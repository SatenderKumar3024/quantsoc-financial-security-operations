"""Execute pinned ModelFortress build and verify its actual releases and inert tamper fixture."""
import copy,json,sys,tempfile
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from fortress import build,verify_release
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp);report=build(p)
    anchors=json.loads((p/"private/anchors.json").read_text())
    events=[]
    for version,name in [("1.0","baseline.json"),("1.1","candidate.json")]:
        bundle=json.loads((p/name).read_text())
        check=verify_release(bundle,anchors)
        events.append({"id":"release-"+version,"version":version,"scenario":"unmodified","allowed":check["allowed"],"checks":check["checks"]})
    candidate=json.loads((p/"candidate.json").read_text())
    changed=copy.deepcopy(candidate);changed["model"]["coef"][0]+=.01
    check=verify_release(changed,anchors)
    assert not check["allowed"] and check["checks"]["artifact_digest"] is False
    events.append({"id":"release-tamper","version":"1.1","scenario":"controlled_artifact_modification","allowed":check["allowed"],"checks":check["checks"]})
    export={"synthetic":True,"source_revision":"1b68121d29c7fb638ffba36ab321bd0c18d2f79a","run_id":"modelfortress-release-fixtures","events":events}
    Path(sys.argv[2]).write_text(json.dumps(export,indent=2)+"\n",encoding="utf-8")
