"""Candidate collector-to-writer boundary. No live workflow is switched."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import time
from surge.report_publish import REPORTS, publish, git
from surge.shadow_auto_eval import api, members

MAX_ZIP = 32 * 1024 * 1024
MAX_FILE = 16 * 1024 * 1024
MANIFEST = "manifest.json"
PATHS = tuple(sorted(set(sum(REPORTS.values(), ()))))

def full_sha(value):
    if not isinstance(value,str) or not re.fullmatch("[0-9a-f]{40}",value):
        raise ValueError("invalid commit")
    return value

def identity(run_id,attempt,source):
    if type(run_id) is not int or run_id<1 or type(attempt) is not int or attempt<1:
        raise ValueError("invalid run identity")
    return {"run_id":run_id,"attempt":attempt,"source_commit":full_sha(source)}

def pack(root,destination,expected):
    root=Path(root).resolve()
    dest=Path(destination)
    dest.mkdir(parents=True,exist_ok=False)
    hashes={}
    for name in PATHS:
        f=root/name
        if not f.is_file() or f.is_symlink() or f.resolve()!=f:
            raise ValueError("invalid report file")
        data=f.read_bytes()
        if not 0<len(data)<=MAX_FILE:
            raise ValueError("invalid report size")
        target=dest/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
        hashes[name]=sha256(data).hexdigest()
    (dest/MANIFEST).write_text(json.dumps({"schema":1,**expected,"hashes":hashes},sort_keys=True)+"\n")

def unpack(z,expected):
    if not isinstance(z,bytes) or not 0<len(z)<=MAX_ZIP:
        raise ValueError("invalid artifact size")
    data=members(z,{**{p:MAX_FILE for p in PATHS},MANIFEST:65536})
    manifest=json.loads(data.pop(MANIFEST))
    if set(manifest)!={"schema","run_id","attempt","source_commit","hashes"} or manifest["schema"]!=1:
        raise ValueError("invalid manifest")
    if any(manifest[k]!=v for k,v in expected.items()):
        raise ValueError("manifest identity mismatch")
    if manifest["hashes"]!={p:sha256(b).hexdigest() for p,b in data.items()}:
        raise ValueError("report digest mismatch")
    if any(not b for b in data.values()):
        raise ValueError("empty report")
    return data

def stage_zip(repo,artifact_id,repo_id,run_id,attempt,head_sha,head_branch,workflow_path,event,label,max_bytes,request=api):
    """Authenticate GitHub same-run metadata and exact ZIP before extracting.

    Run is still active when downstream job starts: require the completed
    collector job via workflow needs, not a successful workflow conclusion.
    The caller supplies trusted context, not values from artifact contents.
    """
    identity(run_id,attempt,head_sha)
    if label not in ('collector-handoff','history-handoff','writer-receipt') or not 0<max_bytes<=128*1024*1024:
        raise ValueError('invalid stage boundary')
    full_sha(head_sha)
    if type(artifact_id) is not int or artifact_id<1:
        raise ValueError("invalid artifact ID")
    run=request(f"repos/{repo}/actions/runs/{run_id}")
    if (run["id"]!=run_id or run["run_attempt"]!=attempt or run["event"]!=event
        or run["head_sha"]!=head_sha or run["head_branch"]!=head_branch
        or run["path"].split("@")[0]!=workflow_path
        or run["repository"]["id"]!=repo_id or run["head_repository"]["id"]!=repo_id):
        raise ValueError("workflow provenance mismatch")
    a=request(f"repos/{repo}/actions/artifacts/{artifact_id}")
    p=a.get("workflow_run") or {}
    if (a["id"]!=artifact_id or a["expired"] or a["name"]!=f"{label}-{run_id}-{attempt}"
        or p.get("id")!=run_id or p.get("head_sha")!=head_sha or p.get("head_branch")!=head_branch
        or p.get("repository_id")!=repo_id or p.get("head_repository_id")!=repo_id
        or not 0<a["size_in_bytes"]<=max_bytes
        or not re.fullmatch("sha256:[0-9a-f]{64}",a.get("digest",""))):
        raise ValueError("artifact provenance mismatch")
    z=request(f"repos/{repo}/actions/artifacts/{artifact_id}/zip",raw=True)
    if len(z)>max_bytes or len(z)!=a["size_in_bytes"] or sha256(z).hexdigest()!=a["digest"][7:]:
        raise ValueError("artifact ZIP digest mismatch")
    return z

def receive(repo,artifact_id,repo_id,run_id,attempt,head_sha,head_branch,source_commit,workflow_path,event,request=api):
    expected=identity(run_id,attempt,source_commit)
    z=stage_zip(repo,artifact_id,repo_id,run_id,attempt,head_sha,head_branch,workflow_path,event,'collector-handoff',MAX_ZIP,request)
    return unpack(z,expected)

def install(root,data,source_commit):
    """Only allow exact report paths and the original checkout as writer base."""
    root=Path(root).resolve()
    if git(root,"rev-parse","HEAD").stdout.strip()!=full_sha(source_commit):
        raise ValueError("writer checkout mismatch")
    if set(data)!=set(PATHS):
        raise ValueError("unexpected report paths")
    for name in PATHS:
        f=root/name
        if not f.is_file() or f.is_symlink() or f.resolve()!=f:
            raise ValueError("unsafe writer path")
    for name in PATHS:
        (root/name).write_bytes(data[name])

def check_fresh(data,now):
    """Production candidate gate; historical rehearsal must not bypass it in live use."""
    from surge.market import utc
    from surge.operational_integrity import publication_integrity
    r=json.loads(data["output/surge_latest.json"])
    rows=json.loads(data["output/surge_all_scores.json"])
    cutoff=utc(r["as_of_utc"]).timestamp()
    if cutoff%3600 or int(now//3600)*3600!=cutoff or now-cutoff>75*60:
        raise ValueError("stale or non-current report")
    if publication_integrity(r,rows,now)["status"]!="consistent":
        raise ValueError("report integrity failure")

def rehearsal(data,source_commit,root):
    """Only push to a newly created local bare repository, never GitHub."""
    from tempfile import TemporaryDirectory
    root=Path(root).resolve()
    with TemporaryDirectory() as tmp:
        t=Path(tmp); remote=t/"remote.git"; local=t/"writer"
        git(t,"init","--bare","--initial-branch=main",str(remote))
        git(root,"push",str(remote),full_sha(source_commit)+":refs/heads/main")
        git(t,"clone",str(remote),str(local))
        git(local,"config","user.name","Rehearsal")
        git(local,"config","user.email","rehearsal@example.invalid")
        install(local,data,source_commit)
        receipts={}
        for kind in REPORTS:
            ref=publish(local,"main",kind)
            receipts[kind]=ref
        for name,payload in data.items():
            committed=subprocess.check_output(["git","-C",str(remote),"show","main:"+name],timeout=90)
            if committed!=payload:
                raise ValueError("writer output mismatch")
        return {"status":"isolated_writer_verified","matched_files":len(data),"receipts":receipts,
                "production_write":False,"limitations":["Historical PR rehearsal; no freshness bypass authorized for production.","No archive acknowledgement or live writer cutover."]}

def main():
    import os
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("pack","rehearse"))
    p.add_argument("--directory",type=Path)
    p.add_argument("--artifact-id",type=int)
    p.add_argument("--source",required=True)
    a=p.parse_args()
    run_id=int(os.environ["GITHUB_RUN_ID"]); attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    expected=identity(run_id,attempt,a.source)
    if a.mode=="pack":
        pack(Path.cwd(),a.directory,expected)
    else:
        event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        if os.environ["GITHUB_EVENT_NAME"]!="pull_request" or event["pull_request"]["head"]["repo"]["id"]!=event["repository"]["id"]:
            raise ValueError("rehearsal restricted to same-repository PR")
        data=receive(os.environ["GITHUB_REPOSITORY"],a.artifact_id,event["repository"]["id"],run_id,attempt,
                     event["pull_request"]["head"]["sha"],event["pull_request"]["head"]["ref"],a.source,
                     ".github/workflows/collector-handoff-rehearsal.yml","pull_request")
        print(json.dumps(rehearsal(data,a.source,Path.cwd())))
if __name__=="__main__":
    main()
