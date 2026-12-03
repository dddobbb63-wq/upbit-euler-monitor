"""Bounded Upbit KRW-wide prospective close-location comparison.
Research only; no production score, execution or schedule changes.
"""
import argparse
from collections import Counter
from dataclasses import asdict
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from surge.cross_venue import get,normalize,STEP,iso,features as coverage_features
from surge.integrated_shadow import market_observation,timestamp,digest,MAX_MARKET_AGE
from surge.prebreakout import features,LOOKBACK
from surge.venue_volume import domestic_bars
from surge.venue_fusion import domestic_score
from surge.close_location_replay import active
from surge.altcoin_prospective import assess
from surge.readable_snapshot import STABLE
from surge.second_leg_replay import TARGET,HORIZON
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

MODE='marketwide_close_prospective_v1'
SOURCE='upbit_marketwide_closed5_v1'
BRANCH='research/v10-5-marketwide-prospective'
WORKFLOW='.github/workflows/marketwide-close.yml'
MODELS=('baseline','close_040')
MAX_CALLS=351
TOP_K=3
# Leave at least 45 seconds for serialization and artifact publication.
CAPTURE_MARGIN=45
RESTRICTED={403,418,429,451}

def eligibility(row):
    m=row['market']
    if not re.fullmatch('KRW-[A-Z0-9]+',m):return 'not_krw'
    if m in STABLE or m=='KRW-BTC':return 'excluded_reference'
    event=row.get('market_event')
    if isinstance(event,dict) and type(event.get('warning')) is bool and isinstance(event.get('caution'),dict):
        values=list(event['caution'].values())
        if any(type(x) is not bool for x in values):return 'metadata_unknown'
        return 'market_caution' if event['warning'] or any(values) else 'eligible'
    if row.get('market_warning')=='CAUTION':return 'market_caution'
    if row.get('market_warning')=='NONE':return 'eligible'
    return 'metadata_unknown'

def collect():
    t=(int(time.time())-60)//STEP*STEP
    listing=get('upbit','/market/all',is_details='true')
    if not isinstance(listing,list):raise ValueError('Invalid listing')
    observed=time.time()
    markets={}
    for r in listing:
        if not isinstance(r,dict) or not isinstance(r.get('market'),str):raise ValueError('Invalid market')
        m=r['market']
        if not m.startswith('KRW-'):continue
        if m in markets:raise ValueError('Duplicate market')
        markets[m]=r
    eligible=sorted(m for m,r in markets.items() if eligibility(r)=='eligible')
    if len(eligible)>MAX_CALLS-1:raise ValueError('Universe exceeds frozen request budget')
    rows={};calls=1;halted=None
    for m in eligible:
        if halted:
            rows[m]={'status':'venue_halted'};continue
        if time.time()>=t+MAX_MARKET_AGE-CAPTURE_MARGIN:
            rows[m]={'status':'deadline_not_collected'};continue
        calls+=1
        try:
            raw=get('upbit','/candles/minutes/5',market=m,count=LOOKBACK,to=iso(t))
            bars=normalize('upbit',raw,t-LOOKBACK*STEP,t,m)
            rows[m]={'status':'ready' if coverage_features(bars,t) is not None else 'insufficient',
                     'received_at_utc':iso(time.time()),'observed_bars':len(bars),
                     'bars':[asdict(bars[k]) for k in sorted(bars)]}
        except HTTPError as e:
            rows[m]={'status':'http_error','http_status':e.code}
            if e.code in RESTRICTED:halted=e.code
        except (OSError,ValueError,KeyError,TypeError,IndexError):
            rows[m]={'status':'unavailable'}
        time.sleep(.25)
    return {'mode':SOURCE,'cutoff':t,'listing_received_at':observed,'listing':markets,
            'rows':rows,'logical_requests':calls,'halted':halted}

def predict(snapshot,now):
    if snapshot['mode']!=SOURCE:raise ValueError('Unexpected source')
    t=snapshot['cutoff']
    if type(t) is not int or t%STEP or not t<=snapshot['listing_received_at']<=now:
        raise ValueError('Invalid listing chronology')
    listing=snapshot['listing'];rows=snapshot['rows']
    if any(m!=r['market'] for m,r in listing.items()):raise ValueError('Invalid listing identity')
    excluded={m:eligibility(r) for m,r in listing.items()}
    eligible={m for m,s in excluded.items() if s=='eligible'}
    if set(rows)!=eligible:raise ValueError('Incomplete universe record')
    states={};candidates=[];ready=[]
    for m in sorted(eligible):
        s,b=market_observation(rows[m],t,now);states[m]=s
        if s!='ready':continue
        bb=domestic_bars(b)
        f=features([bb[k] for k in range(t-LOOKBACK*STEP,t,STEP)],t)
        if f is None:
            states[m]='invalid_features';continue
        ready.append(m);flags=active(f)
        if any(flags[k] for k in MODELS):
            candidates.append({'asset':m,'score':domestic_score(f),'accepted':{k:flags[k] for k in MODELS},
                               'close_location':f['close_location']})
    rankings={k:[r['asset'] for r in sorted((r for r in candidates if r['accepted'][k]),
              key=lambda r:(-r['score'],r['asset']))[:TOP_K]] for k in MODELS}
    status='stale' if now-t>MAX_MARKET_AGE else 'insufficient' if not ready else 'partial' if any(
            s not in ('ready','insufficient') for s in states.values()) else 'ready'
    return {'mode':MODE,'source_sha256':digest(snapshot),'cutoff':t,'generated_at':now,'status':status,
            'universe_count':len(listing),'eligible_count':len(eligible),'ready_count':len(ready),
            'eligibility_counts':dict(Counter(excluded.values())),'source_counts':dict(Counter(states.values())),
            'ready_assets':ready,'rows':candidates,'rankings':rankings,'target':TARGET,
            'horizon_seconds':HORIZON,'promotion_allowed':False}

def validate(snapshot,pred,receipt,now):
    if pred!=predict(snapshot,pred['generated_at']):raise ValueError('Prediction mismatch')
    pub=receipt['published_at']
    if pred['status']!='ready' or not pred['cutoff']<=pred['generated_at']<=pub<=now or pub-pred['cutoff']>MAX_MARKET_AGE:
        raise ValueError('Ineligible or stale publication')
    return pub

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event'] not in ('pull_request','workflow_dispatch')
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['head_branch']!=BRANCH
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=WORKFLOW):raise ValueError('Unexpected source run or changed revision')
    aa=artifacts(repo,run,f"marketwide-intent-{run_id}-{run['run_attempt']}",8*1024*1024)
    if len(aa)!=1:raise ValueError('Missing unique receipt')
    a,z=download(repo,aa[0],run,rid,8*1024*1024)
    raw=members(z,{'snapshot.json':16*1024*1024,'prediction.json':512*1024})
    receipt={'published_at':utc(a['created_at']).timestamp()+1,'artifact_id':a['id'],'sha256':a['digest']}
    if receipt['published_at']<utc(run['run_started_at']).timestamp():raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),receipt

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',type=int);a=p.parse_args()
    root=Path('marketwide-close-output');root.mkdir(exist_ok=False)
    def write(name,x):(root/name).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if a.run_id is None:
        s=collect();pred=predict(s,time.time())
        write('snapshot.json',s);write('prediction.json',pred)
        print('MARKETWIDE_INTENT '+json.dumps({**pred,'logical_requests':s['logical_requests'],'halted':s['halted']},allow_nan=False),flush=True)
    else:
        s,pred,receipt=restore(os.environ['GITHUB_REPOSITORY'],a.run_id)
        now=time.time();pub=validate(s,pred,receipt,now)
        result=assess(pred,pub,now,market_for=lambda m:m)
        result.update(mode='marketwide_close_outcomes_v1',receipt=receipt)
        result['limitations']+=['Fixed top-three domestic comparison, not identical to historical cooldown replay.',
                                'No overseas or onchain confirmation in this arm.']
        write('outcomes.json',result)
        print('MARKETWIDE_OUTCOMES '+json.dumps(result,allow_nan=False),flush=True)
if __name__=='__main__':main()
