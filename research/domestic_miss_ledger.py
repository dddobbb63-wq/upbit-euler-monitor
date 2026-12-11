"""Whole-universe attribution of frozen domestic-fast decisions. Research only."""
from collections import Counter
from math import isfinite
from research.domestic_fast import RULES,rules
from research.wallet_reaction import HORIZONS

def num(x):
    return type(x) in (float,int) and isfinite(x)

def blockers(row,model):
    if model not in RULES:raise ValueError("Unknown rule")
    inv=row["status"];data=row["data_status"];f=row["features"]
    if row["eligible"] is not (inv=="inventory_ready" and data=="ready"):
        raise ValueError("Eligibility parity")
    signals=rules(f)
    if signals!=row["signals"] or row["alerts"][model] is not (row["eligible"] and signals[model] is True):
        raise ValueError("Rule parity")
    if row["alerts"][model]:return "selected",[]
    if inv!="inventory_ready":return "inventory:"+inv,[]
    if data!="ready":return "data:"+data,[]
    gates={"return_15m":(f.get("return_15m"),.005),
           "relative_volume":(f.get("relative_observed_volume"),2)}
    if model=="accelerated":
        gates.update(quote_ratio=(f.get("quote_ratio"),2),quote_acceleration=(f.get("quote_acceleration"),1.5))
    if model=="breakout":gates["distance_to_high"]=(f.get("distance_to_high"),-.005)
    unknown=sorted(k for k,(x,v) in gates.items() if not num(x))
    failed=sorted(k for k,(x,v) in gates.items() if num(x) and x<v)
    if unknown:return "feature_missing",["unknown:"+k for k in unknown]+["failed:"+k for k in failed]
    if not failed:raise ValueError("Unexplained unselected rule")
    return "rule_rejected",["failed:"+k for k in failed]

def audit(p,outcomes):
    rows=p["rows"]
    if not rows or set(rows)!=set(outcomes) or p["markets"]!=len(rows):
        raise ValueError("Outcome universe mismatch")
    decisions={m:{k:blockers(r,k) for k in RULES} for m,r in rows.items()}
    summary={}
    for h in map(str,HORIZONS):
        summary[h]={}
        for k in RULES:
            counts={s:Counter() for s in ("positive","negative","unknown")}
            missed=Counter();sole=Counter();combinations=Counter()
            for m in rows:
                o=outcomes[m][h]
                if o["status"]=="observed":
                    if type(o["hit_5pct"]) is not bool:raise ValueError("Invalid outcome")
                    state="positive" if o["hit_5pct"] else "negative"
                elif o["status"]=="unknown":state="unknown"
                else:raise ValueError("Unexpected outcome state")
                reason,detail=decisions[m][k]
                counts[state][reason]+=1
                if state=="positive" and reason!="selected":
                    missed.update(detail)
                    if len(detail)==1:sole.update(detail)
                    if detail:combinations["+".join(detail)]+=1
            known_hits=sum(counts["positive"].values())
            selected_hits=counts["positive"]["selected"]
            summary[h][k]={"outcomes_by_reason":{s:dict(c) for s,c in counts.items()},
                "known_hits":known_hits,"known_missed_hits":known_hits-selected_hits,
                "known_missed_detail_counts":dict(missed),"known_missed_sole_detail":dict(sole),
                "known_missed_combinations":dict(combinations),
                "unknown_outcomes":sum(counts["unknown"].values())}
    return {"mode":"domestic_fast_miss_attribution_v1","markets":len(rows),"summary":summary,
            "decisions":decisions,"promotion_allowed":False,
            "limitations":["Frozen authenticated grade input required; caller verifies receipt.",
            "Whole captured universe includes reference and caution listings; inventory exclusions are not actionable misses.",
            "Unknown outcomes are not misses. Overlapping gate counts are not additive.",
            "Attribution explains decisions, not causal price moves or hypothetical returns."]}
