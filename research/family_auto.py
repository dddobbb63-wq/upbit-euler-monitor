"""Bounded rolling prospective family evidence, isolated from live scoring."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError
from research.family_comparison import capture,predict,validate,verify_code,compare,FAMILIES
from research.wallet_reaction import grade as wallet_grade,HORIZONS
from surge.cross_venue import fetch_pair,STEP
from surge.altcoin_coverage import RESTRICTED
from surge.evaluation_core import next_open
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

WORKFLOW=".github/workflows/family-auto.yml"
MAX_RUNS=8
MAX_CALLS=24
MAX_BYTES=16*1024*1024
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

def trusted(run,repo_id,branch,current):
    return (run["id"]!=current and run["conclusion"]=="success"
        and run["event"] in ("schedule","workflow_dispatch") and run["run_attempt"]==1
        and run["head_branch"]==branch and run["repository"]["id"]==repo_id
        and run["head_repository"]["id"]==repo_id and run["path"].split("@")[0]==WORKFLOW)

def verify_auto(repo,sha):
    verify_code(repo,sha)
    commit=api(f"repos/{repo}/git/commits/{sha}")
    def tree(s):return {r["path"]:r["sha"] for r in api(f"repos/{repo}/git/trees/{s}")["tree"]}
    root=tree(commit["tree"]["sha"]);r=tree(root["research"]);w=tree(tree(root[".github"])["workflows"])
    for path,blob in {"research/family_auto.py":r["family_auto.py"],WORKFLOW:w["family-auto.yml"]}.items():
        if subprocess.check_output(["git","rev-parse","HEAD:"+path],text=True).strip()!=blob:
            raise ValueError("Changed auto dependency")

def receipts(repo,current,now):
    meta=api(f"repos/{repo}");rid=meta["id"];branch=meta["default_branch"]
    runs=api(f"repos/{repo}/actions/workflows/family-auto.yml/runs?status=success&per_page={MAX_RUNS}")["workflow_runs"]
    rows=[];excluded=[]
    for run in runs[:MAX_RUNS]:
        try:
            if not trusted(run,rid,branch,current):continue
            verify_auto(repo,run["head_sha"])
            aa=artifacts(repo,run,f"family-auto-intent-{run['id']}-1",MAX_BYTES)
            if len(aa)!=1:raise ValueError("Missing or ambiguous intent")
            a,z=download(repo,aa[0],run,rid,MAX_BYTES)
            raw=members(z,{"snapshot.json":32*1024*1024,"prediction.json":128*1024})
            s,p=map(json.loads,(raw["snapshot.json"],raw["prediction.json"]))
            pub=utc(a["created_at"]).timestamp()+1
            if pub<utc(run["run_started_at"]).timestamp():raise ValueError("Artifact precedes run")
            validate(s,p,pub,now)
            rows.append({"run_id":run["id"],"artifact_id":a["id"],"publication":pub,"prediction":p})
        except ERRORS as e:
            excluded.append({"run_id":run["id"],"reason":str(e)[:180]})
    return rows,excluded

def select(rows,now):
    # Earliest verified publication per cutoff, before looking at any outcomes.
    by={}
    for r in sorted(rows,key=lambda r:(r["publication"],r["artifact_id"])):
        by.setdefault(r["prediction"]["cutoff"],r)
    selected=[];pending=[];last_end=0;overlap=[]
    for r in sorted(by.values(),key=lambda r:r["publication"]):
        entry=next_open(r["publication"],STEP);end=entry+max(HORIZONS)
        if entry<last_end:
            overlap.append(r["run_id"]);continue
        last_end=end
        if now<end+60:pending.append(r["run_id"])
        else:selected.append(r)
    return selected,pending,overlap,len(rows)-len(by)

class BoundedFetch:
    def __init__(self,fetch=fetch_pair):
        self.fetch=fetch;self.calls=0;self.halted=None
    def __call__(self,*args):
        if self.halted is not None or self.calls>=MAX_CALLS:raise OSError("Batch halted or budget exhausted")
        self.calls+=1
        try:return self.fetch(*args)
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted=e.code
            raise

def aggregate(reports):
    def combine(items):
        n=sum(r["n"] for r in items);hits=sum(r["hits"] for r in items);u=sum(r["unknown"] for r in items)
        return {"n":n,"hits":hits,"unknown":u,"hit_rate_bounds":[hits/n,(hits+u)/n] if n else None}
    result={"baseline":combine([r["comparison"]["baseline"] for r in reports]),
            "all_family_support":combine([r["comparison"]["all_family_support"] for r in reports]),"families":{}}
    for f in FAMILIES:
        result["families"][f]={k:combine([r["comparison"]["families"][f][k] for r in reports])
            for k in ("matched_baseline","present","absent","missing","all_family_present","all_family_absent")}
    return result

def evaluate(rows,now,fetch=None):
    selected,pending,overlap,duplicates=select(rows,now)
    c=BoundedFetch() if fetch is None else BoundedFetch(fetch)
    reports=[]
    for r in selected[:MAX_RUNS]:
        p=r["prediction"];pub=r["publication"]
        w=wallet_grade(p["wallet_prediction"],pub,now,fetch=c)
        reports.append({"run_id":r["run_id"],"artifact_id":r["artifact_id"],"publication":pub,
                        "cutoff":p["cutoff"],"comparison":compare(p,w["outcomes"]),"wallet_grade":w})
    return {"mode":"family_auto_rolling_v1","generated_at":now,"graded_receipts":len(reports),
            "pending_run_ids":pending,"overlap_excluded":overlap,"duplicate_cutoffs":duplicates,
            "api_calls":c.calls,"halted":c.halted,"aggregate":aggregate(reports),"reports":reports,
            "promotion_allowed":False,
            "limitations":["Rolling last eight successful workflow runs, not lifetime ledger.",
            "Regrades retained receipts; no independence claim or confidence interval.",
            "Only matching source dependencies and nonoverlapping entry horizons.",
            "Three fixed assets; missing data remain unknown, no actual fills or production scores."]}

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("capture","grade"));a=p.parse_args()
    root=Path("family-auto-"+a.mode);root.mkdir(exist_ok=False)
    def write(name,x):(root/(name+".json")).write_text(json.dumps(x,allow_nan=False),encoding="utf-8")
    if a.mode=="capture":
        s=capture();write("snapshot",s);pred=predict(s,time.time());write("prediction",pred)
        print("FAMILY_AUTO_CAPTURE "+json.dumps({"status":pred["status"],"cutoff":pred["cutoff"],
              "eligible":sum(r["eligible"] for r in pred["rows"].values())}),flush=True)
    else:
        now=time.time();rows,excluded=receipts(os.environ["GITHUB_REPOSITORY"],int(os.environ["GITHUB_RUN_ID"]),now)
        result=evaluate(rows,now);result["excluded"]=excluded
        write("summary",result)
        print("FAMILY_AUTO_GRADE "+json.dumps({k:v for k,v in result.items() if k!="reports"},allow_nan=False),flush=True)

if __name__=="__main__":main()
