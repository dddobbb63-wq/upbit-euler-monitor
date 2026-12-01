"""Independent RPC preflight for registry candidates; never approves ownership."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit
from tempfile import TemporaryDirectory

from surge.onchain_flow import Client, address, block, quantity, hexfield, iso

DECIMALS='0x313ce567'
SYMBOL='0x95d89b41'

def abi_symbol(x):
    if not isinstance(x,str) or not x.startswith('0x') or len(x)>1026:
        raise ValueError('Invalid symbol response')
    raw=bytes.fromhex(x[2:])
    if len(raw)==32:
        b=raw.rstrip(b'\x00')
    else:
        if len(raw)<64 or int.from_bytes(raw[:32],'big')!=32:
            raise ValueError('Invalid ABI string offset')
        n=int.from_bytes(raw[32:64],'big')
        if not 1<=n<=64 or len(raw)!=64+((n+31)//32)*32 or any(raw[64+n:]):
            raise ValueError('Invalid ABI string length or padding')
        b=raw[64:64+n]
    s=b.decode('utf-8')
    if not s or any(not c.isprintable() for c in s):
        raise ValueError('Invalid symbol')
    return s

def token_identity(client,a,tag):
    code=client.call('eth_getCode',[a,tag])
    if not isinstance(code,str) or not code.startswith('0x') or len(code)>200002:
        raise ValueError('Invalid contract code')
    raw=bytes.fromhex(code[2:])
    if not raw: raise ValueError('No deployed contract')
    decimals=int(hexfield(client.call('eth_call',[{'to':a,'data':DECIMALS},tag]),32),16)
    if not 0<=decimals<=36: raise ValueError('Unsupported decimals')
    symbol=abi_symbol(client.call('eth_call',[{'to':a,'data':SYMBOL},tag]))
    return {'code_sha256':sha256(raw).hexdigest(),'decimals':decimals,'symbol':symbol}

def check(clients,data):
    if len(clients)!=2 or data.get('chain_id')!=1 or data.get('schema_version')!=1:
        raise ValueError('Two Ethereum mainnet sources required')
    heads=[]
    for c in clients:
        if quantity(c.call('eth_chainId',[]))!=1: raise ValueError('Wrong chain')
        heads.append(block(c,'finalized'))
    n=min(h[0] for h in heads)
    tag=hex(n)
    blocks=[block(c,tag) for c in clients]
    if blocks[0]!=blocks[1] or blocks[0][0]!=n:
        raise ValueError('Finalized block disagreement')
    if abs(heads[0][0]-heads[1][0])>128:
        raise ValueError('Provider finality lag disagreement')
    rows=data['tokens']
    if not isinstance(rows,list) or len(rows)>20:
        raise ValueError('Token candidate limit')
    tokens={}
    for row in rows:
        a=address(row['address'])
        if a in tokens: raise ValueError('Duplicate token')
        try:
            x,y=[token_identity(c,a,tag) for c in clients]
            match=x==y and x['symbol']==row['symbol'] and x['decimals']==row['decimals']
            tokens[a]={'status':'metadata_matches' if match else 'metadata_disagreement',
                       'provider_observations':[x,y],'registry_review_status':row.get('review_status')}
        except (ValueError,RuntimeError,KeyError,TypeError):
            tokens[a]={'status':'unavailable','registry_review_status':row.get('review_status')}
    if [block(c,tag) for c in clients]!=blocks:
        raise ValueError('Block changed during preflight')
    return {'schema_version':'onchain-preflight-0.1','status':'research_only',
            'block':n,'block_hash':blocks[0][1],'block_utc':iso(blocks[0][2]),
            'available_at_utc':datetime.now(timezone.utc).isoformat(),'tokens':tokens,
            'wallet_ownership':'not_verified',
            'notes':['Matching code and metadata do not prove token legitimacy or wallet ownership.',
                     'Distinct provider hosts are a configuration guard, not proof of independent infrastructure.',
                     'No registry writes or approvals.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--registry',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('research/onchain_preflight.json'))
    a=p.parse_args()
    if a.registry.resolve()==a.output.resolve(): p.error('Output must differ from registry')
    urls=[os.environ[k] for k in ('ETH_RPC_URL','ETH_RPC_SECONDARY_URL')]
    if urlsplit(urls[0]).hostname==urlsplit(urls[1]).hostname:
        p.error('Configure two distinct RPC hosts')
    raw=a.registry.read_bytes()
    result=check([Client(u) for u in urls],json.loads(raw))
    result['registry_sha256']=sha256(raw).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as t:
        path=Path(t)/'preflight.json'
        path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        path.replace(a.output)
    print(json.dumps({'status':result['status'],'tokens':len(result['tokens'])}))

if __name__=='__main__':
    main()
