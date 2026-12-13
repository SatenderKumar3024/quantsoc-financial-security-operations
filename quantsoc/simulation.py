"""Bounded, request-driven synthetic playback. No background or external actions."""
import threading
import uuid
from collections import OrderedDict
from datetime import datetime, timezone, timedelta
from time import perf_counter

OPTIONS = {
    "correlation": [("TradeShield","identity.anomaly"),("ModelFortress","release.denied")],
    "market": [("MarketSentinel","surveillance.anomaly")],
    "identity": [("TradeShield","identity.anomaly")],
    "model": [("ModelFortress","release.denied")],
    "availability": [("Infrastructure","feed.interrupted")],
    "benign": [("TradeShield","health.ok"),("Infrastructure","health.ok")],
    "duplicate": [("TradeShield","identity.anomaly")],
    "unrelated": [("TradeShield","identity.anomaly"),("ModelFortress","release.denied")],
    "outside_window": [("TradeShield","identity.anomaly"),("ModelFortress","release.denied")],
    "mixed": [("MarketSentinel","surveillance.anomaly"),("Infrastructure","feed.interrupted"),
              ("TradeShield","health.ok"),("TradeShield","identity.anomaly"),("ModelFortress","release.denied")],
    "stream": [("Infrastructure","health.ok"),("TradeShield","health.ok"),
               ("MarketSentinel","surveillance.anomaly"),("TradeShield","identity.credential_rejected"),
               ("Infrastructure","feed.interrupted"),("TradeShield","identity.anomaly"),
               ("ModelFortress","release.denied"),("MarketSentinel","surveillance.integrity"),
               ("TradeShield","identity.authorization_denied"),("MarketSentinel","health.ok"),
               ("ModelFortress","health.ok"),("Infrastructure","health.ok"),
               ("MarketSentinel","surveillance.model_unavailable"),("TradeShield","health.ok")],
}

def plan(scenario):
    if not isinstance(scenario,str) or scenario not in OPTIONS:
        raise ValueError("Unknown scenario")
    entity="lab-"+uuid.uuid4().hex
    now=datetime.now(timezone.utc)
    events=[]
    for index,(source,kind) in enumerate(OPTIONS[scenario]):
        e={"event_id":uuid.uuid4().hex,"source":source,"event_type":kind,
           "event_time":(now+timedelta(seconds=-301 if scenario=="outside_window" and index==0 else 0)).isoformat(),
           "entity_id":entity if scenario!="unrelated" or index==0 else entity+"-other",
           "asset_id":"synthetic-"+source.lower(),"synthetic":True}
        events.append(e)
        if scenario=="duplicate" or (scenario=="stream" and index==7):
            events.append(dict(e))
    return events

class Playback:
    """A cursor advances only after a committed ingest; repeated cursor requests are idempotent."""
    def __init__(self,store,max_runs=16):
        self.store=store
        self.max_runs=max_runs
        self.runs=OrderedDict()
        self.lock=threading.Lock()
    def start(self,scenario):
        events=plan(scenario)
        with self.lock:
            run_id=uuid.uuid4().hex
            self.runs[run_id]={"events":events,"results":[],"scenario":scenario}
            while len(self.runs)>self.max_runs:
                self.runs.popitem(last=False)
            return {"run_id":run_id,"scenario":scenario,"cursor":0,"total":len(events),"complete":False}
    def step(self,run_id,cursor):
        if not isinstance(run_id,str) or type(cursor) is not int or cursor<0:
            raise ValueError("Invalid playback cursor")
        with self.lock:
            run=self.runs.get(run_id)
            if run is None:
                raise ValueError("Unknown or expired playback; prepare a new run")
            self.runs.move_to_end(run_id)
            results,events=run["results"],run["events"]
            if cursor<len(results):
                return dict(results[cursor])
            if cursor!=len(results) or cursor>=len(events):
                raise ValueError("Invalid or completed playback cursor")
            event=events[cursor]
            started=perf_counter()
            result=self.store.ingest(event,event["source"])
            elapsed=(perf_counter()-started)*1000
            # Logical outcomes reconstructed from the committed transaction, not
            # instrumented per-stage wall-clock spans. The browser only replays them.
            duplicate=result["duplicate"]
            alert=not duplicate and result["alert"]
            stages=[
                {"stage":"Producer delivery","status":"received",
                 "detail":event["source"]+" · "+event["event_type"]+" · synthetic planned input"},
                {"stage":"Schema and source","status":"accepted",
                 "detail":"Exact event schema, UTC timestamp and expected producer accepted by Store.ingest."},
                {"stage":"Deduplication","status":"duplicate" if duplicate else "new",
                 "detail":("Existing identical event; no second write." if duplicate else "New identifier accepted.")+" ID: "+event["event_id"]},
                {"stage":"Detection","status":"skipped" if duplicate else "matched" if alert else "no match",
                 "detail":"Not re-evaluated on duplicate." if duplicate else ("Rule matched: "+event["event_type"] if alert else "No configured rule matched the event type.")},
                {"stage":"Incident","status":"skipped" if duplicate else ("correlated" if result.get("correlated") else "created") if alert else "none",
                 "detail":("Incident "+result["incident_id"]+" · "+result["severity"] if alert else "No incident action; duplicate." if duplicate else "No alert; no incident created.")},
                {"stage":"Persistence and audit","status":"skipped" if duplicate else "committed",
                 "detail":"Original record retained; no duplicate audit write." if duplicate else "New event and applicable alert, evidence and audit records committed in one SQLite transaction."},
            ]
            response={"run_id":run_id,"scenario":run["scenario"],"cursor":cursor+1,"total":len(events),
                      "complete":cursor+1==len(events),"event":event,"result":result,
                      "stages":stages,"processing_ms":round(elapsed,4)}
            results.append(response)
            return dict(response)
