"""Read-only quality audit of the archived hourly holdout, not a signal."""
import argparse
import json
from pathlib import Path

def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected nonnegative integer count")
    return value

def ratio(n, d):
    return n / d if d else None

def bounds(row):
    issued, known, unknown, hits, misses = (
        count(row[k]) for k in ("signals_issued", "labelled_signals",
                               "unlabelled_signals", "true_positives", "false_positives"))
    if issued != known + unknown or known != hits + misses:
        raise ValueError("Inconsistent ranking counts")
    return {"issued": issued, "known": known, "unknown": unknown, "hits": hits,
            "known_precision": ratio(hits, known),
            "label_coverage": ratio(known, issued),
            "precision_lower": ratio(hits, issued),
            "precision_upper": ratio(hits + unknown, issued)}

def audit(report):
    a = report["archived"]
    t = a["splits"]["holdout"]["targets"]["4h_5pct"]
    models = {k: bounds(v) for k, v in t["forecast_comparison"]["rankings"].items()}
    baseline = t["baseline"]["ranking"]
    total, labelled = (count(baseline[k]) for k in ("opportunities", "labelled_opportunities"))
    if labelled > total:
        raise ValueError("Label count exceeds universe")
    scheduled, observed = count(a["scheduled_hours"]), count(a["observed_signal_hours"])
    if observed > scheduled:
        raise ValueError("Observed hours exceed scheduled hours")
    alerts = bounds(t["baseline"]["threshold_alerts"])
    return {"mode": "hourly_holdout_quality_research_only",
            "as_of_utc": report["as_of_utc"], "source_status": report["status"],
            "archive_window_observation_fraction": ratio(observed, scheduled),
            "universe_label_coverage": ratio(labelled, total),
            "rankings": models, "threshold_alerts": alerts,
            "matched_support_verified": False, "event_deduplication_verified": False,
            "promotion_allowed": False,
            "limitations": ["Missing outcome bounds are identification bounds, not confidence intervals.",
                            "Aggregate counts cannot establish common support or paired lift.",
                            "Archive observation fraction is not uptime; window predates collection.",
                            "No change to production thresholds, alerts or orders."]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    args = p.parse_args()
    print(json.dumps(audit(json.loads(args.report.read_text(encoding="utf-8"))),
                     ensure_ascii=False, allow_nan=False, indent=2))

if __name__ == "__main__":
    main()
