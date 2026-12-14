"""Role-aware Isolation Forest over synthetic identity windows; no real employee surveillance."""
from functools import lru_cache
from random import Random
from math import log2, ceil
from statistics import mean
import json
from .core import utcnow
from uuid import uuid4

FEATURES=("request_count","denial_fraction","sensitive_access_count","session_minutes")
ROLES=("trader","service")
VERSION="ueba-hybrid-v2"
def fixture(rng,role,positive=False):
    if role not in ROLES: raise ValueError("Unknown role")
    count=rng.randint(8,26) if role=="trader" else rng.randint(90,220)
    denied=rng.uniform(0,.12)
    sensitive=rng.randint(0,4) if role=="trader" else rng.randint(0,12)
    duration=rng.randint(8,60) if role=="trader" else rng.randint(30,240)
    # Independent fixtures include overlap and legitimate high-volume service sessions.
    if positive:
        if rng.random()<.75: denied=min(1,denied+rng.uniform(.14,.55))
        if rng.random()<.65: sensitive+=rng.randint(2,15)
        if rng.random()<.45: count=int(count*rng.uniform(1.15,1.8))
    return (count,round(denied,6),sensitive,duration)

def c(n):
    return 0 if n<2 else 2*sum(1/i for i in range(1,n))-2*(n-1)/n

class Forest:
    def __init__(self,rows,seed):
        rng=Random(seed);self.size=32
        def grow(data,depth=0):
            if len(data)<2 or depth>=ceil(log2(self.size)):return (len(data),)
            ranges=[(i,min(x[i] for x in data),max(x[i] for x in data)) for i in range(len(FEATURES))]
            ranges=[r for r in ranges if r[1]<r[2]]
            if not ranges:return (len(data),)
            i,lo,hi=rng.choice(ranges);cut=lo+(hi-lo)*max(1e-12,rng.random())
            return (i,cut,grow([x for x in data if x[i]<cut],depth+1),grow([x for x in data if x[i]>=cut],depth+1))
        self.trees=[grow(rng.sample(rows,self.size)) for _ in range(40)]
    def score(self,row):
        def path(tree,depth=0):
            if len(tree)==1:return depth+c(tree[0])
            i,cut,left,right=tree
            return path(left if row[i]<cut else right,depth+1)
        return 2**(-mean(path(t) for t in self.trees)/c(self.size))

@lru_cache(maxsize=2)
def model(role):
    if role not in ROLES:raise ValueError("Unknown role")
    offset=0 if role=="trader" else 10
    rng=Random(100+offset); train=[fixture(rng,role) for _ in range(320)]
    forest=Forest(train,200+offset)
    validation_rng=Random(300+offset)
    scores=sorted(forest.score(fixture(validation_rng,role)) for _ in range(400))
    threshold=scores[ceil(.98*len(scores))-1]
    return forest,threshold,[mean(x[i] for x in train) for i in range(len(FEATURES))]

def rule_decision(role,row):
    return row[1]>=.30 or row[2]>(5 if role=="trader" else 14)

def metrics(labels,decisions):
    tp=sum(y and a for y,a in zip(labels,decisions));fp=sum(not y and a for y,a in zip(labels,decisions))
    tn=sum(not y and not a for y,a in zip(labels,decisions));fn=sum(y and not a for y,a in zip(labels,decisions))
    return {"tp":tp,"fp":fp,"tn":tn,"fn":fn,"precision":tp/(tp+fp) if tp+fp else None,"recall":tp/(tp+fn),"fpr":fp/(fp+tn)}

@lru_cache(maxsize=2)
def hybrid_policy(role):
    forest,legacy,_=model(role)
    seed=400 if role=="trader" else 410
    rng=Random(seed);rows=[];labels=[]
    for i in range(2000):
        positive=i%10==0
        row=fixture(rng,role,positive)
        labels.append(positive);rows.append((rule_decision(role,row),forest.score(row)))
    base=metrics(labels,[rule for rule,score in rows])
    # Fixed search on validation only. A no-ML fallback remains a valid candidate.
    best=None
    for threshold in sorted({1.0,legacy,*[score for rule,score in rows]}):
        result=metrics(labels,[rule or score>threshold for rule,score in rows])
        if result["fpr"]>max(.02,base["fpr"]):continue
        key=(result["recall"],-result["fpr"],threshold)
        if best is None or key>best[0]:best=(key,threshold,result)
    return {"threshold":best[1],"validation_seed":seed,"validation":best[2],"rules_validation":base}

def assess(role,row):
    forest,legacy,baseline=model(role);score=forest.score(row)
    policy=hybrid_policy(role);threshold=policy["threshold"]
    rule=rule_decision(role,row);ml=score>threshold
    return {"model":VERSION,"role":role,"features":dict(zip(FEATURES,row)),"baseline":dict(zip(FEATURES,baseline)),
            "score":score,"threshold":threshold,"alert":rule or ml,"rule_alert":rule,"ml_alert":ml,
            "legacy_threshold":legacy,"scope":"synthetic window; rule OR calibrated ML; score is not probability or proof of misconduct"}

@lru_cache(maxsize=1)
def evaluation():
    out={}
    for role in ROLES:
        seed=600 if role=="trader" else 610
        rng=Random(seed);labels=[];ai=[];rules=[];hybrid=[]
        for i in range(1000):
            positive=i%10==0;row=fixture(rng,role,positive);a=assess(role,row)
            labels.append(positive);ai.append(a["score"]>a["legacy_threshold"])
            rules.append(a["rule_alert"]);hybrid.append(a["alert"])
        h=metrics(labels,hybrid);base=metrics(labels,rules)
        out[role]={"isolation_forest":metrics(labels,ai),"rules":base,"hybrid":h,"n":len(labels),
                   "threshold":hybrid_policy(role)["threshold"],"policy":hybrid_policy(role),"test_seed":seed,
                   "incremental_recall":h["recall"]-base["recall"],"target_met":h["recall"]>=.85 and h["fpr"]<=.02}
    return {"version":VERSION,"roles":out,"scope":"Fresh frozen seeds 600/610; 10% labelled synthetic positives; not real session or incident accuracy",
            "threshold_policy":"Rule OR forest score above threshold selected on separate labelled validation windows (400/410), FPR budget 2%; legacy normal-only forest retained for comparison"}

def simulate(store,scenario):
    if scenario not in ("normal_trader","normal_service","unusual_trader","unusual_service"):raise ValueError("Unknown behavioural scenario")
    role=scenario.split("_")[1];positive=scenario.startswith("unusual")
    # Pick a fixed fixture, not an optimized evasion or attack; report actual decision.
    row=fixture(Random({"normal_trader":701,"normal_service":702,"unusual_trader":703,"unusual_service":704}[scenario]),role,positive)
    result=assess(role,row);result["fixture_label"]=positive;result["scenario"]=scenario
    event={"event_id":"ueba-"+uuid4().hex,"source":"Infrastructure","event_type":"behavior.anomaly" if result["alert"] else "behavior.normal","event_time":utcnow(),
           "entity_id":"synthetic-"+role,"asset_id":"research-and-api-window","synthetic":True}
    return {"analysis":result,"event":event,"result":store.ingest(event,"Infrastructure",analysis=result)}

if __name__=="__main__":print(json.dumps(evaluation(),indent=2))
