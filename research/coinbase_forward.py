"""Independent Coinbase spot confirmation pilot; fixed domestic intents."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError
from research.aligned_okx_history import Client,data
from surge.cross_venue import get,normalize,iso,STEP
from surge.altcoin_coverage import listing,mapped,pair,RESTRICTED
from surge.integrated_shadow import digest,MAX_MARKET_AGE
from surge.prebreakout import features,flags,LOOKBACK
from surge.venue_volume import domestic_bars,anomaly
from surge.second_leg_replay import HORIZON,TARGET
from surge.evaluation_core import evaluate_path,next_open
from surge.cross_venue import fetch_pair
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

ASSETS=("LINK","AAVE","ARB","OP","ENS","LDO","CRV","COMP")
VENUES=("upbit","coinbase")
MAX_CALLS=2+2*len(ASSETS)
MODE="coinbase_forward_v1"
WORKFLOW=".github/workflows/coinbase-forward.yml"
MODULE="research/coinbase_forward.py"
ERRORS=(ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError)

def list_req(v):
    return (v,"/market/all",{"is_details":"true"}) if v=="upbit" else (v,"/products",{})
def candle_req(a,v,t):
    m=pair(a,v)
    if v=="upbit":
        return v,"/candles/minutes/5",{"market":m,"count":48,"to":iso(t)}
    return v,"/products/"+m+"/candles",{"granularity":STEP,"start":iso(t-48*STEP),"end":iso(t)}

def capture(client=None,t=None):
    c=client if client is not None else Client(lambda v,p,args:get(v,p,**args))
    t=(int(time.time())-60)//STEP*STEP if t is None else t
    listings={v:c.get(*list_req(v),t) for v in VENUES}
    entries={v:listing(v,r["raw"]) if r["status"]=="received" else None for v,r in listings.items()}
    rows={}
    for a in ASSETS:
        rows[a]={}
        for v in VENUES:
            req=candle_req(a,v,t)
            permitted=all(mapped(a,w,entries[w])=="provisional_mapping" for w in ("upbit",v))
            rows[a][v]=c.get(*req,t) if permitted else dict(zip(("venue","path","params"),req),status="identity_unconfirmed")
    return {"cutoff":t,"listings":listings,"rows":rows,"calls":c.calls,"halted":c.halted}

def predict(s,now):
    t=s["cutoff"]
    if type(t) is not int or t%STEP or t>now or type(s["calls"]) is not int or not 0<=s["calls"]<=MAX_CALLS or set(s["rows"])!=set(ASSETS) or set(s["listings"])!=set(VENUES):
        raise ValueError("Invalid snapshot")
    entries={}
    for v in VENUES:
        raw=data(s["listings"][v],*list_req(v),t,now)
        entries[v]=listing(v,raw) if raw is not None else None
    rows={}
    for a in ASSETS:
        if set(s["rows"][a])!=set(VENUES):raise ValueError("Invalid venue set")
        states={};bars={}
        for v in VENUES:
            state=mapped(a,v,entries[v]);states[v]=state
            req=s["rows"][a][v]
            raw=data(req,*candle_req(a,v,t),t,now)
            if state!="provisional_mapping" or mapped(a,"upbit",entries["upbit"])!="provisional_mapping":
                continue
            if raw is None:
                states[v]=req["status"];continue
            try:
                bs=normalize(v,raw,t-48*STEP,t,pair(a,v))
                if all(k in bs for k in range(t-LOOKBACK*STEP,t,STEP)):
                    bars[v]=bs;states[v]="ready"
                else:states[v]="insufficient"
            except ERRORS:
                states[v]="invalid_observation"
        f=None
        if "upbit" in bars:
            b=domestic_bars(bars["upbit"])
            seq=[b.get(k) for k in range(t-LOOKBACK*STEP,t,STEP)]
            if all(x is not None for x in seq):f=features(seq,t)
        c=anomaly(bars["coinbase"],t) if "coinbase" in bars else None
        rows[a]={"states":states,"baseline":None if f is None else bool(flags(f)["compression"]),
                 "coinbase_confirmation":None if c is None else c["positive_confirmation"],
                 "coinbase_features":c}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"source_sha256":digest(s),
            "status":"ready" if now-t<=MAX_MARKET_AGE else "stale",
            "rows":rows,"target":TARGET,"horizon_seconds":HORIZON,"promotion_allowed":False}

def validate(s,p,published,now):
    if p!=predict(s,p["generated_at"]):raise ValueError("Prediction mismatch")
    t=p["cutoff"];g=p["generated_at"]
    if p["status"]!="ready" or not t<=g<=published<=now or published-t>MAX_MARKET_AGE:
        raise ValueError("Invalid publication chronology")

def summarize(p,labels):
    baseline=[a for a,r in p["rows"].items() if r["baseline"] is True]
    if set(labels)!=set(baseline) or any(x not in ("positive","negative","unknown") for x in labels.values()):
        raise ValueError("Label universe mismatch")
    groups={"baseline_all":baseline,
        "common_support":[a for a in baseline if p["rows"][a]["coinbase_confirmation"] is not None],
        "confirmed":[a for a in baseline if p["rows"][a]["coinbase_confirmation"] is True],
        "rejected":[a for a in baseline if p["rows"][a]["coinbase_confirmation"] is False],
        "external_unknown":[a for a in baseline if p["rows"][a]["coinbase_confirmation"] is None]}
    result={}
    for k,assets in groups.items():
        n=len(assets);pos,neg,unk=[sum(labels[a]==s for a in assets) for s in ("positive","negative","unknown")]
        result[k]={"assets":assets,"count":n,"positive":pos,"negative":neg,"unknown":unk,
                   "precision_bounds":[pos/n,(pos+unk)/n] if n else None}
    return result

def grade(p,published,now,fetch=fetch_pair):
    if now<published+HORIZON+60:raise ValueError("Outcome pending")
    entry=next_open(published,STEP);end=published+HORIZON;stop=int(end//STEP)*STEP
    labels={};halt=False
    for a,r in p["rows"].items():
        if r["baseline"] is not True:continue
        labels[a]="unknown"
        if halt:continue
        try:
            b=domestic_bars(fetch("upbit",pair(a,"upbit"),entry,stop))
            o=evaluate_path(b,published,entry,stop,STEP,TARGET,missing_policy="full_horizon")
            if o is not None:labels[a]="positive" if o.hit else "negative"
        except HTTPError as e:
            if e.code in RESTRICTED:halt=True
        except (OSError,)+ERRORS:
            pass
        time.sleep(.25)
    return {"mode":"coinbase_forward_grade_v1","published_at":published,"labels":labels,
            "groups":summarize(p,labels),"promotion_allowed":False,
            "limitations":["One fixed eight-asset receipt, not market-wide recall.",
            "Coinbase volume is unsigned; not signed buy flow or causality.",
            "Full observed outcome path, no independent parent reconciliation or actual fills."]}

def verify_code(repo,sha):
    commit=api(f"repos/{repo}/git/commits/{sha}")
    def tree(s):
        return {x["path"]:x["sha"] for x in api(f"repos/{repo}/git/trees/{s}")["tree"]}
    root=tree(commit["tree"]["sha"])
    research=tree(root["research"])
    workflows=tree(tree(root[".github"])["workflows"])
    expected={"surge":root["surge"],MODULE:research["coinbase_forward.py"],
              WORKFLOW:workflows["coinbase-forward.yml"],
              "research/aligned_okx_history.py":research["aligned_okx_history.py"]}
    for path,blob in expected.items():
        actual=subprocess.check_output(["git","rev-parse","HEAD:"+path],text=True).strip()
        if actual!=blob:raise ValueError("Source dependency changed: "+path)

def restore(repo,run_id):
    meta=api(f"repos/{repo}");rid=meta["id"];run=api(f"repos/{repo}/actions/runs/{run_id}")
    if (run["id"]!=run_id or run["conclusion"]!="success" or run["event"]!="workflow_dispatch"
        or run["head_branch"]!=meta["default_branch"] or run["repository"]["id"]!=rid
        or run["head_repository"]["id"]!=rid or run["path"].split("@")[0]!=WORKFLOW
        or run["run_attempt"]!=1):
        raise ValueError("Untrusted source run")
    verify_code(repo,run["head_sha"])
    aa=artifacts(repo,run,f"coinbase-intent-{run_id}-1",16*1024*1024)
    if len(aa)!=1:raise ValueError("Missing or ambiguous intent")
    a,z=download(repo,aa[0],run,rid,16*1024*1024)
    raw=members(z,{"snapshot.json":16*1024*1024,"prediction.json":128*1024})
    pub=utc(a["created_at"]).timestamp()+1
    if pub<utc(run["run_started_at"]).timestamp():raise ValueError("Artifact precedes run")
    return json.loads(raw["snapshot.json"]),json.loads(raw["prediction.json"]),pub

def main():
    p=argparse.ArgumentParser();p.add_argument("--run-id",type=int);a=p.parse_args()
    root=Path("coinbase-forward-output");root.mkdir(exist_ok=False)
    if a.run_id is None:
        s=capture();pred=predict(s,time.time())
        for name,obj in (("snapshot",s),("prediction",pred)):
            (root/(name+".json")).write_text(json.dumps(obj,allow_nan=False),encoding="utf-8")
        print("COINBASE_INTENT "+json.dumps(pred,allow_nan=False),flush=True)
    else:
        s,pred,pub=restore(os.environ["GITHUB_REPOSITORY"],a.run_id)
        now=time.time();validate(s,pred,pub,now);r=grade(pred,pub,now)
        (root/"outcomes.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
        print("COINBASE_GRADE "+json.dumps(r,allow_nan=False),flush=True)

if __name__=="__main__":main()
