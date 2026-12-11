"""Bounded, model-selected public market context. Research only; no rank changes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
import re
from pathlib import Path
import time
from urllib.error import HTTPError

from surge import cross_venue as cv
from surge import onchain_erc20 as chain
from surge.operational_integrity import publication_integrity
from research.expanded_chain import CONTRACTS
from research.wallet_coverage import classify,expanded_registry
from surge.gpt_handoff import EXCLUDED

VENUES=('bithumb','binance','coinbase')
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
    ranks=report['forecast_watch']['rankings'][TARGET]
    selected=[]
    for rank,r in enumerate(ranks,1):
        if r['market'] in EXCLUDED:continue
        if len(selected)>=MAX_ASSETS:break
        market=r['market']
        if not isinstance(market,str) or not market.startswith('KRW-'):
            raise ValueError('Invalid market')
        selected.append({'market':market,'source_rank':rank,'source_score':r['score']})
    return {'status':'hold' if reasons else 'ready','reasons':reasons,'selected':selected}

def capture(report,rows,clock=time.time,sleep=time.sleep,fetch=cv.fetch,chain_fetch=None):
    now=clock();p=plan(report,rows,now)
    cutoff=(int(now)-60)//cv.STEP*cv.STEP
    result={'mode':'model_selected_external_research_only','model_as_of_utc':report['as_of_utc'],
            'model_available_at_utc':report['available_at_utc'],'cutoff_utc':cv.iso(cutoff),
            'plan':p,'rows':[],'promotion_allowed':False,'production_score_changed':False,
            'limitations':['Only reviewed asset mappings, at most first three model candidates.',
                           'Quote currencies not converted; no direct price premium.',
                           'Finalized ERC20 gross transfer activity is not whale or exchange netflow.',
                           'Public sources and missing data are not independent verification of market-wide flows.']}
    if p['status']!='ready':
        result['generated_at_utc']=cv.iso(clock());return result
    halted=set();chain_snapshot=None
    selected=p['selected']
    contracts={x['market'][4:]:CONTRACTS[x['market'][4:]] for x in selected if x['market'][4:] in CONTRACTS}
    if contracts:
        try:
            chain_snapshot=(chain_fetch or (lambda:chain.collect(chain.Client(),block_count=12,contracts=contracts)))()
        except (OSError,RuntimeError,ValueError,KeyError,TypeError) as e:
            result['chain_error']=type(e).__name__
    for x in selected:
        asset=x['market'][4:];data={}
        for venue in VENUES:
            base={'quote':cv.QUOTE[venue],'source':cv.BASE[venue]}
            if asset not in cv.ASSETS:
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
        context={'status':'unmapped' if asset not in contracts else 'unavailable','exchange_netflow':None}
        if asset in contracts and chain_snapshot is not None:
            try:
                q=chain_snapshot
                end=ts(q['end_utc']);receipt=ts(q['received_at_utc'])
                token=q['summary'][asset]
                if (q['mode']!='finalized_erc20_research_only' or q['chain_id']!=1 or q['source']!=chain.RPC
                    or token['contract']!=contracts[asset] or not end<=receipt<=clock()
                    or clock()-end>MAX_CHAIN_AGE or clock()-receipt>MAX_CONTEXT_AGE):
                    raise ValueError('Invalid or stale finalized context')
                context={'status':'gross_activity_only','source':chain.RPC,'contract':token['contract'],
                         'end_utc':q['end_utc'],'received_at_utc':q['received_at_utc'],
                         'counts':token['counts'],'gross_amount_raw_by_kind':token['gross_amount_raw_by_kind'],
                         'exchange_netflow':None,'direction':'unknown',
                         'explorer_url':'https://etherscan.io/token/'+token['contract'],
                         'window_start_utc':q.get('start_utc'),
                         'tagged_boundary_activity':None}
                if isinstance(q.get('events'),list):
                    events=[e for e in q['events'] if e['contract']==contracts[asset]]
                    tagged=classify(events,expanded_registry())
                    context['tagged_boundary_activity']={'status':'partial_public_tags_only',
                        'event_classes':tagged['event_classes'],
                        'flows':{v:{k:z for k,z in f.items() if k!='net_raw'} for v,f in tagged['flows'].items()}}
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
    result['generated_at_utc']=cv.iso(end)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',type=Path,default=Path('output/surge_latest.json'))
    p.add_argument('--scores',type=Path,default=Path('output/surge_all_scores.json'))
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    r,s=a.report.read_bytes(),a.scores.read_bytes()
    out=capture(json.loads(r),json.loads(s))
    ref=os.environ.get('MODEL_SOURCE_REF')
    if ref is not None and not re.fullmatch(r'[0-9a-f]{40}',ref):raise ValueError('Invalid publication reference')
    out['source_ref']=ref
    out['source_report_sha256']=hashlib.sha256(r).hexdigest()
    out['source_scores_sha256']=hashlib.sha256(s).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,allow_nan=False,indent=2),encoding='utf-8')
    print(json.dumps(out,allow_nan=False))
if __name__=='__main__':main()
