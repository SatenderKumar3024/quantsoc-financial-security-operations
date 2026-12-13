"""Execute imported upstream results in a clean QuantSOC store and verify repeat delivery."""
import json
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quantsoc.adapters import ingest_export
from quantsoc.core import Store
out=Path(sys.argv[1])
with tempfile.TemporaryDirectory() as d:
    store=Store(str(Path(d)/"integration.db"))
    receipts=[]
    for source,name in [("MarketSentinel","market-export.json"),("TradeShield","trade-export.json"),("ModelFortress","model-export.json")]:
        raw=(out/name).read_bytes()
        receipt=ingest_export(store,source,raw)
        assert receipt["results"] and any(r.get("alert") for r in receipt["results"])
        repeat=ingest_export(store,source,raw)
        assert all(r["duplicate"] for r in repeat["results"])
        receipts.append(receipt)
    state=store.state()
    assert {r["source"] for r in state["analytics"]["sources"]}=={"MarketSentinel","TradeShield","ModelFortress"}
    assert state["metrics"]["critical_open"]==0, "Unverified identity joins must not correlate"
    (out/"integration-receipts.json").write_text(json.dumps(receipts,indent=2)+"\n")
    (out/"integration-state.json").write_text(json.dumps(state,indent=2)+"\n")
    print(json.dumps(state["metrics"]))
