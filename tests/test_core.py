import tempfile
import unittest
from pathlib import Path
from quantsoc.core import Store, utcnow

class LabTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s = Store(str(Path(self.tmp.name)/"lab.db"))
    def event(self, source="TradeShield", kind="identity.anomaly", ident="e1", entity="account"):
        return dict(event_id=ident,source=source,event_type=kind,event_time=utcnow(),
                    entity_id=entity,asset_id="lab",synthetic=True)
    def test_duplicate_and_conflict(self):
        e=self.event()
        self.s.ingest(e,"TradeShield")
        self.assertTrue(self.s.ingest(e,"TradeShield")["duplicate"])
        with self.assertRaises(ValueError):
            self.s.ingest(dict(e,entity_id="other"),"TradeShield")
        self.assertEqual(self.s.state()["metrics"]["events"],1)
    def test_source_and_schema(self):
        for e,source in [(self.event(),"ModelFortress"),(dict(self.event(),synthetic=False),"TradeShield"),(dict(self.event(),event_time="bad"),"TradeShield")]:
            with self.assertRaises(ValueError):
                self.s.ingest(e,source)
    def test_correlation(self):
        a,b=self.s.replay()
        self.assertEqual(a["incident_id"],b["incident_id"])
        self.assertEqual(self.s.state()["metrics"]["critical_open"],1)
        self.assertEqual(len(self.s.state()["incidents"][0]["evidence"]),2)
    def test_negative_correlation(self):
        a=self.s.ingest(self.event(),"TradeShield")
        b=self.s.ingest(self.event("ModelFortress","release.denied","e2","different"),"ModelFortress")
        self.assertNotEqual(a["incident_id"],b["incident_id"])
    def test_benign(self):
        a=self.s.ingest(self.event(kind="health.ok"),"TradeShield")
        self.assertFalse(a["alert"])
    def test_response(self):
        a,_=self.s.replay()
        i=a["incident_id"]
        self.s.transition(i,"investigate","analyst")
        self.s.transition(i,"request","analyst")
        with self.assertRaises(PermissionError):
            self.s.transition(i,"approve","analyst")
        self.s.transition(i,"approve","approver")
        self.s.transition(i,"recover","analyst")
        self.s.transition(i,"resolve","analyst")
        self.assertEqual(self.s.state()["metrics"]["open_incidents"],0)
    def test_modified_evidence_blocks_response(self):
        a,_=self.s.replay()
        i=a["incident_id"]
        self.s.transition(i,"investigate","analyst")
        self.s.transition(i,"request","analyst")
        with self.s.connect() as db:
            db.execute("UPDATE events SET digest='modified' WHERE id=?", (a["event_id"],))
        with self.assertRaises(ValueError):
            self.s.transition(i,"approve","approver")
        self.assertEqual(self.s.state()["incidents"][0]["status"],"awaiting_approval")

if __name__=="__main__":
    unittest.main()
