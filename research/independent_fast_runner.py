"""Linux-host independent research capture; never publishes or trades."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

def run(root,repo=None,invoke=subprocess.run,clock=time.time):
    repo=Path(repo or Path(__file__).resolve().parents[1]).resolve()
    root=Path(root).resolve()
    if root==repo or repo in root.parents:
        raise ValueError("Output must be outside the checkout")
    root.mkdir(parents=True,exist_ok=True)
    with (root/"capture.lock").open("a") as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return {"status":"collector_active","promotion_allowed":False}
        ref=invoke(["git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,text=True,check=True,timeout=15).stdout.strip()
        import re
        if not re.fullmatch("[0-9a-f]{40}",ref):raise ValueError("Invalid source ref")
        dirty=invoke(["git","-C",str(repo),"status","--porcelain","--untracked-files=no"],capture_output=True,text=True,check=True,timeout=15).stdout
        if dirty.strip():raise ValueError("Tracked checkout changes present")
        from research.domestic_fast import cutoff_at
        # A successful next-window alignment may already have collected the current slot.
        last=root/"last_attempt.json"
        if last.exists():
            previous=json.loads(last.read_text())
            if previous.get("actual_cutoff")==cutoff_at(clock()):
                return {"status":"window_already_attempted","promotion_allowed":False}
        work=Path(tempfile.mkdtemp(prefix="capture-",dir=root))
        started=clock()
        env={**os.environ,"PYTHONPATH":str(repo),"DOMESTIC_FAST_VALIDATE":"0","DOMESTIC_FAST_ALIGN_NEXT":"1"}
        manifest={"mode":"independent_host_research_only","source_ref":ref,"started_at":started,
                  "status":"failed","promotion_allowed":False,"output_dir":str(work)}
        try:
            with (work/"capture.log").open("w") as log:
                proc=invoke([sys.executable,"-m","research.domestic_fast"],cwd=work,env=env,
                            stdout=log,stderr=subprocess.STDOUT,timeout=540,check=False)
            manifest["returncode"]=proc.returncode
            p=work/"domestic-fast-output"/"prediction.json"
            if p.is_file():
                prediction=json.loads(p.read_text())
                manifest["actual_cutoff"]=prediction.get("cutoff")
                manifest["capture_status"]=prediction.get("status")
                if proc.returncode==0 and prediction.get("status") in ("ready","partial"):
                    manifest["status"]=prediction["status"]
        except subprocess.TimeoutExpired:
            manifest["status"]="timeout"
        finally:
            manifest["finished_at"]=clock()
            if "actual_cutoff" not in manifest:manifest["actual_cutoff"]=cutoff_at(started)
            (work/"manifest.json").write_text(json.dumps(manifest,indent=2,allow_nan=False))
            tmp=root/"last_attempt.tmp"
            tmp.write_text(json.dumps(manifest,allow_nan=False))
            tmp.replace(last)
        return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-root",type=Path,required=True)
    a=p.parse_args()
    result=run(a.output_root)
    print(json.dumps(result,allow_nan=False),flush=True)
    if result["status"] not in ("ready","partial","collector_active","window_already_attempted"):raise SystemExit(1)
if __name__=="__main__":main()
