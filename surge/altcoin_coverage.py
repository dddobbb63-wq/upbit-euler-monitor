"""Separate, bounded altcoin coverage discovery; frozen eight-asset replay unchanged."""
from collections import Counter
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
from urllib.error import HTTPError
import json
import time
from surge.cross_venue import BASE,STEP,QUOTE,get,fetch_pair,features
from surge.onchain_erc20 import TOKENS

# Explicit research candidates, not assertions of current listing, size or identity.
# Upbit English names must agree with this reviewed project-name allowlist.
PROJECTS={
 'LINK':('chainlink',), 'UNI':('uniswap',), 'AAVE':('aave',),
 'ARB':('arbitrum',), 'OP':('optimism',), 'ENS':('ethereum name service',),
 'LDO':('lido dao','lido dao token'), 'CRV':('curve dao token','curve dao'),
 'COMP':('compound',), 'BAT':('basic attention token',),
 'ZRX':('0x','0x protocol'), '1INCH':('1inch','1inch network'),
 'SNX':('synthetix','synthetix network token','synthetix network'),
 'AVNT':('avantis',), 'ETHFI':('ether.fi','etherfi'),
 'ORCA':('orca',), 'BIGTIME':('big time','bigtime')}
MAX_CALLS=3+len(PROJECTS)*(len(BASE)+1)
RESTRICTED={403,418,429,451}

def pair(asset,venue):
    if asset not in PROJECTS or venue not in BASE:raise ValueError('Unmapped pair')
    return 'KRW-'+asset if venue in ('upbit','bithumb') else asset+'USDT' if venue=='binance' else asset+'-USD'

def listing(venue,raw):
    if venue=='binance':
        rows=raw['symbols']
        entries=[(r['symbol'],{'status':r['status']=='TRADING' and r.get('isSpotTradingAllowed') is True,
                              'base':r['baseAsset'],'quote':r['quoteAsset']}) for r in rows]
    elif venue=='coinbase':
        entries=[(r['id'],{'status':r['status']=='online' and r.get('trading_disabled') is False
                           and not r.get('cancel_only') and not r.get('post_only') and not r.get('limit_only'),
                           'base':r['base_currency'],'quote':r['quote_currency']}) for r in raw]
    else:
        entries=[(r['market'],{'status':True,'name':r.get('english_name'),
                               'caution':r.get('market_event') or r.get('market_warning')}) for r in raw]
    out={}
    for key,val in entries:
        if key in out:raise ValueError('Duplicate listing')
        out[key]=val
    return out

def discover(venue):
    if venue in ('upbit','bithumb'):
        return listing(venue,get(venue,'/market/all',is_details='true'))
    if venue=='binance':
        raise ValueError('Binance requires bounded individual symbol lookup')
    return listing(venue,get(venue,'/products'))

def discover_binance(asset):
    try:
        entries=listing('binance',get('binance','/exchangeInfo',symbol=pair(asset,'binance'),showPermissionSets='false'))
    except HTTPError as e:
        if e.code==400:
            try:body=json.loads(e.read(4096))
            except (ValueError,OSError):body={}
            if isinstance(body,dict) and body.get('code')==-1121:return {}
        raise
    if set(entries)!={pair(asset,'binance')}:raise ValueError('Unexpected symbol response')
    return entries

def mapped(asset,venue,entries):
    if entries is None:return 'listing_unavailable'
    row=entries.get(pair(asset,venue))
    if row is None:return 'pair_not_listed'
    if not row['status']:return 'pair_not_trading'
    if venue in ('upbit','bithumb'):
        name=row.get('name')
        if not isinstance(name,str) or name.strip().casefold() not in PROJECTS[asset]:
            return 'project_name_unconfirmed'
        caution=row.get('caution')
        if caution=='CAUTION' or isinstance(caution,dict) and (caution.get('warning') is True
              or any(v is True for v in (caution.get('caution') or {}).values())):
            return 'market_caution'
    elif row['base']!=asset or row['quote']!=QUOTE[venue]:
        return 'pair_identity_mismatch'
    return 'provisional_mapping'

def probe():
    cutoff=(int(time.time())-60)//STEP*STEP
    lists={};errors={};halted={};attempts=0
    for v in BASE:
        if v=='binance':continue
        attempts+=1
        try:lists[v]=discover(v)
        except HTTPError as e:
            lists[v]=None;errors[v]=f'HTTP {e.code}'
            if e.code in RESTRICTED:halted[v]=e.code
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:
            lists[v]=None;errors[v]=str(e)[:180]
        time.sleep(.25)
    rows={}
    for a in PROJECTS:
        rows[a]={}
        for v in BASE:
            entries=lists.get(v)
            if v=='binance' and v not in halted:
                if attempts>=MAX_CALLS:raise RuntimeError('Request budget exceeded')
                attempts+=1
                try:entries=discover_binance(a)
                except HTTPError as e:
                    errors[a+':'+v]=f'HTTP {e.code}'
                    if e.code in RESTRICTED:halted[v]=e.code
                except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:
                    errors[a+':'+v]=str(e)[:180]
                time.sleep(.25)
            state=mapped(a,v,entries)
            record={'market':pair(a,v),'mapping_status':state,'status':state,'quote':QUOTE[v]}
            if v in halted:record['status']='venue_halted'
            elif state=='provisional_mapping':
                if attempts>=MAX_CALLS:raise RuntimeError('Request budget exceeded')
                attempts+=1
                try:
                    bars=fetch_pair(v,pair(a,v),cutoff-48*STEP,cutoff)
                    f=features(bars,cutoff)
                    record.update(status='ready' if f is not None else 'insufficient',
                        received_at_utc=datetime.now(timezone.utc).isoformat(),
                        observed_bars=len(bars),features=f,bars=[asdict(bars[t]) for t in sorted(bars)])
                except HTTPError as e:
                    record.update(status='http_error',http_status=e.code)
                    if e.code in RESTRICTED:halted[v]=e.code
                except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
                    record.update(status='unavailable',reason=str(e)[:180])
                time.sleep(.25)
            rows[a][v]=record
    ready=[a for a,r in rows.items() if r['upbit']['status']=='ready'
           and any(r[v]['status']=='ready' for v in ('binance','coinbase'))]
    return {'mode':'altcoin_mapping_coverage_research_only','cutoff_utc':datetime.fromtimestamp(cutoff,timezone.utc).isoformat(),
            'attempts':attempts,'budget':MAX_CALLS,'rows':rows,'listing_errors':errors,'halted':halted,
            'upbit_overseas_ready':ready,'chain_contract_overlap':{a:TOKENS[a] for a in ready if a in TOKENS},
            'counts':{v:dict(Counter(r[v]['status'] for r in rows.values())) for v in BASE},
            'promotion_allowed':False,
            'limitations':['Seventeen preselected project identities; no claim of measured market cap or exhaustive universe.',
                           'Live listing and pair metadata check only; cross-exchange contract/network identity remains provisional.',
                           'Coinbase/Binance public market metadata does not prove token contract equivalence.',
                           'Existing Ethereum contracts only; overlap means mapping opportunity, not fresh chain coverage.',
                           'No score changes, predictive claims, or live orders. Frozen cohorts remain unchanged.']}

def main():
    root=Path('altcoin-coverage-output');root.mkdir(exist_ok=False)
    report=probe()
    (root/'snapshot.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    for asset,vs in report['rows'].items():
        print('ALTCOIN_COVERAGE '+json.dumps({'asset':asset,'venues':{v:{k:x for k,x in r.items() if k!='bars'} for v,r in vs.items()}},allow_nan=False),flush=True)
    print('ALTCOIN_SUMMARY '+json.dumps({k:v for k,v in report.items() if k!='rows'},allow_nan=False),flush=True)
    if not report['upbit_overseas_ready']:raise RuntimeError('No usable provisional cross-venue overlap')

if __name__=='__main__':main()
