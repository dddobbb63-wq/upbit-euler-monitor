"""Pin report reads to one explicit commit; no candidate production switch."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from surge.shadow_auto_eval import api

SUMMARY = "output/surge_latest.json"
SCORES = "output/surge_all_scores.json"
REPORT_PATHS = (SUMMARY, SCORES, "output/surge_latest.md",
                "output/backtest_summary.json", "output/latest.json",
                "output/all_scores.json", "output/latest.md")
CANDIDATE = "reports-data"

def commit_sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{40}", value):
        raise ValueError("Invalid report commit")
    return value

def resolve(repo, branch, request=api):
    if not isinstance(branch, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", branch) or branch.startswith("-") or branch in (".", ".."):
        raise ValueError("Invalid report branch")
    return commit_sha(request(f"repos/{repo}/commits/{branch}")["sha"])

def read(repo, ref, path, request=api):
    commit_sha(ref)
    if path not in REPORT_PATHS:
        raise ValueError("Unsupported report path")
    raw = request(f"repos/{repo}/contents/{path}?ref={ref}", raw=True)
    if not isinstance(raw, bytes) or not raw:
        raise ValueError("Missing report payload")
    return raw

def bundle(repo, ref, now, request=api):
    from surge.operational_integrity import publication_integrity
    raw = read(repo, ref, SUMMARY, request)
    scores = read(repo, ref, SCORES, request)
    report = json.loads(raw)
    integrity = publication_integrity(report, json.loads(scores), now)
    return {"report": report, "source_ref": ref,
            "source_sha256": sha256(raw).hexdigest(),
            "scores_sha256": sha256(scores).hexdigest(),
            "publication_integrity": integrity}

def handoff(repo, now, request=api):
    """Read production only; no branch override or unverified local-file fallback."""
    from surge.gpt_handoff import build
    branch = request(f"repos/{repo}")["default_branch"]
    if branch == CANDIDATE:
        raise ValueError("Candidate branch cannot be production")
    ref = resolve(repo, branch, request)
    b = bundle(repo, ref, now, request)
    if b["publication_integrity"]["status"] != "consistent":
        raise ValueError("Production report and score integrity failure")
    result = build(b["report"], now, ref, b["source_sha256"])
    result.update(source_branch=branch, scores_sha256=b["scores_sha256"],
                  publication_integrity=b["publication_integrity"])
    return result

def parity(repo, source_ref, candidate_ref, request=api):
    """Compare explicitly selected commits; no dispatch, no fallback or promotion."""
    commit_sha(source_ref)
    commit_sha(candidate_ref)
    entries = {}
    for path in REPORT_PATHS:
        a = sha256(read(repo, source_ref, path, request)).hexdigest()
        b = sha256(read(repo, candidate_ref, path, request)).hexdigest()
        entries[path] = {"source_sha256": a, "candidate_sha256": b, "match": a == b}
    return {"source_ref": source_ref, "candidate_ref": candidate_ref, "paths": entries,
            "status": "identical" if all(x["match"] for x in entries.values()) else "mismatch",
            "promotion_allowed": False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"))
    p.add_argument("--output", type=Path, required=True)
    sub = p.add_subparsers(dest="mode", required=True)
    sub.add_parser("handoff")
    q = sub.add_parser("parity")
    q.add_argument("--source-ref", required=True)
    q.add_argument("--candidate-ref", required=True)
    args = p.parse_args()
    if not args.repo:
        p.error("repository required")
    if args.mode == "handoff":
        result = handoff(args.repo, datetime.now(timezone.utc).timestamp())
    else:
        result = parity(args.repo, args.source_ref, args.candidate_ref)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2)+"\n", encoding="utf-8")
    return int(result.get("status") == "mismatch")

if __name__ == "__main__":
    raise SystemExit(main())
