"""Read-only first-parent history checks; not proof of identity or authorization."""
import argparse
import json
from pathlib import Path
import re
import subprocess

BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
PUBLICATIONS = {
    "Update hourly Upbit scan": {
        "output/all_scores.json", "output/latest.json", "output/latest.md",
    },
    "Update hourly Surge report": {
        "output/surge_all_scores.json", "output/surge_latest.json", "output/surge_latest.md", "output/backtest_summary.json",
    },
}
LIMITATIONS = [
    "Baseline must also be kept independently; same-repository checks can be modified or disabled.",
    "Git author and commit subject are spoofable; this is an anomaly detector, not identity verification.",
    "Only first-parent main history since the supplied baseline is assessed; allowed report content is not authenticated.",
    "No repository writes, rollback, trading changes or account-access audit.",
]

def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout

def audit(repo, baseline, head="HEAD"):
    if not re.fullmatch(r"[0-9a-f]{40}", baseline):
        raise ValueError("baseline must be a full commit SHA")
    head_sha = git(repo, "rev-parse", "--verify", head + "^{commit}").decode().strip()
    result = {"baseline": baseline, "head": head_sha, "checked_commits": 0,
              "findings": [], "limitations": LIMITATIONS}
    if git(repo, "rev-parse", "--is-shallow-repository").strip() != b"false":
        result["findings"].append({"reason": "shallow_history"})
    else:
        chain = git(repo, "rev-list", "--first-parent", head_sha).decode().splitlines()
        if baseline not in chain:
            result["findings"].append({"reason": "baseline_not_on_first_parent"})
        else:
            for sha in reversed(chain[:chain.index(baseline)]):
                result["checked_commits"] += 1
                raw = git(repo, "show", "-s", "--format=%ae%x00%ce%x00%s", sha)
                author, committer, subject = raw.decode().rstrip("\n").split("\0", 2)
                if BOT_EMAIL not in (author, committer) and subject not in PUBLICATIONS:
                    continue
                # --no-renames exposes both old and new paths; -z protects unusual path names.
                paths = {p.decode("utf-8", errors="surrogateescape") for p in
                         git(repo, "diff", "--name-only", "--no-renames", "-z",
                             sha + "^1", sha, "--").split(b"\0") if p}
                reasons = []
                if author != BOT_EMAIL or committer != BOT_EMAIL:
                    reasons.append("publication_identity_mismatch")
                if subject not in PUBLICATIONS:
                    reasons.append("unexpected_automation_subject")
                if paths - PUBLICATIONS.get(subject, set()):
                    reasons.append("unexpected_automation_paths")
                # A normal publication is a single-parent commit.
                if len(git(repo, "rev-list", "--parents", "-n", "1", sha).split()) != 2:
                    reasons.append("automation_merge_commit")
                # Deleting even an allowed report is not an expected publication.
                deleted = git(repo, "diff", "--diff-filter=D", "--name-only",
                              "--no-renames", "-z", sha + "^1", sha, "--")
                if deleted:
                    reasons.append("automation_deleted_paths")
                if reasons:
                    result["findings"].append({"commit": sha, "reasons": reasons,
                                               "paths": sorted(paths)})
    result["status"] = "review_required" if result["findings"] else "no_anomaly_observed"
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        report = audit(args.repo, args.baseline)
    except (ValueError, subprocess.CalledProcessError, UnicodeError) as exc:
        report = {"status": "review_required", "findings": [
            {"reason": "audit_unavailable", "error_type": type(exc).__name__}],
            "limitations": LIMITATIONS}
    Path(args.output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(report["status"] != "no_anomaly_observed")

if __name__ == "__main__":
    raise SystemExit(main())
