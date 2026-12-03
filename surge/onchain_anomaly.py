"""Finalized block-window activity diagnostics; no inferred buy/sell pressure."""
from collections import defaultdict
from fractions import Fraction
from statistics import median
from pathlib import Path
import json
from surge.onchain_erc20 import Client,collect,TOKENS,BLOCKS,ZERO,fixed_hex,iso
from surge.wallet_boundary import registry,LARGE_UNITS

BASELINE_WINDOWS=8
WINDOWS=BASELINE_WINDOWS+1
MIN_NONZERO=4
RATIO=3
MIN_TX=3
BUDGET=1200

def describe(values,current):
    """Zero/sparse baseline is unavailable, not an infinite anomaly."""
    if len(values)!=BASELINE_WINDOWS:raise ValueError('Wrong baseline length')
    if any(type(x) is not int or x<0 for x in [*values,current]):
        raise ValueError('Invalid metric')
    nonzero=sum(x>0 for x in values)
    m=median([Fraction(x) for x in values])
    ratio=Fraction(current)/m if m else None
    ready=nonzero>=MIN_NONZERO and m>0
    return {'baseline':list(map(str,values)),'current':str(current),
            'nonzero_baseline_windows':nonzero,
            'median_exact':str(m),'ratio':float(ratio) if ready else None,
            'status':'ready' if ready else 'insufficient_baseline',
            'elevated':ratio>=RATIO if ready else None}

def metrics(events,contract,threshold,labels):
    gross=0;tx_max={};large=set();flows=defaultdict(lambda: {'inbound':0,'outbound':0,'tx':set()})
    for e in events:
        if e['contract']!=contract:continue
        raw=e['amount_raw'];amount=int(raw)
        if not isinstance(raw,str) or raw!=str(amount) or not 0<=amount<2**256:raise ValueError('Invalid amount')
        a,b=e['sender'],e['receiver']
        if not amount or a==ZERO or b==ZERO or a==b:continue
        tx=fixed_hex(e['tx_hash'],64)
        gross+=amount
        tx_max[tx]=max(tx_max.get(tx,0),amount)
        if amount>=threshold:large.add(tx)
        av=labels.get(a);bv=labels.get(b)
        if av==bv:continue
        if av:
            flows[av]['outbound']+=amount;flows[av]['tx'].add(tx)
        if bv:
            flows[bv]['inbound']+=amount;flows[bv]['tx'].add(tx)
    out={'gross_transfer_raw':gross,'unique_transactions':len(tx_max),
         'sum_max_log_per_tx_raw':sum(tx_max.values()),'large_transactions':len(large)}
    for venue in sorted(set(labels.values())):
        f=flows[venue]
        out[venue+'_inbound_raw']=f['inbound']
        out[venue+'_outbound_raw']=f['outbound']
        out[venue+'_boundary_transactions']=len(f['tx'])
    return out

def evaluate(source):
    if source['chain_id']!=1 or source['mode']!='finalized_erc20_research_only':
        raise ValueError('Unexpected source')
    start,end=source['start_block'],source['end_block']
    if end-start+1!=WINDOWS*BLOCKS:raise ValueError('Wrong block span')
    headers=source['headers']
    if [h['number'] for h in headers]!=list(range(start,end+1)):
        raise ValueError('Incomplete block coverage')
    lookup={h['number']:h for h in headers}
    for i,h in enumerate(headers):
        if i and (h['parent']!=headers[i-1]['hash'] or h['timestamp']<=headers[i-1]['timestamp']):
            raise ValueError('Broken header continuity')
    buckets=[[] for _ in range(WINDOWS)];seen=set()
    for e in source['events']:
        n=e['block']
        if (e['chain_id']!=1 or e['contract'] not in TOKENS.values() or n not in lookup
            or e['block_hash']!=lookup[n]['hash'] or e['timestamp']!=lookup[n]['timestamp']):
            raise ValueError('Invalid event coverage')
        key=(e['block_hash'],e['log_index'])
        if key in seen:raise ValueError('Duplicate event')
        seen.add(key)
        buckets[(n-start)//BLOCKS].append(e)
    labels={a:x['exchange'] for a,x in registry().items()}
    result={}
    for symbol,contract in TOKENS.items():
        if source['summary'][symbol]['contract']!=contract or source['summary'][symbol]['decimals']!=18:
            raise ValueError('Unexpected contract metadata')
        rows=[metrics(es,contract,LARGE_UNITS[symbol]*10**18,labels) for es in buckets]
        comparisons={k:describe([r[k] for r in rows[:-1]],rows[-1][k]) for k in rows[-1]}
        # Independent breadth guard: repeated logs in one transaction cannot alone confirm.
        g=comparisons['sum_max_log_per_tx_raw'];c=comparisons['unique_transactions']
        status='insufficient_baseline' if g['elevated'] is None or c['elevated'] is None else 'observed'
        flag=None if status!='observed' else bool(g['elevated'] and c['elevated'] and rows[-1]['unique_transactions']>=MIN_TX)
        result[symbol]={'metrics':comparisons,'activity_status':status,'activity_anomaly':flag,
                        'large_threshold_tokens':LARGE_UNITS[symbol]}
    windows=[]
    for i in range(WINDOWS):
        lo=start+i*BLOCKS;hi=lo+BLOCKS-1
        windows.append({'role':'baseline' if i<BASELINE_WINDOWS else 'evaluation',
                        'start_block':lo,'end_block':hi,'start_utc':iso(lookup[lo]['timestamp']),
                        'end_utc':iso(lookup[hi]['timestamp']),'first_to_last_seconds':lookup[hi]['timestamp']-lookup[lo]['timestamp']})
    return {'mode':'finalized_onchain_activity_research_only','windows':windows,'tokens':result,
            'events':len(seen),'rpc_calls':source['rpc_calls'],'received_at_utc':source['received_at_utc'],
            'registry':registry(),'promotion_allowed':False,
            'limitations':['Eight prior equal-block windows are a short exploratory baseline, not a calibrated long-term norm.',
                           'Equal block counts may span different wall-clock durations.',
                           'Gross logs can repeat movements; max log per transaction is a proxy, not economic volume.',
                           'Unique transaction counts do not identify distinct owners.',
                           'Boundary flows cover only current public tags; unknown counterparties may be internal.',
                           'Sparse or zero medians are unavailable, not zero risk or infinite anomalies.',
                           'Finalized retrospective data, single RPC, no independently verified log completeness or predictive evidence.']}

def main():
    root=Path('onchain-anomaly-output');root.mkdir(exist_ok=False)
    source=collect(Client(max_calls=BUDGET),block_count=WINDOWS*BLOCKS)
    (root/'source.json').write_text(json.dumps(source,allow_nan=False),encoding='utf-8')
    report=evaluate(source)
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('ONCHAIN_ANOMALY '+json.dumps(report,allow_nan=False),flush=True)

if __name__=='__main__':main()
