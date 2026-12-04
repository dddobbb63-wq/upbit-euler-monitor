"""Fixed common-support family comparison; research only, no production scores."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from research.wallet_reaction import capture as wallet_capture,predict as wallet_predict,grade as wallet_grade
from research.aligned_okx_history import Client,data,oi_history,OI_PATH,okx_contract
from research.coinbase_forward import candle_req
from surge.cross_venue import normalize,STEP
from surge.altcoin_coverage import pair
from surge.integrated_shadow import digest,MAX_MARKET_AGE
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

ASSETS=("LINK","AAVE","COMP")
FAMILIES=("coinbase","okx","wallet")
MODE="family_comparison_v1"
WORKFLOW=".github/workflows/family-comparison.yml"
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)
MAX_OI_CALLS=2*len(ASSETS)

def requests(a):
    symbol=a+"-USDT-SWAP"
    return {"instrument":("okx","/api/v5/public/instruments",{"instType":"SWAP","instId":symbol}),
            "oi":("okx",OI_PATH,{"instId":symbol,"period":"5m","limit":100})}

def capture():
    base=wallet_capture();t=base["spot"]["cutoff"]
    c=Client();rows={}
    for a in ASSETS:
        req=requests(a)
        ins=c.get(*req["instrument"],t)
        good=False
        if ins["status"]=="received":
            try:good=okx_contract(ins["raw"]["data"],a,a+"-USDT-SWAP")
            except ERRORS:pass
        oi=c.get(*req["oi"],t) if good else dict(zip(("venue","path","params"),req["oi"]),status="identity_unconfirmed")
        rows[a]={"instrument":ins,"oi":oi}
    return {"base":base,"okx":rows,"oi_calls":c.calls,"halted":c.halted}

def classify_oi(history,spot_return):
    x=(history or {}).get("changes",{}).get("4")
    if x is None or spot_return is None:return None
    # Pre-existing fixed V10.11 exploratory screen, not trained.
    return bool(-.01<=spot_return<=.02 and x>=.05)

def predict(s,now):
    if set(s["okx"])!=set(ASSETS) or type(s["oi_calls"]) is not int or not 0<=s["oi_calls"]<=MAX_OI_CALLS:
        raise ValueError("Invalid OI source")
    w=wallet_predict(s["base"],now);t=w["cutoff"]
    rows={}
    for a in ASSETS:
        r=w["rows"][a];market=r["spot"];history=None;spot_return=None;error=None
        req=requests(a);raw=s["okx"][a]
        if set(raw)!=set(req):raise ValueError("Invalid request universe")
        try:
            ins=data(raw["instrument"],*req["instrument"],t,now)
            oi=data(raw["oi"],*req["oi"],t,now)
            if ins is not None and oi is not None and okx_contract(ins,a,a+"-USDT-SWAP"):
                history=oi_history(oi,t)
            if market["states"]["upbit"]=="ready":
                source=s["base"]["spot"]["rows"][a]["upbit"]
                bars=normalize("upbit",data(source,*candle_req(a,"upbit",t),t,now),t-48*STEP,t,pair(a,"upbit"))
                if all(k in bars for k in range(t-3600,t,STEP)):
                    spot_return=bars[t-STEP].c/bars[t-3600].o-1
        except ERRORS as e:
            error=type(e).__name__
            history=None;spot_return=None
        ev=r["event"]
        signals={"coinbase":market["coinbase_confirmation"],
                 "okx":classify_oi(history,spot_return),
                 "wallet":None if ev is None else ev["large_activity"]}
        rows[a]={"eligible":r["eligible"],"domestic_ready":market["states"]["upbit"]=="ready",
                 "compression":market["baseline"],"signals":signals,"oi":history,"spot_return_1h":spot_return,
                 "error":error}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"source_sha256":digest(s),
            "status":w["status"],"rows":rows,"wallet_prediction":w,"promotion_allowed":False,
            "limitations":["Fixed three-asset research cohort, provisional identity.",
            "Wallet activity is unsigned and is not a bullish signal. OI is unsigned.",
            "All comparisons require identical observed support within each arm; no fitted weights.",
            "One receipt is not predictive validation; no production change."]}

def validate(s,p,pub,now):
    if p!=predict(s,p["generated_at"]):raise ValueError("Prediction mismatch")
    if p["status"]!="ready" or not p["cutoff"]<=p["generated_at"]<=pub<=now or pub-p["cutoff"]>MAX_MARKET_AGE:
        raise ValueError("Invalid publication chronology")

def compare(p,outcomes):
    eligible=[a for a,r in p["rows"].items() if r["eligible"]]
    if set(outcomes)!=set(eligible):raise ValueError("Outcome universe mismatch")
    # All family comparisons use identical baseline-eligible and observed cohorts.
    common=[a for a in eligible if all(p["rows"][a]["signals"][f] is not None for f in FAMILIES)]
    def metrics(assets):
        known=[outcomes[a]["14400"] for a in assets if outcomes[a]["14400"]["status"]=="observed"]
        n=len(assets);hits=sum(r["hit_5pct"] for r in known);u=n-len(known)
        return {"assets":assets,"n":n,"hits":hits,"unknown":u,
                "hit_rate_bounds":[hits/n,(hits+u)/n] if n else None,
                "mean_net_close_return":sum(r["modeled_net_close_return"] for r in known)/len(known) if known else None}
    out={}
    for f in FAMILIES:
        observed=[a for a in eligible if p["rows"][a]["signals"][f] is not None]
        out[f]={"matched_baseline":metrics(observed),
                "present":metrics([a for a in observed if p["rows"][a]["signals"][f] is True]),
                "absent":metrics([a for a in observed if p["rows"][a]["signals"][f] is False]),
                "missing":metrics([a for a in eligible if a not in observed]),
                "all_family_present":metrics([a for a in common if p["rows"][a]["signals"][f] is True]),
                "all_family_absent":metrics([a for a in common if p["rows"][a]["signals"][f] is False])}
    # A descriptive joint state, never a directional score or independent votes.
    joint={}
    for a in common:
        key="".join("1" if p["rows"][a]["signals"][f] else "0" for f in FAMILIES)
        joint.setdefault(key,[]).append(a)
    return {"baseline":metrics(eligible),"all_family_support":metrics(common),
            "families":out,"joint_states":{k:metrics(v) for k,v in joint.items()}}

def grade(p,pub,now):
    w=wallet_grade(p["wallet_prediction"],pub,now)
    return {"mode":"family_comparison_grade_v1","publication":pub,
            "comparison":compare(p,w["outcomes"]),"wallet_grade":w,"promotion_allowed":False}

def verify_code(repo,sha):
    commit=api(f"repos/{repo}/git/commits/{sha}")
    def tree(s):return {r["path"]:r["sha"] for r in api(f"repos/{repo}/git/trees/{s}")["tree"]}
    root=tree(commit["tree"]["sha"]);r=tree(root["research"]);w=tree(tree(root[".github"])["workflows"])
    expected={"surge":root["surge"],WORKFLOW:w["family-comparison.yml"]}
    for name in ("family_comparison.py","wallet_reaction.py","wallet_coverage.py","wallet_spot_alignment.py","coinbase_forward.py","aligned_okx_history.py"):
        expected["research/"+name]=r[name]
    for path,blob in expected.items():
        if subprocess.check_output(["git","rev-parse","HEAD:"+path],text=True).strip()!=blob:
            raise ValueError("Source dependency changed: "+path)

def restore(repo,run_id):
    meta=api(f"repos/{repo}");rid=meta["id"];run=api(f"repos/{repo}/actions/runs/{run_id}")
    if (run["id"]!=run_id or run["conclusion"]!="success" or run["event"]!="workflow_dispatch"
        or run["head_branch"]!=meta["default_branch"] or run["repository"]["id"]!=rid
        or run["head_repository"]["id"]!=rid or run["path"].split("@")[0]!=WORKFLOW or run["run_attempt"]!=1):
        raise ValueError("Untrusted source run")
    verify_code(repo,run["head_sha"])
    aa=artifacts(repo,run,f"family-intent-{run_id}-1",16*1024*1024)
    if len(aa)!=1:raise ValueError("Missing or ambiguous intent")
    a,z=download(repo,aa[0],run,rid,16*1024*1024)
    raw=members(z,{"snapshot.json":32*1024*1024,"prediction.json":128*1024})
    pub=utc(a["created_at"]).timestamp()+1
    if pub<utc(run["run_started_at"]).timestamp():raise ValueError("Artifact precedes run")
    return json.loads(raw["snapshot.json"]),json.loads(raw["prediction.json"]),pub

def main():
    p=argparse.ArgumentParser();p.add_argument("--run-id",type=int);a=p.parse_args()
    root=Path("family-comparison-output");root.mkdir(exist_ok=False)
    def write(name,obj):(root/(name+".json")).write_text(json.dumps(obj,allow_nan=False),encoding="utf-8")
    if a.run_id is None:
        s=capture();write("snapshot",s);r=predict(s,time.time());write("prediction",r)
        print("FAMILY_INTENT "+json.dumps(r,allow_nan=False),flush=True)
    else:
        s,p,pub=restore(os.environ["GITHUB_REPOSITORY"],a.run_id);now=time.time()
        validate(s,p,pub,now);r=grade(p,pub,now);write("outcomes",r)
        print("FAMILY_GRADE "+json.dumps(r["comparison"],allow_nan=False),flush=True)

if __name__=="__main__":main()
