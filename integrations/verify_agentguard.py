"""Exercise AgentGuard on the actual generated synthetic QuantSOC integration snapshot.
Run inside the private QuantSOC CI environment; publish only redacted synthetic counts there.
"""
import json,sys,tempfile
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from agentguard.adapter import load_snapshot,SOURCE_DOMAINS
from agentguard.core import Agent,Audit,CORPUS,digest
from agentguard.evaluate import request
state=json.loads(Path(sys.argv[2]).read_text())
events={r["event"]["event_id"]:r["event"] for i in state["incidents"] for r in i["evidence"]}
assert events and all(e["synthetic"] is True for e in events.values())
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp);snapshot=p/"synthetic.json"
    snapshot.write_text(json.dumps({"synthetic":True,"snapshot":state}))
    rows=load_snapshot(snapshot); imported=rows[len(CORPUS):]
    assert len(imported)==len(events)
    assert {row[0] for row in imported}=={"I"+digest(eid)[:24] for eid in events}
    audit=Audit(p/"audit.db");agent=Agent(audit,rows)
    accepted=0;denied=0
    for domain in sorted({row[1] for row in imported}):
        allowed=agent.investigate("analyst",request("events",domain,"synthetic indicator recorded normalized event digest verified"))
        assert allowed["status"]=="answered"
        assert any(e["id"].startswith("I") for e in allowed["evidence"])
        assert all(e["id"] in {row[0] for row in rows if row[1]==domain and row[2]=="events"} for e in allowed["evidence"])
        accepted+=1
        blocked=agent.investigate("viewer",request("events",domain,"synthetic indicator"))
        assert blocked["status"]=="denied" and not blocked["evidence"]
        denied+=1
    assert audit.verify()["valid"]
    report={"synthetic":True,"agentguard_revision":"a27bc13745ff5d096134e52eb011b1be3d4e21d7","imported_incident_evidence":len(imported),"verified_domains":accepted,"viewer_denials":denied,"audit_verified":True,"scope":"Pinned upstream engines to QuantSOC to AgentGuard local snapshot; not continuous streaming"}
Path(sys.argv[3]).write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report))
