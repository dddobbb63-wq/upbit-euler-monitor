"""Targeted, bounded research samples; not token-wide transfer coverage."""
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from research.multichain_sample import (Client, SOL_URL, SUI_URL, ORCA, SUI_TYPES,
    SUI_QUERY, ERRORS, sol_changes, sui_derive, stamp, coin_type)

SOL_LIMIT=8
SOL_BUDGET=1+SOL_LIMIT
SUI_BUDGET=2
WINDOW=900
HAEDAL_COIN="0x2::coin::Coin<"+SUI_TYPES["HAEDAL"]+">"
DISCOVERY="""query ($type: String!) {
  objects(first: 3, filter: {type: $type}) {
    pageInfo { hasNextPage }
    nodes { address asMoveObject { contents { type { repr } } } }
  }
}"""
HISTORY=SUI_QUERY.replace("query {","query ($objectID: SuiAddress!) {",1).replace(
    "transactions(last: 20)","transactions(last: 20, filter: {affectedObject: $objectID})")

def signature(x):
    if not isinstance(x,str) or not re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{64,88}",x):
        raise ValueError("Invalid signature")
    return x

def sol_index(rows, now):
    if not isinstance(rows,list) or len(rows)>SOL_LIMIT:raise ValueError("Invalid index")
    seen=set();selected=[];quality=dict(failed=0,stale=0,missing_time=0)
    previous=None
    for row in rows:
        sig=signature(row["signature"]);slot=row["slot"]
        if sig in seen or type(slot) is not int or slot<0 or (previous is not None and slot>previous):
            raise ValueError("Invalid signature index order or duplicate")
        seen.add(sig);previous=slot
        if row.get("confirmationStatus")!="finalized" or "err" not in row:
            raise ValueError("Unverified finalized status")
        ts=row.get("blockTime")
        if ts is None:quality["missing_time"]+=1;continue
        if type(ts) is not int or ts>now:raise ValueError("Invalid index time")
        if ts<now-WINDOW:quality["stale"]+=1;continue
        if row["err"] is not None:quality["failed"]+=1;continue
        selected.append(row)
    return selected,quality

def sol_target(c,raw,now):
    rows=c.rpc("getSignaturesForAddress",[ORCA,{"limit":SOL_LIMIT,"commitment":"finalized"}])
    raw["index"]=rows
    selected,q=sol_index(rows,now)
    q.update(complete=0,missing_metadata=0,invalid_metadata=0,unavailable=0,not_requested=0)
    matches=[];raw["details"]={}
    for i,row in enumerate(selected):
        sig=row["signature"]
        if c.halted is not None:
            q["not_requested"]+=len(selected)-i;break
        try:
            tx=c.rpc("getTransaction",[sig,{"encoding":"json","commitment":"finalized","maxSupportedTransactionVersion":1}])
        except (OSError,RuntimeError)+ERRORS as e:
            q["unavailable"]+=1
            raw["details"][sig]={"error":type(e).__name__,"detail":str(e)[:180]}
            continue
        raw["details"][sig]=tx
        if tx is None:q["unavailable"]+=1;continue
        try:
            if (tx["transaction"]["signatures"][0]!=sig or tx["slot"]!=row["slot"]
                or tx["blockTime"]!=row["blockTime"]):
                raise ValueError("Detail does not match index")
            meta=tx.get("meta")
            if not isinstance(meta,dict) or "err" not in meta:
                q["missing_metadata"]+=1;continue
            if meta["err"] is not None:raise ValueError("Conflicting execution status")
            changes=sol_changes(tx)
            if changes is None:q["missing_metadata"]+=1;continue
        except ERRORS:q["invalid_metadata"]+=1;continue
        q["complete"]+=1
        if changes:matches.append({"signature":sig,"time":row["blockTime"],
                                    "owner_net_raw":{a:str(v) for a,v in changes.items()}})
    return {"status":"sample_observed" if q["complete"] else "no_valid_sample",
            "asset":"ORCA","scope":"mint_address_references_only","index_rows":len(rows),
            "index_at_limit":len(rows)==SOL_LIMIT,"quality":q,"matched_transactions":len(matches),
            "rows":matches,"calls":c.calls,"exchange_netflow":None,"promotion_allowed":False}

def gql(c,query,variables,raw,key):
    r=c.call({"query":query,"variables":variables});raw[key]=r
    if not isinstance(r,dict) or r.get("errors") or not isinstance(r.get("data"),dict):
        raise ValueError("GraphQL error: "+str(r.get("errors","invalid response"))[:160])
    return r["data"]

def sui_object(rows):
    if not isinstance(rows,list) or len(rows)>3:raise ValueError("Invalid object page")
    ids=[]
    for r in rows:
        typ=r["asMoveObject"]["contents"]["type"]["repr"]
        m=re.fullmatch(r"(0x[0-9a-fA-F]{1,64})::coin::Coin<([^<>]+)>",typ)
        if not m or int(m[1],16)!=2 or coin_type(m[2])!=coin_type(SUI_TYPES["HAEDAL"]):
            raise ValueError("Unexpected coin object type")
        addr=r["address"]
        if not isinstance(addr,str) or not re.fullmatch(r"0x[0-9a-fA-F]{1,64}",addr):
            raise ValueError("Invalid object ID")
        ids.append(hex(int(addr,16)))
    if len(ids)!=len(set(ids)):raise ValueError("Duplicate object ID")
    return min(ids) if ids else None

def sui_target(c,raw,now):
    d=gql(c,DISCOVERY,{"type":HAEDAL_COIN},raw,"discovery")
    conn=d["objects"];obj=sui_object(conn["nodes"])
    if type(conn["pageInfo"]["hasNextPage"]) is not bool:raise ValueError("Invalid discovery page")
    out={"asset":"HAEDAL","scope":"one_discovered_live_coin_object_only",
         "object_id":obj,"discovered_objects":len(conn["nodes"]),
         "more_objects":conn["pageInfo"]["hasNextPage"],"exchange_netflow":None,"promotion_allowed":False}
    if obj is None:return dict(out,status="no_discovered_object",calls=c.calls,matched_transactions=None)
    d=gql(c,HISTORY,{"objectID":obj},raw,"history")
    received=time.time() if now is None else now
    cp=d["checkpoint"];end=stamp(cp["timestamp"]);seq=int(cp["sequenceNumber"])
    if not received-WINDOW<=end<=received or seq<0:raise ValueError("Invalid checkpoint")
    conn=d["transactions"];nodes=conn["nodes"]
    if not isinstance(nodes,list) or len(nodes)>20 or type(conn["pageInfo"]["hasPreviousPage"]) is not bool:
        raise ValueError("Invalid history page")
    recent=[];stale=0;seen=set()
    for t in nodes:
        sig=t["digest"]
        if not isinstance(sig,str) or not sig or sig in seen:raise ValueError("Duplicate or invalid digest")
        seen.add(sig)
        e=t.get("effects")
        if isinstance(e,dict) and e.get("timestamp") is not None:
            ts=stamp(e["timestamp"])
            if ts>end:raise ValueError("Future transaction")
            if ts<received-WINDOW:stale+=1;continue
        recent.append(t)
    out.update(history_rows=len(nodes),stale=stale,more_history=conn["pageInfo"]["hasPreviousPage"],calls=c.calls)
    if not recent:return dict(out,status="no_recent_sample",matched_transactions=None)
    # Reuse single-response validation for the history query, not the discovery receipt.
    history=dict(d,transactions=dict(conn,nodes=recent))
    r=sui_derive({"data":history,"received_at":received,"calls":1},received)
    out.update(status="sample_observed" if r["quality"]["complete"] else "no_valid_sample",
               quality=r["quality"],matched_transactions=r["matched_transactions"]["HAEDAL"],
               rows=r["rows"]["HAEDAL"],complete_window=r["complete_window"])
    return out

def run():
    raw={};out={}
    for name,url,limit,fn in (("solana",SOL_URL,SOL_BUDGET,sol_target),("sui",SUI_URL,SUI_BUDGET,sui_target)):
        c=Client(url,limit);raw[name]={}
        try:out[name]=fn(c,raw[name],time.time() if name=="solana" else None)
        except (OSError,RuntimeError)+ERRORS as e:
            out[name]={"status":"unavailable","error":type(e).__name__,"detail":str(e)[:200],
                       "calls":c.calls,"halted":c.halted,"http_status":e.code if isinstance(e,HTTPError) else None,
                       "promotion_allowed":False,"exchange_netflow":None}
    return raw,{"mode":"targeted_multichain_v1","chains":out,"promotion_allowed":False,
        "limitations":["Mint references omit transfers without the mint in account keys.",
        "One live coin object is survivor-biased and excludes other objects and address balances.",
        "Owner net changes are not transfer volume, exchange flows or prediction signals.",
        "Zero matches is not zero token activity."]}

def main():
    p=Path("targeted-output");p.mkdir(exist_ok=False)
    raw,out=run()
    for n,v in (("snapshot",raw),("summary",out)):
        (p/(n+".json")).write_text(json.dumps(v,allow_nan=False),encoding="utf-8")
    print("TARGETED_MULTICHAIN "+json.dumps(dict(out,chains={k:{a:b for a,b in v.items() if a!="rows"} for k,v in out["chains"].items()}),allow_nan=False),flush=True)

if __name__=="__main__":main()
