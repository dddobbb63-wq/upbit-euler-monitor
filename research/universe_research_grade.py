"""Grade one predetermined non-overlapping six-hour receipt from trusted main runs."""
import json
import os
import time
import subprocess
from pathlib import Path
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc
from surge.evaluation_core import next_open
from surge.cross_venue import STEP
from research.universe_research import predict,grade,HORIZONS,MODE,ERRORS

WORKFLOW=".github/workflows/universe-research.yml"
LIMIT=64*1024*1024
def verify_code(repo,sha):
    c=api(f"repos/{repo}/git/commits/{sha}")
    def tree(s):return {r["path"]:r["sha"] for r in api(f"repos/{repo}/git/trees/{s}")["tree"]}
    root=tree(c["tree"]["sha"])
    expected={"surge":root["surge"],"research":root["research"],".github":root[".github"]}
    for path,blob in expected.items():
        if subprocess.check_output(["git","rev-parse","HEAD:"+path],text=True).strip()!=blob:
            raise ValueError("Source tree changed: "+path)

def trusted(r,rid,branch):
    return (r["conclusion"]=="success" and r["event"] in ("schedule","workflow_dispatch")
        and r["run_attempt"]==1 and r["head_branch"]==branch and r["repository"]["id"]==rid
        and r["head_repository"]["id"]==rid and r["path"].split("@")[0]==WORKFLOW)

def select(rows,now):
    # One fixed 6h slot, latest mature completed slot. No outcome-driven replacement.
    slot=int((now-max(HORIZONS)-600)//21600)-1
    rr=[x for x in rows if int(x["pub"]//21600)==slot and now>=next_open(x["pub"],STEP)+max(HORIZONS)+60]
    return min(rr,key=lambda x:(x["pub"],x["artifact_id"])) if rr else None

def load(repo,now):
    meta=api(f"repos/{repo}");rid=meta["id"];branch=meta["default_branch"]
    runs=api(f"repos/{repo}/actions/workflows/universe-research.yml/runs?status=success&per_page=24")["workflow_runs"]
    rows=[];excluded=[]
    slot=int((now-max(HORIZONS)-600)//21600)-1
    for r in runs:
        try:
            if not trusted(r,rid,branch):continue
            # Only requested slot, with a 15m publication grace across its opening boundary.
            start=utc(r["run_started_at"]).timestamp()
            if not slot*21600-900<=start<(slot+1)*21600:continue
            aa=artifacts(repo,r,f"universe-research-intent-{r['id']}-1",LIMIT)
            if len(aa)!=1:raise ValueError("Missing intent")
            verify_code(repo,r["head_sha"])
            a,z=download(repo,aa[0],r,rid,LIMIT)
            raw=members(z,{"snapshot.json":96*1024*1024,"chain_raw.json":64*1024*1024,
                           "chain_summary.json":8*1024*1024,"prediction.json":8*1024*1024})
            s,c,p=[json.loads(raw[k]) for k in ("snapshot.json","chain_summary.json","prediction.json")]
            pub=utc(a["created_at"]).timestamp()+1
            if (p["mode"]!=MODE or p["status"]!="ready" or not start<=pub<=now
                or not p["cutoff"]<=p["generated_at"]<=pub or pub-p["cutoff"]>900
                or p!=predict(s,c,p["generated_at"])):raise ValueError("Invalid frozen intent")
            rows.append({"pub":pub,"artifact_id":a["id"],"prediction":p,"run_id":r["id"]})
        except (OSError,RuntimeError,subprocess.SubprocessError)+ERRORS as e:
            excluded.append({"run_id":r["id"],"reason":str(e)[:160]})
    return select(rows,now),excluded

def main():
    now=time.time();row,excluded=load(os.environ["GITHUB_REPOSITORY"],now)
    out={"status":"no_mature_verified_receipt","excluded":excluded,"promotion_allowed":False}
    if row:
        out.update(status="research_grade",run_id=row["run_id"],artifact_id=row["artifact_id"],
                   grade=grade(row["prediction"],row["pub"],now))
    root=Path("universe-grade-output");root.mkdir(exist_ok=False)
    (root/"summary.json").write_text(json.dumps(out,allow_nan=False),encoding="utf-8")
    print("UNIVERSE_GRADE "+json.dumps({**out,"grade":{k:v for k,v in out.get("grade",{}).items() if k!="outcomes"}},allow_nan=False),flush=True)
if __name__=="__main__":main()
