"""Independent read-only public RPC capability probes; no fallback on restrictions."""
import json
import time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
from surge.onchain_erc20 import quantity,header

NETWORKS={"base":(8453,"https://mainnet.base.org"),
          "arbitrum":(42161,"https://arb1.arbitrum.io/rpc"),
          "optimism":(10,"https://mainnet.optimism.io"),
          "polygon":(137,"https://polygon-rpc.com")}
MAX_CALLS=6
MAX_BODY=2*1024*1024
class Failure(ValueError):
    def __init__(self,kind,code=None):
        super().__init__(kind);self.kind=kind;self.code=code

class ProbeClient:
    def __init__(self,url,request=None,sleep=time.sleep):
        self.url=url;self.request=request or self.http;self.sleep=sleep;self.calls=0;self.halted=False
    def http(self,body):
        q=Request(self.url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","User-Agent":"SurgeResearch/0.7"})
        with urlopen(q,timeout=12) as r:raw=r.read(MAX_BODY+1)
        if len(raw)>MAX_BODY:raise Failure("body_limit")
        return json.loads(raw)
    def call(self,method,params):
        if self.halted:raise Failure("halted")
        if self.calls>=MAX_CALLS:raise Failure("budget")
        self.calls+=1
        try:
            d=self.request({"jsonrpc":"2.0","id":self.calls,"method":method,"params":params})
            if not isinstance(d,dict) or d.get("jsonrpc")!="2.0" or d.get("id")!=self.calls:
                raise Failure("response_identity")
            if "error" in d:
                e=d["error"];code=e.get("code") if isinstance(e,dict) else None
                if code in (403,418,429,451,-32005,-32429):self.halted=True
                raise Failure("rpc_restricted" if self.halted else "rpc_error",code)
            if "result" not in d:raise Failure("missing_result")
            return d["result"]
        except HTTPError as e:
            if e.code in (403,418,429,451):self.halted=True
            raise Failure("http_restricted" if self.halted else "http_error",e.code) from e
        except OSError as e:raise Failure("transport_error") from e
        finally:self.sleep(.25)

def probe(network,client=None,now=time.time):
    chain,url=NETWORKS[network];c=client or ProbeClient(url)
    r={"network":network,"chain_id_expected":chain,"stages":{},"status":"unavailable","promotion_allowed":False}
    def run(name,fn):
        try:
            x=fn();r["stages"][name]={"status":"observed","value":x};return x
        except Failure as e:r["stages"][name]={"status":e.kind,"code":e.code}
        except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError):
            r["stages"][name]={"status":"invalid_response"}
        return None
    ident=run("chain_id",lambda:quantity(c.call("eth_chainId",[])))
    if ident!=chain:
        if ident is not None:r["status"]="wrong_chain"
        return dict(r,calls=c.calls,halted=c.halted)
    latest=run("latest",lambda:header(c.call("eth_getBlockByNumber",["latest",False])))
    finalized=run("finalized",lambda:header(c.call("eth_getBlockByNumber",["finalized",False]))) if not c.halted else None
    if latest is not None and finalized is not None:
        if not 0<=finalized["number"]<=latest["number"] or not finalized["timestamp"]<=latest["timestamp"]<=now()+60:
            r["status"]="invalid_anchor_order"
        else:
            r["finalized_lag_seconds"]=latest["timestamp"]-finalized["timestamp"]
            r["finalized_age_seconds"]=now()-finalized["timestamp"]
            n=finalized["number"]
            exact=run("historical_anchor",lambda:header(c.call("eth_getBlockByNumber",[hex(n),False])))
            if exact==finalized:
                def logs():
                    # Query a single finalized block and the ERC20 Transfer topic. Zero-address
                    # filter is a capability check, not a market coverage claim.
                    z=c.call("eth_getLogs",[{"fromBlock":hex(n),"toBlock":hex(n),
                          "address":"0x"+"0"*40,"topics":["0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"]}])
                    if not isinstance(z,list):raise Failure("invalid_log_shape")
                    return len(z)
                result=run("filtered_logs",logs) if not c.halted else None
                r["status"]="capability_observed" if result is not None else "logs_unavailable"
            elif exact is not None:r["status"]="anchor_mismatch"
    return dict(r,calls=c.calls,halted=c.halted)

def main():
    with ThreadPoolExecutor(max_workers=len(NETWORKS)) as pool:
        rows=dict(zip(NETWORKS,pool.map(probe,NETWORKS)))
    p=Path("rpc-diagnostics-output");p.mkdir(exist_ok=False)
    out={"mode":"rpc_capability_diagnostics_v1","rows":rows,"promotion_allowed":False,
         "limitations":["No retries or alternate provider on restriction.","A successful empty filtered query establishes only API capability, not token coverage.","Public endpoint finality is provider-reported, not independent consensus verification."]}
    (p/"summary.json").write_text(json.dumps(out,allow_nan=False),encoding="utf-8")
    print("RPC_DIAGNOSTICS "+json.dumps(out,allow_nan=False),flush=True)
if __name__=="__main__":main()
