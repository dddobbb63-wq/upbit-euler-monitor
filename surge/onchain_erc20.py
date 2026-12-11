"""Bounded, finalized Ethereum ERC-20 Transfer log research; no wallet attribution."""
import json
import re
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
from datetime import datetime,timezone

RPC='https://ethereum-rpc.publicnode.com'
TOPIC='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
TOKENS={'LINK':'0x514910771af9ca656af840dff83e8264ecf986ca',
        'UNI':'0x1f9840a85d5af5bf1d1762f925bdaddc4201f984',
        'AAVE':'0x7fc66500c84a76ad7e9c93437bfc5ac33e2ddae9'}
BLOCKS=120
CHUNK=30
MAX_CALLS=160
MAX_RESEARCH_BLOCKS=1080
MAX_RESEARCH_CALLS=1200
ZERO='0x'+'0'*40

def iso(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()

def fixed_hex(x,n):
    if not isinstance(x,str) or not re.fullmatch('0x[0-9a-fA-F]{'+str(n)+'}',x):
        raise ValueError('Invalid fixed hex field')
    return x.lower()

def quantity(x):
    if not isinstance(x,str) or not re.fullmatch(r'0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)',x):
        raise ValueError('Invalid RPC quantity')
    return int(x,16)

def address_topic(x):
    s=fixed_hex(x,64)
    if s[2:26]!='0'*24:raise ValueError('Invalid address padding')
    return '0x'+s[26:]

class Client:
    def __init__(self,max_calls=MAX_CALLS):
        if type(max_calls) is not int or not 1<=max_calls<=MAX_RESEARCH_CALLS:
            raise ValueError('Invalid RPC budget')
        self.calls=0
        self.max_calls=max_calls
        self.halted_status=None
    def call(self,method,params):
        if self.halted_status is not None:
            raise RuntimeError('RPC halted after HTTP '+str(self.halted_status))
        if self.calls>=self.max_calls:raise RuntimeError('RPC budget exhausted')
        self.calls+=1
        req=Request(RPC,data=json.dumps({'jsonrpc':'2.0','id':self.calls,'method':method,'params':params}).encode(),
                    headers={'Content-Type':'application/json','User-Agent':'surge-research/9.9'})
        try:
            with urlopen(req,timeout=20) as r:
                body=r.read(8*1024*1024+1)
            if len(body)>8*1024*1024:raise ValueError('RPC body exceeds limit')
            v=json.loads(body)
            if v.get('jsonrpc')!='2.0' or v.get('id')!=self.calls or 'error' in v or 'result' not in v:
                raise ValueError('RPC error or mismatched response')
            return v['result']
        except HTTPError as e:
            if e.code in (403,418,429,451):self.halted_status=e.code
            raise
        finally:time.sleep(.25)

def header(raw):
    return {'number':quantity(raw['number']),'hash':fixed_hex(raw['hash'],64),
            'parent':fixed_hex(raw['parentHash'],64),'timestamp':quantity(raw['timestamp'])}

def parse_log(row,start,end,headers,contracts=None):
    if row.get('removed') is not False:raise ValueError('Removed or unconfirmed log')
    token=fixed_hex(row['address'],40)
    if token not in (TOKENS if contracts is None else contracts).values():raise ValueError('Unexpected token')
    n=quantity(row['blockNumber'])
    if not start<=n<=end or n not in headers:raise ValueError('Out-of-range log')
    block_hash=fixed_hex(row['blockHash'],64)
    if block_hash!=headers[n]['hash']:raise ValueError('Block hash mismatch')
    topics=row['topics']
    if len(topics)!=3 or fixed_hex(topics[0],64)!=TOPIC:raise ValueError('Invalid ERC20 Transfer topics')
    sender,receiver=map(address_topic,topics[1:])
    amount=int(fixed_hex(row['data'],64),16)
    kind='zero_value' if amount==0 else 'mint' if sender==ZERO else 'burn' if receiver==ZERO else 'self' if sender==receiver else 'unattributed_transfer'
    return {'chain_id':1,'contract':token,'block':n,'block_hash':block_hash,'timestamp':headers[n]['timestamp'],
            'tx_hash':fixed_hex(row['transactionHash'],64),'log_index':quantity(row['logIndex']),
            'sender':sender,'receiver':receiver,'amount_raw':str(amount),'kind':kind}

def collect(client,block_count=BLOCKS,contracts=None):
    contracts=TOKENS if contracts is None else contracts
    if (not isinstance(contracts,dict) or not 1<=len(contracts)<=3
        or len(set(contracts.values()))!=len(contracts)
        or any(fixed_hex(a,40)!=a for a in contracts.values())):
        raise ValueError('Invalid bounded contract scope')
    if type(block_count) is not int or not 1<=block_count<=MAX_RESEARCH_BLOCKS:
        raise ValueError('Invalid block count')
    if quantity(client.call('eth_chainId',[]))!=1:raise ValueError('Wrong chain')
    anchor=header(client.call('eth_getBlockByNumber',['finalized',False]))
    end=anchor['number'];start=end-block_count+1
    if start<0:raise ValueError('Invalid finalized range')
    decimals={}
    for symbol,contract in contracts.items():
        raw=client.call('eth_call',[{'to':contract,'data':'0x313ce567'},hex(end)])
        d=int(fixed_hex(raw,64),16)
        if d!=18:raise ValueError('Unexpected token decimals')
        decimals[symbol]=d
    headers={}
    for n in range(start,end+1):
        b=header(client.call('eth_getBlockByNumber',[hex(n),False]))
        if b['number']!=n or (n>start and (b['parent']!=headers[n-1]['hash'] or b['timestamp']<=headers[n-1]['timestamp'])):
            raise ValueError('Discontinuous header chain')
        headers[n]=b
    if headers[end]!=anchor:raise ValueError('Finalized anchor changed')
    events=[];seen=set()
    for lo in range(start,end+1,CHUNK):
        hi=min(end,lo+CHUNK-1)
        raw=client.call('eth_getLogs',[{'fromBlock':hex(lo),'toBlock':hex(hi),
                        'address':list(contracts.values()),'topics':[TOPIC]}])
        if not isinstance(raw,list):raise ValueError('Invalid logs response')
        for row in raw:
            event=parse_log(row,lo,hi,headers,contracts)
            key=(event['block_hash'],event['log_index'])
            if key in seen:raise ValueError('Duplicate log')
            seen.add(key);events.append(event)
    if header(client.call('eth_getBlockByNumber',[hex(end),False]))!=anchor:
        raise ValueError('Anchor changed during collection')
    events.sort(key=lambda e:(e['block'],e['log_index']))
    summary={}
    for symbol,contract in contracts.items():
        rows=[e for e in events if e['contract']==contract]
        counts={};amounts={}
        for e in rows:
            k=e['kind'];counts[k]=counts.get(k,0)+1
            amounts[k]=amounts.get(k,0)+int(e['amount_raw'])
        summary[symbol]={'contract':contract,'decimals':decimals[symbol],
                         'counts':counts,'gross_amount_raw_by_kind':{k:str(v) for k,v in amounts.items()},
                         'exchange_netflow':None}
    return {'mode':'finalized_erc20_research_only','chain_id':1,'source':RPC,
            'start_block':start,'end_block':end,'start_utc':iso(headers[start]['timestamp']),
            'end_utc':iso(anchor['timestamp']),'received_at_utc':iso(time.time()),'rpc_calls':client.calls,
            'headers':list(headers.values()),'events':events,'summary':summary,'promotion_allowed':False,
            'limitations':['One public RPC; canonical header consistency does not prove log completeness.',
                           'Finalized historical blocks only; no pending events or original arrival times.',
                           'Gross transfer amounts include repeated movements; not net capital flows.',
                           'No exchange wallet labels, whale identification or price conversion.',
                           'At most three explicitly supplied Ethereum contracts; other networks and bridged assets excluded.']}

def main():
    root=Path('onchain-output');root.mkdir(exist_ok=False)
    result=collect(Client())
    (root/'snapshot.json').write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    print('ONCHAIN_SUMMARY '+json.dumps({k:v for k,v in result.items() if k not in ('headers','events')},allow_nan=False),flush=True)

if __name__=='__main__':main()
