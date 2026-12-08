"""Offline gate audit for published hourly Surge rows. No trading or score changes."""
import argparse
from collections import Counter
import json
from math import isfinite
from pathlib import Path

THRESHOLD = 55
EXPLORATORY_RVOL = 5
GATES = {"liquidity": "pass", "market_warning": "pass",
         "chase": "pass", "reliability": "pass"}

def number(x):
    return type(x) in (int, float) and isfinite(x)

def audit(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected nonempty whole-universe snapshot")
    seen, records, counts = set(), [], Counter()
    for row in rows:
        market = row["market"]
        if not isinstance(market, str) or not market.startswith("KRW-") or market in seen:
            raise ValueError("Invalid or duplicate market")
        seen.add(market)
        filters = row.get("filters") or {}
        blocks = [k for k, v in GATES.items() if filters.get(k) != v]
        score, raw = row.get("score"), row.get("raw_score")
        if not number(score):
            blocks.append("score_unknown")
        elif score < THRESHOLD:
            blocks.append("score_below_threshold")
        risk_cross = (number(raw) and number(score)
                      and raw >= THRESHOLD > score)
        h4 = (row.get("timeframes") or {}).get("h4") or {}
        rv, ret = h4.get("rvol20"), h4.get("return_1")
        context = None if not (number(rv) and number(ret)) else (
            rv >= EXPLORATORY_RVOL and ret > 0)
        low = filters.get("liquidity") == "low"
        ready_other = all(filters.get(k) == GATES[k] for k in
                          ("market_warning", "chase", "reliability"))
        # This is an exploratory audit flag, NOT a candidate or buy signal.
        hint = low and ready_other and context is True
        r = {"market": market, "recorded_signal": row.get("signal") is True,
             "recorded_eligible": row.get("signal_eligible") is True,
             "blockers": blocks, "raw_threshold_lost_after_penalty": risk_cross,
             "h4_context": context, "low_liquidity_context": hint,
             "already_moved_context": filters.get("chase") == "already_moved" and context is True,
             "promotion_allowed": False}
        for key in blocks:
            counts["block:" + key] += 1
        for key in ("recorded_signal", "recorded_eligible",
                    "raw_threshold_lost_after_penalty", "low_liquidity_context",
                    "already_moved_context"):
            counts[key] += int(r[key])
        counts["liquidity_low"] += int(low)
        counts["h4_context_unknown"] += int(context is None)
        records.append(r)
    return {"mode": "retrospective_gate_diagnostic", "markets": len(rows),
            "counts": dict(sorted(counts.items())),
            "records": sorted(records, key=lambda r: r["market"]),
            "outcomes_evaluated": False, "promotion_allowed": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.snapshot.read_text(encoding="utf-8"))),
                     ensure_ascii=False, allow_nan=False))

if __name__ == "__main__":
    main()
