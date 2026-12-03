"""Prospective comparison of fixed close-location arms; no live score changes."""
import argparse
import json
import os
import time
from pathlib import Path
from surge.altcoin_coverage import PROJECTS,probe
from surge.altcoin_prospective import assess
from surge.integrated_shadow import market_observation,timestamp,digest,MAX_MARKET_AGE
from surge.prebreakout import features,LOOKBACK
from surge.venue_volume import domestic_bars
from surge.venue_fusion import domestic_score
from surge.close_location_replay import active
from surge.cross_venue import STEP
from surge.second_leg_replay import HORIZON,TARGET
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

MODE='close_location_prospective_v1'
WORKFLOW='.github/workflows/close-location-prospective.yml'
BRANCH='research/v10-4-5-close-location'
MODELS=('baseline','close_040')
TOP_K=3

def predict(snapshot,now):
    if snapshot['mode']!='altcoin_mapping_coverage_research_only' or set(snapshot['rows'])!=set(PROJECTS):
        raise ValueError('Unexpected universe')
    t=timestamp(snapshot['cutoff_utc'])
    if t%STEP or t>now:raise ValueError('Invalid cutoff')
    t=int(t);ready=[];states={};rows=[]
    for a,venues in sorted(snapshot['rows'].items()):
        status,bars=market_observation(venues.get('upbit'),t,now)
        states[a]=status
        if status!='ready':continue
        bars=domestic_bars(bars)
        f=features([bars[k] for k in range(t-LOOKBACK*STEP,t,STEP)],t)
        if f is None:
            states[a]='invalid_features';continue
        ready.append(a)
        flags=active(f)
        if not any(flags[k] for k in MODELS):continue
        rows.append({'asset':a,'score':domestic_score(f),'accepted':{k:flags[k] for k in MODELS},
                     'close_location':f['close_location']})
    ranks={k:[r['asset'] for r in sorted((r for r in rows if r['accepted'][k]),
           key=lambda r:(-r['score'],r['asset']))[:TOP_K]] for k in MODELS}
    status='stale' if now-t>MAX_MARKET_AGE else 'ready' if ready else 'insufficient'
    return {'mode':MODE,'source_sha256':digest(snapshot),'cutoff':t,'generated_at':now,
            'status':status,'ready_assets':ready,'source_status':states,'rows':rows,'rankings':ranks,
            'target':TARGET,'horizon_seconds':HORIZON,'promotion_allowed':False}

def validate(snapshot,pred,receipt,now):
    if pred!=predict(snapshot,pred['generated_at']):raise ValueError('Prediction mismatch')
    pub=receipt['published_at']
    if pred['status']!='ready' or not pred['cutoff']<=pred['generated_at']<=pub<=now or pub-pred['cutoff']>MAX_MARKET_AGE:
        raise ValueError('Invalid or stale receipt')
    return pub

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event'] not in ('pull_request','workflow_dispatch')
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['repository']['id']!=rid
        or run['head_repository']['id']!=rid or run['head_branch']!=BRANCH
        or run['path'].split('@')[0]!=WORKFLOW):
        raise ValueError('Unexpected source run or code revision')
    name=f"close-intent-{run_id}-{run['run_attempt']}"
    aa=artifacts(repo,run,name,4*1024*1024)
    if len(aa)!=1:raise ValueError('Missing unique intent artifact')
    a,z=download(repo,aa[0],run,rid,4*1024*1024)
    raw=members(z,{'snapshot.json':8*1024*1024,'prediction.json':128*1024})
    receipt={'published_at':utc(a['created_at']).timestamp()+1,'artifact_id':a['id'],'sha256':a['digest']}
    if receipt['published_at']<utc(run['run_started_at']).timestamp():raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),receipt

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',type=int);a=p.parse_args()
    root=Path('close-prospective-output');root.mkdir(exist_ok=False)
    def write(name,x):(root/name).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if a.run_id is None:
        s=probe();pred=predict(s,time.time())
        write('snapshot.json',s);write('prediction.json',pred)
        print('CLOSE_INTENT '+json.dumps(pred,allow_nan=False),flush=True)
    else:
        s,pred,receipt=restore(os.environ['GITHUB_REPOSITORY'],a.run_id)
        now=time.time();pub=validate(s,pred,receipt,now)
        report=assess(pred,pub,now);report['mode']='close_location_prospective_outcome_v1'
        report['receipt']=receipt
        report['limitations']+=['Top-three contemporaneous ranking comparison, not equivalent to historical all-signal cooldown replay.',
                                 'One fixed 17-project cohort; no statistical inference or promotion.']
        write('outcomes.json',report)
        print('CLOSE_OUTCOMES '+json.dumps(report,allow_nan=False),flush=True)
if __name__=='__main__':main()
