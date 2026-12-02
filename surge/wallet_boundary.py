"""Partial, publicly tagged wallet boundary flows, not customer deposits."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from surge.onchain_erc20 import Client,collect,TOKENS,ZERO,fixed_hex

# Public Etherscan name tags reviewed 2026-12-03 KST. Third-party attribution,
# not proof of control or historical ownership; do not infer unlabeled wallets.
REGISTRY_VERSION='2026-12-03-v1'
LABELS={
    '0x28c6c06298d514db089934071355e5743bf21d60':('binance','Binance 14'),
    '0xf977814e90da44bfa03b6295a0616a897441acec':('binance','Binance Hot Wallet 20'),
    '0x0e58e8993100f1cbe45376c410f97f4893d9bfcd':('upbit','Upbit 41'),
    '0x17e5545b11b468072283cee1f066a059fb0dbf24':('bithumb','Bithumb Hot Wallet'),
}
EXCHANGES=('upbit','bithumb','binance','coinbase')
# Exploratory size thresholds in whole token units, not USD or owner balances.
LARGE_UNITS={'LINK':10000,'UNI':10000,'AAVE':1000}

def registry():
    return {a:{'chain_id':1,'exchange':v,'label':label,
               'source':'https://etherscan.io/address/'+a,
               'reviewed_date_kst':'2026-12-03','confidence':'public_third_party_tag'}
            for a,(v,label) in LABELS.items()}

def new_flow():
    return {'inbound_unknown_counterparty':0,'outbound_unknown_counterparty':0,
            'interexchange_inbound':0,'interexchange_outbound':0,
            'same_exchange_internal':0,'mint_to_tagged':0,'burn_from_tagged':0}

def summarize(snapshot):
    if snapshot['chain_id']!=1 or snapshot['mode']!='finalized_erc20_research_only':
        raise ValueError('Unexpected source snapshot')
    reg=registry()
    by_token={a:s for s,a in TOKENS.items()}
    report={}
    for s in TOKENS:
        meta=snapshot['summary'][s]
        if meta['contract']!=TOKENS[s] or meta['decimals']!=18:
            raise ValueError('Unexpected source token identity')
        report[s]={'counts':Counter(),'gross_raw':Counter(),
                   'flows':{v:new_flow() for v in EXCHANGES if any(x['exchange']==v for x in reg.values())},
                   'large_count':0,'large_transfer_examples':[]}
    seen=set()
    for e in snapshot['events']:
        if e['chain_id']!=1 or e['contract'] not in by_token:
            raise ValueError('Unexpected event identity')
        key=(fixed_hex(e['block_hash'],64),e['log_index'])
        if key in seen:raise ValueError('Duplicate source event')
        seen.add(key)
        s=by_token[e['contract']];r=report[s]
        raw=e['amount_raw']
        if not isinstance(raw,str) or not raw.isascii() or not raw.isdecimal():
            raise ValueError('Invalid raw amount')
        amount=int(raw)
        if amount>=2**256:raise ValueError('Amount outside uint256')
        sender=fixed_hex(e['sender'],40);receiver=fixed_hex(e['receiver'],40)
        a=reg.get(sender,{}).get('exchange');b=reg.get(receiver,{}).get('exchange')
        f=r['flows']
        if amount==0:kind='zero'
        elif sender==ZERO:
            kind='mint'
            if b:f[b]['mint_to_tagged']+=amount
        elif receiver==ZERO:
            kind='burn'
            if a:f[a]['burn_from_tagged']+=amount
        elif sender==receiver:kind='self'
        elif a and b and a==b:
            kind='same_exchange_internal';f[a]['same_exchange_internal']+=amount
        elif a and b:
            kind='interexchange';f[a]['interexchange_outbound']+=amount;f[b]['interexchange_inbound']+=amount
        elif b:
            kind='inbound_unknown_counterparty';f[b][kind]+=amount
        elif a:
            kind='outbound_unknown_counterparty';f[a][kind]+=amount
        else:kind='unattributed'
        r['counts'][kind]+=1;r['gross_raw'][kind]+=amount
        if kind not in ('mint','burn','self','zero') and amount>=LARGE_UNITS[s]*10**18:
            r['large_count']+=1
            r['large_transfer_examples'].append({'tx_hash':e['tx_hash'],'log_index':e['log_index'],
                'block':e['block'],'amount_raw':raw,'kind':kind,'sender_exchange':a,'receiver_exchange':b})
    for s,r in report.items():
        r['large_transfer_examples']=sorted(r['large_transfer_examples'],
            key=lambda e:(-int(e['amount_raw']),e['block'],e['log_index']))[:10]
        r['large_threshold_tokens']=LARGE_UNITS[s]
        r['gross_raw']={k:str(v) for k,v in r['gross_raw'].items()}
        for v in EXCHANGES:
            if v not in r['flows']:
                r['flows'][v]={'status':'no_labels','boundary_net_raw':None}
                continue
            f=r['flows'][v]
            net=f['inbound_unknown_counterparty']+f['interexchange_inbound']-f['outbound_unknown_counterparty']-f['interexchange_outbound']
            r['flows'][v]={'status':'partial_tagged_scope','boundary_net_raw':str(net),
                          **{k:str(x) for k,x in f.items()}}
    return {'mode':'partial_public_tag_boundary_research_only','registry_version':REGISTRY_VERSION,
            'registry':reg,'registry_sha256':sha256(json.dumps(reg,sort_keys=True).encode()).hexdigest(),
            'source_window':{k:snapshot[k] for k in ('start_block','end_block','start_utc','end_utc','received_at_utc','rpc_calls')},
            'events_count':len(seen),'tokens':report,'promotion_allowed':False,
            'limitations':['Public third-party name tags, possibly stale; not proof of wallet control.',
                           'Unknown counterparty can belong to the same exchange; boundary flow is not customer deposit or withdrawal.',
                           'Zero within tagged subset is not zero exchange-wide flow; Coinbase unmeasured.',
                           'Mint/burn, self and known internal transfers excluded from boundary net.',
                           'Large transfer thresholds are arbitrary token-unit research settings, not whale ownership or net buying.',
                           'Current tag review does not establish historical label validity; no prediction or live scoring.',
                           'Single RPC log completeness not independently verified.']}

def main():
    root=Path('wallet-boundary-output');root.mkdir(exist_ok=False)
    source=collect(Client())
    (root/'source.json').write_text(json.dumps(source,allow_nan=False),encoding='utf-8')
    report=summarize(source)
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('WALLET_BOUNDARY '+json.dumps(report,allow_nan=False),flush=True)

if __name__=='__main__':main()
