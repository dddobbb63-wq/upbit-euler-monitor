"""Frozen hourly hypothesis comparison. No thresholds are fitted or promoted."""
from collections import Counter
from math import isfinite
from statistics import mean
from surge.gpt_handoff import EXCLUDED
from surge.shadow_quality import frame_verified
from surge.market import utc

FAMILIES=("low_liquidity_expansion","signed_accumulation","continuation_proxy")
BUDGET=3
# Fixed before the next UTC day. Later historical replays are still not live receipts.
POST_REGISTRATION_START=1797033600  # 2026-12-12 00:00 UTC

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
    if (h4 is not None and day is not None and filters.get("liquidity")=="low"
        and 100_000_000<=day["median_value20"]<500_000_000
        and filters.get("chase")=="pass" and filters.get("reliability")=="pass" and filters.get("market_warning")=="pass"):
        result["low_liquidity_expansion"]=(h4["rvol20"]>=5 and 0<h4["return_1"]<=.10)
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
        forecast=r.get("forecast") or {}
        rows[m]={"flags":classify(r),"score":r.get("score"),
                 "objective_score":forecast.get("surge_4h") if forecast.get("version")==2 else None,
                 "eligible":r.get("signal_eligible") is True}
    return rows

def measure(picks,labels,returns):
    c=Counter(labels[m] for m in picks);n=len(picks)
    values=[returns[m] for m in picks if labels[m]!="unknown" and number(returns.get(m))]
    return {"picks":picks,"n":n,"positive":c["positive"],"negative":c["negative"],"unknown":c["unknown"],
            "precision_bounds":[c["positive"]/n,(c["positive"]+c["unknown"])/n] if n else None,
            "mean_modeled_net_return":mean(values) if values else None,"return_count":len(values)}

def paired(proposed,base,labels,returns):
    a,b=set(proposed)-set(base),set(base)-set(proposed)
    lo=sum(labels[m]=="positive" for m in a)-sum(labels[m]!="negative" for m in b)
    hi=sum(labels[m]!="negative" for m in a)-sum(labels[m]=="positive" for m in b)
    # Common picks cancel exactly; unequal or missing return support is not zero.
    complete=bool(proposed) and all(labels[m]!="unknown" and number(returns.get(m)) for m in a|b)
    return {"hypothesis":measure(proposed,labels,returns),"baseline":measure(base,labels,returns),
            "paired_hit_delta_bounds":[lo,hi],
            "paired_return_delta_sum":sum(returns[m] for m in a)-sum(returns[m] for m in b) if complete else None,
            "paired_return_count":len(proposed) if complete else 0}

def evaluate(rows,labels,returns):
    expected={m for m in rows if m.startswith("KRW-") and m not in ("KRW-BTC","KRW-EUL")}
    if set(labels)!=expected or any(s not in ("positive","negative","unknown") for s in labels.values()):
        raise ValueError("Invalid outcome universe")
    out={}
    for k in FAMILIES:
        supported=[m for m in rows if m in labels and rows[m]["flags"][k] is not None]
        state=Counter(labels[m] for m in supported if rows[m]["flags"][k] is True)
        # Low-liquidity scope compares only within the fixed low-liquidity research
        # lane; production eligibility is never changed.
        pool=[m for m in supported if number(rows[m]["objective_score"]) and
              (k=="low_liquidity_expansion" or rows[m]["eligible"])]
        pool.sort(key=lambda m:(-rows[m]["objective_score"],m))
        proposed=[m for m in pool if rows[m]["flags"][k] is True][:BUDGET]
        base=pool[:len(proposed)]
        out[k]={"feature_ready":len(supported),"feature_unknown":len(labels)-len(supported),
                "diagnostic_positive_flags_by_outcome":dict(state),"common_eligible_pool":len(pool) if k!="low_liquidity_expansion" else 0,
                "comparison_pool":len(pool),"scope":"low_liquidity_research_only" if k=="low_liquidity_expansion" else "production_eligible_research_only",
                "baseline_order":"surge_4h_v2",**paired(proposed,base,labels,returns),"promotion_allowed":False}
    return {"mode":"frozen_hypothesis_comparison_v2","families":out,"promotion_allowed":False}

def select_audit_cohorts(mature,limit=24,recent=12):
    """Bounded, outcome-blind time sampling: recent plus distinct prior UTC days."""
    if type(limit) is not int or type(recent) is not int or not 0<recent<=limit<=24:
        raise ValueError("Invalid audit sample budget")
    ordered=sorted(mature,key=lambda v:(v["report"]["as_of"],v["receipt"]["artifact_id"]))
    if len({v["report"]["as_of"] for v in ordered})!=len(ordered):
        raise ValueError("Duplicate mature hour")
    chosen=ordered[-recent:];used={v["report"]["as_of"] for v in chosen}
    days={int(t//86400) for t in used}
    for v in reversed(ordered):
        if len(chosen)>=limit:break
        t=v["report"]["as_of"];d=int(t//86400)
        if t in used or d in days:continue
        chosen.append(v);used.add(t);days.add(d)
    for v in reversed(ordered):
        if len(chosen)>=limit:break
        t=v["report"]["as_of"]
        if t not in used:chosen.append(v);used.add(t)
    return sorted(chosen,key=lambda v:v["report"]["as_of"])

def aggregate_scope(cohorts):
    seen=set();summary={}
    for c in cohorts:
        t=c["as_of"]
        if t in seen:raise ValueError("Duplicate hourly cohort")
        seen.add(t)
    for k in FAMILIES:
        n=hp=hu=bp=bu=lo=hi=0;ready=unknown=0;rd=0.;rn=0;days=set()
        for c in cohorts:
            r=c["hypothesis_comparison"]["families"][k]
            a,b=r["hypothesis"],r["baseline"]
            if a["n"]!=b["n"]:raise ValueError("Unequal budgets")
            n+=a["n"];hp+=a["positive"];hu+=a["unknown"];bp+=b["positive"];bu+=b["unknown"]
            lo+=r["paired_hit_delta_bounds"][0];hi+=r["paired_hit_delta_bounds"][1]
            ready+=r["feature_ready"];unknown+=r["feature_unknown"]
            if a["n"]:days.add(int(c["as_of"]//86400))
            if r["paired_return_count"]:
                rn+=r["paired_return_count"];rd+=r["paired_return_delta_sum"]
        enough=len(days)>=10 and n>=30 and max(hu,bu)<=.05*n and rn>=.95*n
        summary[k]={"selected_per_arm":n,"selected_days":len(days),"hypothesis_hits":hp,"baseline_hits":bp,
                    "hypothesis_unknown":hu,"baseline_unknown":bu,"feature_ready":ready,"feature_unknown":unknown,
                    "hypothesis_false_discovery_bounds":[(n-hp-hu)/n,(n-hp)/n] if n else None,
                    "paired_precision_delta_bounds":[lo/n,hi/n] if n else None,
                    "paired_return_count":rn,"paired_mean_modeled_net_return_delta":rd/rn if rn else None,
                    "sample_gate":"exploratory_only" if enough else "insufficient",
                    "promotion_allowed":False}
    return {"observed_hours":len(seen),"observed_days":len({int(t//86400) for t in seen}),"families":summary}

def aggregate(cohorts):
    all_results=aggregate_scope(cohorts)
    later=aggregate_scope([c for c in cohorts if c["as_of"]>=POST_REGISTRATION_START])
    return {"mode":"bounded_frozen_hypothesis_summary_v2",**all_results,
            "post_registration_start_utc":POST_REGISTRATION_START,"post_registration_replay":later,
            "promotion_allowed":False,
            "limitations":["Bounded audited hours, not full scheduled coverage.",
            "Fixed exploratory hypotheses; post-registration replay is not proof of live predictions.",
            "Objective-ranked same-support baseline; low liquidity remains research-only.",
            "Continuation is a proxy; overlapping windows and multiple tests preclude independent significance claims.",
            "Paired return differences use complete differing picks; common picks cancel. No actual fills."]}
