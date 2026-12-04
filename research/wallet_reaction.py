"""Frozen wallet-event cohort and post-publication price reaction research."""
import argparse
import json
import os
import subprocess
import time
from dataclasses import asdict
from math import isfinite
from pathlib import Path
from urllib.error import HTTPError
from surge.onchain_erc20 import Client,collect,TOKENS,ZERO
from surge.wallet_boundary import LARGE_UNITS
from surge.integrated_shadow import digest,timestamp,MAX_MARKET_AGE
from surge.cross_venue import STEP,fetch_pair
from surge.altcoin_coverage import pair,RESTRICTED
from surge.evaluation_core import next_open,net_return
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc
from research.wallet_coverage import collect_comp,report,expanded_registry,MAX_CALLS,COMP
from research.wallet_spot_alignment import validate_chain
from research.coinbase_forward import capture as spot_capture,predict as spot_predict

ASSETS=("LINK","AAVE","COMP")
CONTRACTS={**TOKENS,"COMP":COMP}
THRESHOLDS={**LARGE_UNITS,"COMP":1000}
HORIZONS=(900,3600,14400)
MODE="wallet_reaction_v1"
WORKFLOW=".github/workflows/wallet-reaction.yml"
MODULE="research/wallet_reaction.py"
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

def event_summary(events,a,registry):
    """Count distinct large-log transactions; no owner or trade inference."""
    labels={k:r["exchange"] for k,r in registry.items()}
    groups={k:set() for k in ("domestic_in","domestic_out","known_interexchange","other_tagged","unattributed")}
    threshold=THRESHOLDS[a]*10**18
    for e in events:
        if e["contract"]!=CONTRACTS[a]:continue
        q=int(e["amount_raw"]);x,y=e["sender"],e["receiver"]
        if q<threshold or x==y or ZERO in (x,y):continue
        av,bv=labels.get(x),labels.get(y)
        if av and av==bv:continue
        if av and bv:k="known_interexchange"
        elif bv in ("upbit","bithumb"):k="domestic_in"
        elif av in ("upbit","bithumb"):k="domestic_out"
        elif av or bv:k="other_tagged"
        else:k="unattributed"
        groups[k].add(e["tx_hash"])
    all_tx=set().union(*groups.values())
    return {"threshold_tokens":THRESHOLDS[a],"large_transactions":len(all_tx),
            "groups":{k:len(v) for k,v in groups.items()},
            "large_activity":bool(all_tx)}

def capture():
    c=Client(max_calls=MAX_CALLS)
    chain=None;comp=None;errors={}
    try:
        chain=collect(c)
    except (OSError,RuntimeError)+ERRORS as e:
        errors["chain"]=type(e).__name__
    if chain is not None:
        try:comp=collect_comp(c,chain)
        except (OSError,RuntimeError)+ERRORS as e:errors["comp"]=type(e).__name__
    spot=spot_capture()
    return {"chain":chain,"comp":comp,"spot":spot,"calls":c.calls,"errors":errors}

def predict(s,now):
    p=spot_predict(s["spot"],now);t=p["cutoff"]
    chain,comp=s["chain"],s["comp"]
    chain_state="unavailable";validated=None
    if chain is not None:
        chain_state=validate_chain(chain,t,now)
        if chain_state=="aligned":
            validated=report(chain,comp,now,s["calls"])
            if comp is not None and not timestamp(chain["end_utc"])<=comp["received_at"]<=now:
                raise ValueError("Invalid COMP receipt")
    elif comp is not None:raise ValueError("COMP without anchor")
    rows={}
    for a in ASSETS:
        market=p["rows"][a];ev=None
        if validated is not None and validated["rows"][a]["status"]=="observed":
            source=comp if a=="COMP" else chain
            ev=event_summary(source["events"],a,expanded_registry())
        # Match controls and exposed cases on observed domestic data; no post-event selection.
        eligible=market["states"]["upbit"]=="ready" and ev is not None
        rows[a]={"spot":market,"event":ev,"eligible":eligible}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"source_sha256":digest(s),
            "status":p["status"],"chain_status":chain_state,"rows":rows,
            "horizons_seconds":list(HORIZONS),"promotion_allowed":False,
            "limitations":["Fixed three assets and illustrative token thresholds, COMP 1000 units.",
            "Large log activity may be internal or repeated economic movements; no signed trading inference.",
            "Groups can overlap at transaction level; known internal transfers excluded.",
            "Provisional market identity and partial public tags; no market-wide recall."]}

def validate(s,p,pub,now):
    if p!=predict(s,p["generated_at"]):raise ValueError("Prediction mismatch")
    if p["status"]!="ready" or not p["cutoff"]<=p["generated_at"]<=pub<=now or pub-p["cutoff"]>MAX_MARKET_AGE:
        raise ValueError("Invalid publication chronology")

def reactions(bars,entry):
    result={}
    for h in HORIZONS:
        seq=[bars.get(t) for t in range(entry,entry+h,STEP)]
        if any(b is None for b in seq):
            result[str(h)]={"status":"unknown","reason":"incomplete_path"};continue
        price=seq[0].o
        if not isfinite(price) or price<=0:raise ValueError("Invalid entry")
        hi=max(b.h for b in seq);lo=min(b.l for b in seq);close=seq[-1].c
        result[str(h)]={"status":"observed","close_return":close/price-1,
            "max_upside":hi/price-1,"max_downside":lo/price-1,
            "hit_5pct":hi>=price*1.05,"modeled_net_close_return":net_return(price,close)}
    return result

def summarize(p,outcomes):
    eligible={a for a,r in p["rows"].items() if r["eligible"]}
    if eligible!=set(outcomes):raise ValueError("Outcome universe mismatch")
    groups={"all":sorted(eligible),"large_activity":[],"no_large_activity":[],
            "domestic_in":[],"domestic_out":[],"known_interexchange":[],"other_tagged":[],"unattributed":[]}
    for a in sorted(eligible):
        ev=p["rows"][a]["event"]
        groups["large_activity" if ev["large_activity"] else "no_large_activity"].append(a)
        for k,n in ev["groups"].items():
            if n:groups[k].append(a)
    result={}
    for k,assets in groups.items():
        rr={}
        for h in HORIZONS:
            rows=[outcomes[a][str(h)] for a in assets]
            known=[r for r in rows if r["status"]=="observed"]
            hits=sum(r["hit_5pct"] for r in known);unknown=len(rows)-len(known)
            rr[str(h)]={"n":len(rows),"known":len(known),"unknown":unknown,
                "hit_5pct":hits,"hit_rate_bounds":[hits/len(rows),(hits+unknown)/len(rows)] if rows else None,
                "mean_close_return":sum(r["close_return"] for r in known)/len(known) if known else None}
        result[k]={"assets":assets,"horizons":rr}
    return result

def grade(p,pub,now,fetch=fetch_pair):
    entry=next_open(pub,STEP);end=entry+max(HORIZONS)
    if now<end+60:raise ValueError("Outcome pending")
    outcomes={};raw={};halted=False
    for a,r in sorted(p["rows"].items()):
        if not r["eligible"]:continue
        b={};reason=None
        if not halted:
            try:b=fetch("upbit",pair(a,"upbit"),entry,end)
            except HTTPError as e:
                reason="HTTP "+str(e.code)
                if e.code in RESTRICTED:halted=True
            except (OSError,)+ERRORS:reason="collection_error"
            time.sleep(.25)
        else:reason="venue_halted"
        raw[a]={"reason":reason,"bars":[asdict(b[t]) for t in sorted(b)]}
        outcomes[a]=reactions(b,entry)
    return {"mode":"wallet_reaction_grade_v1","publication":pub,"entry":entry,
        "outcomes":outcomes,"groups":summarize(p,outcomes),"raw_outcome_bars":raw,
        "promotion_allowed":False,"limitations":["Full observed 5m paths after strict next open; horizon starts at entry.",
        "No parent reconciliation, actual fills or causal identification.",
        "One receipt, overlapping groups, no significance or performance claim."]}

def verify_code(repo,sha):
    commit=api(f"repos/{repo}/git/commits/{sha}")
    def tree(s):return {r["path"]:r["sha"] for r in api(f"repos/{repo}/git/trees/{s}")["tree"]}
    root=tree(commit["tree"]["sha"]);r=tree(root["research"]);w=tree(tree(root[".github"])["workflows"])
    expected={"surge":root["surge"],WORKFLOW:w["wallet-reaction.yml"]}
    for name in ("wallet_reaction.py","wallet_coverage.py","wallet_spot_alignment.py","coinbase_forward.py","aligned_okx_history.py"):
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
    aa=artifacts(repo,run,f"wallet-intent-{run_id}-1",16*1024*1024)
    if len(aa)!=1:raise ValueError("Missing or ambiguous intent")
    a,z=download(repo,aa[0],run,rid,16*1024*1024)
    raw=members(z,{"snapshot.json":32*1024*1024,"prediction.json":128*1024})
    pub=utc(a["created_at"]).timestamp()+1
    if pub<utc(run["run_started_at"]).timestamp():raise ValueError("Artifact precedes run")
    return json.loads(raw["snapshot.json"]),json.loads(raw["prediction.json"]),pub

def main():
    p=argparse.ArgumentParser();p.add_argument("--run-id",type=int);a=p.parse_args()
    root=Path("wallet-reaction-output");root.mkdir(exist_ok=False)
    def write(name,obj):(root/(name+".json")).write_text(json.dumps(obj,allow_nan=False),encoding="utf-8")
    if a.run_id is None:
        s=capture();write("snapshot",s);r=predict(s,time.time());write("prediction",r)
        print("WALLET_INTENT "+json.dumps(r,allow_nan=False),flush=True)
    else:
        s,p,pub=restore(os.environ["GITHUB_REPOSITORY"],a.run_id);now=time.time()
        validate(s,p,pub,now);r=grade(p,pub,now);write("outcomes",r)
        print("WALLET_GRADE "+json.dumps({k:v for k,v in r.items() if k!="raw_outcome_bars"},allow_nan=False),flush=True)

if __name__=="__main__":main()
