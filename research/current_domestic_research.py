"""Read current domestic research receipt from authenticated GitHub Actions evidence.
No Upbit calls or trade execution; never substitute old data for a missed cutoff.
"""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from urllib.parse import urlencode

from research.domestic_fast import cutoff_at, MAX_LAG, readable_alerts
from research.domestic_fast_grade import MAX_ARCHIVE, WORKFLOW, trusted
from research.domestic_signal_ledger import fingerprint, validate, FAILURES
from surge.shadow_auto_eval import api, artifacts, download, members
from surge.market import utc
from surge.cross_venue import STEP

def report(candidates, now):
    current=cutoff_at(now)
    # Earliest valid publication of current cutoff wins, regardless of its alert count.
    rows=sorted((r for r in candidates if r["prediction"]["cutoff"]==current
                 and r["publication"]<=now),key=lambda r:(r["publication"],r["artifact_id"]))
    base={"mode":"authenticated_current_domestic_research","checked_at":now,
          "expected_cutoff":current,"promotion_allowed":False,"alerts":[],
          "alert_count":None}
    if not rows:return dict(base,status="no_current_verified_receipt")
    r=rows[0];p=r["prediction"]
    base.update(run_id=r["run_id"],artifact_id=r["artifact_id"],publication=r["publication"],
                source_sha256=p["source_sha256"],capture_status=p["status"],
                cutoff=p["cutoff"],age_seconds=now-p["cutoff"],markets=p.get("markets"),
                coverage_fraction=p.get("coverage_fraction"))
    if p["status"]!="ready" or now-p["cutoff"]>MAX_LAG:
        return dict(base,status="current_receipt_not_ready")
    alerts=readable_alerts(p,now)
    return dict(base,status="current_research_only",alerts=alerts,
                alert_count=sum(any(x["alerts"].values()) and x["eligible"] for x in p["rows"].values()),
                displayed_count=len(alerts))

def read(repo,clock=time.time):
    started=clock();meta=api(f"repos/{repo}");rid,branch=meta["id"],meta["default_branch"]
    expected={p:subprocess.check_output(["git","rev-parse","HEAD:"+p],text=True).strip()
              for p in ("surge","research/domestic_fast.py",WORKFLOW)}
    query=urlencode({"branch":branch,"per_page":8})
    batch=api(f"repos/{repo}/actions/workflows/domestic-fast.yml/runs?"+query)["workflow_runs"]
    candidates=[];excluded=[];versions={}
    for r in batch[:8]:
        try:
            if not trusted(r,rid,branch,WORKFLOW):continue
            if not started-2*STEP<=utc(r["run_started_at"]).timestamp()<=clock():continue
            aa=artifacts(repo,r,f"domestic-fast-intent-{r['id']}-1",MAX_ARCHIVE)
            if not aa:continue
            if len(aa)!=1:raise ValueError("Ambiguous receipt")
            sha=r["head_sha"]
            if sha not in versions:versions[sha]=fingerprint(repo,sha)==expected
            if not versions[sha]:raise ValueError("Different source fingerprint")
            a,z=download(repo,aa[0],r,rid,MAX_ARCHIVE)
            pub=utc(a["created_at"]).timestamp()+1
            if pub<utc(r["run_started_at"]).timestamp():raise ValueError("Publication precedes run")
            raw=members(z,{"snapshot.json":MAX_ARCHIVE,"prediction.json":8*1024*1024})
            s,p=[json.loads(raw[k]) for k in ("snapshot.json","prediction.json")]
            validate(s,p,pub,clock())
            candidates.append({"prediction":p,"publication":pub,"run_id":r["id"],"artifact_id":a["id"]})
        except FAILURES as exc:
            excluded.append({"run_id":r["id"],"reason":type(exc).__name__})
    return dict(report(candidates,clock()),excluded=excluded,inspected_runs=len(batch[:8]),
                limitation="Bounded recent-run lookup; no current receipt is not proof of no surge or no capture.")

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=Path("current-research-output/report.json"));a=p.parse_args()
    r=read(os.environ["GITHUB_REPOSITORY"]);a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix(".tmp");tmp.write_text(json.dumps(r,allow_nan=False),encoding="utf-8");tmp.replace(a.output)
    print("CURRENT_RESEARCH "+json.dumps(r,allow_nan=False),flush=True)
    if r["status"]!="current_research_only":raise SystemExit(1)

if __name__=="__main__":main()
