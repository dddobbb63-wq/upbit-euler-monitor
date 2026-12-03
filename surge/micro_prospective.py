"""Fixed prospective microstructure hypotheses on common observed support."""
from collections import Counter
from pathlib import Path
import argparse
import json
import os
import time
from urllib.error import HTTPError
from surge.microstructure_research import collect,MARKETS,RESTRICTED,normalize_ticks,reconcile,trade_metrics,book,book_change
from surge.cross_venue import get,normalize,iso,STEP
from surge.integrated_shadow import timestamp,digest
from surge.venue_volume import domestic_bars
from surge.prebreakout import features,flags
from surge.altcoin_prospective import assess
from surge.second_leg_replay import HORIZON,TARGET
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

MODE='microstructure_prospective_v1'
BRANCH='research/v10-7-1-micro-comparison'
WORKFLOW='.github/workflows/micro-prospective.yml'
MODELS=('candle_common','signed_common','combined_common','book_confirmed_common')
AGE=600
MIN_BUY_BASE=1e6
MIN_RECENT_TURNOVER=3e6
MIN_RECENT_COUNT=10

def signed(m):
    a=m['3'];b=m['5'];r=a['recent'];p=a['prior']
    return (p['buy_krw']>=MIN_BUY_BASE and r['turnover_krw']>=MIN_RECENT_TURNOVER
            and r['count']>=MIN_RECENT_COUNT and a['buy_acceleration'] is not None
            and a['buy_acceleration']>=2 and r['buy_share'] is not None and r['buy_share']>=.6
            and r['cvd_krw']>0 and b['recent']['cvd_krw']>0)

def book_confirmation(change,samples):
    return (change['top5_ask_change']<=-.1 and change['top5_bid_change']>=-.1
            and change['imbalance_change']>0 and samples[-1]['spread_bps']<=50
            and change['spread_bps_change']<=5)

def capture():
    micro=collect();t=int(timestamp(micro['cutoff_utc']));parents={}
    halted=micro['halted'];calls=0
    for m in MARKETS:
        if halted:
            parents[m]={'status':'venue_halted'};continue
        if time.time()-t>AGE-45:
            parents[m]={'status':'deadline'};continue
        calls+=1
        try:
            raw=get('upbit','/candles/minutes/5',market=m,count=24,to=iso(t))
            parents[m]={'status':'collected','raw':raw,'received_at':time.time()}
        except HTTPError as e:
            parents[m]={'status':'http_error','code':e.code}
            if e.code in RESTRICTED:halted=e.code
        except (OSError,ValueError,KeyError,TypeError):parents[m]={'status':'unavailable'}
        time.sleep(.25)
    return {'mode':'micro_joint_raw_v1','micro':micro,'parents':parents,
            'requests':micro['requests']+calls,'halted':halted}

def predict(s,now):
    if s['mode']!='micro_joint_raw_v1':raise ValueError('Wrong source')
    micro=s['micro'];t=int(timestamp(micro['cutoff_utc']))
    if t%STEP or t>now or set(micro['rows'])!=set(MARKETS) or set(s['parents'])!=set(MARKETS):
        raise ValueError('Invalid universe or chronology')
    rows={};ranks={k:[] for k in MODELS}
    for m in MARKETS:
        r=micro['rows'][m];p=s['parents'][m];tr=r['trades'];bk=r['book']
        row={'status':'unavailable'}
        rows[m]=row
        if p['status']!='collected' or tr['status']!='verified' or bk['status']!='observed':continue
        received=timestamp(tr['received_at_utc'])
        if not t<=received<=now or not t<=p['received_at']<=now:raise ValueError('Invalid receipt time')
        bars=normalize('upbit',p['raw'],t-24*STEP,t,m)
        if len(bars)!=24:row['status']='insufficient_candles';continue
        last=normalize('upbit',tr['candles'],t-600,t,m)
        if last!={k:bars[k] for k in range(t-600,t,STEP)}:
            row['status']='independent_candle_mismatch';continue
        ticks,covered=normalize_ticks(tr['pages'],m,t-600,t,received)
        if not covered or not reconcile(ticks,last,t-600,t):
            row['status']='unreconciled';continue
        metrics=trade_metrics(ticks,t)
        if metrics!=tr['metrics']:raise ValueError('Trade metric mismatch')
        samples=[]
        for raw in bk['raw_samples']:
            if not t<=raw['received_at']<=now or now-raw['received_at']>AGE:
                raise ValueError('Invalid book time')
            samples.append(book(raw['raw'],m,raw['received_at']))
        change=book_change(samples)
        if change is None or samples!=bk['samples'] or change!=bk['change']:
            raise ValueError('Book metric mismatch')
        db=domestic_bars(bars);f=features([db[k] for k in range(t-24*STEP,t,STEP)],t)
        if f is None:row['status']='invalid_features';continue
        c=flags(f)['compression'];a=signed(metrics);b=book_confirmation(change,samples)
        accepted=dict(zip(MODELS,(c,a,c and a,c and a and b)))
        row.update(status='common_ready',accepted=accepted,metrics=metrics,book_change=change)
        for k,yes in accepted.items():
            if yes:ranks[k].append(m)
    ready=sum(r['status']=='common_ready' for r in rows.values())
    return {'mode':MODE,'source_sha256':digest(s),'cutoff':t,'generated_at':now,
            'status':'stale' if now-t>AGE else 'ready' if ready else 'insufficient',
            'common_ready':ready,'rows':rows,'rankings':ranks,'target':TARGET,
            'horizon_seconds':HORIZON,'promotion_allowed':False}

def validate(s,p,r,now):
    if p!=predict(s,p['generated_at']):raise ValueError('Prediction mismatch')
    pub=r['published_at']
    if p['status']!='ready' or not p['cutoff']<=p['generated_at']<=pub<=now or pub-p['cutoff']>AGE:
        raise ValueError('Stale or invalid publication')
    return pub

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event'] not in ('pull_request','workflow_dispatch')
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['head_branch']!=BRANCH
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=WORKFLOW):raise ValueError('Unexpected source run')
    aa=artifacts(repo,run,f"micro-intent-{run_id}-{run['run_attempt']}",8*1024*1024)
    if len(aa)!=1:raise ValueError('Missing receipt')
    a,z=download(repo,aa[0],run,rid,8*1024*1024)
    raw=members(z,{'snapshot.json':32*1024*1024,'prediction.json':1024*1024})
    r={'published_at':utc(a['created_at']).timestamp()+1,'artifact_id':a['id'],'sha256':a['digest']}
    if r['published_at']<utc(run['run_started_at']).timestamp():raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),r

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',type=int);a=p.parse_args()
    root=Path('micro-prospective-output');root.mkdir(exist_ok=False)
    def write(n,x):(root/n).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if a.run_id is None:
        s=capture();pred=predict(s,time.time());write('snapshot.json',s);write('prediction.json',pred)
        print('MICRO_INTENT '+json.dumps({k:v for k,v in pred.items() if k!='rows'}|{'requests':s['requests'],
              'statuses':{m:r['status'] for m,r in pred['rows'].items()}},allow_nan=False),flush=True)
    else:
        s,p,r=restore(os.environ['GITHUB_REPOSITORY'],a.run_id);now=time.time();pub=validate(s,p,r,now)
        out=assess(p,pub,now,market_for=lambda m:m)
        out.update(mode='micro_prospective_outcomes_v1',receipt=r)
        out['limitations']+=['Fixed four-market diagnostic cohort; not all-market recall.',
                             'Hypothesis thresholds exploratory; shared observed support and no market-wide ranking.',
                             'Book changes are observed snapshots, not cancellation or absorption evidence.']
        write('outcomes.json',out);print('MICRO_OUTCOMES '+json.dumps(out,allow_nan=False),flush=True)
if __name__=='__main__':main()
