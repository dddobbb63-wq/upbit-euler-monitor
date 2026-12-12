"""Authenticate split publication evidence before readers trust a new report."""
import json
import subprocess
from surge.collector_handoff import identity, stage_zip
from surge.publication_finalize import verify
from surge.report_source import read
from surge.report_publish import REPORTS
from surge.shadow_auto_eval import api, members
from surge.split_publication_evidence import evidence,JOBS,STEPS
from surge.market import utc

def is_split(jobs):
    return any(j.get("name") in JOBS for j in jobs)

def confirmed(repo,branch,run,jobs,ref,report,now,request=api):
    """Production only; legacy single-job paths are handled by callers."""
    try:
        rid=run["repository"]["id"]
        if (run["event"] not in ("schedule","workflow_dispatch")
            or run["head_branch"]!=branch or run["head_repository"]["id"]!=rid
            or run["path"].split("@")[0]!=".github/workflows/collect.yml"
            or evidence(report,jobs,run,now)!="split_steps_confirmed"):
            return False
        name=f"writer-receipt-{run['id']}-{run['run_attempt']}"
        listing=request(f"repos/{repo}/actions/runs/{run['id']}/artifacts?per_page=100")
        if listing["total_count"]>100:return False
        matches=[a for a in listing["artifacts"] if a["name"]==name and not a["expired"]]
        if len(matches)!=1:return False
        z=stage_zip(repo,matches[0]["id"],rid,run["id"],run["run_attempt"],
                    run["head_sha"],branch,".github/workflows/collect.yml",run["event"],
                    "writer-receipt",1024*1024,request)
        item=json.loads(members(z,{"receipt.json":65536})["receipt.json"])
        if item["kind"]!="surge":return False
        writer=next(j for j in jobs if j["name"]==JOBS[1])
        step=next(s for s in writer["steps"] if s["name"]==STEPS[1])
        a=utc(item["acknowledged_at_utc"]).timestamp()
        if not utc(step["started_at"]).timestamp()<=a<=utc(step["completed_at"]).timestamp()+1:
            return False
        data=verify(repo,branch,identity(run["id"],run["run_attempt"],run["head_sha"]),item,now,request)
        # A later Euler-only commit may be the read ref, but all Surge bytes
        # must match. Never accept a previous publication for a newer snapshot.
        if json.loads(data["output/surge_latest.json"])!=report:return False
        return all(read(repo,ref,p,request)==data[p] for p in REPORTS["surge"])
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError,OSError,RuntimeError,subprocess.SubprocessError):
        return False
