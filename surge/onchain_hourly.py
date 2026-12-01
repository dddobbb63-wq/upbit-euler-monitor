"""Hourly finalized Ethereum research windows verified by two RPC providers."""
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from surge.onchain_flow import Client, block, collect, registry, quantity, stamp, iso, MAX_BLOCKS
from surge.onchain_preflight import token_identity

HOUR=3600

def first_at_or_after(client,head,target):
    if head[2]<target:
        raise ValueError('Finalized head has not reached window end')
    lo,hi=0,head[0]
    while lo<hi:
        mid=(lo+hi)//2
        b=block(client,hex(mid))
        if b[0]!=mid: raise ValueError('Unexpected block number')
        if b[2]<target: lo=mid+1
        else: hi=mid
    b=block(client,hex(lo))
    if b[0]!=lo or b[2]<target:
        raise ValueError('Invalid boundary')
    if lo:
        prior=block(client,hex(lo-1))
        if prior[0]!=lo-1 or prior[2]>=target:
            raise ValueError('Invalid preceding boundary')
    return b

def collect_hour(clients,data,end):
    if len(clients)!=2 or end%HOUR:
        raise ValueError('Two providers and UTC hour boundary required')
    start=end-HOUR
    tokens,wallets=registry(data,start)
    tokens={a:r for a,r in tokens.items() if not r.get('valid_until_utc') or stamp(r['valid_until_utc'])>=end}
    wallets={a:r for a,r in wallets.items() if not r.get('valid_until_utc') or stamp(r['valid_until_utc'])>=end}
    common={'schema_version':'ethereum-hourly-0.1','window_start_utc':iso(start),'window_end_utc':iso(end),
            'status':'insufficient_registry','available_at_utc':iso(datetime.now(timezone.utc).timestamp()),
            'tokens':{},'limitations':['Reviewed wallet subset only; no ownership or completeness proof.',
                'Matching providers do not guarantee independent infrastructure or complete logs.',
                'Window is block timestamp based, not exchange credit time. No live score changes.']}
    if not tokens or not wallets:
        return common
    cfg={'schema_version':1,'chain_id':1,'tokens':list(tokens.values()),'wallets':list(wallets.values())}
    boundaries=[]
    for c in clients:
        if quantity(c.call('eth_chainId',[]))!=1:
            raise ValueError('Wrong chain')
        head=block(c,'finalized')
        boundaries.append((first_at_or_after(c,head,start),first_at_or_after(c,head,end)))
    if boundaries[0]!=boundaries[1]:
        raise ValueError('Provider boundary disagreement')
    left,right=boundaries[0]
    first,last=left[0],right[0]-1
    if not 0<=first<=last or last-first+1>MAX_BLOCKS:
        raise ValueError('Unsupported block window')
    for a,meta in tokens.items():
        values=[token_identity(c,a,hex(last)) for c in clients]
        if values[0]!=values[1] or values[0]['symbol']!=meta['symbol'] or values[0]['decimals']!=meta['decimals']:
            raise ValueError('Token identity disagreement')
    reports=[collect(c,cfg,first,last) for c in clients]
    fields=('start_block','end_block','start_hash','end_hash','start_utc','end_utc','token_count','labeled_address_count','tokens')
    if any(reports[0][k]!=reports[1][k] for k in fields):
        raise ValueError('Provider transfer log disagreement')
    if any(x['status']!='research_only' for x in reports):
        raise ValueError('No verified collection')
    for c in clients:
        if block(c,hex(left[0]))!=left or block(c,hex(right[0]))!=right:
            raise ValueError('Boundary changed during verification')
    common.update({k:reports[0][k] for k in fields})
    common.update(status='research_only',provider_agreement=True,
                  available_at_utc=iso(datetime.now(timezone.utc).timestamp()))
    return common

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        p=Path(tmp)/'report.json'
        p.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
        p.replace(path)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--registry',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('research/onchain_hourly.json'))
    p.add_argument('--end',help='Explicit completed UTC hour; default latest completed hour')
    a=p.parse_args()
    if a.output.resolve()==a.registry.resolve(): p.error('Output must differ from registry')
    now=datetime.now(timezone.utc).timestamp()
    end=stamp(a.end) if a.end else int(now//HOUR)*HOUR
    if end%HOUR or end>now: p.error('End must be a completed UTC hour')
    raw=a.registry.read_bytes()
    data=json.loads(raw)
    urls=[os.environ.get(k) for k in ('ETH_RPC_URL','ETH_RPC_SECONDARY_URL')]
    if not all(urls):
        result={'schema_version':'ethereum-hourly-0.1','status':'rpc_not_configured',
                'window_start_utc':iso(end-HOUR),'window_end_utc':iso(end),'tokens':{},
                'available_at_utc':iso(now)}
    else:
        if urlsplit(urls[0]).hostname==urlsplit(urls[1]).hostname: p.error('Distinct RPC hosts required')
        result=collect_hour([Client(u) for u in urls],data,end)
    result['registry_sha256']=sha256(raw).hexdigest()
    result['explicit_window']=bool(a.end)
    write(a.output,result)
    print(json.dumps({'status':result['status'],'window_end_utc':result['window_end_utc'],'tokens':len(result['tokens'])}))

if __name__=='__main__': main()
