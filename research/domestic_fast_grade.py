"""Compare fixed domestic routes on identical prospective outcomes.

Combined comparison is restricted to simultaneous, authenticated matched receipts.
No assumed negative external signals when no matching external capture exists.
"""
import json
import time
import os
import subprocess
from pathlib import Path
from collections import Counter
from urllib.error import HTTPError
from surge.cross_venue import fetch_pair,STEP
from surge.evaluation_core import next_open
from surge.integrated_shadow import digest
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc
from research.domestic_fast import predict,RULES,MODE,MAX_LAG,ERRORS
from research.wallet_reaction import reactions,HORIZONS
from research.universe_research import predict as combined_predict
from research.universe_research_grade import verify_code

WORKFLOW=".github/workflows/domestic-fast.yml"
COMBINED=".github/workflows/universe-research.yml"
MAX_CALLS=500
MAX_ARCHIVE=64*1024*1024
MATCH_OFFSET=95*60  # 01:35, 07:35, 13:35, 19:35 UTC; combined capture at :37

def miss_attribution(p,outcomes):
    """Mutually exclusive pre-outcome decisions, evaluated over every listed asset."""
    if set(outcomes)!=set(p["rows"]):raise ValueError("Incomplete outcomes")
    result={}
    for h in map(str,HORIZONS):
        by_rule={}
        for rule in RULES:
            counts={};missed=[]
            for a,r in sorted(p["rows"].items()):
                signal=r["signals"][rule]
                if r["alerts"][rule]:
                    reason="selected"
                elif r["status"]!="inventory_ready":
                    reason="inventory_"+r["status"]
                elif r["data_status"]!="ready":
                    reason="data_"+r["data_status"]
                elif not r["eligible"]:
                    reason="ineligible"
                elif signal is None:
                    reason="feature_missing"
                elif signal is False:
                    reason="rule_rejected"
                else:
                    raise ValueError("Inconsistent alert decision")
                o=outcomes[a][h]
                if o["status"]=="observed":
                    if type(o["hit_5pct"]) is not bool:raise ValueError("Invalid label")
                    label="positive" if o["hit_5pct"] else "negative"
                else:label="unknown"
                c=counts.setdefault(reason,dict.fromkeys(("positive","negative","unknown"),0))
                c[label]+=1
                if label=="positive" and reason!="selected":
                    missed.append({"asset":a,"reason":reason})
            by_rule[rule]={"by_reason":counts,"known_missed":missed,
                "known_missed_count":len(missed),
                "unknown_count":sum(c["unknown"] for c in counts.values())}
        result[h]=by_rule
    return result

def compare(p,outcomes,combined=None):
    if set(outcomes)!=set(p["rows"]):raise ValueError("Incomplete outcomes")
    if combined is not None and (combined["cutoff"]!=p["cutoff"] or set(combined["rows"])!=set(p["rows"])):
        raise ValueError("Unmatched combined cohort")
    groups={"whole_universe":set(p["rows"])}
    for k in RULES:
        groups[k]={a for a,r in p["rows"].items() if r["alerts"][k]}
        groups[k+"_missing"]={a for a,r in p["rows"].items() if not r["eligible"] or r["signals"][k] is None}
    if combined is not None:
        support={a for a,r in p["rows"].items() if r["eligible"] and combined["rows"][a]["eligible"]
                 and combined["rows"][a]["observed_families"]>0}
        groups["matched_support"]=support
        groups["matched_domestic"]=groups["domestic"]&support
        groups["matched_combined"]={a for a in support if combined["rows"][a]["research_alert"]}
    out={}
    for h in map(str,HORIZONS):
        def measure(assets):
            obs=[outcomes[a][h] for a in assets if outcomes[a][h]["status"]=="observed"]
            hits=sum(x["hit_5pct"] for x in obs);n=len(assets);u=n-len(obs)
            return {"n":n,"hits":hits,"unknown":u,"false_positive_known":len(obs)-hits,
                    "hit_rate_bounds":[hits/n,(hits+u)/n] if n else None}
        m={k:measure(v) for k,v in groups.items()}
        for k in RULES:
            missed=measure(groups["whole_universe"]-groups[k]);m[k]["known_missed_hits"]=missed["hits"]
            hit=m[k]["hits"];u=m[k]["unknown"];other=missed["hits"];ou=missed["unknown"]
            m[k]["recall_bounds"]=[hit/(hit+other+ou) if hit+other+ou else None,
                    (hit+u)/(hit+other+u) if hit+other+u else None]
        out[h]=m
    return out

def grade(p,pub,now,combined=None,combined_pub=None,fetch=fetch_pair,sleep=time.sleep):
    if combined is not None:
        if combined_pub is None:raise ValueError("Missing combined publication")
        pub=max(pub,combined_pub)
    entry=next_open(pub,STEP);end=entry+max(HORIZONS)
    if now<end+60:raise ValueError("Outcome pending")
    outcomes={};calls=0;halt=None
    for a in sorted(p["rows"]):
        b={}
        if halt is None and calls<MAX_CALLS:
            try:
                calls+=1;b=fetch("upbit",p["rows"][a]["market"],entry,end)
            except HTTPError as e:
                if e.code in (401,403,418,429,451):halt=e.code
            except (OSError,)+ERRORS:pass
            finally:sleep(.25)
        outcomes[a]=reactions(b,entry)
    return {"entry":entry,"calls":calls,"halted":halt,"metrics":compare(p,outcomes,combined),
            "outcomes":outcomes,"miss_attribution":miss_attribution(p,outcomes),"promotion_allowed":False}

def trusted(r,rid,branch,path):
    return (r["conclusion"]=="success" and r["event"] in ("schedule","workflow_dispatch")
            and r["run_attempt"]==1 and r["head_branch"]==branch and r["repository"]["id"]==rid
            and r["head_repository"]["id"]==rid and r["path"].split("@")[0]==path)

def load(repo,now):
    meta=api(f"repos/{repo}");rid=meta["id"];branch=meta["default_branch"]
    # A fixed six-hour slot, chosen without observing outcomes. At most 100 metadata rows.
    slot=int((now-max(HORIZONS)-600)//21600)-1
    target=slot*21600+MATCH_OFFSET
    from datetime import datetime,timezone
    from urllib.parse import urlencode
    def stamp(t):return datetime.fromtimestamp(t,timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    query=urlencode({"status":"success","per_page":100,"created":stamp(target-300)+".."+stamp(target+600)})
    runs=api(f"repos/{repo}/actions/workflows/domestic-fast.yml/runs?"+query)["workflow_runs"]
    candidates=[];excluded=[]
    for r in runs:
        try:
            if not trusted(r,rid,branch,WORKFLOW):continue
            start=utc(r["run_started_at"]).timestamp()
            if not target<=start<target+STEP:continue
            aa=artifacts(repo,r,f"domestic-fast-intent-{r['id']}-1",MAX_ARCHIVE)
            if len(aa)!=1:continue
            pub=utc(aa[0]["created_at"]).timestamp()+1
            if not target<=pub<=target+MAX_LAG+60 or now<next_open(pub,STEP)+max(HORIZONS)+60:continue
            candidates.append((pub,aa[0]["id"],r,aa[0]))
        except (OSError,RuntimeError,subprocess.SubprocessError)+ERRORS as e:excluded.append({"run_id":r["id"],"reason":type(e).__name__})
    if not candidates:return None,excluded
    pub,aid,r,a=min(candidates,key=lambda x:x[:2])
    try:
        verify_code(repo,r["head_sha"])
        a,z=download(repo,a,r,rid,MAX_ARCHIVE)
        files=members(z,{"snapshot.json":64*1024*1024,"prediction.json":8*1024*1024})
        s,p=[json.loads(files[k]) for k in ("snapshot.json","prediction.json")]
        if p["cutoff"]!=target or p["mode"]!=MODE or p["status"]!="ready" or p!=predict(s,p["generated_at"]) or not p["cutoff"]<=p["generated_at"]<=pub<=now or pub-p["cutoff"]>MAX_LAG+60:
            raise ValueError("Invalid receipt")
        combined,combined_pub=load_combined(repo,rid,branch,p,now)
        return {"prediction":p,"pub":pub,"artifact_id":aid,"run_id":r["id"],"combined":combined,"combined_pub":combined_pub},excluded
    except (OSError,RuntimeError,subprocess.SubprocessError)+ERRORS as e:
        excluded.append({"run_id":r["id"],"reason":type(e).__name__});return None,excluded

def load_combined(repo,rid,branch,p,now):
    runs=api(f"repos/{repo}/actions/workflows/universe-research.yml/runs?status=success&per_page=20")["workflow_runs"]
    candidates=[]
    for r in runs:
        try:
            if not trusted(r,rid,branch,COMBINED):continue
            start=utc(r["run_started_at"]).timestamp()
            if not p["cutoff"]<=start<=p["cutoff"]+900:continue
            aa=artifacts(repo,r,f"universe-research-intent-{r['id']}-1",MAX_ARCHIVE)
            if len(aa)!=1:continue
            pub=utc(aa[0]["created_at"]).timestamp()+1
            if pub>p["cutoff"]+900 or now<next_open(pub,STEP)+max(HORIZONS)+60:continue
            verify_code(repo,r["head_sha"])
            a,z=download(repo,aa[0],r,rid,MAX_ARCHIVE)
            raw=members(z,{"snapshot.json":96*1024*1024,"chain_raw.json":64*1024*1024,
                           "chain_summary.json":8*1024*1024,"prediction.json":8*1024*1024})
            s,c,q=[json.loads(raw[k]) for k in ("snapshot.json","chain_summary.json","prediction.json")]
            if q["cutoff"]!=p["cutoff"] or q["status"]!="ready" or set(q["rows"])!=set(p["rows"]):continue
            if not q["cutoff"]<=q["generated_at"]<=pub or q!=combined_predict(s,c,q["generated_at"]):continue
            candidates.append((pub,a["id"],q))
        except (OSError,RuntimeError,subprocess.SubprocessError)+ERRORS:continue
    if not candidates:return None,None
    pub,_,q=min(candidates,key=lambda x:x[:2])
    return q,pub

def main():
    root=Path("domestic-grade-output");root.mkdir(exist_ok=False)
    now=time.time();row,excluded=load(os.environ["GITHUB_REPOSITORY"],now)
    out={"status":"no_mature_verified_receipt","excluded":excluded,"promotion_allowed":False,
         "combined_comparison":"not_matched_in_this_run","selection":"fixed 01:35/07:35/13:35/19:35 UTC cutoff; no outcome-based replacement"}
    if row:
        g=grade(row["prediction"],row["pub"],now,row["combined"],row["combined_pub"])
        if row["combined"] is not None:out["combined_comparison"]="matched_cutoff_common_entry"
        out.update(status="research_grade",run_id=row["run_id"],artifact_id=row["artifact_id"],grade=g)
    (root/"summary.json").write_text(json.dumps(out,allow_nan=False),encoding="utf-8")
    print("DOMESTIC_GRADE "+json.dumps({**out,"grade":{k:v for k,v in out.get("grade",{}).items() if k!="outcomes"}},allow_nan=False),flush=True)
if __name__=="__main__":main()
