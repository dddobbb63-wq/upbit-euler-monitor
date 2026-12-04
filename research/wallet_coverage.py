"""Compare fixed and expanded public-tag registries on identical finalized logs."""
import json
import time
from collections import Counter
from pathlib import Path
from surge.onchain_erc20 import (
    Client,collect,TOKENS,TOPIC,CHUNK,ZERO,header,quantity,fixed_hex,address_topic
)
from surge.wallet_boundary import registry,summarize
from surge.integrated_shadow import digest
from research.wallet_spot_alignment import validate_chain
from surge.cross_venue import STEP

COMP="0xc00e94cb662c3520282e6f5717214004a7f26888"
TOKEN_SCOPE={**TOKENS,"COMP":COMP}
MAX_CALLS=160
NEW_TAGS={
    "0x390de26d772d2e2005c6d1d24afc902bae37a4bb":("upbit","Upbit 1"),
    "0x4c95d66ffd6d043b873d12089ad85d63d0e79404":("upbit","Upbit 31"),
    "0x3052cd6bf951449a984fe4b5a38b46aef9455c8e":("bithumb","Bithumb 2"),
    "0x71660c4005ba85c37ccec55d0c4493e66fe775d3":("coinbase","Coinbase 1"),
}
VENUES=("upbit","bithumb","binance","coinbase")

def expanded_registry():
    old=registry()
    if set(old)&set(NEW_TAGS):raise ValueError("Registry collision")
    return {**old,**{a:{"chain_id":1,"exchange":v,"label":label,
        "source":"https://etherscan.io/address/"+a,
        "reviewed_date_kst":"2026-12-04","confidence":"public_third_party_tag",
        "activity_status":"not_verified_currently_active"} for a,(v,label) in NEW_TAGS.items()}}

def parse_comp(row,lo,hi,headers):
    if row.get("removed") is not False or fixed_hex(row["address"],40)!=COMP:
        raise ValueError("Unexpected COMP log")
    n=quantity(row["blockNumber"])
    if not lo<=n<=hi or n not in headers:raise ValueError("Unexpected block")
    h=headers[n]
    if fixed_hex(row["blockHash"],64)!=h["hash"]:raise ValueError("Block hash mismatch")
    topics=row["topics"]
    if len(topics)!=3 or fixed_hex(topics[0],64)!=TOPIC:raise ValueError("Unexpected topics")
    a,b=map(address_topic,topics[1:])
    return {"chain_id":1,"contract":COMP,"block":n,"block_hash":h["hash"],
        "timestamp":h["timestamp"],"tx_hash":fixed_hex(row["transactionHash"],64),
        "log_index":quantity(row["logIndex"]),"sender":a,"receiver":b,
        "amount_raw":str(int(fixed_hex(row["data"],64),16))}

def collect_comp(c,s):
    end=s["end_block"];start=s["start_block"]
    headers={h["number"]:h for h in s["headers"]}
    decimals=int(fixed_hex(c.call("eth_call",[{"to":COMP,"data":"0x313ce567"},hex(end)]),64),16)
    if decimals!=18:raise ValueError("COMP decimals mismatch")
    rows=[];seen=set()
    for lo in range(start,end+1,CHUNK):
        hi=min(end,lo+CHUNK-1)
        raw=c.call("eth_getLogs",[{"fromBlock":hex(lo),"toBlock":hex(hi),"address":COMP,"topics":[TOPIC]}])
        if not isinstance(raw,list):raise ValueError("Invalid logs response")
        for r in raw:
            e=parse_comp(r,lo,hi,headers);key=(e["block"],e["log_index"])
            if key in seen:raise ValueError("Duplicate log")
            seen.add(key);rows.append(e)
    if header(c.call("eth_getBlockByNumber",[hex(end),False]))!=headers[end]:
        raise ValueError("Finalized anchor changed")
    return {"contract":COMP,"decimals":decimals,"start_block":start,"end_block":end,
            "received_at":time.time(),"events":sorted(rows,key=lambda e:(e["block"],e["log_index"]))}

def classify(events,labels):
    labels={a:r["exchange"] for a,r in labels.items()}
    amounts={v:Counter() for v in VENUES}
    kinds=Counter()
    for e in events:
        a,b=fixed_hex(e["sender"],40),fixed_hex(e["receiver"],40)
        q=e["amount_raw"]
        if not isinstance(q,str) or not q.isascii() or not q.isdecimal() or not 0<=int(q)<2**256:
            raise ValueError("Invalid amount")
        q=int(q)
        if not q or a==b or ZERO in (a,b):continue
        av,bv=labels.get(a),labels.get(b)
        if av and av==bv:
            kinds["internal"]+=1;amounts[av]["internal"]+=q
        elif av and bv:
            kinds["interexchange"]+=1;amounts[av]["inter_out"]+=q;amounts[bv]["inter_in"]+=q
        elif av:
            kinds["unknown_out"]+=1;amounts[av]["unknown_out"]+=q
        elif bv:
            kinds["unknown_in"]+=1;amounts[bv]["unknown_in"]+=q
        else:kinds["unattributed"]+=1
    out={}
    for v in VENUES:
        if v not in labels.values():
            out[v]={"status":"no_labels","net_raw":None};continue
        f=amounts[v]
        out[v]={"status":"partial_tagged_scope","net_raw":str(f["unknown_in"]+f["inter_in"]-f["unknown_out"]-f["inter_out"]),
                **{k:str(f[k]) for k in ("unknown_in","unknown_out","inter_in","inter_out","internal")}}
    return {"event_classes":dict(kinds),"flows":out}

def report(s,comp,now,calls):
    if type(calls) is not int or not s["rpc_calls"]<=calls<=MAX_CALLS:
        raise ValueError("Invalid RPC budget")
    t=int(now)//STEP*STEP
    if validate_chain(s,t,now)!="aligned":raise ValueError("Unaligned original source")
    summarize(s)
    old,new=registry(),expanded_registry()
    events={a:[e for e in s["events"] if e["contract"]==c] for a,c in TOKENS.items()}
    seen={(e["block"],e["log_index"]) for e in s["events"]}
    if comp is not None:
        if (comp["contract"]!=COMP or comp["decimals"]!=18 or
            (comp["start_block"],comp["end_block"])!=(s["start_block"],s["end_block"])
            or not s["headers"][-1]["timestamp"]<=comp["received_at"]<=now):
            raise ValueError("COMP source mismatch")
        hs={h["number"]:h for h in s["headers"]}
        for e in comp["events"]:
            h=hs[e["block"]];k=(e["block"],e["log_index"])
            if (e["contract"]!=COMP or e["chain_id"]!=1 or e["block_hash"]!=h["hash"]
                or e["timestamp"]!=h["timestamp"] or k in seen or type(k[1]) is not int or k[1]<0):
                raise ValueError("Invalid COMP event")
            fixed_hex(e["tx_hash"],64);seen.add(k)
        events["COMP"]=comp["events"]
    rows={}
    for a in TOKEN_SCOPE:
        if a not in events:
            rows[a]={"status":"unavailable"};continue
        e=events[a];x=classify(e,old);y=classify(e,new)
        rows[a]={"status":"observed","events":len(e),"original":x,"expanded":y,
                 "newly_attributed_events":x["event_classes"].get("unattributed",0)-y["event_classes"].get("unattributed",0)}
    return {"mode":"wallet_registry_sensitivity_diagnostic","cutoff":t,"generated_at":now,
            "rpc_calls":calls,"registry_original":old,"registry_expanded":new,
            "registry_digests":[digest(old),digest(new)],"source_digests":[digest(s),digest(comp) if comp else None],
            "token_scope":TOKEN_SCOPE,"rows":rows,"promotion_allowed":False,
            "limitations":["Same finalized block window; current activity and ownership of new public tags not verified.",
            "Unknown counterparties may be internal; zero tagged flows do not mean zero exchange flows.",
            "COMP Ethereum contract only; spot coverage and chain-to-market identity not established here.",
            "Single RPC, no independent log-completeness proof, no predictive or directional score."]}

def main():
    root=Path("wallet-coverage-output");root.mkdir(exist_ok=False)
    c=Client(max_calls=MAX_CALLS);s=collect(c)
    (root/"source.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    comp=None;error=None
    try:
        comp=collect_comp(c,s)
    except (OSError,RuntimeError,ValueError,KeyError,TypeError,IndexError) as e:
        error=type(e).__name__
    (root/"comp.json").write_text(json.dumps(comp,allow_nan=False),encoding="utf-8")
    r=report(s,comp,time.time(),c.calls);r["comp_error"]=error
    (root/"summary.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
    print("WALLET_COVERAGE "+json.dumps(r,allow_nan=False),flush=True)

if __name__=="__main__":main()
