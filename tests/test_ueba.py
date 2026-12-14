import json,tempfile,unittest
from pathlib import Path
from quantsoc.core import Store,utcnow
from quantsoc.ueba import evaluation,simulate,assess,fixture,model,ROLES
from quantsoc.adapters import normalize,REVISIONS
from random import Random
class BehaviorTests(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.store=Store(str(Path(tmp.name)/"soc.db"))
 def test_evaluation(self):
  report=evaluation();self.assertEqual(report,evaluation())
  for role in ROLES:
   for classifier in ("isolation_forest","rules","hybrid"):
    m=report["roles"][role][classifier]
    self.assertEqual(m["tp"]+m["fn"],100);self.assertEqual(m["tn"]+m["fp"],900)
    self.assertTrue(0<=m["recall"]<=1 and 0<=m["fpr"]<=1)
 def test_validation_and_hybrid(self):
  for role,r in evaluation()["roles"].items():
   self.assertNotEqual(r["test_seed"],r["policy"]["validation_seed"])
   self.assertGreaterEqual(r["hybrid"]["recall"],r["rules"]["recall"])
   self.assertLessEqual(r["policy"]["validation"]["fpr"],.02)
 def test_record_and_integrity(self):
  for scenario in ("normal_trader","normal_service","unusual_trader","unusual_service"):
   result=simulate(self.store,scenario)
   self.assertEqual(result["analysis"]["alert"],result["result"]["alert"])
   self.assertEqual(result["analysis"]["alert"],result["analysis"]["rule_alert"] or result["analysis"]["ml_alert"])
  records=self.store.state()["behavior"];self.assertEqual(len(records),4);self.assertTrue(all(r["verified"] for r in records))
  with self.store.connect() as db:db.execute("UPDATE behavior_windows SET digest='invalid'")
  self.assertTrue(all(not r["verified"] for r in self.store.state()["behavior"]))
 def test_external_cannot_assert_model_result(self):
  event={"event_id":"external","source":"Infrastructure","event_type":"behavior.anomaly","event_time":utcnow(),"entity_id":"test","asset_id":"test","synthetic":True}
  with self.assertRaises(ValueError):self.store.ingest(event,"Infrastructure")
 def test_model_adapter(self):
  checks={x:True for x in ("approval_signature","release_signature","artifact_digest","evidence_binding","policy","separation")}
  data={"synthetic":True,"source_revision":REVISIONS["ModelFortress"],"run_id":"fixture","events":[{"id":"r1","version":"1.0","scenario":"clean","allowed":True,"checks":checks},{"id":"r2","version":"1.1","scenario":"tamper","allowed":False,"checks":dict(checks,artifact_digest=False)}]}
  events,receipt=normalize("ModelFortress",json.dumps(data).encode())
  self.assertEqual([e["event_type"] for e in events],["release.verified","release.denied"])
  data["events"][1]["allowed"]=True
  with self.assertRaises(ValueError):normalize("ModelFortress",json.dumps(data).encode())
