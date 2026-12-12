"""Paired fixed-cohort research audit, no outcome-driven selection or live promotion."""
import argparse
import json
import math
from pathlib import Path
from research import live_price as lp

def number(x):
    return type(x) in (int,float) and math.isfinite(x)

def evaluate(rows, now):
    if not number(now) or not isinstance(rows,list):raise ValueError("invalid input")
    seen=set()
    counts={k:{"positive":0,"negative":0,"unknown":0,"selected_positive":0,"selected_unknown":0,"selected_negative":0} for k in ("baseline","freshness_policy")}
    paired={"both_hit":0,"baseline_only_hit":0,"policy_only_hit":0,"neither_hit":0}
    for r in rows:
        market=r["market"];t=r["decision_at"];end=r["outcome_end"];freeze=r["frozen_at"]
        if not lp.market_ok(market) or not all(map(number,(t,end,freeze))) or not freeze<=t<end<=now:raise ValueError("invalid cohort chronology")
        key=(market,t,end)
        if key in seen:raise ValueError("duplicate opportunity")
        seen.add(key)
        outcome=r["hit"]
        if outcome is not None and type(outcome) is not bool:raise ValueError("bad label")
        a,b=r["baseline_selected"],r["policy_selected"]
        if type(a) is not bool or type(b) is not bool:raise ValueError("invalid selection")
        for name,selected in (("baseline",a),("freshness_policy",b)):
            state="unknown" if outcome is None else "positive" if outcome else "negative"
            c=counts[name];c[state]+=1
            if selected:c["selected_"+state]+=1
        if outcome is True:
            paired["both_hit" if a and b else "baseline_only_hit" if a else "policy_only_hit" if b else "neither_hit"]+=1
    for c in counts.values():
        pos=c["positive"];hit=c["selected_positive"];u=c["unknown"];su=c["selected_unknown"]
        # Unknown labels can be hits or misses; never treat them as known negatives.
        c["known_recall"]=hit/pos if pos else None
        c["recall_lower"]=hit/(pos+u-su) if pos+u-su else None
        c["recall_upper"]=(hit+su)/(pos+su) if pos+su else None
        c["known_misses"]=pos-hit
    return {"mode":"paired_delay_recall_research_only","opportunities":len(seen),"models":counts,"paired_known_positives":paired,
            "promotion_allowed":False,"status":"unverified_input_research" if seen else "no_outcomes",
            "limitations":["Caller must authenticate frozen decisions and independent full-universe outcome ledger.",
                           "No causal effect of delay inferred. Equal cohort does not guarantee equal alert budget.",
                           "No measured performance claimed without actual matured cohort."]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--now",type=float,required=True);a=p.parse_args()
    lp.write(a.output,evaluate(json.loads(a.input.read_text()),a.now))
if __name__=="__main__":main()
