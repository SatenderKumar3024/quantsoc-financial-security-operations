"""Build standalone offline playback from actual Python engine states."""
import json
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quantsoc.core import Store
from quantsoc.simulation import Playback, OPTIONS
from quantsoc.ueba import evaluation
ROOT=Path(__file__).resolve().parents[1]
def main():
    snapshots={}
    frames={}
    with tempfile.TemporaryDirectory() as d:
        for name in OPTIONS:
            store=Store(str(Path(d)/(name+".db")))
            player=Playback(store)
            run=player.start(name)
            frame=[{"state":store.state(),"step":None}]
            results=[]
            for cursor in range(run["total"]):
                step=player.step(run["run_id"],cursor)
                results.append(step["result"])
                frame.append({"state":store.state(),"step":step})
            frames[name]=frame
            snapshots[name]={"result":results,"state":frame[-1]["state"]}
        store=Store(str(Path(d)/"mixed.db"))
        incident=next(i for i in store.state()["incidents"] if i["severity"]=="critical")
        for action,role in [("investigate","analyst"),("request","analyst"),("approve","approver"),("recover","analyst"),("resolve","analyst")]:
            result=store.transition(incident["id"],action,role)
            snapshots["recorded_"+action]={"result":result,"state":store.state()}
    if len(sys.argv)>1:
        state=json.loads(Path(sys.argv[1]).read_text())
        snapshots["upstream_imports"]={"result":{"recorded":True},"state":state}
    html=(ROOT/"quantsoc/index.html").read_text()
    encoded=json.dumps({"snapshots":snapshots,"frames":frames,"ueba":evaluation()},separators=(",",":"),allow_nan=False).replace("<","\\u003c")
    marker="const OFFLINE_DATA = null;"
    if html.count(marker)!=1:
        raise RuntimeError("Offline data marker missing or duplicated")
    html=html.replace(marker,"const OFFLINE_DATA = "+encoded+";")
    out=ROOT/"docs/replay.html"
    out.write_text(html,encoding="utf-8")
    (ROOT/"docs/visual-lab.html").write_text(html,encoding="utf-8")
    print("Generated",out,len(snapshots),"snapshots",sum(len(f) for f in frames.values()),"playback frames")
if __name__=="__main__":
    main()
