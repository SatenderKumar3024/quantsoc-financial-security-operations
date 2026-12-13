import tempfile
import unittest
from pathlib import Path
from quantsoc.core import Store, utcnow
from quantsoc.simulation import Playback

class PlaybackTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s=Store(str(Path(self.tmp.name)/"lab.db"))
        self.p=Playback(self.s)
    def test_incremental_stream(self):
        r=self.p.start("stream")
        self.assertEqual(r["total"],15)
        self.assertEqual(self.s.state()["metrics"]["events"],0)
        counts=[]
        for i in range(r["total"]):
            step=self.p.step(r["run_id"],i)
            counts.append(self.s.state()["metrics"]["events"])
            self.assertEqual(step["cursor"],i+1)
            self.assertEqual(len(step["stages"]),6)
        self.assertEqual(counts[:3],[1,2,3])
        self.assertEqual(counts[-1],14)
        self.assertTrue(step["complete"])
        self.assertEqual(self.s.state()["metrics"]["critical_open"],1)
        self.assertEqual(len(self.s.state()["analytics"]["recent_seconds"]),30)
    def test_retry_and_duplicate(self):
        r=self.p.start("duplicate")
        a=self.p.step(r["run_id"],0)
        self.assertEqual(a,self.p.step(r["run_id"],0))
        self.assertEqual(self.s.state()["metrics"]["events"],1)
        b=self.p.step(r["run_id"],1)
        self.assertTrue(b["result"]["duplicate"])
        self.assertEqual(b["stages"][-1]["status"],"skipped")
        self.assertEqual(self.s.state()["metrics"]["events"],1)
    def test_bad_cursor(self):
        r=self.p.start("mixed")
        for cursor in [-1,True,"0",1]:
            with self.assertRaises(ValueError):
                self.p.step(r["run_id"],cursor)
        self.assertEqual(self.s.state()["metrics"]["events"],0)
    def test_only_intended_event_types_correlate(self):
        now=utcnow()
        common=dict(event_time=now,entity_id="shared",asset_id="fixture",synthetic=True)
        a=self.s.ingest(dict(common,event_id="1",source="ModelFortress",event_type="release.denied"),"ModelFortress")
        b=self.s.ingest(dict(common,event_id="2",source="TradeShield",event_type="identity.authorization_denied"),"TradeShield")
        self.assertNotEqual(a["incident_id"],b["incident_id"])
        self.assertEqual(self.s.state()["metrics"]["critical_open"],0)
    def test_rolling_buckets(self):
        self.s.replay("mixed")
        rows=self.s.state()["analytics"]["recent_seconds"]
        self.assertEqual(len(rows),30)
        self.assertEqual(sum(r["count"] for r in rows),5)
        self.assertTrue(any(r["count"]==0 for r in rows))
