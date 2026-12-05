"""Full Coinbase identity metadata comparison and bounded rotating spot diagnostics."""
import json
import time
from pathlib import Path
from collections import Counter
from research.universe_discovery import capture as inventory_capture,derive as inventory_derive,request,english,MAX_AGE
from research.aligned_okx_history import Client,data
from research.wallet_coverage import TOKEN_SCOPE
from surge.altcoin_coverage import PROJECTS
from surge.cross_venue import STEP,iso,normalize,features
from surge.venue_volume import anomaly
from surge.integrated_shadow import digest

CURRENCY=("coinbase","/currencies",{})
BATCH=10
MAX_CALLS=1+2*BATCH
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

def currencies(raw):
    if raw is None:return None
    if not isinstance(raw,list):raise ValueError("Unexpected currency payload")
    out={}
    for r in raw:
        a=r["id"]
        if not isinstance(a,str) or a in out:raise ValueError("Invalid or duplicate currency")
        out[a]=r
    return out

def identity(row,asset,metadata):
    if row["venues"]["coinbase"]!="ticker_pair_candidate":
        return {"status":row["venues"]["coinbase"],"networks":[],"ethereum_registry_match":None}
    if metadata is None:return {"status":"currency_metadata_unavailable","networks":[],"ethereum_registry_match":None}
    r=metadata.get(asset)
    if r is None:return {"status":"currency_missing","networks":[],"ethereum_registry_match":None}
    local,external=english(row["name"]),english(r.get("name"))
    aliases=PROJECTS.get(asset,())
    match=local is not None and external is not None and (local==external or local in aliases and external in aliases)
    status="name_match_candidate" if match else "name_unconfirmed"
    networks=[];eth=set()
    for n in r.get("supported_networks") or []:
        if not isinstance(n,dict):raise ValueError("Invalid network metadata")
        name=n.get("id");contract=n.get("contract_address")
        if not isinstance(name,str) or contract is not None and not isinstance(contract,str):
            raise ValueError("Invalid network fields")
        networks.append({"id":name,"contract_address":contract})
        if name.casefold() in ("ethereum","ethereum-mainnet","eth") and contract:
            eth.add(contract.lower())
    registry_match=None
    if asset in TOKEN_SCOPE and eth:
        registry_match=eth=={TOKEN_SCOPE[asset].lower()}
        if not registry_match:status="ethereum_registry_conflict"
    return {"status":status,"coinbase_name":r.get("name"),"networks":networks,
            "ethereum_registry_match":registry_match,"cross_venue_identity_verified":False}

def mapping(s,meta,now):
    inv=inventory_derive(s,now)
    try:cs=currencies(data(meta,*CURRENCY,inv["cutoff"],now))
    except ERRORS:cs=None
    rows={}
    for a,r in inv["rows"].items():
        try:x=identity(r,a,cs)
        except ERRORS:x={"status":"invalid_currency_metadata","networks":[],"ethereum_registry_match":None}
        rows[a]={"market":r["market"],"name":r["name"],"domestic_status":r["domestic_status"],**x}
    pool=sorted(a for a,r in rows.items() if r["domestic_status"]=="inventory_ready" and r["status"]=="name_match_candidate")
    return inv,rows,pool

def batch(pool,t):
    if not pool:return []
    if len(pool)<=BATCH:return list(pool)
    # Rotate in six-hour slots; all fixed members are visited before repetition for a stable pool.
    start=((t//21600)*BATCH)%len(pool)
    return (pool+pool)[start:start+BATCH]

def plan(a,t):
    return {"upbit":("upbit","/candles/minutes/5",{"market":"KRW-"+a,"count":48,"to":iso(t)}),
        "coinbase":("coinbase","/products/"+a+"-USD/candles",{"granularity":STEP,"start":iso(t-48*STEP),"end":iso(t)})}

def capture():
    s=inventory_capture();t=s["cutoff"]
    c=Client(request)
    meta=c.get(*CURRENCY,t)
    inv,_,pool=mapping(s,meta,time.time())
    selected=batch(pool,t) if inv["status"]=="ready" else []
    rows={}
    for a in selected:
        rows[a]={v:c.get(*req,t) for v,req in plan(a,t).items()}
    return {"inventory":s,"currency":meta,"selected":selected,"rows":rows,
            "calls":c.calls,"halted":c.halted}

def derive(s,now):
    inv,identities,pool=mapping(s["inventory"],s["currency"],now)
    t=inv["cutoff"]
    if type(s["calls"]) is not int or not 0<=s["calls"]<=MAX_CALLS:raise ValueError("Invalid request budget")
    selected=batch(pool,t)
    if s["selected"]!=selected or set(s["rows"])!=set(selected):
        raise ValueError("Unexpected selected cohort")
    rows={}
    for a in selected:
        expected=plan(a,t);source=s["rows"][a]
        if set(source)!=set(expected):raise ValueError("Unexpected venue universe")
        rec={}
        for v,req in expected.items():
            try:
                raw=data(source[v],*req,t,now)
                if raw is None:
                    rec[v]={"status":source[v]["status"],"features":None};continue
                m="KRW-"+a if v=="upbit" else a+"-USD"
                bars=normalize(v,raw,t-48*STEP,t,m)
                f=features(bars,t)
                rec[v]={"status":"ready" if f is not None else "insufficient",
                        "observed_bars":len(bars),"features":f,
                        "volume_anomaly":anomaly(bars,t) if f is not None else None}
            except ERRORS:rec[v]={"status":"invalid_observation","features":None}
        rows[a]=rec
    ready=[a for a,r in rows.items() if all(x["status"]=="ready" for x in r.values())]
    return {"mode":"marketwide_coinbase_identity_spot_diagnostic","cutoff":t,"generated_at":now,
            "status":"ready" if now-t<=MAX_AGE else "stale","source_sha256":digest(s),
            "requests":s["calls"]+s["inventory"]["calls"],"halted":s["halted"],
            "inventory_counts":inv["counts"],"identity_counts":dict(Counter(r["status"] for r in identities.values())),
            "name_match_pool":len(pool),"selected":selected,"matched_ready":ready,
            "identity_rows":identities,"spot_rows":rows,"promotion_allowed":False,
            "limitations":["Full name metadata review, at most ten spot pairs per execution, not full market chart coverage.",
                "Same asset name and ticker are candidate evidence, not exchange contract identity verification.",
                "Coinbase reported network metadata is not Upbit deposit-network evidence.",
                "Rotating batch depends on stable pool and six-hour slots; no guaranteed schedule or complete rotation yet.",
                "Unsigned activity only, no price forecast, scoring change or orders."]}

def main():
    root=Path("identity-spot-output");root.mkdir(exist_ok=False)
    s=capture();r=derive(s,time.time())
    for name,obj in (("snapshot",s),("summary",r)):
        (root/(name+".json")).write_text(json.dumps(obj,allow_nan=False),encoding="utf-8")
    print("IDENTITY_SPOT "+json.dumps({k:v for k,v in r.items() if k not in ("identity_rows","spot_rows")},allow_nan=False),flush=True)
    for a,row in r["spot_rows"].items():
        print("IDENTITY_SPOT_ROW "+json.dumps({"asset":a,"venues":row},allow_nan=False),flush=True)

if __name__=="__main__":main()
