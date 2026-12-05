"""Bounded authenticated scheduled capture and mature outcome grading."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from research.marketwide_pilot import capture,predict,validate,grade,FAMILIES,HORIZONS
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc
from surge.evaluation_core import next_open
from surge.cross_venue import STEP,fetch_pair
from research.family_auto import trusted as old_trusted
from surge.altcoin_coverage import RESTRICTED
from urllib.error import HTTPError

WORKFLOW=".github/workflows/marketwide-pilot.yml"
MAX_RUNS=8
MAX_GRADE_RECEIPTS=2
MAX_BYTES=32*1024*1024
MAX_CALLS=100
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

def trusted(r,rid,branch,current):
    return (r["id"]!=current and r["conclusion"]=="success"
        and r["event"] in ("schedule","workflow_dispatch") and r["run_attempt"]==1
        and r["head_branch"]==branch and r["repository"]["id"]==rid
        and r["head_repository"]["id"]==rid and r["path"].split("@")[0]==WORKFLOW)

def verify_code(repo,sha):
    c=api(f"repos/{repo}/git/commits/{sha}")
    def tree(s):return {r["path"]:r["sha"] for r in api(f"repos/{repo}/git/trees/{s}")["tree"]}
    root=tree(c["tree"]["sha"]);r=tree(root["research"]);w=tree(tree(root[".github"])["workflows"])
    expected={"surge":root["surge"],WORKFLOW:w["marketwide-pilot.yml"]}
    for name in ("marketwide_auto.py","marketwide_pilot.py","marketwide_spot.py","expanded_chain.py",
                 "identity_spot.py","universe_discovery.py","aligned_okx_history.py",
                 "wallet_coverage.py","wallet_reaction.py","wallet_spot_alignment.py","coinbase_forward.py"):
        expected["research/"+name]=r[name]
    for path,blob in expected.items():
        if subprocess.check_output(["git","rev-parse","HEAD:"+path],text=True).strip()!=blob:
            raise ValueError("Source dependency changed: "+path)

def receipts(repo,current,now):
    meta=api(f"repos/{repo}");rid=meta["id"];branch=meta["default_branch"]
    runs=api(f"repos/{repo}/actions/workflows/marketwide-pilot.yml/runs?status=success&per_page={MAX_RUNS}")["workflow_runs"]
    rows=[];excluded=[]
    for r in runs[:MAX_RUNS]:
        try:
            if not trusted(r,rid,branch,current):continue
            aa=artifacts(repo,r,f"marketwide-intent-{r['id']}-1",MAX_BYTES)
            if len(aa)!=1:raise ValueError("Missing or ambiguous intent")
            verify_code(repo,r["head_sha"])
            a,z=download(repo,aa[0],r,rid,MAX_BYTES)
            raw=members(z,{"snapshot.json":64*1024*1024,"prediction.json":256*1024})
            s,p=map(json.loads,(raw["snapshot.json"],raw["prediction.json"]))
            pub=utc(a["created_at"]).timestamp()+1
            if pub<utc(r["run_started_at"]).timestamp():raise ValueError("Artifact precedes run")
            validate(s,p,pub,now)
            rows.append({"run_id":r["id"],"artifact_id":a["id"],"publication":pub,"prediction":p})
        except ERRORS as e:excluded.append({"run_id":r["id"],"reason":str(e)[:180]})
    return rows,excluded

def select(rows,now):
    unique={}
    for r in sorted(rows,key=lambda r:(r["publication"],r["artifact_id"])):
        unique.setdefault(r["prediction"]["cutoff"],r)
    chosen=[];pending=[];overlap=[];last=0
    for r in sorted(unique.values(),key=lambda x:x["publication"]):
        entry=next_open(r["publication"],STEP);end=entry+max(HORIZONS)
        if entry<last:overlap.append(r["run_id"]);continue
        last=end
        if now<end+60:pending.append(r["run_id"])
        else:chosen.append(r)
    return chosen[-MAX_GRADE_RECEIPTS:],pending,overlap,len(rows)-len(unique)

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
    def combine(groups):
        result={}
        for h in map(str,HORIZONS):
            rr=[g[h] for g in groups];n=sum(r["n"] for r in rr)
            hits=sum(r["hits"] for r in rr);u=sum(r["unknown"] for r in rr)
            known=n-u
            result[h]={"n":n,"hits":hits,"unknown":u,
                       "hit_rate_bounds":[hits/n,(hits+u)/n] if n else None,
                       "mean_net_close_return":sum(r["mean_net_close_return"]*(r["n"]-r["unknown"])
                         for r in rr if r["mean_net_close_return"] is not None)/known if known else None}
        return result
    cs=[r["grade"]["comparison"] for r in reports]
    return {**{k:combine([c[k] for c in cs]) for k in ("baseline","all_family_support","all_present")},
        "families":{f:{k:combine([c["families"][f][k] for c in cs])
                    for k in ("matched_baseline","present","absent","missing")} for f in FAMILIES}}

def evaluate(rows,now,fetch=fetch_pair):
    chosen,pending,overlap,duplicates=select(rows,now);c=BoundedFetch(fetch);reports=[]
    for r in chosen:
        p=r["prediction"];pub=r["publication"]
        reports.append({"run_id":r["run_id"],"artifact_id":r["artifact_id"],"cutoff":p["cutoff"],
                        "grade":grade(p,pub,now,fetch=c)})
    return {"mode":"marketwide_rolling_grade_v1","generated_at":now,"graded_receipts":len(reports),
            "pending":pending,"overlap_excluded":overlap,"duplicate_cutoffs":duplicates,
            "requests":c.calls,"halted":c.halted,"aggregate":aggregate(reports),"reports":reports,
            "promotion_allowed":False,
            "limitations":["Rolling latest two mature verified receipts, not lifetime performance.",
                "Six-hour rotation depends on stable candidate pool and scheduler.",
                "Missing outcomes remain unknown; no calibrated model or independent statistical proof."]}

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("capture","grade"));a=p.parse_args()
    root=Path("marketwide-"+a.mode);root.mkdir(exist_ok=False)
    def write(n,x):(root/(n+".json")).write_text(json.dumps(x,allow_nan=False),encoding="utf-8")
    if a.mode=="capture":
        s=capture();write("snapshot",s);pred=predict(s,time.time());write("prediction",pred)
        print("MARKETWIDE_CAPTURE "+json.dumps({k:v for k,v in pred.items() if k!="rows"},allow_nan=False),flush=True)
    else:
        now=time.time();rows,excluded=receipts(os.environ["GITHUB_REPOSITORY"],int(os.environ["GITHUB_RUN_ID"]),now)
        result=evaluate(rows,now);result["excluded"]=excluded;write("summary",result)
        print("MARKETWIDE_GRADE "+json.dumps({k:v for k,v in result.items() if k!="reports"},allow_nan=False),flush=True)
if __name__=="__main__":main()
