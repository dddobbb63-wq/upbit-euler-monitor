"""Candidate publication receipt/finalizer; never dispatch or push."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from surge.collector_handoff import full_sha, identity
from surge.report_publish import REPORTS
from surge.report_source import read, resolve, SUMMARY, SCORES
from surge.shadow_auto_eval import api
from surge.market import utc
from surge.archive import acknowledge
from surge.gpt_handoff import build
from surge.operational_integrity import publication_integrity

def stamp(value):
    return utc(value).timestamp()

def receipt(expected,kind,ref,at,data):
    if kind not in REPORTS:raise ValueError("unknown publication group")
    full_sha(ref)
    return {"schema":1,**expected,"kind":kind,"commit":ref,"acknowledged_at_utc":at,
            "hashes":{p:sha256(data[p]).hexdigest() for p in REPORTS[kind]}}

def verify(repo,branch,expected,item,now,request=api):
    """Validate a caller-authenticated receipt against reachable immutable Git bytes.

    Receipt transport/authentication must be performed by the enclosing trusted
    workflow; a self-asserted receipt is not proof of who pushed a commit.
    """
    if set(item)!={"schema","run_id","attempt","source_commit","kind","commit","acknowledged_at_utc","hashes"}:
        raise ValueError("invalid receipt fields")
    if item["schema"]!=1 or any(item[k]!=v for k,v in expected.items()):
        raise ValueError("receipt run identity mismatch")
    kind=item["kind"];ref=full_sha(item["commit"])
    if kind not in REPORTS or set(item["hashes"])!=set(REPORTS[kind]):
        raise ValueError("receipt group mismatch")
    when=stamp(item["acknowledged_at_utc"])
    if when>now:raise ValueError("future acknowledgement")
    head=resolve(repo,branch,request)
    # Exact commit must be reachable from the currently designated branch.
    # Also require the collected checkout to be an ancestor of the publication.
    for base,target in ((ref,head),(expected["source_commit"],ref)):
        if base!=target:
            compare=request(f"repos/{repo}/compare/{base}...{target}")
            if compare.get("status") not in ("ahead","identical") or (compare.get("merge_base_commit") or {}).get("sha")!=base:
                raise ValueError("publication ancestry mismatch")
    data={p:read(repo,ref,p,request) for p in REPORTS[kind]}
    if item["hashes"]!={p:sha256(v).hexdigest() for p,v in data.items()}:
        raise ValueError("committed report digest mismatch")
    if kind=="surge":
        r=json.loads(data[SUMMARY]);rows=json.loads(data[SCORES])
        if stamp(r["available_at_utc"])>when:
            raise ValueError("acknowledgement predates report")
        if publication_integrity(r,rows,when)["status"]!="consistent":
            raise ValueError("publication integrity failure")
    return data

def finalize(repo,branch,expected,item,now,db,request=api):
    """Read-only remote access, local SQLite write after verification only."""
    if item.get("kind")!="surge":raise ValueError("Surge receipt required")
    data=verify(repo,branch,expected,item,now,request)
    r=json.loads(data[SUMMARY])
    # Build before changing local archive so a malformed GPT report cannot
    # leave a partially finalized result. Preserve original freshness gate.
    out=build(r,now,item["commit"],sha256(data[SUMMARY]).hexdigest())
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/"scores.json";p.write_bytes(data[SCORES])
        recorded=acknowledge(Path(db),p,"git_push",item["commit"],utc(item["acknowledged_at_utc"]))
    return {"status":"finalized","archive_recorded":recorded,
            "source_ref":item["commit"],"scores_sha256":sha256(data[SCORES]).hexdigest(),
            "acknowledged_at_utc":item["acknowledged_at_utc"],"gpt_handoff":out,
            "limitations":["Caller must authenticate writer receipt transport.",
                           "First archived publication wins; no backdating or replacement.",
                           "No remote writes or automatic dispatch."]}
