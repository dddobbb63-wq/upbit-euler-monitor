"""Bounded finalized Solana block and Sui GraphQL balance-change samples.

No exchange attribution, transfer-volume inference, scoring, or production changes.
"""
import json
import re
import time
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from urllib.request import Request,urlopen
from urllib.error import HTTPError

SOL_URL="https://api.mainnet-beta.solana.com"
SUI_URL="https://graphql.mainnet.sui.io/graphql"
ORCA="orcaEKTdK7LKz57vaAYr9QeNsVEPfiu6QeMU1kektZE"
SUI_TYPES={"SUI":"0x2::sui::SUI",
           "HAEDAL":"0x3a304c7feba2d819ea57c3542d68439ca2c386ba02159c740f7b406e592c62ea::haedal::HAEDAL"}
SOURCES={"ORCA":"https://solscan.io/token/"+ORCA,
         "HAEDAL":"https://haedal-protocol.gitbook.io/haedal-protocol-docs/tokenomics/haedal"}
SOL_MAX=4
SUI_MAX=1
MAX_BODY=24*1024*1024
SUI_QUERY="""query {
  checkpoint { sequenceNumber timestamp digest }
  transactions(last: 20) {
    pageInfo { hasPreviousPage }
    nodes { digest effects { status timestamp checkpoint { sequenceNumber }
      balanceChanges(first: 50) { pageInfo { hasNextPage } nodes {
        owner { address } coinType { repr } amount
      } }
    } }
  }
}"""
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

class Client:
    def __init__(self,url,limit,request=None):
        self.url=url;self.limit=limit;self.calls=0;self.halted=None
        self.request=request or self.http
    def http(self,body):
        q=Request(self.url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","User-Agent":"SurgeResearch/0.4"})
        with urlopen(q,timeout=25) as r:raw=r.read(MAX_BODY+1)
        if len(raw)>MAX_BODY:raise ValueError("Response exceeds byte cap")
        return json.loads(raw)
    def call(self,body):
        if self.halted is not None or self.calls>=self.limit:raise RuntimeError("Halted or budget exhausted")
        self.calls+=1
        try:return self.request(body)
        except HTTPError as e:
            if e.code in (403,418,429,451):self.halted=e.code
            raise
        finally:time.sleep(.3)
    def rpc(self,method,params):
        ident=self.calls+1
        r=self.call({"jsonrpc":"2.0","id":ident,"method":method,"params":params})
        if r.get("id")!=ident or r.get("jsonrpc")!="2.0":raise ValueError("RPC response mismatch: "+method)
        if "error" in r:
            e=r["error"];code=e.get("code") if isinstance(e,dict) else None
            if code in (403,418,429,451,-32429):self.halted=code
            raise ValueError("RPC "+method+" code="+str(code)+" "+str(e.get("message","") if isinstance(e,dict) else "")[:140])
        if "result" not in r:raise ValueError("RPC missing result: "+method)
        return r["result"]

def unsigned(x):
    if not isinstance(x,str) or not re.fullmatch(r"0|[1-9][0-9]*",x) or len(x)>39:raise ValueError("Invalid unsigned amount")
    n=int(x)
    if n>=2**128:raise ValueError("Amount out of range")
    return n

def signed(x):
    if not isinstance(x,str) or not re.fullmatch(r"0|-?[1-9][0-9]*",x) or len(x)>40:raise ValueError("Invalid signed amount")
    n=int(x)
    if not -2**127<=n<2**127:raise ValueError("Amount out of range")
    return n

def sol_key(x):
    if not isinstance(x,str) or not re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}",x):raise ValueError("Invalid public key")
    return x

def sol_capture(c):
    slot=c.rpc("getSlot",[{"commitment":"finalized"}])
    if type(slot) is not int or slot<40:raise ValueError("Invalid slot")
    slots=c.rpc("getBlocks",[slot-39,slot-32,{"commitment":"finalized"}])
    if not isinstance(slots,list) or not slots or slots!=sorted(set(slots)) or any(type(n) is not int or not slot-39<=n<=slot-32 for n in slots):
        raise ValueError("Invalid finalized slots")
    selected=slots[-2:]
    blocks=[]
    for n in selected:
        b=c.rpc("getBlock",[n,{"commitment":"finalized","encoding":"json","transactionDetails":"full","rewards":False,"maxSupportedTransactionVersion":1}])
        if b is None:raise ValueError("Missing finalized block")
        blocks.append({"slot":n,"block":b})
    return {"finalized_slot":slot,"slots":slots,"blocks":blocks,"received_at":time.time(),"calls":c.calls}

def token_balances(rows,mint=ORCA):
    if not isinstance(rows,list):raise ValueError("Missing token balance metadata")
    out={};seen=set()
    for r in rows:
        if r["mint"]!=mint:continue
        i=r["accountIndex"]
        if type(i) is not int or i<0 or i in seen:raise ValueError("Duplicate account")
        seen.add(i);owner=sol_key(r["owner"])
        q=r["uiTokenAmount"]
        d=q["decimals"]
        if type(d) is not int or not 0<=d<=18:raise ValueError("Invalid decimals")
        out[i]=(owner,unsigned(q["amount"]),d)
    return out

def sol_changes(tx,mint=ORCA):
    if type(tx.get("version","legacy")) is bool or tx.get("version","legacy") not in ("legacy",0,1):raise ValueError("Unsupported transaction version")
    m=tx["meta"]
    if not isinstance(m,dict) or "err" not in m or m["err"] is not None:return None
    if m.get("preTokenBalances") is None or m.get("postTokenBalances") is None:return None
    before=token_balances(m["preTokenBalances"],mint);after=token_balances(m["postTokenBalances"],mint)
    decimals={r[2] for r in list(before.values())+list(after.values())}
    if len(decimals)>1:raise ValueError("Inconsistent decimals")
    # Owner-level net changes within one transaction, not transfers between owners.
    by=defaultdict(int)
    for owner,q,_ in before.values():by[owner]-=q
    for owner,q,_ in after.values():by[owner]+=q
    return {k:v for k,v in by.items() if v}

def sol_derive(s,now,mint=ORCA):
    if not 0<s["calls"]<=SOL_MAX or not s["received_at"]<=now or now-s["received_at"]>900:
        raise ValueError("Invalid Solana receipt")
    slots=s["slots"];anchor=s["finalized_slot"]
    if slots!=sorted(set(slots)) or not slots or any(type(x) is not int or not anchor-39<=x<=anchor-32 for x in slots):
        raise ValueError("Invalid slot range")
    if [x["slot"] for x in s["blocks"]]!=slots[-2:]:raise ValueError("Unexpected sample")
    rows=[];seen=set();total=0;times=[]
    quality=dict(failed=0,missing_metadata=0,invalid_metadata=0,complete=0)
    for x in s["blocks"]:
        b=x["block"];stamp=b["blockTime"]
        if type(stamp) is not int or not now-900<=stamp<=s["received_at"]:raise ValueError("Invalid block time")
        sol_key(b["blockhash"]);times.append(stamp)
        for tx in b["transactions"]:
            total+=1;sig=tx["transaction"]["signatures"][0]
            if not isinstance(sig,str) or not re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{64,88}",sig) or sig in seen:raise ValueError("Invalid signature")
            seen.add(sig)
            m=tx.get("meta")
            if not isinstance(m,dict) or "err" not in m:
                quality["missing_metadata"]+=1;continue
            if m["err"] is not None:
                quality["failed"]+=1;continue
            try:changes=sol_changes(tx,mint)
            except ERRORS:
                quality["invalid_metadata"]+=1;continue
            if changes is None:
                quality["missing_metadata"]+=1;continue
            quality["complete"]+=1
            if changes:rows.append({"signature":sig,"slot":x["slot"],"time":stamp,"owner_net_raw":{a:str(v) for a,v in changes.items()}})
    return {"status":"sample_observed","asset":"ORCA" if mint==ORCA else None,"mint":mint,"sample_offset_slots":32,"sampled_blocks":len(s["blocks"]),
            "transactions":total,"missing_or_failed_metadata":total-quality["complete"],"matched_transactions":len(rows),
            "quality":quality,"complete_sample_fraction":quality["complete"]/total if total else None,
            "sampled_slots":[x["slot"] for x in s["blocks"]],
            "complete_without_match":quality["complete"]-len(rows),
            "window":[min(times),max(times)],"rows":rows,"calls":s["calls"],
            "exchange_netflow":None,"promotion_allowed":False}

def coin_type(x):
    if not isinstance(x,str):raise ValueError("Invalid coin type")
    p=x.split("::")
    if len(p)!=3 or not re.fullmatch(r"0x[0-9a-fA-F]{1,64}",p[0]) or any(not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*",v) for v in p[1:]):
        return None
    return hex(int(p[0],16))+"::"+p[1]+"::"+p[2]

def sui_capture(c):
    raw=c.call({"query":SUI_QUERY})
    if raw.get("errors") or not isinstance(raw.get("data"),dict):raise ValueError("GraphQL error")
    return {"data":raw["data"],"received_at":time.time(),"calls":c.calls}

def stamp(x):
    if not isinstance(x,str):raise ValueError("Invalid timestamp")
    d=datetime.fromisoformat(x.replace("Z","+00:00"))
    if d.tzinfo is None:raise ValueError("Missing timezone")
    return d.timestamp()

def sui_derive(s,now,types_map=None):
    types_map=SUI_TYPES if types_map is None else types_map
    if s["calls"]!=SUI_MAX or not s["received_at"]<=now or now-s["received_at"]>900:raise ValueError("Invalid Sui receipt")
    d=s["data"];cp=d["checkpoint"];end=stamp(cp["timestamp"]);seq=int(cp["sequenceNumber"])
    if seq<0 or not now-900<=end<=s["received_at"]:raise ValueError("Invalid checkpoint")
    conn=d["transactions"];nodes=conn["nodes"]
    if not isinstance(nodes,list) or not 0<len(nodes)<=20:raise ValueError("Invalid sample size")
    seen=set();rows={a:[] for a in types_map};types={coin_type(v):a for a,v in types_map.items()}
    if None in types or len(types)!=len(types_map):raise ValueError("Invalid or duplicate coin types")
    quality=dict(failed=0,missing_metadata=0,truncated=0,invalid_metadata=0,complete=0)
    times=[]
    for tx in nodes:
        sig=tx["digest"]
        if not isinstance(sig,str) or not sig or sig in seen:raise ValueError("Duplicate digest")
        seen.add(sig);e=tx.get("effects")
        if not isinstance(e,dict) or e.get("status") not in ("SUCCESS","FAILURE"):
            quality["missing_metadata"]+=1;continue
        if e["status"]=="FAILURE":quality["failed"]+=1;continue
        ts=stamp(e["timestamp"]);n=int(e["checkpoint"]["sequenceNumber"])
        if not now-900<=ts<=end or not 0<=n<=seq:raise ValueError("Transaction beyond checkpoint")
        b=e.get("balanceChanges")
        if not isinstance(b,dict) or not isinstance(b.get("pageInfo"),dict) or not isinstance(b.get("nodes"),list):
            quality["missing_metadata"]+=1;continue
        more=b["pageInfo"].get("hasNextPage")
        if more is True:quality["truncated"]+=1;continue
        if more is not False:quality["missing_metadata"]+=1;continue
        if len(b["nodes"])>50:raise ValueError("Oversize balance changes")
        by=defaultdict(int)
        try:
            for z in b["nodes"]:
                a=types.get(coin_type(z["coinType"]["repr"]))
                if a is None:continue
                owner=z["owner"]["address"]
                if not re.fullmatch(r"0x[0-9a-fA-F]{1,64}",owner):raise ValueError("Invalid owner")
                by[(a,hex(int(owner,16)))]+=signed(z["amount"])
        except ERRORS:quality["invalid_metadata"]+=1;continue
        quality["complete"]+=1;times.append(ts)
        for a in rows:
            changes={owner:str(v) for (asset,owner),v in by.items() if asset==a and v}
            if changes:rows[a].append({"digest":sig,"checkpoint":n,"time":ts,"owner_net_raw":changes})
    return {"status":"sample_observed","checkpoint":seq,"sampled_transactions":len(nodes),
            "missing_truncated_or_failed":len(nodes)-quality["complete"],"matched_transactions":{a:len(v) for a,v in rows.items()},
            "quality":quality,"complete_sample_fraction":quality["complete"]/len(nodes),
            "complete_without_match":{a:quality["complete"]-len(v) for a,v in rows.items()},
            "complete_window":[min(times),max(times)] if times else None,
            "rows":rows,"calls":s["calls"],"exchange_netflow":None,"promotion_allowed":False}

def run():
    out={};raw={}
    for name,url,limit,capture,derive in (("solana",SOL_URL,SOL_MAX,sol_capture,sol_derive),("sui",SUI_URL,SUI_MAX,sui_capture,sui_derive)):
        c=Client(url,limit)
        try:
            raw[name]=capture(c);out[name]=derive(raw[name],time.time())
        except (OSError,RuntimeError)+ERRORS as e:
            out[name]={"status":"unavailable","error":type(e).__name__,"detail":str(e)[:180],
                       "http_status":e.code if isinstance(e,HTTPError) else None,"calls":c.calls,"halted":c.halted}
    return raw,{"mode":"multichain_balance_sample_v2","sources":SOURCES,"chains":out,"promotion_allowed":False,
                "limitations":["Bounded recent samples, not complete token history or market coverage.",
                 "Net balance changes can include fees, staking, mint/burn, swaps and account ownership changes.",
                 "No exchange labels, no cross-chain aggregation, no predictive claim.",
                 "Zero observed matches in a sample is not zero network activity.",
                 "Complete means parseable sampled metadata, not complete chain history."]}

def main():
    root=Path("multichain-output");root.mkdir(exist_ok=False)
    s,r=run()
    for n,v in (("snapshot",s),("summary",r)):
        (root/(n+".json")).write_text(json.dumps(v,allow_nan=False),encoding="utf-8")
    print("MULTICHAIN_SAMPLE "+json.dumps({**r,"chains":{k:{a:b for a,b in v.items() if a!="rows"} for k,v in r["chains"].items()}},allow_nan=False),flush=True)
if __name__=="__main__":main()
