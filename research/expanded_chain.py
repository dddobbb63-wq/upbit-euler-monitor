"""Fixed independently reviewed Ethereum contract pilot, separate from legacy scope."""
import time
from urllib.error import HTTPError
from collections import defaultdict
from surge.onchain_erc20 import Client,header,quantity,fixed_hex,address_topic,TOPIC,ZERO
from research.wallet_coverage import TOKEN_SCOPE,expanded_registry,classify

CONTRACTS={**TOKEN_SCOPE,
 "ENS":"0xc18360217d8f7ab5e7c516566761ea12ce7f9d72",
 "1INCH":"0x111111111117dc0aa78b770fa6a738034120c302",
 "BAT":"0x0d8775f648430679a709e98d2b0cb6250d2887ef",
 "CRV":"0xd533a949740bb3306d119cc777fa900ba034cd52",
 "ZRX":"0xe41d2489571d322189246dafa5ebde1f4699f498",
 "LDO":"0x5a98fcbea516cf06857215779fd812ca3bef1b32",
 "SNX":"0xc011a73ee8576fb46f5e1c5751ca3b9fe0af2a6f"}
BLOCKS=60
CHUNK=15
MAX_CALLS=110
GROUP_SIZE=3

def query_plan(start,end):
    addresses=list(CONTRACTS.values())
    return [(lo,min(end,lo+CHUNK-1),addresses[i:i+GROUP_SIZE])
            for lo in range(start,end+1,CHUNK) for i in range(0,len(addresses),GROUP_SIZE)]

class ChainCollectionError(RuntimeError):
    def __init__(self,stage,client,cause):
        super().__init__(stage)
        self.details={"stage":stage,"calls":client.calls,"error":type(cause).__name__,
                      "http_status":cause.code if isinstance(cause,HTTPError) else None,
                      "halted_status":getattr(client,"halted_status",None)}

def parse(row,lo,hi,headers,allowed):
    a=fixed_hex(row["address"],40);n=quantity(row["blockNumber"])
    if a not in allowed or row.get("removed") is not False or not lo<=n<=hi:
        raise ValueError("Invalid log identity")
    h=headers[n];bh=fixed_hex(row["blockHash"],64)
    if bh!=h["hash"]:raise ValueError("Wrong anchor")
    topics=row["topics"]
    if len(topics)!=3 or fixed_hex(topics[0],64)!=TOPIC:raise ValueError("Invalid topic")
    x,y=map(address_topic,topics[1:])
    return {"contract":a,"block":n,"block_hash":bh,"timestamp":h["timestamp"],
            "sender":x,"receiver":y,"amount_raw":str(int(fixed_hex(row["data"],64),16)),
            "tx_hash":fixed_hex(row["transactionHash"],64),"log_index":quantity(row["logIndex"])}

def collect(c=None):
    c=c or Client(max_calls=MAX_CALLS)
    def call(stage,method,params):
        try:return c.call(method,params)
        except (OSError,RuntimeError,ValueError,TypeError,KeyError) as e:
            raise ChainCollectionError(stage,c,e) from e
    if quantity(call("chain_id","eth_chainId",[]))!=1:raise ValueError("Wrong chain")
    anchor=header(call("finalized_anchor","eth_getBlockByNumber",["finalized",False]))
    end=anchor["number"];start=end-BLOCKS+1
    if start<0:raise ValueError("Invalid start")
    decimals={}
    for a,contract in CONTRACTS.items():
        d=int(fixed_hex(call("decimals:"+a,"eth_call",[{"to":contract,"data":"0x313ce567"},hex(end)]),64),16)
        if d!=18:raise ValueError("Unexpected decimals: "+a)
        decimals[a]=d
    headers={}
    for n in range(start,end+1):
        h=header(call("header","eth_getBlockByNumber",[hex(n),False]))
        if h["number"]!=n or n>start and (h["parent"]!=headers[n-1]["hash"] or h["timestamp"]<=headers[n-1]["timestamp"]):
            raise ValueError("Discontinuous headers")
        headers[n]=h
    if headers[end]!=anchor:raise ValueError("Anchor mismatch")
    # All contracts share identical windows; no retry or provider switching.
    raw=[]
    for lo,hi,addresses in query_plan(start,end):
        r=call("transfer_logs","eth_getLogs",[{"fromBlock":hex(lo),"toBlock":hex(hi),"address":addresses,"topics":[TOPIC]}])
        if not isinstance(r,list):raise ValueError("Invalid log response")
        raw.append({"lo":lo,"hi":hi,"addresses":addresses,"logs":r})
    if header(call("anchor_recheck","eth_getBlockByNumber",[hex(end),False]))!=anchor:raise ValueError("Anchor changed")
    return {"chain_id":1,"headers":list(headers.values()),"anchor":anchor,"decimals":decimals,
            "chunks":raw,"received_at":time.time(),"calls":c.calls}

def derive(s,cutoff,now):
    if s is None:return {"status":"unavailable","rows":{}}
    if s["chain_id"]!=1 or type(s["calls"]) is not int or not 1<=s["calls"]<=MAX_CALLS or s["decimals"]!={a:18 for a in CONTRACTS}:
        raise ValueError("Invalid source")
    hs=s["headers"];end=s["anchor"]["number"];start=end-BLOCKS+1
    if [h["number"] for h in hs]!=list(range(start,end+1)) or hs[-1]!=s["anchor"]:
        raise ValueError("Header range mismatch")
    for i,h in enumerate(hs):
        fixed_hex(h["hash"],64);fixed_hex(h["parent"],64)
        if type(h["timestamp"]) is not int or i and (h["parent"]!=hs[i-1]["hash"] or h["timestamp"]<=hs[i-1]["timestamp"]):
            raise ValueError("Invalid header chain")
    right=hs[-1]["timestamp"];received=s["received_at"]
    if not right<=received<=now:raise ValueError("Invalid chain receipt")
    if right>cutoff or cutoff-right>3600 or now-received>900:
        return {"status":"unaligned","rows":{}}
    expected=query_plan(start,end)
    if [(r["lo"],r["hi"],r["addresses"]) for r in s["chunks"]]!=expected:raise ValueError("Chunk mismatch")
    headers={h["number"]:h for h in hs};seen=set();events=defaultdict(list)
    for r in s["chunks"]:
        for raw in r["logs"]:
            e=parse(raw,r["lo"],r["hi"],headers,r["addresses"])
            k=(e["block"],e["log_index"])
            if k in seen:raise ValueError("Duplicate log")
            seen.add(k);events[e["contract"]].append(e)
    rows={}
    for a,c in CONTRACTS.items():
        es=events[c];flows=classify(es,expanded_registry())
        # Unsigned boundary presence only; not net buying, no fixed arbitrary size across tokens.
        domestic=sum(int(flows["flows"][v][k]) for v in ("upbit","bithumb") for k in ("unknown_in","unknown_out"))
        rows[a]={"contract":c,"source":"https://etherscan.io/token/"+c,"events":len(es),
                 "unique_transactions":len({e["tx_hash"] for e in es if int(e["amount_raw"]) and e["sender"]!=e["receiver"] and ZERO not in (e["sender"],e["receiver"])}),
                 "boundary_observed":bool(domestic),"flows":flows}
    return {"status":"aligned","rows":rows,"window":[hs[0]["timestamp"],right],
            "received_at":received,"events":len(seen),"calls":s["calls"],
            "limitations":["One RPC; finalized logs only, not independently complete.",
             "Public tags partial and ownership not guaranteed; unsigned boundary presence is not trade direction.",
             "Ethereum registry only, not verified exchange deposit networks."]}
