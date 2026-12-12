"""Read-only real snapshot rehearsal in temporary local Git repositories."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from surge.external_git_backup import backup, git
from surge.report_publish import publish, REPORTS
from surge.report_data_branch import DATA_BRANCH, publish_candidate, verify_seed
from surge.report_source import parity, REPORT_PATHS

SEED = "48f37cf7c94396d541f2c5fee6d9c5d134a3961c"
SURGE = "de6b2bc7e579102dede1b86b69bb171c7961d669"
EULER = "5da16a64e7ae9621338d64ee8e665073dac52039"

def blob(repo, ref, path):
    return subprocess.check_output(["git","-C",str(repo),"show",ref+":"+path], timeout=90)

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def copy_reports(source, ref, local, paths):
    for path in paths:
        f = local / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(blob(source,ref,path))

def rehearsal(mirror):
    mirror = Path(mirror).resolve()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest = backup(mirror,root/"backup")
        for previous, current in ((SEED,SURGE),(SURGE,EULER)):
            require(git(mirror,"rev-parse",current+"^1").strip()==previous,
                    "historical publication parent mismatch")
        remote = root/"isolated.git"
        local = root/"working"
        git(root,"init","--bare","--initial-branch=main",str(remote))
        # The destination is a local temporary path, never a remote GitHub ref.
        git(mirror,"push",str(remote),SEED+":refs/heads/main")
        git(root,"clone",str(remote),str(local))
        git(local,"config","user.name","Rehearsal")
        git(local,"config","user.email","rehearsal@example.invalid")
        git(local,"checkout","--orphan",DATA_BRANCH)
        git(local,"rm","-rf",".")
        copy_reports(mirror,SEED,local,REPORT_PATHS)
        git(local,"add","--",*REPORT_PATHS)
        git(local,"commit","-m","isolated report-only seed")
        data = git(local,"rev-parse","HEAD").strip()
        git(local,"push","origin",DATA_BRANCH)
        git(local,"checkout","main")
        seed = verify_seed(local,SEED,data)

        def request(path,raw=False):
            prefix = "repos/rehearsal/isolated/contents/"
            require(raw and path.startswith(prefix),"unexpected read")
            name,ref = path[len(prefix):].split("?ref=")
            return blob(remote,ref,name)

        cycles = []
        for kind, original in (("surge",SURGE),("euler",EULER)):
            copy_reports(mirror,original,local,REPORTS[kind])
            source = publish(local,"main",kind)
            data = publish_candidate(local,kind,data)
            require(bool(source and data),"missing publication acknowledgement")
            comparison = parity("rehearsal/isolated",source,data,request)
            require(comparison["status"]=="identical","paired report mismatch")
            for path in REPORT_PATHS:
                expected = blob(mirror,original,path)
                require(blob(remote,source,path)==expected and blob(remote,data,path)==expected,
                        "historical payload mismatch: "+path)
            cycles.append({"kind":kind,"original_commit":original,"local_source":source,
                           "local_data":data,"matched_files":len(REPORT_PATHS),
                           "status":"identical"})
        require(blob(remote,source,"output/surge_latest.json")==blob(remote,data,"output/surge_latest.json"),
                "reader rollback parity failed")
        return {"status":"rehearsal_passed","backup_status":manifest["status"],
                "backup_ref_count":len(manifest["refs"]),"backup_sha256":manifest["bundle_sha256"],
                "backup_bytes":manifest["size_bytes"],"seed":seed,"cycles":cycles,
                "limitations":["Actual historical report bytes, not a new live paired publication.",
                               "Local isolated Git refs only; no production branch or settings changes.",
                               "Temporary CI backup is deleted; independent retention not provisioned."]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mirror",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        result=rehearsal(a.mirror)
    except Exception as exc:
        # Retain a failure receipt without publishing raw command output or credentials.
        a.output.write_text(json.dumps({"status":"rehearsal_failed","error_type":type(exc).__name__},indent=2)+"\n",encoding="utf-8")
        raise
    a.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result))
if __name__=="__main__":
    main()
