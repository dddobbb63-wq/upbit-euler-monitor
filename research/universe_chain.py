"""All-listing chain identity discovery and bounded Ethereum event diagnostics.
Reported exchange metadata is provisional; no new trusted identity or order logic.
"""
import re
import json
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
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
EXTRA_EVM={"base":(8453,"https://mainnet.base.org"),"arbitrum":(42161,"https://arb1.arbitrum.io/rpc"),"optimism":(10,"https://mainnet.optimism.io"),"polygon":(137,"https://polygon-rpc.com")}
SUPPORTED={"ethereum","solana","sui",*EXTRA_EVM}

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

def registry(rows,catalog=None):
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
        for n,x in (catalog or {}).get(a,[]):
            x=address(n,x)
            if x and not (n=="ethereum" and c["status"]=="registry_conflict"):
                candidates.setdefault((n,x),"catalog_name_symbol_candidate")
        for key in candidates:owners[key].add(a)
        ledger[a]={"identity_status":c["status"],"candidates":[{"network":n,"address":x,"source":src}
                      for (n,x),src in sorted(candidates.items())],"identity_verified":False}
    for a,r in ledger.items():
        for c in r["candidates"]:
            key=c["network"],c["address"]
            c["status"]=("shared_address_conflict" if len(owners[key])!=1 else
                 "multiple_same_network_candidates" if sum(z["network"]==key[0] for z in r["candidates"])!=1 else
                 "candidate" if key[0] in SUPPORTED else "adapter_pending")
    return ledger

def ethereum_plan(ledger,t,network="ethereum"):
    all_rows=sorted((a,c["address"]) for a,r in ledger.items() for c in r["candidates"]
                    if c["network"]==network and c["status"]=="candidate")
    if len(all_rows)<=MAX_CONTRACTS:return all_rows
    start=(t//1800*MAX_CONTRACTS)%len(all_rows)
    return (all_rows+all_rows)[start:start+MAX_CONTRACTS]

def collect_eth(ledger,cutoff,client=None,clock=time.time,network="ethereum"):
    chain_id=1 if network=="ethereum" else EXTRA_EVM[network][0]
    c=client or (Client(max_calls=BUDGET) if network=="ethereum" else EvmClient(network))
    selected=ethereum_plan(ledger,cutoff,network)
    block_count=BLOCKS if network=="ethereum" else 20
    out={a:{"contract":x,"status":"not_collected"} for a,x in selected}
    raw={"network":network,"chain_id":chain_id,"labels":research_labels() if network=="ethereum" else {},"selected":selected,"headers":[],"chunks":[],"decimals":{},"anchor":None}
    def call(method,params):
        if clock()>cutoff+900:raise RuntimeError("Chain deadline")
        return c.call(method,params)
    try:
        if not selected:return raw,{"status":"no_candidates","rows":out,"calls":0}
        if quantity(call("eth_chainId",[]))!=chain_id:raise ValueError("Wrong chain")
        anchor=header(call("eth_getBlockByNumber",["finalized",False]));raw["anchor"]=anchor
        if anchor["timestamp"]>cutoff:
            # Never treat post-cutoff blocks as pre-cutoff evidence. Search bounded historical headers.
            lo=max(0,anchor["number"]-20000);hi=anchor["number"]
            while lo<hi:
                mid=(lo+hi+1)//2
                b=header(call("eth_getBlockByNumber",[hex(mid),False]))
                if b["number"]!=mid:raise ValueError("Wrong historical block")
                if b["timestamp"]<=cutoff:lo=mid
                else:hi=mid-1
            anchor=header(call("eth_getBlockByNumber",[hex(lo),False]));raw["anchor"]=anchor
        if not cutoff-3600<=anchor["timestamp"]<=cutoff:
            return raw,{"status":"unaligned","rows":out,"calls":c.calls}
        end=anchor["number"];start=end-block_count+1;hs={}
        for n in range(start,end+1):
            h=header(call("eth_getBlockByNumber",[hex(n),False]))
            if h["number"]!=n or n>start and (h["parent"]!=hs[n-1]["hash"] or (h["timestamp"]<hs[n-1]["timestamp"] or network=="ethereum" and h["timestamp"]==hs[n-1]["timestamp"])):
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
                    ev=events[x];flows=classify(ev,research_labels()) if network=="ethereum" else None
                    out[a].update(status="observed_provisional",events=len(ev),decimals=raw["decimals"][a],
                                  tagged_flows=flows,network=network,attribution=attribution(ev,research_labels() if network=="ethereum" else {}),window=[hs[start]["timestamp"],anchor["timestamp"]])
            except (OSError,RuntimeError)+ERRORS:
                for a,x in batch:out[a]["status"]="logs_unavailable"
        if header(call("eth_getBlockByNumber",[hex(end),False]))!=anchor:raise ValueError("Anchor changed")
        return raw,{"status":"partial_tagged_scope" if network=="ethereum" else "unattributed_contract_scope","rows":out,"calls":c.calls,"halted":c.halted_status}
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

class EvmClient:
    def __init__(self,network):
        self.url=EXTRA_EVM[network][1];self.calls=0;self.halted_status=None
    def call(self,method,params):
        if self.halted_status is not None or self.calls>=BUDGET:raise RuntimeError("RPC halted or budget")
        self.calls+=1
        q=Request(self.url,data=json.dumps({"jsonrpc":"2.0","id":self.calls,"method":method,"params":params}).encode(),
                  headers={"Content-Type":"application/json","User-Agent":"SurgeResearch/0.6"})
        try:
            with urlopen(q,timeout=15) as r:raw=r.read(8*1024*1024+1)
            if len(raw)>8*1024*1024:raise ValueError("RPC size")
            d=json.loads(raw)
            if d.get("jsonrpc")!="2.0" or d.get("id")!=self.calls:raise ValueError("RPC identity")
            if "error" in d:
                code=(d["error"] or {}).get("code")
                if code in (403,418,429,451,-32005,-32429):self.halted_status=code
                raise ValueError("RPC error")
            return d["result"]
        except HTTPError as e:
            if e.code in (403,418,429,451):self.halted_status=e.code
            raise
        finally:time.sleep(.25)

def collect_extra(ledger,cutoff):
    def work(n):return collect_eth(ledger,cutoff,network=n)
    with ThreadPoolExecutor(max_workers=len(EXTRA_EVM)) as pool:
        pairs=dict(zip(EXTRA_EVM,pool.map(work,EXTRA_EVM)))
    return {n:p[0] for n,p in pairs.items()},{n:p[1] for n,p in pairs.items()}

def attribution(events,labels):
    # Public tags only. Distinct transaction counts; no inferred ownership expansion.
    from surge.onchain_erc20 import ZERO
    total=set();tagged=set();boundary=set();unattributed=set();counterparties=set()
    for e in events:
        a,b=e["sender"],e["receiver"]
        if a==b or ZERO in (a,b) or not int(e["amount_raw"]):continue
        sig=e["tx_hash"];total.add(sig)
        av,bv=labels.get(a),labels.get(b)
        if av or bv:tagged.add(sig)
        if not av and not bv:unattributed.add(sig)
        if bool(av)!=bool(bv):
            boundary.add(sig);counterparties.add(b if av else a)
    return {"scope":"public_tagged_addresses_only" if labels else "no_chain_specific_labels",
            "label_count":len(labels),"transfer_transactions":len(total),"tagged_transactions":len(tagged),
            "boundary_transactions":len(boundary),"unattributed_transactions":len(unattributed),
            "unknown_counterparties":len(counterparties),
            "tagged_fraction":len(tagged)/len(total) if total and labels else None,
            "exchange_wide_netflow":None}

def research_labels():
    old=expanded_registry()
    additional={
      "0xba826fec90cefdf6706858e5fbafcb27a290fbe0":("upbit","Upbit 2"),
      "0x88d34944cf554e9cccf4a24292d891f620e9c94f":("bithumb","Bithumb 1")}
    if set(old)&set(additional):raise ValueError("Label collision")
    return {**old,**{a:{"chain_id":1,"exchange":v,"label":label,
        "source":"https://etherscan.io/address/"+a,"reviewed_date_kst":"2026-12-05",
        "confidence":"public_third_party_tag","activity_status":"not_verified_currently_active"}
        for a,(v,label) in additional.items()}}
