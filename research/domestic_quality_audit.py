"""Research-only, fixed-policy domestic ranking and complete-universe audit.

Ranks are generated from frozen prediction features only, never outcome data.
No production score change; single-cohort results are not validation of lift.
"""
from collections import Counter, defaultdict
from math import isfinite
from statistics import mean

from research.domestic_fast import RULES

POLICY = "domestic_liquidity_rank_v1"
FIELDS = ("return_15m", "relative_observed_volume", "quote_ratio",
          "quote_acceleration", "distance_to_high")
MIN_TIER = 5
TOP_K = (3, 5, 10)


def finite(x):
    return type(x) in (int, float) and isfinite(x)


def tier(q):
    # Predeclared illustrative 5m KRW turnover buckets, not trained thresholds.
    if not finite(q) or q <= 0:
        return None
    return "low" if q < 10_000_000 else "medium" if q < 100_000_000 else "high"


def percentile(values):
    # Equal values get equal midranks; avoid alphabetical tie bias in features.
    ordered = sorted(values.items(), key=lambda p: p[1])
    result = {}
    i = 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][1] == ordered[i][1]:
            j += 1
        for key, _ in ordered[i:j]:
            result[key] = (i + j - 1) / (2 * (len(ordered) - 1)) if len(ordered) > 1 else .5
        i = j
    return result


def rank(p):
    groups, excluded = defaultdict(dict), {}
    for a, row in p["rows"].items():
        f = row.get("features")
        if row.get("eligible") is not True:
            excluded[a] = "not_eligible"
        elif not isinstance(f, dict) or not all(finite(f.get(k)) for k in FIELDS):
            excluded[a] = "missing_features"
        elif tier(f.get("last_quote_krw")) is None:
            excluded[a] = "missing_turnover"
        else:
            groups[tier(f["last_quote_krw"])][a] = f
    scores, base, counts = {}, {}, {}
    for group, rows in sorted(groups.items()):
        counts[group] = len(rows)
        if len(rows) < MIN_TIER:
            excluded.update({a: "insufficient_tier_support" for a in rows})
            continue
        ranks = {k: percentile({a: f[k] for a, f in rows.items()}) for k in FIELDS}
        for a, f in rows.items():
            scores[a] = mean(ranks[k][a] for k in FIELDS)
            base[a] = f["return_15m"]
    return {"policy": POLICY, "cutoff": p["cutoff"], "tier_counts": counts,
            "support": sorted(scores), "excluded": excluded,
            "adaptive_order": sorted(scores, key=lambda a: (-scores[a], a)),
            "momentum_order": sorted(base, key=lambda a: (-base[a], a)),
            "adaptive_scores": scores, "promotion_allowed": False}


def miss_reason(row, rule):
    if row["alerts"][rule] is True:
        return "detected"
    if row.get("status") != "inventory_ready":
        return "inventory_gate"
    if row.get("data_status") != "ready":
        return "data_gate"
    if row.get("eligible") is not True:
        return "other_eligibility_gate"
    signal = row.get("signals", {}).get(rule)
    return "feature_unknown" if signal is None else "rule_not_met" if signal is False else "alert_gate"


def audit(p, outcomes):
    if set(p["rows"]) != set(outcomes):
        raise ValueError("Incomplete outcome universe")
    ranking = rank(p)
    horizons = ("900", "3600", "14400")
    out = {}
    for h in horizons:
        known = {}
        unknown = []
        for a, result in outcomes.items():
            x = result[h]
            if x["status"] == "observed":
                if type(x["hit_5pct"]) is not bool:
                    raise ValueError("Invalid observed label")
                known[a] = x
            else:
                unknown.append(a)
        def measure(assets):
            assets = list(assets)
            observed = [known[a] for a in assets if a in known]
            n, k = len(assets), len(observed)
            hits = sum(x["hit_5pct"] for x in observed)
            def avg(field):
                vals = [x.get(field) for x in observed]
                return mean(vals) if vals and all(finite(v) for v in vals) else None
            return {"selected": n, "observed": k, "unknown": n-k, "hits": hits,
                    "known_misses": k-hits, "precision_bounds": [hits/n, (hits+n-k)/n] if n else None,
                    "mean_mfe": avg("max_upside"), "mean_mae": avg("max_downside"),
                    "mean_modeled_net_close_return": avg("modeled_net_close_return")}
        attribution = {}
        for rule in RULES:
            counts = Counter(miss_reason(p["rows"][a], rule) for a,x in known.items() if x["hit_5pct"])
            attribution[rule] = {"observed_hit_reasons": dict(counts),
                                 "unknown_outcomes": len(unknown),
                                 "known_hits": sum(counts.values())}
        comparisons = {}
        for k in TOP_K:
            if len(ranking["support"]) < k:
                comparisons[str(k)] = {"status": "insufficient_common_support"}
                continue
            aa, bb = ranking["adaptive_order"][:k], ranking["momentum_order"][:k]
            comparisons[str(k)] = {"status": "research_comparison",
                                    "adaptive": measure(aa), "momentum": measure(bb),
                                    "shared_selections": len(set(aa) & set(bb))}
        out[h] = {"whole_universe": measure(p["rows"]), "common_support": measure(ranking["support"]),
                  "miss_attribution": attribution, "top_k": comparisons}
    return {"ranking": ranking, "horizons": out, "promotion_allowed": False,
            "limitations": ["Fixed exploratory 5m features; no microstructure or fill evidence.",
                            "Unknown outcomes are retained, not treated as misses.",
                            "Matched eligibility support, single cohort; no significance or causal lift claim."]}
