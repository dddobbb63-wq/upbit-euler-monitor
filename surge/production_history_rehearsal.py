"""Read-only rehearsal of an actual retained production history backup.

No production state, cache, branch or report is changed.
"""
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
from surge.archive import restore,inspect,read_only
from surge.market import utc
from surge.shadow_auto_eval import api,download,members
from surge.report_source import read,resolve,SUMMARY,SCORES
from surge.operational_integrity import publication_integrity
from surge.gpt_handoff import build
from contextlib import closing

ZIP_LIMIT=250*1024*1024
DB_LIMIT=1024*1024*1024
COLLECT=".github/workflows/collect.yml"

def eligible(run,branch,rid):
    return (run.get("status")=="completed" and run.get("conclusion")=="success"
            and run.get("event") in ("schedule","workflow_dispatch")
            and run.get("head_branch")==branch and run.get("path","").split("@")[0]==COLLECT
            and (run.get("repository") or {}).get("id")==rid
            and (run.get("head_repository") or {}).get("id")==rid)

def inspect_backup(repo,run_id,artifact_id,now,request=api):
    meta=request(f"repos/{repo}")
    branch=meta["default_branch"];rid=meta["id"]
    run=request(f"repos/{repo}/actions/runs/{run_id}")
    if run["id"]!=run_id or not eligible(run,branch,rid):
        raise ValueError("untrusted production backup run")
    a=request(f"repos/{repo}/actions/artifacts/{artifact_id}")
    if a["id"]!=artifact_id or a["name"]!=f"surge-history-verified-{run['run_attempt']}":
        raise ValueError("unexpected backup identity")
    # Existing production artifact verifier checks repository, branch, run,
    # immutable head SHA, size and remote ZIP digest.
    actual,z=download(repo,a,run,rid,ZIP_LIMIT) if request is api else _download(repo,a,run,rid,request)
    data=members(z,{"history.sqlite3":DB_LIMIT,"manifest.json":65536})
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);bundle=d/"bundle";bundle.mkdir()
        for name,blob in data.items():(bundle/name).write_bytes(blob)
        dest=d/"history.sqlite3"
        manifest=restore(bundle,dest,"branch-"+branch)
        stats=inspect(dest)
        with closing(read_only(dest)) as db:
            publications=db.execute("SELECT COUNT(*) FROM publications").fetchone()[0]
            latest=db.execute("SELECT as_of,published_at,source,reference FROM publications ORDER BY as_of DESC LIMIT 1").fetchone()
        if not latest or latest[2]!="git_push":raise ValueError("missing production publication")
        if utc(latest[1]).timestamp()>now:raise ValueError("future archive receipt")
        # Verify the archived publication against its immutable source;
        # do not infer it is today's latest report.
        ref=latest[3]
        report=json.loads(read(repo,ref,SUMMARY,request))
        scores=json.loads(read(repo,ref,SCORES,request))
        if int(utc(report["as_of_utc"]).timestamp())!=latest[0]:
            raise ValueError("archive and report cutoff differ")
        if publication_integrity(report,scores,utc(latest[1]).timestamp())["status"]!="consistent":
            raise ValueError("archive source integrity failure")
        gpt=build(report,now,ref,sha256(read(repo,ref,SUMMARY,request)).hexdigest())
        return {"status":"production_backup_restored_in_isolation","run_id":run_id,
                "artifact_id":artifact_id,"compressed_bytes":len(z),
                "database_bytes":manifest["size_bytes"],"score_rows":stats["score_rows"],
                "publications":publications,"last_archived_source":ref,
                "last_archived_cutoff":report["as_of_utc"],"gpt_gate_status":gpt["status"],
                "production_write":False,"external_backup":False,
                "limitations":["Restored existing production backup only; no production database modification.",
                               "Historical GPT gate is diagnostic only. No live writer cutover."]}

def _download(repo,a,run,rid,request):
    # Test-injection path uses the identical production verifier.
    from unittest.mock import patch
    with patch("surge.shadow_auto_eval.api",request):
        return download(repo,a,run,rid,ZIP_LIMIT)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",type=int,required=True)
    p.add_argument("--artifact",type=int,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    if os.environ["GITHUB_EVENT_NAME"]!="pull_request" or event["pull_request"]["head"]["repo"]["id"]!=event["repository"]["id"]:
        raise ValueError("same-repository PR only")
    result=inspect_backup(os.environ["GITHUB_REPOSITORY"],a.run,a.artifact,datetime.now(timezone.utc).timestamp())
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))
if __name__=="__main__":
    main()
