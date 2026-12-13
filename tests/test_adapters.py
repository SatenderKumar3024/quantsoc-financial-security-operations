import json
import tempfile
import unittest
from pathlib import Path
from quantsoc.adapters import REVISIONS, normalize, ingest_export
from quantsoc.core import Store

def payload(source,rows,**kwargs):
    return json.dumps({"synthetic":True,"source_revision":REVISIONS[source],"run_id":"fixture-1",
       ("incidents" if source=="MarketSentinel" else "events"):rows,**kwargs}).encode()

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store=Store(str(Path(self.tmp.name)/"lab.db"))
    def test_market_categories(self):
        rows=[dict(id="I"+str(i),category=k,account="A",instrument="GC-SIM") for i,k in enumerate(["SURVEILLANCE_INDICATOR","MODEL_UNAVAILABLE","INVALID_SIGNATURE"])]
        raw=payload("MarketSentinel",rows)
        events,receipt=normalize("MarketSentinel",raw)
        self.assertEqual([e["event_type"] for e in events],["surveillance.anomaly","surveillance.model_unavailable","surveillance.integrity"])
        self.assertEqual(len(receipt["export_sha256"]),64)
        ingest_export(self.store,"MarketSentinel",raw)
        again=ingest_export(self.store,"MarketSentinel",raw)
        self.assertTrue(all(r["duplicate"] for r in again["results"]))
        self.assertEqual(self.store.state()["metrics"]["alerts"],3)
    def test_gateway_mapping(self):
        rows=[dict(id="R1",identity="A",reason="ORDER_ACCEPTED",decision="ALLOW"),
              dict(id="R2",identity="A",reason="AUTHORIZATION",decision="DENY"),
              dict(id="R3",identity="unknown",reason="INVALID_OR_EXPIRED",decision="DENY"),
              dict(id="R4",identity="A",reason="EXPOSURE_LIMIT",decision="DENY")]
        raw=payload("TradeShield",rows,reviews=[{"id":"R4","band":"REVIEW"}])
        events,_=normalize("TradeShield",raw)
        self.assertEqual([e["event_type"] for e in events],["gateway.decision","identity.authorization_denied","identity.credential_rejected","identity.anomaly"])
    def test_source_namespacing(self):
        m=payload("MarketSentinel",[dict(id="I",category="SURVEILLANCE_INDICATOR",account="A",instrument="GC-SIM")])
        t=payload("TradeShield",[dict(id="I",identity="A",reason="AUTHORIZATION",decision="DENY")])
        self.assertNotEqual(normalize("MarketSentinel",m)[0][0]["entity_id"],normalize("TradeShield",t)[0][0]["entity_id"])
    def test_invalid_exports(self):
        for data in [b'{}',b'[]',b'{"synthetic":false}',payload("TradeShield",[{"id":"X"}]),payload("MarketSentinel",[dict(id="I",category="SURVEILLANCE_INDICATOR",account="A",instrument="GC-SIM")]*2)]:
            with self.assertRaises(ValueError):
                normalize("TradeShield" if b'TradeShield' in data else "MarketSentinel",data)
