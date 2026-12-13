import argparse
import json
import math
import platform
import statistics
import sys
import tempfile
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quantsoc.core import Store

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--runs",type=int,default=100)
    args=p.parse_args()
    if not 1<=args.runs<=10000:
        p.error("runs must be 1..10000")
    with tempfile.TemporaryDirectory() as d:
        s=Store(str(Path(d)/"benchmark.db"))
        samples=[]
        start=time.perf_counter()
        for _ in range(args.runs):
            t=time.perf_counter()
            s.replay()
            samples.append((time.perf_counter()-t)*1000)
        elapsed=time.perf_counter()-start
        events=s.state()["metrics"]["events"]
    print(json.dumps({"python":platform.python_version(),"platform":platform.platform(),"runs":args.runs,"events":events,"seconds":elapsed,"events_per_second":events/elapsed,"median_ms":statistics.median(samples),"p95_ms":sorted(samples)[math.ceil(.95*len(samples))-1]},indent=2))
if __name__=="__main__":
    main()
