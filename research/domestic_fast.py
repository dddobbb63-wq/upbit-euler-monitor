"""Domestic-only fast research path. No external confirmation requirement or live trading.
Each scan requests all current KRW markets. Observed candles only.
"""
import json
import os
import re
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from urllib.parse import urlencode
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

MODE="domestic_fast_v2"
MAX_CALLS=500
MAX_LAG=240
PACE=.16
WORKERS=6
CLOSE_GRACE=10
MIN_START_HEADROOM=100
MAX_BODY=4*1024*1024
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

def request_upbit(venue,path,**params):
    # One approved public endpoint; short timeouts and one shared request gate.
    if venue!="upbit":raise ValueError("Unexpected venue")
    q=Request("https://api.upbit.com/v1"+path+"?"+urlencode(params),
              headers={"User-Agent":"SurgeResearch/0.8","Accept":"application/json"})
    with urlopen(q,timeout=6) as r:
        raw=r.read(MAX_BODY+1)
    if len(raw)>MAX_BODY:raise ValueError("Response too large")
    return json.loads(raw)

def cutoff_at(now):
    return (int(now)-CLOSE_GRACE)//STEP*STEP

def validation_delay(now):
    t=cutoff_at(now)
    if t+MAX_LAG-now>=MIN_START_HEADROOM:return 0
    return max(0,t+STEP+CLOSE_GRACE+1-now)

class RequestGate:
    """Single global request-start budget for all concurrent candle workers."""
    def __init__(self,t,clock,sleep):
        self.t=t;self.clock=clock;self.sleep=sleep
        self.lock=threading.Lock();self.calls=1;self.halted=None;self.next_at=clock()
    def acquire(self):
        with self.lock:
            if self.halted is not None:return "venue_halted"
            if self.calls>=MAX_CALLS:return "budget"
            now=self.clock();delay=max(0,self.next_at-now)
            if now+delay>self.t+MAX_LAG-10:return "deadline"
            if delay:self.sleep(delay)
            if self.clock()>self.t+MAX_LAG-10:return "deadline"
            self.next_at=self.clock()+PACE
            self.calls+=1
            return None
    def halt(self,code):
        with self.lock:
            if self.halted is None:self.halted=code

def collect(clock=time.time,request=request_upbit,sleep=time.sleep,workers=WORKERS):
    if type(workers) is not int or not 1<=workers<=WORKERS:raise ValueError("Worker budget")
    started=clock();t=cutoff_at(started)
    # Do not choose an older cutoff or move the cutoff after receiving data.
    # A delayed GitHub runner is recorded as skipped before spending API quota.
    if t+MAX_LAG-started<MIN_START_HEADROOM:
        return {"cutoff":t,"started_at":started,"capture_status":"late_start",
                "inventory":None,"inventory_received_at":None,"records":{},"calls":0,"halted":None}
    try:
        raw=request("upbit","/market/all",is_details="true");received=clock()
        rows=inventory(raw)
    except HTTPError as e:
        return {"cutoff":t,"started_at":started,"capture_status":"inventory_unavailable",
                "inventory":None,"inventory_received_at":None,"records":{},"calls":1,
                "halted":e.code if e.code in RESTRICTED else None,"http_status":e.code}
    except (OSError,)+ERRORS:
        return {"cutoff":t,"started_at":started,"capture_status":"inventory_unavailable",
                "inventory":None,"inventory_received_at":None,"records":{},"calls":1,"halted":None}
    gate=RequestGate(t,clock,sleep)
    def work(a):
        r={"market":rows[a]["market"],"status":"not_collected"}
        state=gate.acquire()
        if state:return dict(r,status=state)
        try:
            x=request("upbit","/candles/minutes/5",market=r["market"],count=48,to=iso(t))
            return dict(r,status="received",raw=x,received_at=clock())
        except HTTPError as e:
            if e.code in RESTRICTED:gate.halt(e.code)
            return dict(r,status="http_error",code=e.code)
        except (OSError,)+ERRORS:return dict(r,status="unavailable")
    # Only up to WORKERS in flight, no retry and no additional lanes on restriction.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        records=dict(zip(order(rows,t),pool.map(work,order(rows,t))))
    return {"cutoff":t,"started_at":started,"capture_status":"collected",
            "inventory":raw,"inventory_received_at":received,"records":records,
            "calls":gate.calls,"halted":gate.halted}

def predict(s,now):
    t=s["cutoff"]
    if s.get("capture_status") in ("late_start","inventory_unavailable"):
        return {"mode":MODE,"cutoff":t,"generated_at":now,"status":s["capture_status"],"source_sha256":digest(s),
                "markets":None,"calls":s["calls"],"halted":s["halted"],"data_states":{},"eligible":0,
                "alerts":dict.fromkeys(RULES,0),"rows":{},"promotion_allowed":False}
    if type(t) is not int or t%STEP or not t<=s["inventory_received_at"]<=now or type(s["calls"]) is not int or not 1<=s["calls"]<=MAX_CALLS:raise ValueError("Chronology or budget")
    inv=inventory(s["inventory"])
    if set(s["records"])!=set(inv):raise ValueError("Incomplete universe")
    if s["calls"]!=1+sum(r["status"] not in ("deadline","venue_halted","budget") for r in s["records"].values()):raise ValueError("Call ledger mismatch")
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
    attempted=sum(r["data_status"] not in ("deadline","venue_halted","budget") for r in rows.values())
    received=sum(r["data_status"] in ("ready","insufficient") for r in rows.values())
    status="stale_or_empty" if now-t>MAX_LAG or not any(r["eligible"] for r in rows.values()) else "ready" if received==len(rows) and s["halted"] is None else "partial"
    return {"mode":MODE,"cutoff":t,"generated_at":now,"status":status,
            "attempted_markets":attempted,"received_markets":received,"coverage_fraction":received/len(rows),
            "duration_seconds":now-s.get("started_at",t),
            "source_sha256":digest(s),"markets":len(rows),"calls":s["calls"],"halted":s["halted"],
            "data_states":dict(Counter(r["data_status"] for r in rows.values())),
            "eligible":sum(r["eligible"] for r in rows.values()),
            "alerts":{k:sum(r["alerts"][k] for r in rows.values()) for k in RULES},"rows":rows,"promotion_allowed":False}

def capture_timing(now, allow_next=False):
    """Plan once, before any API requests; never relabel a missed cutoff."""
    cutoff=cutoff_at(now)
    delay=validation_delay(now)
    if not delay:
        return {"initial_cutoff":cutoff,"planned_cutoff":cutoff,"wait_seconds":0,"status":"on_time"}
    # Fixed six-hour grading slots must never be substituted with another window.
    fixed=lambda t:t%21600==5700
    if not allow_next or fixed(cutoff) or fixed(cutoff+STEP):
        return {"initial_cutoff":cutoff,"planned_cutoff":cutoff,"wait_seconds":0,"status":"late_start"}
    return {"initial_cutoff":cutoff,"planned_cutoff":cutoff+STEP,"wait_seconds":delay,"status":"next_window_planned"}

def timed_capture(allow_next=False, clock=time.time, sleep=time.sleep, capture=collect):
    timing=capture_timing(clock(),allow_next)
    if timing["wait_seconds"]:sleep(timing["wait_seconds"])
    now=clock()
    if cutoff_at(now)!=timing["planned_cutoff"] or timing["status"]=="late_start" or validation_delay(now):
        s={"cutoff":timing["planned_cutoff"],"started_at":now,"capture_status":"late_start",
           "inventory":None,"inventory_received_at":None,"records":{},"calls":0,"halted":None}
    else:
        s=capture(clock=clock,sleep=sleep)
    timing["actual_cutoff"]=s["cutoff"]
    timing["capture_status"]=s["capture_status"]
    timing["missed_initial_cutoff"]=timing["status"]!="on_time"
    return s,timing

def readable_alerts(prediction,now):
    """Bounded research-only log view; no stale or partial cohort shortlist."""
    if (prediction.get("status")!="ready" or not prediction["cutoff"]<=prediction["generated_at"]<=now
            or now-prediction["cutoff"]>MAX_LAG):
        return []
    rows=[]
    for row in prediction["rows"].values():
        if not row["eligible"] or not any(row["alerts"].values()):continue
        f=row["features"]
        rows.append({"market":row["market"],"name":row["name"],"cutoff":prediction["cutoff"],
                     "generated_at":prediction["generated_at"],"source_sha256":prediction["source_sha256"],
                     "alerts":row["alerts"],"return_15m":f["return_15m"],
                     "relative_observed_volume":f["relative_observed_volume"],
                     "quote_ratio":f["quote_ratio"],"quote_acceleration":f["quote_acceleration"],
                     "last_quote_krw":f["last_quote_krw"],"promotion_allowed":False})
    return sorted(rows,key=lambda row:(-row["relative_observed_volume"],row["market"]))[:10]

def main():
    p=Path("domestic-fast-output");p.mkdir(exist_ok=False)
    strict=os.environ.get("DOMESTIC_FAST_VALIDATE")=="1"
    if strict:
        delay=validation_delay(time.time())
        if delay:time.sleep(delay)
    if strict:
        s=collect()
    else:
        s,timing=timed_capture(os.environ.get("DOMESTIC_FAST_ALIGN_NEXT")=="1")
        print("DOMESTIC_FAST_TIMING "+json.dumps(timing,allow_nan=False),flush=True)
    r=predict(s,time.time())
    for n,x in (("snapshot",s),("prediction",r)):
        (p/(n+".json")).write_text(json.dumps(x,allow_nan=False),encoding="utf-8")
    print("DOMESTIC_FAST "+json.dumps({k:v for k,v in r.items() if k!="rows"},allow_nan=False),flush=True)
    for row in readable_alerts(r,time.time()):
        print("DOMESTIC_FAST_ALERT "+json.dumps(row,allow_nan=False),flush=True)
    if strict and r["status"]!="ready":raise RuntimeError("Validation requires fresh complete universe")
    if r["status"] not in ("ready","partial"):raise RuntimeError("No fresh eligible scan: "+r["status"])
if __name__=="__main__":main()
