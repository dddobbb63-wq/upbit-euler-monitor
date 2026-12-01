"""Bounded, read-only Ethereum ERC-20 flow research for reviewed address sets."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

TRANSFER='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
ZERO='0x'+'0'*40
MAX_BLOCKS=400
MAX_LOGS=5000

def hexfield(x,size):
    if not isinstance(x,str) or not re.fullmatch(r'0x[0-9a-fA-F]{'+str(size*2)+r'}',x):
        raise ValueError('Invalid hex field')
    return x.lower()

def address(x):
    return hexfield(x,20)

def quantity(x):
    if not isinstance(x,str) or not re.fullmatch(r'0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)',x):
        raise ValueError('Invalid RPC quantity')
    return int(x,16)

def stamp(x):
    d=datetime.fromisoformat(x)
    if d.tzinfo is None: raise ValueError('Timezone required')
    return d.timestamp()

def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()

def registry(data,start_time):
    if data.get('chain_id')!=1 or data.get('schema_version')!=1:
        raise ValueError('Only Ethereum mainnet registry v1 supported')
    tokens,wallets={},{}
    for name,limit,output in [('tokens',20,tokens),('wallets',100,wallets)]:
        rows=data[name]
        if not isinstance(rows,list) or len(rows)>limit: raise ValueError('Registry size limit')
        seen=set()
        for row in rows:
            a=address(row['address'])
            if a==ZERO or a in seen: raise ValueError('Duplicate or zero registry address')
            seen.add(a)
            if row.get('review_status')!='approved': continue
            if not isinstance(row.get('source'),str) or not row['source'].startswith('https://'):
                raise ValueError('Approved registry row needs source URL')
            if not isinstance(row.get('reviewer'),str) or not row['reviewer'].strip():
                raise ValueError('Approved registry row needs reviewer')
            if stamp(row['verified_at_utc'])>start_time: continue
            if row.get('valid_until_utc') is not None and stamp(row['valid_until_utc'])<=start_time: continue
            if name=='tokens':
                if type(row['decimals']) is not int or not 0<=row['decimals']<=36 or not row.get('symbol'):
                    raise ValueError('Invalid token identity')
            else:
                if row.get('kind') not in ('exchange','treasury','large_holder') or not row.get('entity'):
                    raise ValueError('Invalid wallet label')
            output[a]=row
    return tokens,wallets

class Client:
    def __init__(self,url):
        p=urlsplit(url)
        if p.scheme!='https' or not p.hostname or p.username or p.password:
            raise ValueError('Use a configured HTTPS RPC URL')
        self.url=url
        self.id=0
    def call(self,method,params):
        self.id+=1
        data=json.dumps({'jsonrpc':'2.0','id':self.id,'method':method,'params':params}).encode()
        try:
            with urlopen(Request(self.url,data=data,headers={'Content-Type':'application/json'}),timeout=20) as r:
                raw=r.read(32*1024*1024+1)
            if len(raw)>32*1024*1024: raise ValueError('Response too large')
            result=json.loads(raw)
        except (OSError,ValueError) as exc:
            raise RuntimeError('RPC transport or response failure') from None
        if result.get('id')!=self.id or result.get('jsonrpc')!='2.0' or 'error' in result or 'result' not in result:
            raise RuntimeError('RPC rejected request')
        return result['result']

def block(client,tag):
    row=client.call('eth_getBlockByNumber',[tag,False])
    if not row: raise ValueError('Block unavailable')
    return quantity(row['number']),hexfield(row['hash'],32),quantity(row['timestamp'])

def topic(a):
    return '0x'+'0'*24+a[2:]

def decode_log(row,token,start,end,wallets):
    if address(row['address'])!=token or row.get('removed') is not False:
        raise ValueError('Unexpected or removed log')
    topics=row['topics']
    if len(topics)!=3 or hexfield(topics[0],32)!=TRANSFER:
        raise ValueError('Not a standard ERC-20 Transfer')
    parties=[]
    for t in topics[1:]:
        t=hexfield(t,32)
        if t[2:26]!='0'*24: raise ValueError('Invalid indexed address')
        parties.append(address('0x'+t[26:]))
    sender,receiver=parties
    n=quantity(row['blockNumber'])
    if not start<=n<=end or not ({sender,receiver}&wallets.keys()):
        raise ValueError('Log outside requested scope')
    return (hexfield(row['transactionHash'],32),quantity(row['logIndex'])),(
        n,hexfield(row['blockHash'],32),sender,receiver,int(hexfield(row['data'],32),16))

def summarize(events,wallets):
    flows=defaultdict(lambda:defaultdict(int))
    for n,b,s,r,value in events:
        if value==0: continue
        a,b=wallets.get(s),wallets.get(r)
        aa=(a['kind'],a['entity']) if a else None
        bb=(b['kind'],b['entity']) if b else None
        if s==ZERO:
            if bb: flows[bb]['mint_to_labeled']+=value
        elif r==ZERO:
            if aa: flows[aa]['burn_from_labeled']+=value
        elif aa and aa==bb:
            flows[aa]['internal']+=value
        else:
            if aa: flows[aa]['out_to_other_labeled' if bb else 'out_to_unlabeled']+=value
            if bb: flows[bb]['in_from_other_labeled' if aa else 'in_from_unlabeled']+=value
    result=[]
    for kind,entity in sorted({(r['kind'],r['entity']) for r in wallets.values()}):
        d=flows[kind,entity]
        result.append({'kind':kind,'entity':entity,**{k:str(d[k]) for k in (
            'in_from_unlabeled','out_to_unlabeled','in_from_other_labeled','out_to_other_labeled',
            'internal','mint_to_labeled','burn_from_labeled')},
            'net_external_raw':str(d['in_from_unlabeled']+d['in_from_other_labeled']-
                                   d['out_to_unlabeled']-d['out_to_other_labeled'])})
    return result

def collect(client,data,start,end):
    if not (0<=start<=end and end-start+1<=MAX_BLOCKS):
        raise ValueError('Block window exceeds bounded range')
    if quantity(client.call('eth_chainId',[]))!=1: raise ValueError('Wrong chain')
    finalized=block(client,'finalized')
    if end>finalized[0]: raise ValueError('Window is not finalized')
    left,right=block(client,hex(start)),block(client,hex(end))
    if left[0]!=start or right[0]!=end or left[2]>right[2]:
        raise ValueError('Invalid boundary blocks')
    # Require labels to cover the whole window; late-expiring labels excluded.
    tokens,wallets=registry(data,left[2])
    wallets={a:r for a,r in wallets.items() if not r.get('valid_until_utc') or stamp(r['valid_until_utc'])>right[2]}
    tokens={a:r for a,r in tokens.items() if not r.get('valid_until_utc') or stamp(r['valid_until_utc'])>right[2]}
    results={}
    for token,meta in tokens.items():
        if not wallets: break
        seen={}
        watched=[topic(a) for a in wallets]
        base={'address':token,'fromBlock':hex(start),'toBlock':hex(end)}
        for topics in ([TRANSFER,watched],[TRANSFER,None,watched]):
            rows=client.call('eth_getLogs',[dict(base,topics=topics)])
            if not isinstance(rows,list) or len(rows)>=MAX_LOGS:
                raise ValueError('Log result limit; use smaller block window')
            for row in rows:
                key,event=decode_log(row,token,start,end,wallets)
                if key in seen and seen[key]!=event: raise ValueError('Conflicting duplicate log')
                seen[key]=event
        results[token]={'symbol':meta['symbol'],'decimals':meta['decimals'],
                        'event_count':len(seen),
                        'logs_sha256':sha256(json.dumps(sorted(seen.items()),separators=(',',':')).encode()).hexdigest(),
                        'flows_raw':summarize(seen.values(),wallets)}
    if block(client,hex(start))!=left or block(client,hex(end))!=right:
        raise ValueError('Boundary changed during collection')
    return {'schema_version':'ethereum-flow-0.1','status':'research_only' if results else 'insufficient_registry',
            'chain_id':1,'start_block':start,'end_block':end,'start_hash':left[1],'end_hash':right[1],
            'start_utc':iso(left[2]),'end_utc':iso(right[2]),'finalized_head':finalized[0],
            'available_at_utc':iso(datetime.now(timezone.utc).timestamp()),
            'token_count':len(results),'labeled_address_count':len(wallets),'tokens':results,
            'limitations':['Approved means locally reviewed registry entry, not independently proven ownership.',
                'Only watched ERC-20 Transfer logs; no native ETH, internal calls, balance snapshots or total supply claims.',
                'Provider responses trusted; successful calls do not cryptographically prove log completeness.',
                'Unlabeled counterparties may belong to the same entity. Net flow is limited to reviewed addresses.',
                'Raw integer token units; no USD valuation or buy/sell inference.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--registry',type=Path,required=True)
    p.add_argument('--start-block',type=int,required=True)
    p.add_argument('--end-block',type=int,required=True)
    p.add_argument('--output',type=Path,default=Path('research/onchain_flow.json'))
    a=p.parse_args()
    if a.registry.resolve()==a.output.resolve(): p.error('Output must differ from registry')
    raw=a.registry.read_bytes()
    data=collect(Client(os.environ['ETH_RPC_URL']),json.loads(raw),a.start_block,a.end_block)
    data['registry_sha256']=sha256(raw).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as temp:
        path=Path(temp)/'report.json'
        path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
        path.replace(a.output)
    print(json.dumps({'status':data['status'],'tokens':data['token_count'],'wallets':data['labeled_address_count']}))

if __name__=='__main__':
    main()
