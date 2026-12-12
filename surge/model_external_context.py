"""Bounded, model-selected public market context. Research only; no rank changes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import subprocess
from pathlib import Path
import time
from urllib.error import HTTPError

from surge import cross_venue as cv
from surge import onchain_erc20 as chain
from surge.operational_integrity import publication_integrity
from surge.gpt_handoff import EXCLUDED, MARKET, number

VENUES=('upbit','bithumb','binance','coinbase')

def fetch_candidate(venue,asset,start,end):
    if venue=='upbit':return cv.fetch_pair(venue,'KRW-'+asset,start,end)
    return cv.fetch(venue,asset,start,end)

def verify_source(ref,report,scores):
    if not isinstance(ref,str) or not re.fullmatch(r'[0-9a-f]{40}',ref):
        raise ValueError('Missing immutable publication ref')
    for path,data in (('output/surge_latest.json',report),('output/surge_all_scores.json',scores)):
        committed=subprocess.run(['git','show',ref+':'+path],capture_output=True,check=True,timeout=20).stdout
        if committed!=data:raise ValueError('Source bytes differ from committed report: '+path)
MAX_ASSETS=3
MAX_CONTEXT_AGE=600
MAX_CHAIN_AGE=2700
TARGET='surge_4h'

def ts(s):
    d=datetime.fromisoformat(s)
    if d.tzinfo is None:raise ValueError('Missing timezone')
    return d.timestamp()

def plan(report,rows,now):
    quality=publication_integrity(report,rows,now)
    reasons=list(quality['findings'])
    t=ts(report['as_of_utc'])
    if int(now//3600)*3600!=t or now-t>4500:reasons.append('stale_model')
    if report['fresh_h1_count']/report['market_count']<.95:reasons.append('low_coverage')
    if report['api_errors']:reasons.append('api_errors')
    if report.get('ticker_error'):reasons.append('ticker_error')
    ranks=report['forecast_watch']['rankings'][TARGET]
    selected=[]
    seen=set()
    for rank,r in enumerate(ranks,1):
        market=r['market']
        if not isinstance(market,str) or not MARKET.fullmatch(market) or market in seen or not number(r['score']):
            raise ValueError('Invalid market')
        seen.add(market)
        if market in EXCLUDED or len(selected)>=MAX_ASSETS:continue
        selected.append({'market':market,'source_rank':rank,'source_score':r['score']})
    return {'status':'hold' if reasons else 'ready','reasons':reasons,'selected':selected}

def capture(report,rows,clock=time.time,sleep=time.sleep,fetch=fetch_candidate,chain_fetch=None):
    now=clock();p=plan(report,rows,now)
    cutoff=(int(now)-60)//cv.STEP*cv.STEP
    result={'mode':'model_selected_external_research_only','model_as_of_utc':report['as_of_utc'],
            'model_available_at_utc':report['available_at_utc'],'cutoff_utc':cv.iso(cutoff),
            'plan':p,'rows':[],'promotion_allowed':False,'production_score_changed':False,
            'limitations':['Upbit reference for at most three model-selected altcoins; external spot restricted to the reviewed allowlist.',
                           'Same closed five-minute cutoff for spot comparisons; no ticker-only joins.',
                           'Finalized chain context has its own earlier window and cannot establish predictive lead.',
                           'Quote currencies not converted; no direct price premium.',
                           'Finalized ERC20 gross transfer activity is not whale or exchange netflow.',
                           'Public sources and missing data are not independent verification of market-wide flows.']}
    if p['status']!='ready':
        result['generated_at_utc']=cv.iso(clock());return result
    halted=set();chain_snapshot=None
    selected=p['selected']
    if any(x['market'][4:] in chain.TOKENS for x in selected):
        try:
            chain_snapshot=(chain_fetch or (lambda:chain.collect(chain.Client(),block_count=3)))()
        except (OSError,RuntimeError,ValueError,KeyError,TypeError) as e:
            result['chain_error']=type(e).__name__
    for x in selected:
        asset=x['market'][4:];data={}
        for venue in VENUES:
            instrument='KRW-'+asset if venue in ('upbit','bithumb') else asset+'USDT' if venue=='binance' else asset+'-USD'
            base={'quote':cv.QUOTE[venue],'source':cv.BASE[venue],'instrument':instrument,
                  'identity_scope':'local_listing' if venue=='upbit' else 'reviewed_allowlist' if asset in cv.ASSETS else 'unmapped'}
            if venue!='upbit' and asset not in cv.ASSETS:
                data[venue]={**base,'status':'unmapped'};continue
            if venue in halted:
                data[venue]={**base,'status':'venue_halted'};continue
            if clock()-cutoff>MAX_CONTEXT_AGE:
                data[venue]={**base,'status':'deadline'};continue
            try:
                bars=fetch(venue,asset,cutoff-24*cv.STEP,cutoff)
                f=cv.features(bars,cutoff)
                receipt=clock()
                data[venue]={**base,'status':'ready' if f is not None and cutoff<=receipt<=cutoff+MAX_CONTEXT_AGE else 'insufficient_or_late',
                             'received_at_utc':cv.iso(receipt),'features':f if f is not None and cutoff<=receipt<=cutoff+MAX_CONTEXT_AGE else None}
            except HTTPError as e:
                data[venue]={**base,'status':'http_error','http_status':e.code}
                if e.code in (403,418,429,451):halted.add(venue)
            except (OSError,ValueError,KeyError,TypeError,IndexError,RuntimeError) as e:
                data[venue]={**base,'status':'unavailable','reason':type(e).__name__}
            sleep(.25)
        context={'status':'unmapped' if asset not in chain.TOKENS else 'unavailable','exchange_netflow':None}
        if asset in chain.TOKENS and chain_snapshot is not None:
            try:
                q=chain_snapshot
                end=ts(q['end_utc']);receipt=ts(q['received_at_utc'])
                token=q['summary'][asset]
                if (q['mode']!='finalized_erc20_research_only' or q['chain_id']!=1 or q['source']!=chain.RPC
                    or token['contract']!=chain.TOKENS[asset] or not end<=cutoff or not end<=receipt<=clock()
                    or clock()-end>MAX_CHAIN_AGE or clock()-receipt>MAX_CONTEXT_AGE):
                    raise ValueError('Invalid or stale finalized context')
                context={'status':'gross_activity_only','source':chain.RPC,'contract':token['contract'],
                         'end_utc':q['end_utc'],'received_at_utc':q['received_at_utc'],
                         'explorer_url':'https://etherscan.io/token/'+token['contract'],
                         'counts':token['counts'],'gross_amount_raw_by_kind':token['gross_amount_raw_by_kind'],
                         'exchange_netflow':None,'direction':'unknown'}
            except (KeyError,ValueError,TypeError,AttributeError):
                context['status']='invalid_or_stale'
        result['rows'].append({**x,'venues':data,'chain':context})
    end=clock()
    for row in result['rows']:
        for v in row['venues'].values():
            if v['status']=='ready' and (end-cutoff>MAX_CONTEXT_AGE or end<ts(v['received_at_utc'])):
                v.update(status='stale',features=None)
        c=row['chain']
        if c['status']=='gross_activity_only' and (end-ts(c['end_utc'])>MAX_CHAIN_AGE or end-ts(c['received_at_utc'])>MAX_CONTEXT_AGE):
            row['chain']={'status':'stale','exchange_netflow':None}
        local=row['venues']['upbit']
        row['aligned_spot_venues']=[v for v in VENUES if v!='upbit' and local['status']=='ready' and row['venues'][v]['status']=='ready']
    result['generated_at_utc']=cv.iso(end)
    from surge.aligned_context_diagnostics import diagnose
    result['aligned_diagnostics']=diagnose(result,ts,MAX_CONTEXT_AGE)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',type=Path,default=Path('output/surge_latest.json'))
    p.add_argument('--scores',type=Path,default=Path('output/surge_all_scores.json'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--source-ref',required=True)
    a=p.parse_args()
    r,s=a.report.read_bytes(),a.scores.read_bytes()
    verify_source(a.source_ref,r,s)
    out=capture(json.loads(r),json.loads(s))
    out['source_ref']=a.source_ref
    out['source_report_sha256']=hashlib.sha256(r).hexdigest()
    out['source_scores_sha256']=hashlib.sha256(s).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,allow_nan=False,indent=2),encoding='utf-8')
    print(json.dumps(out,allow_nan=False))
if __name__=='__main__':main()
