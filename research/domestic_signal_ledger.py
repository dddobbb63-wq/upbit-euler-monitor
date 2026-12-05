"""Rolling domestic signal-only audit. The fixed matched experiment is unchanged."""
import json
import os
import subprocess
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from math import isclose
from urllib.parse import urlencode
from zipfile import BadZipFile

from research.domestic_fast import ERRORS, MAX_LAG, MODE, RULES, predict
from research.domestic_fast_grade import MAX_ARCHIVE, WORKFLOW, trusted
from research.wallet_reaction import HORIZONS, reactions
from surge.cross_venue import STEP, fetch_pair
from surge.evaluation_core import next_open
from surge.market import utc
from surge.shadow_auto_eval import api, artifacts, download, members
from urllib.error import HTTPError

LOOKBACK = 12 * 3600
MAX_FETCH = 240
FAILURES = (OSError, RuntimeError, subprocess.SubprocessError, BadZipFile) + ERRORS


def fingerprint(repo, sha):
    # Do not reject an older receipt just because unrelated research or reports changed.
    def tree(ref):
        return {x["path"]: x["sha"] for x in api(f"repos/{repo}/git/trees/{ref}")["tree"]}

    root = tree(api(f"repos/{repo}/git/commits/{sha}")["tree"]["sha"])
    return {
        "surge": root["surge"],
        "research/domestic_fast.py": tree(root["research"])["domestic_fast.py"],
        WORKFLOW: tree(tree(root[".github"])["workflows"])["domestic-fast.yml"],
    }


ROUNDOFF = {"relative_observed_volume", "quote_ratio", "quote_acceleration"}


def same_prediction(p, q):
    # Python minor versions use different float summation. Only allow tiny
    # roundoff in these derived ratios, never in labels, timestamps or source hashes.
    if ({k: v for k, v in p.items() if k != "rows"}
            != {k: v for k, v in q.items() if k != "rows"} or p["rows"].keys() != q["rows"].keys()):
        return False
    for asset, a in p["rows"].items():
        b = q["rows"][asset]
        if a == b:
            continue
        if ({k: v for k, v in a.items() if k != "features"}
                != {k: v for k, v in b.items() if k != "features"}):
            return False
        x, y = a["features"], b["features"]
        if not isinstance(x, dict) or not isinstance(y, dict) or x.keys() != y.keys():
            return False
        for k, v in x.items():
            w = y[k]
            if v != w and not (k in ROUNDOFF and type(v) is type(w) is float
                               and isclose(v, w, rel_tol=1e-13, abs_tol=0)):
                return False
    return True


def validate(snapshot, p, pub, now):
    if (p["mode"] != MODE
            or not p["cutoff"] <= p["generated_at"] <= pub <= now
            or pub - p["cutoff"] > MAX_LAG + 60
            or not same_prediction(p, predict(snapshot, p["generated_at"]))):
        raise ValueError("Invalid receipt")


def collect(repo, now):
    meta = api(f"repos/{repo}")
    rid, branch = meta["id"], meta["default_branch"]
    def stamp(t):
        return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    expected = {
        p: subprocess.check_output(["git", "rev-parse", "HEAD:" + p], text=True).strip()
        for p in ("surge", "research/domestic_fast.py", WORKFLOW)
    }
    rows, exclusions, statuses, visited, compatible = [], [], Counter(), set(), {}
    truncated = False
    usable, late = set(), set()
    for page in (1, 2):
        query = urlencode({"branch": branch, "per_page": 100, "page": page,
                           "created": stamp(now - LOOKBACK) + ".." + stamp(now)})
        batch = api(f"repos/{repo}/actions/workflows/domestic-fast.yml/runs?" + query)
        for r in batch["workflow_runs"]:
            run_id = r["id"]
            if run_id in visited:
                continue
            visited.add(run_id)
            if not trusted(r, rid, branch, WORKFLOW):
                statuses["not_successful_or_not_trusted"] += 1
                continue
            try:
                aa = artifacts(repo, r, f"domestic-fast-intent-{run_id}-1", MAX_ARCHIVE)
                if not aa:  # This workflow also runs the separate fixed grader.
                    statuses["no_capture_artifact"] += 1
                    continue
                if len(aa) != 1:
                    raise ValueError("Ambiguous receipt")
                sha = r["head_sha"]
                if sha not in compatible:
                    compatible[sha] = fingerprint(repo, sha) == expected
                if not compatible[sha]:
                    statuses["different_source_version"] += 1
                    continue
                a, z = download(repo, aa[0], r, rid, MAX_ARCHIVE)
                pub = utc(a["created_at"]).timestamp() + 1
                # Late skips can be recorded, but never evaluated.
                if pub < utc(r["run_started_at"]).timestamp():
                    raise ValueError("Publication predates run")
                files = members(z, {"snapshot.json": MAX_ARCHIVE, "prediction.json": 8 * 1024 * 1024})
                s, p = (json.loads(files[k]) for k in ("snapshot.json", "prediction.json"))
                if (p["status"] == "late_start" and p == predict(s, p["generated_at"])
                        and p["cutoff"] <= p["generated_at"] <= pub <= now):
                    statuses["late_start"] += 1
                    late.add(p["cutoff"])
                    continue
                validate(s, p, pub, now)
                statuses[p["status"]] += 1
                if p["status"] in ("ready", "partial"):
                    usable.add(p["cutoff"])
                    # Retain only published flagged rows in memory.
                    p = {**p, "rows": {sym: x for sym, x in p["rows"].items()
                                      if any(x["alerts"].values())}}
                    rows.append({"prediction": p, "publication": pub, "run_id": run_id,
                                 "artifact_id": a["id"]})
            except FAILURES as e:
                exclusions.append({"run_id": run_id, "reason": str(e)[:160] if type(e) is ValueError else type(e).__name__})
        if len(batch["workflow_runs"]) < 100:
            break
        if page == 2:
            truncated = True
    expected_slots = set(range(next_open(now - LOOKBACK, STEP),
                               int(now - (MAX_LAG + 60)) + 1, STEP))
    return rows, {"scanned_runs": len(visited), "capture_statuses": dict(statuses),
                  "cutoffs_expected_5m": len(expected_slots),
                  "cutoffs_usable": len(expected_slots & usable),
                  "cutoffs_late_without_usable": len((expected_slots & late) - usable),
                  "cutoffs_no_usable_or_late": len(expected_slots - usable - late),
                  "excluded": exclusions, "run_list_may_be_truncated": truncated}


def evaluate(rows, now, fetch=fetch_pair, sleep=time.sleep, budget=MAX_FETCH):
    # First publication of each cutoff/market/rule wins, even if its outcome is unknown.
    signals = {}
    for r in sorted(rows, key=lambda x: (x["publication"], x["artifact_id"])):
        p = r["prediction"]
        for x in p["rows"].values():
            for rule in RULES:
                if x["alerts"][rule]:
                    signals.setdefault((p["cutoff"], x["market"], rule), r)
    records, cache, groups, counts = [], {}, {}, {}
    calls, halted = 0, None
    for (cutoff, market, rule), r in sorted(signals.items(), key=lambda item: (
            item[1]["publication"], item[0])):
        pub = r["publication"]
        entry = next_open(pub, STEP)
        end = entry + max(HORIZONS)
        key = market, entry
        if entry >= groups.get((market, rule), -1):
            groups[market, rule] = end
            first = True
        else:
            first = False
        why = None
        if now < end + 60:
            why = "pending"
        elif key not in cache:
            b = {}
            failure = None
            if halted is not None:
                failure = "rate_or_access_halt"
            elif calls >= budget:
                failure = "budget"
            else:
                try:
                    calls += 1
                    b = fetch("upbit", market, entry, end)
                except HTTPError as e:
                    failure = "upbit_http"
                    if e.code in (401, 403, 418, 429, 451):
                        halted = e.code
                except FAILURES:
                    failure = "upbit_unavailable"
                finally:
                    sleep(.25)
            cache[key] = (reactions(b, entry), failure)
        outcome, failure = ({}, why) if why else cache[key]
        if why != "pending":
            why = failure or (None if outcome[str(max(HORIZONS))]["status"] == "observed" else "incomplete_path")
        status = ("pending" if why == "pending" else "unknown" if why else
                  "hit" if outcome[str(max(HORIZONS))]["hit_5pct"] else "miss")
        for arm in (["raw", "first_nonoverlap"] if first else ["raw"]):
            counts.setdefault(arm, {}).setdefault(rule, Counter())[status] += 1
        records.append({"market": market, "rule": rule, "cutoff": cutoff,
                        "published_at": pub, "entry": entry, "run_id": r["run_id"],
                        "artifact_id": r["artifact_id"], "first_nonoverlap": first,
                        "status_4h": status, "reason": why, "outcomes": outcome})
    return {"records": records, "counts_4h": counts, "requests": calls, "halted": halted}


def main():
    now = time.time()
    rows, coverage = collect(os.environ["GITHUB_REPOSITORY"], now)
    result = {"mode": "domestic_signal_ledger_v1", "evaluated_at": now,
              "lookback_seconds": LOOKBACK, "coverage": coverage,
              **evaluate(rows, now), "promotion_allowed": False}
    path = Path("domestic-signal-ledger/summary.json")
    path.parent.mkdir()
    path.write_text(json.dumps(result, allow_nan=False), encoding="utf-8")
    print("DOMESTIC_SIGNAL_LEDGER " + json.dumps({k: v for k, v in result.items() if k != "records"}))


if __name__ == "__main__":
    main()
