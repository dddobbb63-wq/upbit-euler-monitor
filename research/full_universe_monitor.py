"""Full observed Upbit KRW universe, all eligible cross-venue chart candidates.

Independent research snapshot; never join provisional identities into production scores.
"""
import json
import time
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from statistics import median
from math import isfinite
from research.universe_discovery import capture as inventory_capture,request,english
from research.identity_spot import CURRENCY,mapping
from research.aligned_okx_history import Client as InventoryClient,data,oi_history,OI_PATH,RESTRICTED
from research.expanded_chain import CONTRACTS
from surge.altcoin_coverage import PROJECTS
from surge.cross_venue import STEP,iso,normalize,features
from surge.integrated_shadow import digest

VENUES=("upbit","bithumb","coinbase","binance","okx")
MAX_PER_VENUE=500
MAX_LAG=900
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

def inventory_request(v,p,args):
    # A full Binance listing may exceed the old 4 MiB generic cap.
    if (v,p)!=("binance","/exchangeInfo"):return request(v,p,args)
    url="https://data-api.binance.vision/api/v3/exchangeInfo?"+urlencode(args)
    with urlopen(Request(url,headers={"User-Agent":"SurgeResearch/0.5","Accept":"application/json"}),timeout=20) as r:
        raw=r.read(24*1024*1024+1)
    if len(raw)>24*1024*1024:raise ValueError("Inventory exceeds cap")
    return json.loads(raw)

def sparse(bars,t):
    recent=[bars[k] for k in sorted(bars) if t-3*STEP<=k<t]
    base=[bars[k] for k in sorted(bars) if t-24*STEP<=k<t-3*STEP]
    out={"recent_observed":len(recent),"baseline_observed":len(base),"return_15m":None,"relative_observed_volume":None}
    # No imputation: only compare observed recent and baseline buckets.
    # The last closed bucket must be observed; minimum 2/3 recent and 8/21 prior.
    if len(recent)<2 or len(base)<8 or recent[-1].t!=t-STEP or recent[0].t!=t-3*STEP:return out
    ref=median(b.v for b in base)
    if ref<=0:return out
    ret=recent[-1].c/recent[0].o-1;ratio=sum(b.v for b in recent)/len(recent)/ref
    if isfinite(ret) and isfinite(ratio):out.update(return_15m=ret,relative_observed_volume=ratio)
    return out

def full_inventory():
    return inventory_capture(InventoryClient(inventory_request))

class Lane:
    def __init__(self,venue,t,request_fn=request,clock=time.time,sleep=time.sleep,halted=None):
        self.venue=venue;self.t=t;self.request=request_fn;self.clock=clock;self.sleep=sleep
        self.calls=0;self.halted=halted
    def get(self,venue,path,params):
        if venue!=self.venue:raise ValueError("Wrong venue lane")
        r={"venue":venue,"path":path,"params":params}
        if self.halted is not None:return dict(r,status="venue_halted")
        if self.calls>=MAX_PER_VENUE:return dict(r,status="budget_exhausted")
        if self.clock()>self.t+MAX_LAG-30:return dict(r,status="deadline")
        self.calls+=1
        try:
            raw=self.request(venue,path,params)
            r.update(raw=raw,received_at=self.clock())
            if venue=="okx" and (not isinstance(raw,dict) or raw.get("code")!="0"):
                code=raw.get("code") if isinstance(raw,dict) else None
                if code in ("50011","50040","50013"):self.halted=code
                return dict(r,status="api_error")
            return dict(r,status="received")
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted=e.code
            return dict(r,status="http_error",http_status=e.code)
        except (OSError,)+ERRORS:return dict(r,status="unavailable")
        finally:self.sleep(.25)

def plan(asset,t,inv,identity):
    m="KRW-"+asset
    p={"upbit":("upbit","/candles/minutes/5",{"market":m,"count":48,"to":iso(t)})}
    r=inv["rows"][asset]["venues"]
    if r["bithumb"]=="name_match_candidate":
        end=datetime.fromtimestamp(t,timezone(timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S")
        p["bithumb"]=("bithumb","/candles/minutes/5",{"market":m,"count":48,"to":end})
    if identity["status"]=="name_match_candidate":
        p["coinbase"]=("coinbase","/products/"+asset+"-USD/candles",{"granularity":STEP,"start":iso(t-48*STEP),"end":iso(t)})
    if r["binance"]=="ticker_pair_candidate":
        p["binance"]=("binance","/klines",{"symbol":asset+"USDT","interval":"5m","startTime":(t-48*STEP)*1000,"endTime":t*1000-1,"limit":48})
    if r["okx"]=="ticker_contract_candidate":
        p["okx"]=("okx",OI_PATH,{"instId":asset+"-USDT-SWAP","period":"5m","limit":100})
    return p

def collection_order(assets,t):
    # Every listing is included; rotate starting point only to share deadline risk.
    a=sorted(assets)
    if not a:return []
    start=(t//1800*53)%len(a)
    return a[start:]+a[:start]

def collect(inventory_fn=full_inventory,lane_factory=Lane,clock=time.time):
    s=inventory_fn();t=s["cutoff"]
    lanes={v:lane_factory(v,t,halted=s["halted"].get(v)) for v in VENUES}
    meta=lanes["coinbase"].get(*CURRENCY)
    inv,ids,_=mapping(s,meta,clock())
    order=collection_order(inv["rows"],t)
    plans={a:plan(a,t,inv,ids[a]) for a in order}
    def work(v):
        c=lanes[v]
        return {a:c.get(*plans[a][v]) for a in order if v in plans[a]}
    with ThreadPoolExecutor(max_workers=len(VENUES)) as pool:
        results=dict(zip(VENUES,pool.map(work,VENUES)))
    return {"inventory":s,"currency":meta,"order":order,"venues":results,
            "calls":{v:c.calls for v,c in lanes.items()},"halted":{v:c.halted for v,c in lanes.items() if c.halted is not None}}

def chain_status(asset,inv,identity):
    # Exchange-reported addresses are discovery evidence, not verified Upbit identity.
    candidates=[]
    for n in identity.get("networks",[]):
        addr=n.get("contract_address")
        if not isinstance(addr,str) or not addr.strip():continue
        candidates.append({"network":n["id"],"contract_address":addr,"source":"coinbase_currency_metadata",
                           "identity_verified":False})
    known=CONTRACTS.get(asset)
    reviewed=known is not None and english(inv["name"]) in PROJECTS.get(asset,())
    eth={n["contract_address"].lower() for n in candidates if n["network"].casefold() in ("ethereum","eth","ethereum-mainnet")}
    if reviewed and eth and eth!={known.lower()}:status="registry_conflict"
    elif reviewed:status="reviewed_registry_candidate"
    elif identity["status"]=="name_match_candidate" and candidates:status="network_address_review_required"
    else:status="chain_identity_unresolved"
    return {"status":status,"registry_contract":known if reviewed else None,
            "reported_networks":candidates,"wallet_observation":"not_collected_in_this_scan",
            "exchange_netflow":None,"promotion_allowed":False}

def missing(v,inv,identity):
    if v=="coinbase":return identity["status"]
    return inv["venues"][v]

def derive(s,now):
    inv,ids,_=mapping(s["inventory"],s["currency"],now);t=inv["cutoff"]
    order=collection_order(inv["rows"],t)
    if s["order"]!=order or set(s["venues"])!=set(VENUES) or set(s["calls"])!=set(VENUES):
        raise ValueError("Unexpected universe")
    plans={a:plan(a,t,inv,ids[a]) for a in order}
    for v in VENUES:
        if set(s["venues"][v])!={a for a in order if v in plans[a]}:
            raise ValueError("Incomplete venue ledger")
        if type(s["calls"][v]) is not int or not 0<=s["calls"][v]<=MAX_PER_VENUE:
            raise ValueError("Request budget")
    rows={}
    for a in order:
        ir=inv["rows"][a];i=ids[a];vr={}
        for v in VENUES:
            row={"status":"not_eligible","identity_status":missing(v,ir,i) if v!="upbit" else "local_listing",
                 "features":None,"sparse_features":None,"observed_bars":None}
            if v in plans[a]:
                r=s["venues"][v][a]
                try:
                    raw=data(r,*plans[a][v],t,now)
                    if raw is None:row["status"]=r["status"]
                    elif r["received_at"]>t+MAX_LAG:row["status"]="late_receipt"
                    elif v=="okx":
                        row["oi"]=oi_history(raw,t);row["status"]=row["oi"]["status"]
                    else:
                        m="KRW-"+a if v in ("upbit","bithumb") else a+"USDT" if v=="binance" else a+"-USD"
                        bars=normalize(v,raw,t-48*STEP,t,m)
                        row["observed_bars"]=len(bars);row["features"]=features(bars,t)
                        row["sparse_features"]=sparse(bars,t)
                        row["status"]="ready" if row["features"] is not None else "insufficient"
                except ERRORS:row["status"]="invalid_observation"
            vr[v]=row
        rows[a]={"market":ir["market"],"name":ir["name"],"domestic_status":ir["domestic_status"],
                 "venues":vr,"chain":chain_status(a,ir,i),"cross_venue_identity_verified":False,"promotion_allowed":False}
    return {"mode":"full_krw_universe_monitor_v2","cutoff":t,"generated_at":now,
            "status":"ready" if now-t<=MAX_LAG else "stale","source_sha256":digest(s),
            "markets":len(rows),"calls":s["calls"],"inventory_calls":s["inventory"]["calls"],"halted":s["halted"],
            "eligible":{v:sum(v in plans[a] for a in order) for v in VENUES},
            "states":{v:dict(Counter(r["venues"][v]["status"] for r in rows.values())) for v in VENUES},
            "chain_states":dict(Counter(r["chain"]["status"] for r in rows.values())),
            "inventory_errors":inv["errors"],
            "identity_states":{v:dict(Counter(r["venues"][v]["identity_status"] for r in rows.values())) for v in VENUES},
            "sparse_ready":{v:sum((r["venues"][v]["sparse_features"] or {}).get("return_15m") is not None for r in rows.values()) for v in VENUES if v!="okx"},
            "rows":rows,"promotion_allowed":False,
            "limitations":["All observed Upbit KRW listings including caution and reference assets; no fixed cohort.",
              "Cross-venue candles and OI are provisional independent observations, not verified identity joins.",
              "Five-minute closed bars; missing or zero-volume slots are never interpolated.",
              "Network addresses are identity-review leads, not wallet coverage. No onchain calls in this scan.",
              "Deadline, request caps, venue restrictions and listing gaps may reduce actual data coverage."]}

def main():
    root=Path("full-universe-output");root.mkdir(exist_ok=False)
    s=collect();(root/"snapshot.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    r=derive(s,time.time());(root/"summary.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
    print("FULL_UNIVERSE "+json.dumps({k:v for k,v in r.items() if k!="rows"},allow_nan=False),flush=True)
    if r["status"]!="ready" or not r["sparse_ready"]["upbit"]:raise RuntimeError("No fresh usable domestic candle windows")

if __name__=="__main__":main()
