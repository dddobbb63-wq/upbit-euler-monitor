"""Frozen hourly hypothesis comparison. No thresholds are fitted or promoted."""
from collections import Counter
from math import isfinite
from statistics import mean
from surge.gpt_handoff import EXCLUDED
from surge.shadow_quality import frame_verified
from surge.market import utc

FAMILIES=("low_liquidity_expansion","signed_accumulation","continuation_proxy")
BUDGET=3

def number(x):return type(x) in (int,float) and isfinite(x)

def frame(row,name,keys):
    q=(row.get("data_quality") or {}).get(name) or {}
    f=(row.get("timeframes") or {}).get(name) or {}
    if (not frame_verified(row,name) or q["contiguous"]<21 or
        any(x.get("parent")==name or x.get("child")==name for x in row.get("aggregate_mismatches",[]))):
        return None
    if any(not number(f.get(k)) for k in keys):return None
    return f

def classify(row):
    result=dict.fromkeys(FAMILIES)
    m=row["market"];filters=row.get("filters") or {}
    if m in EXCLUDED or not m.startswith("KRW-") or row.get("trade_warning") is not False or row.get("market_alerts") or row.get("aggregate_mismatches"):
        return result
    h4=frame(row,"h4",("rvol20","return_1"))
    h1=frame(row,"h1",("rvol20","return_1","obv_trend20","cmf"))
    m15=frame(row,"m15",("return_1","rvol20"))
    day=frame(row,"day",("median_value20",))
    # Low liquidity stays a separate research cohort, not a live filter override.
    if h4 is not None and day is not None and filters.get("liquidity")=="low":
        result["low_liquidity_expansion"]=(100_000_000<=day["median_value20"]<500_000_000 and h4["rvol20"]>=5 and 0<h4["return_1"]<=.10)
    flow=row.get("trade_flow") or {}
    if h1 is not None and flow.get("status")=="verified" and all(number(flow.get(k)) for k in ("buy_value_share","cvd_krw")):
        try:
            end=utc(flow["end_utc"]).timestamp();start=utc(flow["start_utc"]).timestamp()
            asof=utc(row["as_of_utc"]).timestamp()
        except (KeyError,ValueError,TypeError,AttributeError):end=start=asof=None
        if end is not None and end==asof and end-start==3600 and 0<=flow["buy_value_share"]<=1:
            result["signed_accumulation"]=(1.3<=h1["rvol20"]<5 and h1["obv_trend20"]>0 and h1["cmf"]>.05 and flow["buy_value_share"]>=.55 and flow["cvd_krw"]>0 and -.02<=h1["return_1"]<=.04)
    # Hourly proxy only: cannot reconstruct a first-leg/pullback/recovery sequence.
    if h4 is not None and h1 is not None and m15 is not None:
        result["continuation_proxy"]=(.03<=h4["return_1"]<=.15 and -.03<=h1["return_1"]<=.025 and .003<=m15["return_1"]<=.025 and m15["rvol20"]>=1.5)
    return result

def plan(source):
    rows={}
    for r in source:
        m=r["market"]
        if m in rows:raise ValueError("Duplicate market")
        rows[m]={"flags":classify(r),"score":r.get("score"),"eligible":r.get("signal_eligible") is True}
    return rows

def measure(picks,labels,returns):
    c=Counter(labels[m] for m in picks);n=len(picks)
    values=[returns[m] for m in picks if labels[m]!="unknown" and number(returns.get(m))]
    return {"picks":picks,"n":n,"positive":c["positive"],"negative":c["negative"],"unknown":c["unknown"],
            "precision_bounds":[c["positive"]/n,(c["positive"]+c["unknown"])/n] if n else None,
            "mean_modeled_net_return":mean(values) if values else None,"return_count":len(values)}

def evaluate(rows,labels,returns):
    if not set(labels)<=set(rows) or any(s not in ("positive","negative","unknown") for s in labels.values()):
        raise ValueError("Invalid outcome universe")
    out={}
    for k in FAMILIES:
        # Same feature-ready eligible pool, equal selection count, deterministic score ordering.
        supported=[m for m,r in rows.items() if r["flags"][k] is not None and m in labels]
        state=Counter(labels[m] for m in supported if rows[m]["flags"][k] is True)
        pool=[m for m in supported if rows[m]["eligible"] and number(rows[m]["score"])]
        pool.sort(key=lambda m:(-rows[m]["score"],m))
        proposed=[m for m in pool if rows[m]["flags"][k] is True][:BUDGET]
        base=pool[:len(proposed)]
        a,b=set(proposed)-set(base),set(base)-set(proposed)
        lo=sum(labels[m]=="positive" for m in a)-sum(labels[m]!="negative" for m in b)
        hi=sum(labels[m]!="negative" for m in a)-sum(labels[m]=="positive" for m in b)
        out[k]={"feature_ready":len(supported),"feature_unknown":len(labels)-len(supported),
                "diagnostic_positive_flags_by_outcome":dict(state),"common_eligible_pool":len(pool),
                "hypothesis":measure(proposed,labels,returns),"baseline":measure(base,labels,returns),
                "paired_hit_delta_bounds":[lo,hi],"promotion_allowed":False}
    return {"mode":"frozen_hypothesis_comparison_v1","families":out,"promotion_allowed":False}

def aggregate(cohorts):
    seen=set();days=set();summary={}
    for c in cohorts:
        t=c["as_of"]
        if t in seen:raise ValueError("Duplicate hourly cohort")
        seen.add(t);days.add(int(t//86400))
    for k in FAMILIES:
        n=hp=hu=bp=bu=lo=hi=0;ready=unknown=0
        for c in cohorts:
            r=c["hypothesis_comparison"]["families"][k]
            a,b=r["hypothesis"],r["baseline"]
            if a["n"]!=b["n"]:raise ValueError("Unequal budgets")
            n+=a["n"];hp+=a["positive"];hu+=a["unknown"];bp+=b["positive"];bu+=b["unknown"]
            lo+=r["paired_hit_delta_bounds"][0];hi+=r["paired_hit_delta_bounds"][1]
            ready+=r["feature_ready"];unknown+=r["feature_unknown"]
        summary[k]={"selected_per_arm":n,"hypothesis_hits":hp,"baseline_hits":bp,
                    "hypothesis_unknown":hu,"baseline_unknown":bu,"feature_ready":ready,"feature_unknown":unknown,
                    "paired_precision_delta_bounds":[lo/n,hi/n] if n else None,
                    "sample_gate":"insufficient" if len(days)<10 or n<30 or max(hu,bu)>.05*n else "exploratory_only",
                    "promotion_allowed":False}
    return {"mode":"bounded_frozen_hypothesis_summary_v1","observed_hours":len(seen),"observed_days":len(days),
            "families":summary,"promotion_allowed":False,
            "limitations":["Bounded audited hours, not historical coverage across the full schedule.",
            "Thresholds exploratory; outcomes do not train or promote models.",
            "Low liquidity remains diagnostic; continuation is a proxy, not verified second leg.",
            "Overlapping forward windows and multiple tests prevent independent significance claims."]}
