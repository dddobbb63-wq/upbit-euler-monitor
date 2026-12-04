"""Fixed-control Binance/OKX OI agreement, research only."""
import json
import time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from research.aligned_okx_history import (
    ASSETS,STEP,MAX_AGE,Client,fetch,data,positive,oi_history,listing,mapped,okx_contract,OI_PATH
)
MAX_CALLS=2+3*len(ASSETS)
ERRORS=(ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError)
EXCHANGE="/fapi/v1/exchangeInfo"
HISTORY="/futures/data/openInterestHist"

def request(venue,path,params):
    if venue!="binance":
        return fetch(venue,path,params)
    with urlopen(Request("https://fapi.binance.com"+path+"?"+urlencode(params),
                         headers={"Accept":"application/json","User-Agent":"SurgeResearch/0.4"}),timeout=12) as r:
        raw=r.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:
        raise ValueError("Response too large")
    return json.loads(raw)

class BoundedClient(Client):
    def __init__(self,request=request,clock=time.time):
        super().__init__(request,clock)
    def get(self,venue,path,params,cutoff):
        if self.calls>=MAX_CALLS:
            return {"venue":venue,"path":path,"params":params,"status":"budget_exhausted"}
        r=super().get(venue,path,params,cutoff)
        if venue=="binance" and r["status"]=="received":
            raw=r["raw"]
            if isinstance(raw,dict) and "code" in raw:
                if raw["code"] in (-1003,-1015,"-1003","-1015"):
                    self.halted[venue]=raw["code"]
                r["status"]="api_error"
        return r

def binance_contract(raw,a):
    if not isinstance(raw,dict) or not isinstance(raw.get("symbols"),list):
        raise ValueError("Invalid metadata")
    rows=[r for r in raw["symbols"] if r.get("symbol")==a+"USDT"]
    if len(rows)!=1:
        return False
    r=rows[0]
    return all(r.get(k)==v for k,v in {"baseAsset":a,"quoteAsset":"USDT",
        "marginAsset":"USDT","contractType":"PERPETUAL","status":"TRADING"}.items())

def binance_history(rows,a,t):
    if not isinstance(rows,list):
        raise ValueError("Invalid history")
    canonical=[]
    for r in rows:
        if r["symbol"]!=a+"USDT":
            raise ValueError("Wrong symbol")
        # Reuse exact timestamp and quantity validation, with no notional comparison.
        q=positive(r["sumOpenInterest"])
        usd=positive(r["sumOpenInterestValue"])
        canonical.append([r["timestamp"],q,q,usd])
    return oi_history(canonical,t)

def plan(a,t):
    return {"binance_oi":("binance",HISTORY,{"symbol":a+"USDT","period":"5m","limit":100,
                 "startTime":(t-14400)*1000,"endTime":t*1000}),
            "okx_contract":("okx","/api/v5/public/instruments",{"instType":"SWAP","instId":a+"-USDT-SWAP"}),
            "okx_oi":("okx",OI_PATH,{"instId":a+"-USDT-SWAP","period":"5m","limit":100})}

def agreement(b,o):
    out={}
    for h in ("1","4"):
        x=(b or {}).get("changes",{}).get(h)
        y=(o or {}).get("changes",{}).get(h)
        if x is None or y is None:
            status="unknown"
        elif x>0 and y>0:
            status="both_increasing"
        elif x<0 and y<0:
            status="both_decreasing"
        elif x==0 or y==0:
            status="flat_or_mixed"
        else:
            status="opposite"
        out[h]={"binance_change":x,"okx_change":y,"status":status}
    return out

def capture(client=None,cutoff=None):
    c=client if client is not None else BoundedClient()
    t=cutoff if cutoff is not None else (int(time.time())-120)//STEP*STEP
    li=c.get("upbit","/market/all",{"is_details":"true"},t)
    bi=c.get("binance",EXCHANGE,{},t)
    entries=listing("upbit",li["raw"]) if li["status"]=="received" else None
    rows={}
    for a in ASSETS:
        row={};rows[a]=row
        domestic=mapped(a,"upbit",entries)=="provisional_mapping"
        try:
            b_ok=domestic and bi["status"]=="received" and binance_contract(bi["raw"],a)
        except ERRORS:
            b_ok=False
        o_ok=False
        for k,(v,p,args) in plan(a,t).items():
            permitted=domestic and (b_ok if k=="binance_oi" else o_ok if k=="okx_oi" else True)
            r=c.get(v,p,args,t) if permitted else {"venue":v,"path":p,"params":args,"status":"identity_unconfirmed"}
            row[k]=r
            if k=="okx_contract" and r["status"]=="received":
                try:
                    o_ok=okx_contract(r["raw"]["data"],a,a+"-USDT-SWAP")
                except ERRORS:
                    o_ok=False
    return {"cutoff":t,"listing":li,"binance_metadata":bi,"rows":rows,"calls":c.calls,"halted":c.halted}

def derive(s,now):
    t=s["cutoff"]
    if type(t) is not int or t%STEP or t>now or type(s["calls"]) is not int or not 0<=s["calls"]<=MAX_CALLS or set(s["rows"])!=set(ASSETS):
        raise ValueError("Invalid snapshot")
    li=data(s["listing"],"upbit","/market/all",{"is_details":"true"},t,now)
    entries=listing("upbit",li) if li is not None else None
    metadata_error=None
    try:
        bi=data(s["binance_metadata"],"binance",EXCHANGE,{},t,now)
    except ERRORS as e:
        bi=None;metadata_error=type(e).__name__
    result={}
    for a in ASSETS:
        row={"mapping":mapped(a,"upbit",entries),"errors":{},"binance":None,"okx":None}
        result[a]=row
        if row["mapping"]=="provisional_mapping":
            r=s["rows"][a]
            expected=plan(a,t)
            if set(r)!=set(expected):
                raise ValueError("Request universe mismatch")
            payload={}
            for k,req in expected.items():
                try:
                    payload[k]=data(r[k],*req,t,now)
                except ERRORS as e:
                    payload[k]=None;row["errors"][k]=type(e).__name__
            try:
                if bi is not None and binance_contract(bi,a) and payload["binance_oi"] is not None:
                    row["binance"]=binance_history(payload["binance_oi"],a,t)
            except ERRORS as e:
                row["errors"]["binance"]=type(e).__name__
            try:
                if payload["okx_contract"] is not None and okx_contract(payload["okx_contract"],a,a+"-USDT-SWAP") and payload["okx_oi"] is not None:
                    row["okx"]=oi_history(payload["okx_oi"],t)
            except ERRORS as e:
                row["errors"]["okx"]=type(e).__name__
        row["agreement"]=agreement(row["binance"],row["okx"])
    return {"mode":"cross_oi_diagnostic","cutoff":t,"generated_at":now,
            "status":"stale" if now-t>MAX_AGE else "diagnostic","rows":result,
            "requests":s["calls"],"halted":s["halted"],"binance_metadata_error":metadata_error,
            "promotion_allowed":False,
            "limitations":["Fixed controls, provisional identity, no ranking or prospective outcomes.",
            "Exact common 5m cutoff and 1h/4h endpoints, missing stays unknown.",
            "Compare direction of quantity changes only; no summing OI or cross-venue notional.",
            "Both increasing does not identify long/short direction or predict a surge."]}

def main():
    root=Path("cross-oi-output");root.mkdir(exist_ok=False)
    s=capture()
    (root/"snapshot.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    r=derive(s,time.time())
    (root/"summary.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
    print("CROSS_OI "+json.dumps(r,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
