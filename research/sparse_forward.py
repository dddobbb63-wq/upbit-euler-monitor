"""Fresh sparse-model prospective pilot, separate from the live surge tree."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import os
import time
from urllib.error import HTTPError
from surge.cross_venue import get,normalize,iso
from surge.market import Candle,utc
from surge.marketwide_close import eligibility
from surge.close_location_replay import active
from surge.integrated_shadow import digest
from surge.second_leg_replay import STEP,HOUR,HORIZON,TARGET
from surge.shadow_auto_eval import api,artifacts,download,members
from research.sparse_event_replay import sparse_features,parent_matches
from research.sparse_selectivity import describe,screens
from research.sparse_label_audit import observed_outcome,summarize

MODE='sparse_forward_v1'
BRANCH='research/v10-9-4-sparse-forward'
WORKFLOW='.github/workflows/sparse-forward.yml'
SEED='sparse-forward-v1-20261204'
SIZE=32
MAX_AGE=600
MAX_CALLS=1+2*SIZE
MODELS=('original','persistence','joint')
RESTRICTED={403,418,429,451}

def pool(listing):
    if any(m!=r['market'] for m,r in listing.items()):raise ValueError('Listing identity')
    eligible=[m for m,r in listing.items() if eligibility(r)=='eligible']
    return sorted(eligible,key=lambda m:(sha256((SEED+':'+m).encode()).hexdigest(),m))[:SIZE]

class Client:
    def __init__(self,fetch=get):
        self.fetch=fetch;self.calls=0;self.halted=None
    def request(self,path,**kwargs):
        if self.halted or self.calls>=MAX_CALLS:raise OSError('Budget or venue halt')
        self.calls+=1
        try:return self.fetch('upbit',path,**kwargs)
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted=e.code
            raise
        finally:time.sleep(.25)

def candles(raw,market,start,end,step):
    rows=normalize('upbit',raw,start,end,market)
    if any(t%step for t in rows):raise ValueError('Unaligned candle')
    return {t:Candle(t,b.o,b.h,b.l,b.c,b.v,b.q) for t,b in rows.items()}

def collect_pair(client,m,a,b):
    raw5=client.request('/candles/minutes/5',market=m,count=(b-a)//STEP,to=iso(b))
    raw1=client.request('/candles/minutes/60',market=m,count=(b-a)//HOUR,to=iso(b))
    return {'status':'received','received_at':time.time(),'m5':raw5,'h1':raw1}

def collect():
    client=Client();t=(int(time.time())-60)//HOUR*HOUR
    raw=client.request('/market/all',is_details='true');received=time.time()
    if not isinstance(raw,list):raise ValueError('Invalid listing')
    listing={}
    for r in raw:
        m=r['market']
        if not m.startswith('KRW-'):continue
        if m in listing:raise ValueError('Duplicate market')
        listing[m]=r
    rows={}
    for m in pool(listing):
        if client.halted:rows[m]={'status':'venue_halted'};continue
        if time.time()>t+MAX_AGE-45:rows[m]={'status':'deadline'};continue
        try:rows[m]=collect_pair(client,m,t-2*HOUR,t)
        except (OSError,ValueError,KeyError,TypeError):rows[m]={'status':'unavailable'}
    return {'mode':MODE,'cutoff':t,'listing_received_at':received,'listing':listing,'rows':rows,
            'requests':client.calls,'halted':client.halted}

def predict(s,now):
    t=s['cutoff']
    if s['mode']!=MODE or type(t) is not int or t%HOUR or not t<=s['listing_received_at']<=now:
        raise ValueError('Invalid source chronology')
    markets=pool(s['listing'])
    if set(markets)!=set(s['rows']) or not 1<=s['requests']<=MAX_CALLS:raise ValueError('Source universe or budget')
    states={};rows=[];rankings={k:[] for k in MODELS}
    for m in markets:
        r=s['rows'][m]
        if r['status']!='received':states[m]=r['status'];continue
        if not s['listing_received_at']<=r['received_at']<=now:raise ValueError('Receipt chronology')
        raw=candles(r['m5'],m,t-2*HOUR,t,STEP)
        parents=candles(r['h1'],m,t-2*HOUR,t,HOUR)
        state,f=sparse_features(raw,parents,set(parents),t);states[m]=state
        if state!='sparse_ready' or not active(f)['close_040']:continue
        ff=describe(raw,parents,set(parents),t);flags=screens(ff)
        rows.append({'market':m,'features':ff,'screens':flags})
        for k in MODELS:
            if flags[k]:rankings[k].append(m)
    status='stale' if now-t>MAX_AGE else 'partial' if any(s['rows'][m]['status']!='received' for m in markets) else 'ready'
    return {'mode':MODE,'source_sha256':digest(s),'cutoff':t,'generated_at':now,'status':status,
            'markets':markets,'states':states,'counts':dict(Counter(states.values())),
            'rows':rows,'rankings':rankings,'target':TARGET,'horizon_seconds':HORIZON,'promotion_allowed':False}

def validate(s,p,pub,now):
    if p!=predict(s,p['generated_at']):raise ValueError('Prediction changed')
    if p['status']!='ready' or not p['cutoff']<=p['generated_at']<=pub<=now or pub-p['cutoff']>MAX_AGE:
        raise ValueError('Invalid or stale publication')
    return pub

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event'] not in ('pull_request','workflow_dispatch')
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['head_branch']!=BRANCH
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=WORKFLOW):raise ValueError('Unexpected run or revision')
    aa=artifacts(repo,run,f"sparse-forward-intent-{run_id}-{run['run_attempt']}",8*1024*1024)
    if len(aa)!=1:raise ValueError('Missing unique receipt')
    a,z=download(repo,aa[0],run,rid,8*1024*1024)
    raw=members(z,{'snapshot.json':16*1024*1024,'prediction.json':512*1024})
    pub=utc(a['created_at']).timestamp()+1
    if pub<utc(run['run_started_at']).timestamp():raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),pub

def grade(p,pub,now,client):
    aligned=int(pub//STEP)*STEP
    end=aligned+HORIZON;a=aligned//HOUR*HOUR;b=((end-1)//HOUR+1)*HOUR
    if now<b+60:raise ValueError('Containing outcome hours not mature')
    outcomes={};evidence={}
    for m in sorted(set().union(*map(set,p['rankings'].values()))):
        unknown={'status':'collection_unknown','positive':None,'net_return':None}
        if client.halted:outcomes[m]=unknown;continue
        try:
            r=collect_pair(client,m,a,b);evidence[m]=r
            raw=candles(r['m5'],m,a,b,STEP);parents=candles(r['h1'],m,a,b,HOUR)
            good={h for h,parent in parents.items() if parent_matches(parent,[raw[k] for k in range(h,h+HOUR,STEP) if k in raw])}
            outcomes[m]=observed_outcome(raw,good,aligned)
        except (OSError,ValueError,KeyError,TypeError):outcomes[m]=unknown
    return {'mode':'sparse_forward_outcomes_v1','publication':pub,'outcome_stop':end,
            'outcomes':outcomes,'evidence':evidence,'requests':client.calls,
            'groups':{k:summarize([outcomes[m] for m in p['rankings'][k]]) for k in MODELS},
            'promotion_allowed':False}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run-id',type=int);args=parser.parse_args()
    root=Path('sparse-forward-output');root.mkdir(exist_ok=False)
    def write(n,x):(root/n).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if args.run_id is None:
        s=collect();p=predict(s,time.time());write('snapshot.json',s);write('prediction.json',p)
        print('SPARSE_FORWARD '+json.dumps(p,allow_nan=False),flush=True)
    else:
        s,p,pub=restore(os.environ['GITHUB_REPOSITORY'],args.run_id);now=time.time();validate(s,p,pub,now)
        r=grade(p,pub,now,Client());write('outcomes.json',r)
        print('SPARSE_FORWARD_GRADE '+json.dumps({k:v for k,v in r.items() if k!='evidence'},allow_nan=False),flush=True)
if __name__=='__main__':main()
