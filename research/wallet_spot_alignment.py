"""Matched finalized tagged-wallet and spot evidence, not a directional signal."""
import json
import time
from pathlib import Path
from collections import defaultdict
from surge.onchain_erc20 import Client,collect,TOKENS,BLOCKS,fixed_hex,ZERO,MAX_CALLS
from surge.wallet_boundary import summarize,registry
from surge.integrated_shadow import timestamp,digest,MAX_CHAIN_AGE,MAX_CHAIN_RECEIPT_AGE
from research.coinbase_forward import capture,predict,ASSETS
from surge.cross_venue import STEP

ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)
DOMESTIC=("upbit","bithumb")

def validate_chain(s,cutoff,now):
    if s["chain_id"]!=1 or s["mode"]!="finalized_erc20_research_only":
        raise ValueError("Unexpected chain")
    start,end=s["start_block"],s["end_block"]
    if type(start) is not int or type(end) is not int or start<0 or end-start+1!=BLOCKS:
        raise ValueError("Invalid span")
    hs=s["headers"]
    if [h["number"] for h in hs]!=list(range(start,end+1)):
        raise ValueError("Incomplete headers")
    for i,h in enumerate(hs):
        fixed_hex(h["hash"],64);fixed_hex(h["parent"],64)
        if type(h["timestamp"]) is not int or (i and (h["parent"]!=hs[i-1]["hash"] or h["timestamp"]<=hs[i-1]["timestamp"])):
            raise ValueError("Invalid header chronology")
    left,right,received=map(timestamp,(s["start_utc"],s["end_utc"],s["received_at_utc"]))
    if left!=hs[0]["timestamp"] or right!=hs[-1]["timestamp"] or not right<=received<=now:
        raise ValueError("Invalid receipt chronology")
    if type(s["rpc_calls"]) is not int or not 1<=s["rpc_calls"]<=MAX_CALLS:
        raise ValueError("Invalid budget")
    seen=set()
    for e in s["events"]:
        n=e["block"];idx=e["log_index"]
        if type(n) is not int or not start<=n<=end or type(idx) is not int or idx<0:
            raise ValueError("Invalid event location")
        h=hs[n-start]
        if e["timestamp"]!=h["timestamp"] or e["block_hash"]!=h["hash"]:
            raise ValueError("Event/header mismatch")
        key=(n,idx)
        if key in seen:raise ValueError("Duplicate event")
        seen.add(key)
        fixed_hex(e["tx_hash"],64)
    if right>cutoff:return "chain_window_after_spot_cutoff"
    if cutoff-right>MAX_CHAIN_AGE or now-received>MAX_CHAIN_RECEIPT_AGE:
        return "stale_chain"
    return "aligned"

def wallet_metrics(s,token):
    labels={a:v["exchange"] for a,v in registry().items()}
    tx=defaultdict(lambda:defaultdict(lambda:[0,0]))
    for e in s["events"]:
        if e["contract"]!=TOKENS[token]:continue
        a,b=e["sender"],e["receiver"];q=int(e["amount_raw"])
        if not q or a==b or ZERO in (a,b):continue
        av,bv=labels.get(a),labels.get(b)
        # Known interexchange movements are not unknown-counterparty activity.
        if av and bv:continue
        if bv in DOMESTIC:tx[bv][e["tx_hash"]][0]+=q
        if av in DOMESTIC:tx[av][e["tx_hash"]][1]+=q
    out={}
    for v in DOMESTIC:
        if v not in labels.values():
            out[v]={"status":"no_labels"};continue
        amounts=list(tx[v].values())
        inbound=sum(a for a,b in amounts);outbound=sum(b for a,b in amounts)
        def share(i,total):
            return max((r[i] for r in amounts),default=0)/total if total else None
        out[v]={"status":"partial_tagged_scope",
                "unknown_counterparty_in_raw":str(inbound),"unknown_counterparty_out_raw":str(outbound),
                "unknown_counterparty_net_raw":str(inbound-outbound),
                "unique_boundary_transactions":len(amounts),
                "largest_inbound_tx_share":share(0,inbound),"largest_outbound_tx_share":share(1,outbound)}
    return out

def assemble(chain,spot,now,chain_error=None):
    p=predict(spot,now);t=p["cutoff"]
    status="unavailable";boundary=None
    if chain is not None:
        status=validate_chain(chain,t,now)
        if status=="aligned":boundary=summarize(chain)
    rows={}
    for a in ASSETS:
        r=p["rows"][a]
        row={"spot":r,"chain_status":"unmapped" if a not in TOKENS else status,
             "wallet_metrics":None,"tagged_boundary":None,"directional_score":None}
        if a in TOKENS and boundary is not None:
            if r["states"]["upbit"] not in ("ready","insufficient"):
                row["chain_status"]="domestic_mapping_or_data_unconfirmed"
            else:
                row["wallet_metrics"]=wallet_metrics(chain,a)
                row["tagged_boundary"]=boundary["tokens"][a]["flows"]
        rows[a]=row
    return {"mode":"wallet_spot_alignment_diagnostic","cutoff":t,"generated_at":now,
            "spot_status":p["status"],"chain_status":status,"chain_error":chain_error,
            "source_sha256":{"spot":digest(spot),"chain":digest(chain) if chain is not None else None},
            "registry_sha256":boundary["registry_sha256"] if boundary is not None else None,
            "chain_window":boundary["source_window"] if boundary is not None else None,
            "rows":rows,"promotion_allowed":False,
            "limitations":["Finalized chain data precedes spot cutoff, but receipt may be later and must precede assembly.",
                "Only LINK and AAVE overlap the fixed Coinbase pilot; Ethereum contracts only.",
                "Partial public tags, unknown counterparties can be internal, not deposits or withdrawals.",
                "Per-transaction gross log concentration is not owner concentration or economic net volume.",
                "No causal lead, prospective outcome, live score or trading claim."]}

def main():
    root=Path("wallet-spot-output");root.mkdir(exist_ok=False)
    chain=None;error=None
    try:
        chain=collect(Client())
    except (OSError,RuntimeError)+ERRORS as e:
        error=type(e).__name__
    spot=capture();now=time.time()
    for name,obj in (("chain",chain),("spot",spot)):
        (root/(name+".json")).write_text(json.dumps(obj,allow_nan=False),encoding="utf-8")
    r=assemble(chain,spot,now,error)
    (root/"summary.json").write_text(json.dumps(r,allow_nan=False),encoding="utf-8")
    print("WALLET_SPOT "+json.dumps(r,allow_nan=False),flush=True)

if __name__=="__main__":main()
