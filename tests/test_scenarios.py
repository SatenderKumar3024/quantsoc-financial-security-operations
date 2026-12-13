import tempfile
import unittest
from pathlib import Path
from quantsoc.core import Store

class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store=Store(str(Path(self.tmp.name)/"lab.db"))
    def test_negative_controls(self):
        self.store.replay("benign")
        self.assertEqual(self.store.state()["metrics"]["alerts"],0)
        self.store.replay("unrelated")
        self.store.replay("outside_window")
        self.assertEqual(self.store.state()["metrics"]["open_incidents"],4)
        self.assertEqual(self.store.state()["metrics"]["critical_open"],0)
    def test_duplicate_fixture(self):
        results=self.store.replay("duplicate")
        self.assertTrue(results[1]["duplicate"])
        self.assertEqual(self.store.state()["metrics"]["events"],1)
    def test_mixed_analytics(self):
        self.store.replay("mixed")
        s=self.store.state()
        self.assertEqual(s["metrics"]["events"],5)
        self.assertEqual(s["metrics"]["alerts"],4)
        self.assertEqual(s["metrics"]["open_incidents"],3)
        self.assertEqual(s["analytics"]["evidence_count"],4)
        self.assertEqual(sum(r["count"] for r in s["analytics"]["sources"]),5)
        self.assertEqual(sum(r["count"] for r in s["analytics"]["severity"]),3)
    def test_unknown_scenario(self):
        with self.assertRaises(ValueError):
            self.store.replay("unknown")
    def test_all_single_sources(self):
        for name in ("market","identity","model","availability"):
            self.store.replay(name)
        self.assertEqual(self.store.state()["metrics"]["open_incidents"],4)
