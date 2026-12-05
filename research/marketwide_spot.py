"""Fifty-asset bounded spot/OI pilot, isolated from the thirty-asset control."""
import json
import time
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from math import isfinite
from research.universe_discovery import capture as inventory_capture,request,MAX_AGE
from research.identity_spot import CURRENCY,mapping,plan as spot_plan
from research.aligned_okx_history import data,oi_history,OI_PATH,RESTRICTED
from surge.cross_venue import STEP,normalize,features
from surge.integrated_shadow import digest
from research.expanded_chain import CONTRACTS
from surge.altcoin_coverage import PROJECTS
from research.universe_discovery import english

BATCH=50
MAX_CALLS=1+3*BATCH
SLOT=21600
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

class BudgetClient:
    def __init__(self,request_fn=request,clock=time.time,halted=None):
        self.request=request_fn;self.clock=clock;self.calls=0;self.halted=dict(halted or {})
    def get(self,v,p,args,t):
        r={"venue":v,"path":p,"params":args}
        if v in self.halted:return {**r,"status":"venue_halted"}
        if self.calls>=MAX_CALLS:return {**r,"status":"budget_exhausted"}
        if self.clock()>t+MAX_AGE-45:return {**r,"status":"deadline"}
        self.calls+=1
        try:
            raw=self.request(v,p,args);r.update(raw=raw,received_at=self.clock())
            if v=="okx" and (not isinstance(raw,dict) or raw.get("code")!="0"):
                code=raw.get("code") if isinstance(raw,dict) else None
                if code in ("50011","50040","50013"):self.halted[v]=code
                return {**r,"status":"api_error"}
            return {**r,"status":"received"}
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted[v]=e.code
            return {**r,"status":"http_error","http_status":e.code}
        except (OSError,)+ERRORS:return {**r,"status":"unavailable"}
        finally:time.sleep(.25)

def batch(pool,t):
    if len(pool)<=BATCH:return list(pool)
    start=(t//SLOT*BATCH)%len(pool)
    return (pool+pool)[start:start+BATCH]

def chain_candidates(pool,ids):
    out=[]
    for a in sorted(set(pool)&set(CONTRACTS)):
        r=ids[a]
        if english(r.get("name")) not in PROJECTS.get(a,()):continue
        eth={n["contract_address"].lower() for n in r.get("networks",[])
             if n["id"].casefold() in ("ethereum","ethereum-mainnet","eth") and n.get("contract_address")}
        if eth and eth!={CONTRACTS[a].lower()}:continue
        out.append(a)
    return out

def select(pool,ids,t):
    # Reserve independently reviewed chain candidates, not outcome-selected.
    anchors=chain_candidates(pool,ids)
    remaining=[a for a in pool if a not in anchors]
    size=BATCH-len(anchors)
    if len(remaining)<=size:return anchors+remaining
    start=(t//SLOT*size)%len(remaining)
    return anchors+(remaining+remaining)[start:start+size]

def plan(a,t,inv):
    r=spot_plan(a,t)
    if inv["rows"][a]["venues"]["okx"]=="ticker_contract_candidate":
        r["okx"]=("okx",OI_PATH,{"instId":a+"-USDT-SWAP","period":"5m","limit":100})
    return r

def capture():
    s=inventory_capture();t=s["cutoff"]
    c=BudgetClient(halted=s["halted"])
    meta=c.get(*CURRENCY,t)
    inv,ids,pool=mapping(s,meta,time.time())
    selected=select(pool,ids,t)
    # Interleave both spot feeds before derivatives, so a budget/deadline
    # cannot preferentially retain assets with an OI response.
    rows={a:{} for a in selected}
    for a in selected:
        for v,req in plan(a,t,inv).items():
            if v!="okx":rows[a][v]=c.get(*req,t)
    for a in selected:
        req=plan(a,t,inv).get("okx")
        if req is not None:rows[a]["okx"]=c.get(*req,t)
    return {"inventory":s,"currency":meta,"selected":selected,"rows":rows,
            "calls":c.calls,"halted":c.halted}

def coverage(a,b,t,hours=2):
    if hours not in (1,2,4) or type(t) is not int or t%STEP:raise ValueError("Invalid window")
    grid=list(range(t-hours*3600,t,STEP))
    sa=set(grid)&a.keys();sb=set(grid)&b.keys()
    matched=sa&sb
    def endpoints(bars):
        if grid[0] not in bars or grid[-1] not in bars:return None
        o=bars[grid[0]].o;c=bars[grid[-1]].c
        if not all(isfinite(x) and x>0 for x in (o,c)):raise ValueError("Invalid price")
        return c/o-1
    # Nonempty observed 15m groups are not complete official 15m candles.
    bins=[set(grid[i:i+3]) for i in range(0,len(grid),3)]
    ea,eb=endpoints(a),endpoints(b)
    strict=len(matched)==len(grid)
    return {"expected_5m":len(grid),"upbit_observed":len(sa),"coinbase_observed":len(sb),
            "matched_5m":len(matched),"upbit_missing":sorted(set(grid)-sa),
            "coinbase_missing":sorted(set(grid)-sb),
            "observed_nonempty_15m_groups":sum(bool(x&sa) and bool(x&sb) for x in bins),
            "fully_matched_15m_groups":sum(x<=matched for x in bins),
            "expected_15m_groups":len(bins),
            "strict_returns":{"upbit":ea,"coinbase":eb} if strict else None,
            "endpoint_only_returns":{"upbit":ea,"coinbase":eb} if ea is not None and eb is not None else None,
            "status":"complete" if strict else "endpoint_only" if ea is not None and eb is not None else "boundary_missing"}

def derive(s,now):
    inv,ids,pool=mapping(s["inventory"],s["currency"],now);t=inv["cutoff"]
    if type(s["calls"]) is not int or not 0<=s["calls"]<=MAX_CALLS:raise ValueError("Invalid budget")
    selected=select(pool,ids,t)
    if s["selected"]!=selected or set(s["rows"])!=set(selected):raise ValueError("Cohort mismatch")
    rows={}
    for a in selected:
        reqs=plan(a,t,inv);raw=s["rows"][a]
        if set(raw)!=set(reqs):raise ValueError("Venue mismatch")
        bars={};states={};oi=None
        for v,req in reqs.items():
            try:
                payload=data(raw[v],*req,t,now)
                if payload is None:
                    states[v]=raw[v]["status"];continue
                if v=="okx":
                    oi=oi_history(payload,t);states[v]=oi["status"]
                else:
                    m="KRW-"+a if v=="upbit" else a+"-USD"
                    bars[v]=normalize(v,payload,t-48*STEP,t,m)
                    states[v]="ready" if features(bars[v],t) is not None else "insufficient"
            except ERRORS:states[v]="invalid_observation"
        windows=None
        if set(bars)=={"upbit","coinbase"}:
            windows={str(h):coverage(bars["upbit"],bars["coinbase"],t,h) for h in (1,2,4)}
        rows[a]={"states":states,"windows":windows,"oi":oi,
                 "identity_status":ids[a]["status"],"promotion_allowed":False}
    strict=[a for a,r in rows.items() if r["windows"] and r["windows"]["2"]["status"]=="complete"]
    endpoint=[a for a,r in rows.items() if r["windows"] and r["windows"]["2"]["status"]=="endpoint_only"]
    oi_ready=[a for a,r in rows.items() if r["oi"] is not None and all(x is not None for x in r["oi"]["changes"].values())]
    return {"mode":"expanded_spot_oi_coverage_diagnostic","cutoff":t,"generated_at":now,
            "status":"ready" if now-t<=MAX_AGE else "stale","source_sha256":digest(s),
            "requests":s["calls"]+s["inventory"]["calls"],"halted":s["halted"],
            "name_match_pool":len(pool),"chain_candidates":chain_candidates(pool,ids),"selected":selected,"strict_matched":strict,"endpoint_only":endpoint,
            "oi_ready":oi_ready,"strict_plus_oi":sorted(set(strict)&set(oi_ready)),
            "state_counts":{v:dict(Counter(r["states"].get(v,"not_requested") for r in rows.values())) for v in ("upbit","coinbase","okx")},
            "rows":rows,"promotion_allowed":False,
            "limitations":["Fifty candidates including fixed eligible chain anchors plus rotating remainder; not simultaneous whole-market coverage.",
                "Upbit/Coinbase names and OKX instrument metadata are provisional identity evidence only.",
                "Missing slots never filled; observed 15m group counts are not official complete 15m candles.",
                "Endpoint-only data are diagnostic, not strict signals; OI is unsigned.",
                "Exact common cutoff; no performance, production score or trading claim."]}

def main():
    root=Path("marketwide-spot-output");root.mkdir(exist_ok=False)
    s=capture()
    (root/"snapshot.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    r=derive(s,time.time())
    (root/"summary.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
    print("MARKETWIDE_SPOT "+json.dumps({k:v for k,v in r.items() if k!="rows"},allow_nan=False),flush=True)
    for a,r in r["rows"].items():
        print("MARKETWIDE_SPOT_ROW "+json.dumps({"asset":a,"states":r["states"],"window_2h":r["windows"]["2"] if r["windows"] else None,"oi":r["oi"]},allow_nan=False),flush=True)

if __name__=="__main__":main()
