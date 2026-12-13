"""Normalize explicit synthetic upstream exports; never connect to real trading systems."""
import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from .core import Store, validate, canonical

ANCHOR = "2026-01-01T00:00:00+00:00"
MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 2000
REVISIONS = {
    "MarketSentinel": "4fc052ed7c2efb60aa88ad863cc9ccb4beb21105",
    "TradeShield": "82166b1087b938fec7b0490926999d21639df7bb",
    "ModelFortress": "1b68121d29c7fb638ffba36ab321bd0c18d2f79a",
}

def token(value):
    return hashlib.sha256(str(value).encode()).hexdigest()[:24]

def text_id(value):
    if not isinstance(value,str) or not 1 <= len(value) <= 128:
        raise ValueError("Invalid source identifier")
    return value

def normalize(source, raw):
    if source not in REVISIONS or not isinstance(raw,bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("Unsupported source or input size")
    data=json.loads(raw)
    if not isinstance(data,dict) or data.get("synthetic") is not True:
        raise ValueError("Explicit synthetic export required")
    if data.get("source_revision") != REVISIONS[source]:
        raise ValueError("Unsupported upstream revision")
    rows=data.get("incidents" if source=="MarketSentinel" else "events")
    if not isinstance(rows,list) or len(rows)>MAX_ROWS:
        raise ValueError("Invalid export rows")
    fingerprint=hashlib.sha256(raw).hexdigest()
    run=text_id(data.get("run_id"))
    anchor=datetime.fromisoformat(ANCHOR)
    seen=set()
    events=[]
    refs=[]
    reviews=data.get("reviews",[]) if source=="TradeShield" else []
    if not isinstance(reviews,list) or len(reviews)>MAX_ROWS or any(not isinstance(r,dict) for r in reviews):
        raise ValueError("Invalid review list")
    review_ids={text_id(r.get("id")) for r in reviews if r.get("band")=="REVIEW"}
    for index,row in enumerate(rows):
        if not isinstance(row,dict):
            raise ValueError("Invalid export row")
        upstream_id=text_id(row.get("id"))
        if upstream_id in seen:
            raise ValueError("Duplicate upstream row ID")
        seen.add(upstream_id)
        if source=="MarketSentinel":
            category=text_id(row.get("category"))
            account=text_id(row.get("account"))
            instrument=text_id(row.get("instrument"))
            kind=("surveillance.anomaly" if category=="SURVEILLANCE_INDICATOR" else
                  "surveillance.model_unavailable" if category=="MODEL_UNAVAILABLE" else "surveillance.integrity")
            identity=account
            asset=instrument
        elif source=="ModelFortress":
            category=text_id(row.get("scenario"))
            identity="model-release-service"
            asset="surveillance-"+text_id(row.get("version"))
            allowed=row.get("allowed"); checks=row.get("checks")
            if type(allowed) is not bool or not isinstance(checks,dict) or not checks or any(type(v) is not bool for v in checks.values()) or allowed!=(len(checks)==6 and all(checks.values())):
                raise ValueError("Invalid model verification outcome")
            kind="release.verified" if allowed else "release.denied"
        else:
            category=text_id(row.get("reason"))
            identity=text_id(row.get("identity"))
            asset="GOLD-DEMO"
            decision=row.get("decision")
            if decision not in ("ALLOW","DENY"):
                raise ValueError("Invalid gateway decision")
            kind=("identity.authorization_denied" if decision=="DENY" and category=="AUTHORIZATION" else
                  "identity.credential_rejected" if decision=="DENY" and category=="INVALID_OR_EXPIRED" else
                  "identity.anomaly" if upstream_id in review_ids else "gateway.decision")
        # Source-specific namespace: equal account names are NOT proof of shared identity.
        # Relative synthetic sequence is anchored to a declared fixed UTC time, not real event time.
        event={"event_id":source.lower()+":"+token(run)+":"+token(upstream_id),
               "source":source,"event_type":kind,"event_time":(anchor+timedelta(seconds=index)).isoformat(),
               "entity_id":source.lower()+":"+token(run)+":"+token(identity),
               "asset_id":source.lower()+":"+token(asset),"synthetic":True}
        validate(event,source)
        events.append(event)
        refs.append({"upstream_id":upstream_id,"category":category,"event_id":event["event_id"]})
    return events, {"source":source,"source_revision":REVISIONS[source],"run_id":run,
        "export_sha256":fingerprint,"time_basis":"synthetic sequence anchored at "+ANCHOR,
        "mapping":refs,"synthetic":True,"authenticity":"caller-supplied export; not signature verification"}

def ingest_export(store,source,raw):
    events,receipt=normalize(source,raw)
    results=[store.ingest(e,source) for e in events]
    receipt["results"]=results
    return receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",choices=sorted(REVISIONS))
    p.add_argument("export",type=Path)
    p.add_argument("--db",type=Path,default=Path("quantsoc.db"))
    p.add_argument("--receipt",type=Path)
    args=p.parse_args()
    with args.export.open("rb") as stream:
        raw=stream.read(MAX_BYTES+1)
    # Trusted local operator CLI; does not pass through HTTP bearer authorization.
    receipt=ingest_export(Store(str(args.db)),args.source,raw)
    if args.receipt:
        args.receipt.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))
if __name__=="__main__":
    main()
