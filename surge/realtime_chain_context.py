"""Optional finalized tagged-wallet diagnostic, not exchange-wide flow."""
from surge.market import utc
from surge.onchain_erc20 import TOKENS,Client,collect,fixed_hex,RPC
from surge.wallet_boundary import summarize
from collections import Counter

def fetch_context(markets):
    if not set(markets)&{'KRW-'+a for a in TOKENS}:return {'status':'no_mapped_selected_asset','source':None}
    try:
        return {'status':'received','source':collect(Client(),block_count=3)}
    except (OSError,RuntimeError,ValueError,KeyError,TypeError) as e:
        return {'status':'unavailable','source':None,'reason':type(e).__name__}

def validate_snapshot(s,start,end):
    # Recheck the normalized source at receipt replay; not independent RPC proof.
    if s['source']!=RPC or s['chain_id']!=1 or s['mode']!='finalized_erc20_research_only':
        raise ValueError('Unexpected source')
    lo,hi=s['start_block'],s['end_block']
    hs=s['headers']
    if any(type(x) is not int for x in (lo,hi)) or not 0<=lo<=hi or hi-lo+1!=3 or len(hs)!=3:
        raise ValueError('Unexpected finalized scope')
    by={}
    for i,h in enumerate(hs):
        n=h['number'];t=h['timestamp']
        fixed_hex(h['hash'],64);fixed_hex(h['parent'],64)
        if type(n) is not int or n!=lo+i or type(t) is not int or t<0:
            raise ValueError('Invalid header')
        if i and (h['parent']!=hs[i-1]['hash'] or t<=hs[i-1]['timestamp']):
            raise ValueError('Discontinuous headers')
        by[n]=h
    if hs[0]['timestamp']!=start or hs[-1]['timestamp']!=end:
        raise ValueError('Window mismatch')
    counts={a:Counter() for a in TOKENS.values()}
    amounts={a:Counter() for a in TOKENS.values()}
    seen=set()
    for e in s['events']:
        n=e['block'];idx=e['log_index'];contract=e['contract']
        if type(n) is not int or n not in by or type(idx) is not int or idx<0 or contract not in counts:
            raise ValueError('Invalid event scope')
        if e['chain_id']!=1 or e['block_hash']!=by[n]['hash'] or e['timestamp']!=by[n]['timestamp']:
            raise ValueError('Event/header mismatch')
        key=(n,idx)
        if key in seen:raise ValueError('Duplicate event')
        seen.add(key)
        fixed_hex(e['tx_hash'],64)
        raw=e['amount_raw']
        if not isinstance(raw,str) or not raw.isascii() or not raw.isdecimal() or len(raw)>78:
            raise ValueError('Invalid amount')
        amount=int(raw)
        if amount>=2**256:raise ValueError('Invalid amount')
        sender=fixed_hex(e['sender'],40);receiver=fixed_hex(e['receiver'],40)
        zero='0x'+'0'*40
        kind='zero_value' if amount==0 else 'mint' if sender==zero else 'burn' if receiver==zero else 'self' if sender==receiver else 'unattributed_transfer'
        if e['kind']!=kind:raise ValueError('Event kind mismatch')
        counts[contract][kind]+=1;amounts[contract][kind]+=amount
    if set(s['summary'])!=set(TOKENS):raise ValueError('Token summary mismatch')
    for a,contract in TOKENS.items():
        r=s['summary'][a]
        if r['contract']!=contract or r['decimals']!=18 or r['counts']!=dict(counts[contract]) or r['gross_amount_raw_by_kind']!={k:str(v) for k,v in amounts[contract].items()}:
            raise ValueError('Token summary mismatch')

def context(record,market,cutoff,now):
    a=market[4:]
    if a not in TOKENS:return {'status':'unmapped','direction':None}
    if record.get('status')!='received':return {'status':record.get('status','unavailable'),'direction':None}
    try:
        s=record['source'];start=utc(s['start_utc']).timestamp();end=utc(s['end_utc']).timestamp()
        receipt=utc(s['received_at_utc']).timestamp()
        if not start<=end<=cutoff<=now or not end<=receipt<=now or cutoff-end>3600:
            return {'status':'unaligned_or_stale','direction':None}
        validate_snapshot(s,start,end)
        report=summarize(s);r=report['tokens'][a]
        return {'status':'partial_tagged_scope','window_end':end,'received_at':receipt,
                'large_count':r['large_count'],'flows':r['flows'],'direction':None,
                'registry_version':report['registry_version'],'registry_sha256':report['registry_sha256'],
                'window_start':start,'block_count':3,'large_transfer_examples':r['large_transfer_examples'],
                'exchange_wide_coverage_proven':False,
                'promotion_allowed':False}
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,OverflowError):
        return {'status':'invalid_observation','direction':None}
