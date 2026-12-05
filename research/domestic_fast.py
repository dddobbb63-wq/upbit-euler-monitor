"""Domestic-only fast research path. No external confirmation requirement or live trading.
Each scan requests all current KRW markets. Observed candles only.
"""
import json
import re
import time
from collections import Counter
from pathlib import Path
from statistics import median
from math import isfinite
from surge.cross_venue import get,normalize,STEP,iso
from surge.altcoin_coverage import listing
from research.universe_discovery import caution,english,EXCLUDED
from research.full_universe_monitor import sparse,ERRORS
from surge.integrated_shadow import digest
from urllib.error import HTTPError

MODE="domestic_fast_v1"
MAX_CALLS=500
MAX_LAG=240
PACE=.18
RESTRICTED={401,403,418,429,451}
RULES=("domestic","accelerated","breakout")
def inventory(raw):
    out={}
    for m,r in sorted(listing("upbit",raw).items()):
        if not m.startswith("KRW-"):continue
        a=m[4:]
        if not re.fullmatch(r"[A-Z0-9]+",a):raise ValueError("Invalid symbol")
        out[a]={"name":r.get("name"),"market":m,
                "status":"excluded_reference_or_peg" if m in EXCLUDED else "caution" if caution(r) else
                "name_missing" if english(r.get("name")) is None else "inventory_ready"}
    if not out:raise ValueError("No markets")
    return out

def order(rows,t):
    a=sorted(rows);start=(t//STEP*53)%len(a)
    return a[start:]+a[:start]

def features(bars,t):
    s=sparse(bars,t)
    recent=[bars.get(k) for k in range(t-3*STEP,t,STEP)]
    prev=[bars.get(k) for k in range(t-6*STEP,t-3*STEP,STEP)]
    hist=[bars[k] for k in sorted(bars) if t-24*STEP<=k<t-3*STEP]
    f={**s,"quote_ratio":None,"quote_acceleration":None,"last_quote_krw":None,
       "prior_high":None,"distance_to_high":None,"breakout":None}
    if recent[-1] is not None:f["last_quote_krw"]=recent[-1].q
    # Require three contiguous bars for turnover comparisons. No zero fill.
    if all(b is not None and b.q is not None and b.q>0 for b in recent):
        baseline=[b.q for b in hist if b.q is not None and b.q>0]
        total=sum(b.q for b in recent)
        if len(baseline)>=8:f["quote_ratio"]=total/3/median(baseline)
        if all(b is not None and b.q is not None and b.q>0 for b in prev):
            f["quote_acceleration"]=total/sum(b.q for b in prev)
    # High is from preceding 105 min, explicitly excludes signal window.
    if len(hist)==21 and recent[-1] is not None:
        high=max(b.h for b in hist);close=recent[-1].c
        f.update(prior_high=high,distance_to_high=close/high-1,breakout=close>high)
    return f

def rules(f):
    if f is None or f["return_15m"] is None or f["relative_observed_volume"] is None:
        return dict.fromkeys(RULES)
    d=f["return_15m"]>=.005 and f["relative_observed_volume"]>=2
    q=f["quote_ratio"];acc=f["quote_acceleration"];dist=f["distance_to_high"]
    return {"domestic":d,"accelerated":None if q is None or acc is None else d and q>=2 and acc>=1.5,
            "breakout":None if dist is None else d and dist>=-.005}

def collect(clock=time.time,request=get,sleep=time.sleep):
    t=(int(clock())-10)//STEP*STEP
    raw=request("upbit","/market/all",is_details="true");received=clock()
    rows=inventory(raw);records={};calls=1;halt=None
    for a in order(rows,t):
        r={"market":rows[a]["market"],"status":"not_collected"}
        if halt is not None:r["status"]="venue_halted"
        elif calls>=MAX_CALLS:r["status"]="budget"
        elif clock()>t+MAX_LAG-10:r["status"]="deadline"
        else:
            try:
                calls+=1
                x=request("upbit","/candles/minutes/5",market=r["market"],count=48,to=iso(t))
                r.update(status="received",raw=x,received_at=clock())
            except HTTPError as e:
                r.update(status="http_error",code=e.code)
                if e.code in RESTRICTED:halt=e.code
            except (OSError,)+ERRORS:r["status"]="unavailable"
            finally:sleep(PACE)
        records[a]=r
    return {"cutoff":t,"inventory":raw,"inventory_received_at":received,"records":records,"calls":calls,"halted":halt}

def predict(s,now):
    t=s["cutoff"]
    if type(t) is not int or t%STEP or not t<=s["inventory_received_at"]<=now or not 1<=s["calls"]<=MAX_CALLS:raise ValueError("Chronology or budget")
    inv=inventory(s["inventory"])
    if set(s["records"])!=set(inv):raise ValueError("Incomplete universe")
    rows={}
    for a,x in inv.items():
        r=s["records"][a];f=None;status=r["status"]
        if r["market"]!=x["market"]:raise ValueError("Market mismatch")
        if status=="received":
            if not t<=r["received_at"]<=now or r["received_at"]>t+MAX_LAG:status="late_or_invalid"
            else:
                try:
                    f=features(normalize("upbit",r["raw"],t-48*STEP,t,x["market"]),t)
                    status="ready" if f["return_15m"] is not None else "insufficient"
                except ERRORS:status="invalid"
        signals=rules(f);eligible=x["status"]=="inventory_ready" and status=="ready"
        rows[a]={**x,"data_status":status,"features":f,"eligible":eligible,
                 "signals":signals,"alerts":{k:eligible and v is True for k,v in signals.items()},
                 "promotion_allowed":False}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"status":"ready" if now-t<=MAX_LAG and any(r["eligible"] for r in rows.values()) else "stale_or_empty",
            "source_sha256":digest(s),"markets":len(rows),"calls":s["calls"],"halted":s["halted"],
            "data_states":dict(Counter(r["data_status"] for r in rows.values())),
            "eligible":sum(r["eligible"] for r in rows.values()),
            "alerts":{k:sum(r["alerts"][k] for r in rows.values()) for k in RULES},"rows":rows,"promotion_allowed":False}

def main():
    p=Path("domestic-fast-output");p.mkdir(exist_ok=False)
    s=collect();r=predict(s,time.time())
    for n,x in (("snapshot",s),("prediction",r)):
        (p/(n+".json")).write_text(json.dumps(x,allow_nan=False),encoding="utf-8")
    print("DOMESTIC_FAST "+json.dumps({k:v for k,v in r.items() if k!="rows"},allow_nan=False),flush=True)
    if r["status"]!="ready":raise RuntimeError("No fresh eligible scan")
if __name__=="__main__":main()
