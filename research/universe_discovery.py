"""Market-wide listing inventory; never promote ticker-only identity."""
import json
import re
import time
from collections import Counter
from pathlib import Path
from surge.cross_venue import get,STEP
from surge.altcoin_coverage import PROJECTS,listing
from surge.readable_snapshot import STABLE
from surge.derivatives_venues import okx_contract
from surge.integrated_shadow import digest
from research.aligned_okx_history import Client,fetch,data
from research.wallet_coverage import TOKEN_SCOPE

REQUESTS={
    "upbit":("upbit","/market/all",{"is_details":"true"}),
    "bithumb":("bithumb","/market/all",{"is_details":"true"}),
    "coinbase":("coinbase","/products",{}),
    "binance":("binance","/exchangeInfo",{"showPermissionSets":"false","permissions":"SPOT"}),
    "okx":("okx","/api/v5/public/instruments",{"instType":"SWAP"})
}
MAX_CALLS=len(REQUESTS)
MAX_AGE=600
EXCLUDED=STABLE|{"KRW-BTC","KRW-EUL"}
ERRORS=(ValueError,KeyError,TypeError,AttributeError,IndexError,OverflowError)

def request(v,p,args):
    return fetch(v,p,args) if v=="okx" else get(v,p,**args)

def capture(client=None,cutoff=None):
    t=(int(time.time())-60)//STEP*STEP if cutoff is None else cutoff
    c=client if client is not None else Client(request)
    rows={v:c.get(*req,t) for v,req in REQUESTS.items()}
    return {"cutoff":t,"requests":rows,"calls":c.calls,"halted":c.halted}

def english(x):
    return x.strip().casefold() if isinstance(x,str) and x.strip() else None

def caution(r):
    c=r.get("caution")
    if c=="CAUTION":return True
    if isinstance(c,dict):
        return c.get("warning") is True or any(x is True for x in (c.get("caution") or {}).values())
    return False

def market_state(a,row,other,venue):
    if other is None:return "unavailable"
    name=english(row.get("name"))
    if venue=="bithumb":
        r=other.get("KRW-"+a)
        if r is None:return "not_listed"
        if caution(r):return "caution"
        return "name_match_candidate" if name is not None and name==english(r.get("name")) else "name_unconfirmed"
    symbol=a+"USDT" if venue=="binance" else a+"-USD"
    r=other.get(symbol)
    if r is None:return "not_listed"
    if not r["status"]:return "not_trading"
    if r["base"]!=a or r["quote"]!=("USDT" if venue=="binance" else "USD"):
        return "pair_mismatch"
    return "ticker_pair_candidate"

def derive(s,now):
    t=s["cutoff"]
    if type(t) is not int or t%STEP or t>now or type(s["calls"]) is not int or not 0<=s["calls"]<=MAX_CALLS or set(s["requests"])!=set(REQUESTS):
        raise ValueError("Invalid inventory snapshot")
    entries={};errors={}
    for v,req in REQUESTS.items():
        try:
            raw=data(s["requests"][v],*req,t,now)
            if raw is None:
                entries[v]=None;errors[v]=s["requests"][v]["status"];continue
            if v=="okx":
                entries[v]={}
                for r in raw:
                    symbol=r["instId"]
                    if symbol in entries[v]:raise ValueError("Duplicate instrument")
                    entries[v][symbol]=r
            else:entries[v]=listing(v,raw)
        except ERRORS as e:
            entries[v]=None;errors[v]=type(e).__name__
    if entries["upbit"] is None:raise ValueError("Upbit universe unavailable")
    rows={}
    for m,r in sorted(entries["upbit"].items()):
        if not m.startswith("KRW-"):continue
        a=m[4:]
        if not re.fullmatch(r"[A-Z0-9]+",a):raise ValueError("Unexpected market symbol")
        n=english(r.get("name"))
        domestic="excluded_reference_or_peg" if m in EXCLUDED else "caution" if caution(r) else "name_missing" if n is None else "inventory_ready"
        venues={v:market_state(a,r,entries[v],v) for v in ("bithumb","coinbase","binance")}
        o=entries["okx"]
        if o is None:venues["okx"]="unavailable"
        elif a+"-USDT-SWAP" not in o:venues["okx"]="not_listed"
        else:venues["okx"]="ticker_contract_candidate" if okx_contract([o[a+"-USDT-SWAP"]],a,a+"-USDT-SWAP") else "contract_unconfirmed"
        reviewed=a in PROJECTS and n in PROJECTS[a]
        rows[a]={"market":m,"name":r.get("name"),"domestic_status":domestic,
                 "reviewed_project_name":reviewed,"ethereum_registry_candidate":a in TOKEN_SCOPE and reviewed,
                 "venues":venues,"cross_venue_identity_verified":False,"promotion_allowed":False}
    if not rows:raise ValueError("Empty KRW universe")
    ready=[a for a,r in rows.items() if r["domestic_status"]=="inventory_ready"]
    def candidate(r,v):return r["venues"][v].endswith("_candidate")
    def overseas_count(r):return sum(candidate(r,v) for v in ("coinbase","binance","okx"))
    # This is an identity-review work queue, not a surge ranking.
    queue=sorted((a for a in ready if overseas_count(rows[a])>0),
        key=lambda a:(not rows[a]["reviewed_project_name"],-overseas_count(rows[a]),
                      not candidate(rows[a],"bithumb"),a))
    return {"mode":"market_wide_identity_inventory_v1","cutoff":t,"generated_at":now,
            "status":"ready" if now-t<=MAX_AGE else "stale","source_sha256":digest(s),
            "requests":s["calls"],"halted":s["halted"],"errors":errors,
            "counts":{"krw_markets":len(rows),"domestic_inventory_ready":len(ready),
                "domestic_status":dict(Counter(r["domestic_status"] for r in rows.values())),
                "overseas_review_candidates":len(queue),
                "reviewed_project_names":sum(rows[a]["reviewed_project_name"] for a in ready),
                "ethereum_registry_candidates":sum(rows[a]["ethereum_registry_candidate"] for a in ready),
                "venue_states":{v:dict(Counter(rows[a]["venues"][v] for a in ready)) for v in REQUESTS if v!="upbit"}},
            "identity_review_queue":queue,"rows":rows,"promotion_allowed":False,
            "limitations":["Full observed Upbit KRW listing inventory, not all cross-venue price coverage.",
                "Name/pair/contract metadata candidates are not proof of asset equivalence or chain identity.",
                "Stable/reference exclusions are inherited finite research policy, not exhaustive.",
                "No external candle requests or predictive scoring; restricted or malformed venues stay unavailable.",
                "Ethereum registry membership is only a candidate, not verified bridge or exchange deposit network."]}

def main():
    root=Path("universe-discovery-output");root.mkdir(exist_ok=False)
    s=capture()
    (root/"snapshot.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    r=derive(s,time.time())
    (root/"inventory.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
    print("UNIVERSE_DISCOVERY "+json.dumps({k:v for k,v in r.items() if k not in ("rows","identity_review_queue")},allow_nan=False),flush=True)
    print("IDENTITY_QUEUE "+json.dumps(r["identity_review_queue"][:30]),flush=True)

if __name__=="__main__":main()
