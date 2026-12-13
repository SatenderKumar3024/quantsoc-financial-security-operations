"""Run the pinned MarketSentinel engine and export its actual synthetic incidents."""
import json
import sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from marketsentinel.detection import Detector
from marketsentinel.pipeline import run
fixture=run(Detector(42),4042,"GC-SIM","integrity",80)
assert fixture["incidents"], "Expected integrity fixture incidents"
out={"synthetic":True,"source_revision":"4fc052ed7c2efb60aa88ad863cc9ccb4beb21105",
     "run_id":"marketsentinel-integrity-4042","incidents":fixture["incidents"]}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
