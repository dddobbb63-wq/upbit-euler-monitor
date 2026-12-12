"""Candidate continuity research only; never emits a buy signal."""
from math import isfinite
from collections import Counter
from statistics import median

TTL=86400
STEP=300
CAP=50
PRIORITY_CAP=40
FOREIGN_RESERVE=10
CARRY_RESERVE=10
MAX_FRESH_AGE=1800
HORIZONS=(900,3600,14400)
FOREIGN=("binance","coinbase")
SPOT=("upbit","bithumb",*FOREIGN)

def observation(row,venue):
    v=row.get("venues",{}).get(venue,{})
    f=v.get("sparse_features") or {}
    ratio=f.get("relative_observed_volume");ret=f.get("return_15m")
    if any(type(x) not in (int,float) or not isfinite(x) for x in (ratio,ret)) or ratio<0:
        return None
    return {"ratio":ratio,"return":ret}

def detect(row):
    obs={v:observation(row,v) for v in SPOT}
    def active(v,threshold):
        x=obs[v]
        return x is not None and x["ratio"]>=threshold and -.01<=x["return"]<=.02
    domestic=active("upbit",2)
    # Independent provisional venue evidence, never a verified asset identity or buy signal.
    foreign=all(active(v,2) for v in FOREIGN)
    return obs,domestic,foreign

def update(previous,summary):
    t=summary["cutoff"]
    if summary["status"]!="ready" or type(t) is not int or t%STEP:
        raise ValueError("Unusable summary")
    rows=summary["rows"]
    ledger={}
    for a in sorted(set(previous)|set(rows)):
        old=previous.get(a);row=rows.get(a)
        if old and old["last_signal"]>t:raise ValueError("Future memory")
        obs,d,f=detect(row or {})
        eligible=row is not None and row.get("domestic_status")=="inventory_ready"
        current=eligible and (d or f)
        if not current and old is None:continue
        last=t if current else old["last_signal"]
        first=old["first_signal"] if old and (not current or t-old["last_signal"]<TTL) else t
        if not eligible and row is not None:
            state,reason="excluded","domestic_listing_not_ready"
        elif not current and t-last>=TTL:
            state,reason="expired","signal_ttl_elapsed"
        elif current:
            state,reason="active","domestic_and_foreign" if d and f else "domestic" if d else "foreign_dual_venue"
        elif row is None or obs["upbit"] is None or any(obs[v] is None for v in FOREIGN):
            state,reason="verification_pending","missing_or_unobserved_current_data"
        else:
            state,reason="cooling","observed_below_threshold"
        ledger[a]={"first_signal":first,"last_signal":last,"observed_cutoff":t,
            "state":state,"reason":reason,"domestic":d,"foreign":f,
            "observations":obs,"identity_verified":False,"promotion_allowed":False}
    return ledger

def select(ledger,baseline=False,cap=PRIORITY_CAP):
    def priority(item):
        a,r=item
        obs=r["observations"]
        x=obs["upbit"]
        overseas=[obs[v]["ratio"] for v in FOREIGN if obs[v] is not None]
        strength=max([x["ratio"]] if x else [0])
        if not baseline and r["foreign"]:strength=max(strength,min(overseas))
        tier=0 if r["state"]=="active" else 1 if r["state"]=="verification_pending" else 2
        return tier,-r["last_signal"],-strength,a
    eligible=[(a,r) for a,r in ledger.items()
              if r["state"] in ("active","verification_pending","cooling")
              and (not baseline or (r["state"]=="active" and r["domestic"]))]
    ordered=sorted(eligible,key=priority)
    if baseline:return [a for a,_ in ordered[:cap]]
    # Reserve slots for independent foreign-only evidence and prior unresolved signals.
    # Reservations are bounded; unused slots return to the common queue.
    overseas=[a for a,r in ordered if r["state"]=="active" and r["foreign"] and not r["domestic"]]
    carry=[a for a,r in ordered if r["state"] in ("verification_pending","cooling")]
    chosen=overseas[:min(FOREIGN_RESERVE,cap)]+carry[:min(CARRY_RESERVE,max(0,cap-min(FOREIGN_RESERVE,len(overseas))))]
    seen=set(chosen)
    return (chosen+[a for a,_ in ordered if a not in seen])[:cap]

def precision_plan(pool,priority,cutoff):
    pool=sorted(set(pool));p=set(pool)
    chosen=list(dict.fromkeys(a for a in priority if a in p))[:PRIORITY_CAP]
    rest=[a for a in pool if a not in chosen]
    if rest:
        start=(cutoff//1800*CAP)%len(rest)
        chosen+=(rest+rest)[start:start+min(CAP-len(chosen),len(rest))]
    return chosen

def plan_audit(ledger,chosen,pool=None):
    selected=set(chosen); eligible=set(pool) if pool is not None else None
    return {a:(r["reason"] if r["state"] not in ("active","cooling","verification_pending") else
               "selected_for_refresh" if a in selected else
               "not_in_eligible_inventory" if eligible is not None and a not in eligible else
               "not_selected_capacity") for a,r in ledger.items()}

def outcome(bars,entry,horizon):
    # A full observed path is required. Missing slots and conflicts are unknown.
    seq=[bars.get(t) for t in range(entry,entry+horizon,STEP)]
    if any(b is None for b in seq):return None
    return max(b[1] for b in seq)/seq[0][0]-1>=.05

def replay(frames,asof):
    """Chronological replay; no future artifacts consulted when selecting candidates."""
    frames=sorted(frames,key=lambda f:(f["publication"],f["summary"]["cutoff"]))
    unique=[];seen=set();last=-1
    for f in frames:
        t=f["summary"]["cutoff"]
        if not t<=f["publication"]<=asof or t in seen or t<=last:continue
        unique.append(f);seen.add(t);last=t
    memory={};decisions=[]
    for f in unique:
        t=f["summary"]["cutoff"]
        memory=update({a:r for a,r in memory.items() if t-r["last_signal"]<TTL+3600},f["summary"])
        decisions.append({"cutoff":t,"publication":f["publication"],
            "baseline":select(memory,True),"continuity":select(memory)})
    # At evaluation only: take later published closed bars, conflicting observations become unknown.
    counts={m:{str(h):Counter() for h in HORIZONS} for m in ("baseline","continuity")}
    for i,d in enumerate(decisions):
        entry=(int(d["publication"])//STEP+1)*STEP
        for a in set(d["baseline"])|set(d["continuity"]):
            bars={};conflicts=set()
            for f in unique[i+1:]:
                for t,b in f.get("bars",{}).get(a,{}).items():
                    if not entry<=t<entry+max(HORIZONS):continue
                    if t in bars and bars[t]!=b:conflicts.add(t)
                    bars[t]=b
            for t in conflicts:bars[t]=None
            for m in counts:
                if a not in d[m]:continue
                for h in HORIZONS:
                    c=counts[m][str(h)]
                    if asof<entry+h:c["pending"]+=1;continue
                    hit=outcome(bars,entry,h)
                    c["unknown" if hit is None else "hits" if hit else "misses"]+=1
    result={}
    for m,by_h in counts.items():
        result[m]={}
        for h,c in by_h.items():
            n=c["hits"]+c["misses"]+c["unknown"]
            result[m][h]={**{k:c[k] for k in ("hits","misses","unknown","pending")},
                "mature":n,"hit_rate_bounds":[c["hits"]/n,(c["hits"]+c["unknown"])/n] if n else None}
    return {"decisions":decisions,"comparison":result,"ledger":memory,
            "promotion_allowed":False,
            "limitations":["Retrospective replay, not independent forward proof; overlapping observations not independent.",
             "Equal maximum capacity; actual candidate counts may differ. No fill or fee model.",
             "Thresholds provisional; dual foreign activity is not signed flow or verified identity.",
             "5% high from next 5m open, complete candle path required; missing is unknown."]}
