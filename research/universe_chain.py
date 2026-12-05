"""All-listing chain identity discovery and bounded Ethereum event diagnostics.
Reported exchange metadata is provisional; no new trusted identity or order logic.
"""
import re
import time
from collections import Counter, defaultdict
from surge.onchain_erc20 import Client,header,quantity,fixed_hex,TOPIC
from research.expanded_chain import parse
from research.wallet_coverage import classify,expanded_registry
from research.full_universe_monitor import ERRORS

MAX_CONTRACTS=150
BLOCKS=30
GROUP=5
BUDGET=220
ALIASES={"eth":"ethereum","ethereum-mainnet":"ethereum","ethereum":"ethereum",
         "sol":"solana","solana-mainnet":"solana","solana":"solana",
         "sui":"sui","sui-mainnet":"sui","base-mainnet":"base","base":"base",
         "polygon":"polygon","polygon-mainnet":"polygon","arbitrum":"arbitrum",
         "arbitrum-one":"arbitrum","optimism":"optimism","avalanche-c-chain":"avalanche",
         "bsc":"bsc","bnb-smart-chain":"bsc"}
EVM={"ethereum","base","polygon","arbitrum","optimism","avalanche","bsc"}

def address(network,raw):
    if not isinstance(raw,str):return None
    if network in EVM:
        if re.fullmatch(r"0x[0-9a-fA-F]{40}",raw) and int(raw,16)>0:return raw.lower()
    elif network=="solana":
        if re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}",raw):return raw
    elif network=="sui":
        m=re.fullmatch(r"0x([0-9a-fA-F]{1,64})::([A-Za-z_][A-Za-z_0-9]*)::([A-Za-z_][A-Za-z_0-9]*)",raw)
        if m:return hex(int(m[1],16))+"::"+m[2]+"::"+m[3]
    return None

def registry(rows):
    ledger={};owners=defaultdict(set)
    for a,r in sorted(rows.items()):
        c=r["chain"];identity=r["venues"]["coinbase"]["identity_status"]
        candidates={}
        if c["status"]=="reviewed_registry_candidate":
            x=address("ethereum",c["registry_contract"])
            if x:candidates[("ethereum",x)]="reviewed_registry"
        if identity=="name_match_candidate" and c["status"]!="registry_conflict":
            for n in c["reported_networks"]:
                net=ALIASES.get(n["network"].casefold())
                x=address(net,n["contract_address"])
                if x:candidates.setdefault((net,x),"exchange_metadata_candidate")
        for key in candidates:owners[key].add(a)
        ledger[a]={"identity_status":c["status"],"candidates":[{"network":n,"address":x,"source":src}
                      for (n,x),src in sorted(candidates.items())],"identity_verified":False}
    for a,r in ledger.items():
        for c in r["candidates"]:
            key=c["network"],c["address"]
            c["status"]=("shared_address_conflict" if len(owners[key])!=1 else
                 "multiple_same_network_candidates" if sum(z["network"]==key[0] for z in r["candidates"])!=1 else
                 "candidate" if key[0] in ("ethereum","solana","sui") else "adapter_pending")
    return ledger

def ethereum_plan(ledger,t):
    all_rows=sorted((a,c["address"]) for a,r in ledger.items() for c in r["candidates"]
                    if c["network"]=="ethereum" and c["status"]=="candidate")
    if len(all_rows)<=MAX_CONTRACTS:return all_rows
    start=(t//1800*MAX_CONTRACTS)%len(all_rows)
    return (all_rows+all_rows)[start:start+MAX_CONTRACTS]

def collect_eth(ledger,cutoff,client=None,clock=time.time):
    c=client or Client(max_calls=BUDGET);selected=ethereum_plan(ledger,cutoff)
    out={a:{"contract":x,"status":"not_collected"} for a,x in selected}
    raw={"selected":selected,"headers":[],"chunks":[],"decimals":{},"anchor":None}
    def call(method,params):
        if clock()>cutoff+900:raise RuntimeError("Chain deadline")
        return c.call(method,params)
    try:
        if not selected:return raw,{"status":"no_candidates","rows":out,"calls":0}
        if quantity(call("eth_chainId",[]))!=1:raise ValueError("Wrong chain")
        anchor=header(call("eth_getBlockByNumber",["finalized",False]));raw["anchor"]=anchor
        if not cutoff-3600<=anchor["timestamp"]<=cutoff:
            return raw,{"status":"unaligned","rows":out,"calls":c.calls}
        end=anchor["number"];start=end-BLOCKS+1;hs={}
        for n in range(start,end+1):
            h=header(call("eth_getBlockByNumber",[hex(n),False]))
            if h["number"]!=n or n>start and (h["parent"]!=hs[n-1]["hash"] or h["timestamp"]<=hs[n-1]["timestamp"]):
                raise ValueError("Discontinuous header")
            hs[n]=h
        if hs[end]!=anchor:raise ValueError("Anchor mismatch")
        raw["headers"]=list(hs.values())
        valid=[]
        for a,x in selected:
            if c.halted_status is not None:break
            try:
                d=int(fixed_hex(call("eth_call",[{"to":x,"data":"0x313ce567"},hex(end)]),64),16)
                if not 0<=d<=36:raise ValueError("Invalid decimals")
                raw["decimals"][a]=d;valid.append((a,x))
            except (OSError,RuntimeError)+ERRORS:
                out[a]["status"]="decimals_unavailable"
        for i in range(0,len(valid),GROUP):
            batch=valid[i:i+GROUP];addresses=[x for a,x in batch]
            if c.halted_status is not None:break
            try:
                logs=call("eth_getLogs",[{"fromBlock":hex(start),"toBlock":hex(end),"address":addresses,"topics":[TOPIC]}])
                if not isinstance(logs,list):raise ValueError("Invalid logs")
                events=defaultdict(list);seen=set()
                for z in logs:
                    e=parse(z,start,end,hs,addresses);k=e["block"],e["log_index"]
                    if k in seen:raise ValueError("Duplicate event")
                    seen.add(k);events[e["contract"]].append(e)
                raw["chunks"].append({"addresses":addresses,"logs":logs})
                for a,x in batch:
                    ev=events[x];flows=classify(ev,expanded_registry())
                    out[a].update(status="observed_provisional",events=len(ev),decimals=raw["decimals"][a],
                                  tagged_flows=flows,window=[hs[start]["timestamp"],anchor["timestamp"]])
            except (OSError,RuntimeError)+ERRORS:
                for a,x in batch:out[a]["status"]="logs_unavailable"
        if header(call("eth_getBlockByNumber",[hex(end),False]))!=anchor:raise ValueError("Anchor changed")
        return raw,{"status":"partial_tagged_scope","rows":out,"calls":c.calls,"halted":c.halted_status}
    except (OSError,RuntimeError)+ERRORS as e:
        return raw,{"status":"unavailable","rows":{a:{"contract":x,"status":"unavailable"} for a,x in selected},
                    "calls":c.calls,"error":type(e).__name__,"halted":c.halted_status}

def sampled_plan(ledger,network):
    return {a:c["address"] for a,r in ledger.items() for c in r["candidates"]
            if c["network"]==network and c["status"]=="candidate"}

def collect_samples(ledger):
    # Each network uses one shared bounded sample, not one RPC per token.
    from research.multichain_sample import (Client as SampleClient,SOL_URL,SUI_URL,
        SOL_MAX,SUI_MAX,sol_capture,sui_capture,sol_derive,sui_derive)
    raw={};summary={}
    for network,url,budget,capture in (("solana",SOL_URL,SOL_MAX,sol_capture),("sui",SUI_URL,SUI_MAX,sui_capture)):
        assets=sampled_plan(ledger,network)
        if not assets:
            summary[network]={"status":"no_candidates","assets":{},"calls":0};continue
        c=SampleClient(url,budget)
        try:
            s=capture(c);raw[network]=s;now=time.time()
            if network=="solana":
                rows={}
                for a,mint in assets.items():
                    r=sol_derive(s,now,mint)
                    rows[a]={k:v for k,v in r.items() if k not in ("asset","rows")}
                    rows[a]["owner_balance_changes"]=r["rows"]
                summary[network]={"status":"bounded_sample","assets":rows,"calls":c.calls}
            else:
                r=sui_derive(s,now,assets)
                summary[network]={"status":"bounded_sample","calls":c.calls,"quality":r["quality"],
                    "assets":{a:{"coin_type":assets[a],"matched_transactions":r["matched_transactions"][a],
                    "owner_balance_changes":r["rows"][a]} for a in assets}}
        except (OSError,RuntimeError)+ERRORS as e:
            summary[network]={"status":"unavailable","assets":{a:{"status":"unavailable"} for a in assets},
                "calls":c.calls,"error":type(e).__name__,"halted":c.halted}
    return raw,summary
