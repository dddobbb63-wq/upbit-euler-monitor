"""Matched, time-aligned prospective test of signed-flow ranking.
Orderbook snapshots are retained as diagnostic evidence, not score inputs.
"""
import argparse
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from surge.marketwide_close import collect as collect_market,predict as market_prediction
from surge.microstructure_research import (Client,collect_trades,collect_books,
    normalize_ticks,reconcile,trade_metrics,book,book_change,MAX_CALLS,RESTRICTED)
from surge.cross_venue import normalize,STEP
from surge.integrated_shadow import digest,timestamp,MAX_MARKET_AGE
from surge.altcoin_prospective import assess
from surge.second_leg_replay import TARGET,HORIZON
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

MODE='microstructure_matched_prospective_v1'
BRANCH='research/v10-7-1-microstructure-fusion'
WORKFLOW='.github/workflows/microstructure-fusion.yml'
MAX_POOL=4
BONUS_CAP=10.
MIN_PRIOR_BUY=1_000_000.
MIN_COUNT=5
MARGIN=45

def pool(pred):
    if pred['status']!='ready':return []
    return [r['asset'] for r in sorted((r for r in pred['rows'] if r['accepted']['close_040']),
            key=lambda r:(-r['score'],r['asset']))[:MAX_POOL]]

def strength(metrics):
    a=metrics['3'];b=metrics['5'];recent=a['recent'];prior=a['prior']
    if (min(recent['count'],prior['count'])<MIN_COUNT or prior['buy_krw']<MIN_PRIOR_BUY
        or a['buy_acceleration'] is None or recent['buy_share'] is None or b['recent']['buy_share'] is None):
        return None
    positive=(recent['buy_share']>=.60 and a['buy_acceleration']>=1.5
              and b['recent']['buy_share']>=.55 and b['recent']['cvd_krw']>0)
    if not positive:return 0.
    # Fixed bounded research hypothesis: cap the influence of extreme ratios.
    return BONUS_CAP*(.5+.5*min(1.,max(0.,(a['buy_acceleration']-1.5)/3.5)))

def verify_trades(record,market,cutoff,now,source):
    if record.get('status')!='verified':return record.get('status','unavailable'),None
    received=timestamp(record['received_at_utc'])
    if timestamp(record['cutoff_utc'])!=cutoff or not cutoff<=received<=now:
        raise ValueError('Invalid trade chronology')
    bars=normalize('upbit',record['candles'],cutoff-600,cutoff,market)
    old={r['t']:r for r in source['bars']}
    # The independently requested last two parent candles must agree with
    # the original closed marketwide snapshot; never revise past features.
    from dataclasses import asdict
    if any(old.get(t)!=asdict(b) for t,b in bars.items()):raise ValueError('Parent candle changed')
    rows,covered=normalize_ticks(record['pages'],market,cutoff-600,cutoff,received)
    if not covered or not reconcile(rows,bars,cutoff-600,cutoff):
        raise ValueError('Unverified claimed trades')
    metrics=trade_metrics(rows,cutoff)
    if metrics!=record['metrics'] or len(rows)!=record['observed_trades']:
        raise ValueError('Trade metric reproduction mismatch')
    bonus=strength(metrics)
    return ('insufficient_flow_baseline' if bonus is None else 'observed'),bonus

def verify_book(record,market,cutoff,now):
    status=record.get('status','unavailable')
    if status not in ('observed','insufficient_distinct_snapshots'):return status
    rr=record['raw_samples']
    if any(not cutoff<=r['received_at']<=now for r in rr):raise ValueError('Book chronology')
    samples=[book(r['raw'],market,r['received_at']) for r in rr]
    change=book_change(samples)
    if samples!=record['samples'] or change!=record['change'] or (change is not None)!=(status=='observed'):
        raise ValueError('Book reproduction mismatch')
    return status

def assemble(snapshot,now):
    source=snapshot['market'];pred=snapshot['domestic_prediction']
    if pred!=market_prediction(source,pred['generated_at']):raise ValueError('Domestic prediction mismatch')
    cutoff=pred['cutoff'];selected=pool(pred)
    if set(snapshot['micro'])!=set(selected) or not cutoff<=pred['generated_at']<=now:
        raise ValueError('Pool or chronology mismatch')
    by_asset={r['asset']:r for r in pred['rows']};rows=[]
    for m in selected:
        raw=snapshot['micro'][m]
        st,bonus=verify_trades(raw['trades'],m,cutoff,now,source['rows'][m])
        bs=verify_book(raw['book'],m,cutoff,now)
        score=by_asset[m]['score']
        rows.append({'asset':m,'domestic_score':score,'flow_status':st,'book_status':bs,
                     'flow_bonus':bonus,'fusion_score':score+bonus if bonus is not None else None})
    common=[r for r in rows if r['flow_bonus'] is not None]
    def rank(rs,key):return [r['asset'] for r in sorted(rs,key=lambda r:(-r[key],r['asset']))[:1]]
    ranks={'domestic_all':rank(rows,'domestic_score'),'domestic_common':rank(common,'domestic_score'),
           'flow_common':rank(common,'fusion_score')}
    status='stale' if now-cutoff>MAX_MARKET_AGE else 'diagnostic' if pred['status']!='ready' else 'ready'
    return {'mode':MODE,'source_sha256':digest(snapshot),'cutoff':cutoff,'generated_at':now,
            'status':status,'pool':selected,'rows':rows,'rankings':ranks,
            'competitive':len(common)>=2,'rank_changed':ranks['domestic_common']!=ranks['flow_common'],
            'target':TARGET,'horizon_seconds':HORIZON,'promotion_allowed':False}

def capture():
    source=collect_market();pred=market_prediction(source,time.time());t=pred['cutoff']
    client=Client();client.halted=source['halted']
    rows={}
    for m in pool(pred):
        row={}
        for key,fn in (('trades',lambda:collect_trades(client,m,t)),('book',lambda:collect_books(client,m))):
            if client.halted is not None:row[key]={'status':'venue_halted'};continue
            if time.time()>=t+MAX_MARKET_AGE-MARGIN:row[key]={'status':'deadline_not_collected'};continue
            try:row[key]=fn()
            except HTTPError as e:row[key]={'status':'http_error','http_status':e.code}
            except (OSError,ValueError,KeyError,TypeError,IndexError):row[key]={'status':'unavailable'}
        rows[m]=row
    return {'market':source,'domestic_prediction':pred,'micro':rows,'micro_requests':client.calls,
            'micro_budget':MAX_CALLS,'halted':client.halted}

def validate(snapshot,pred,receipt,now):
    if pred!=assemble(snapshot,pred['generated_at']):raise ValueError('Prediction mismatch')
    pub=receipt['published_at']
    if pred['status']!='ready' or not pred['cutoff']<=pred['generated_at']<=pub<=now or pub-pred['cutoff']>MAX_MARKET_AGE:
        raise ValueError('Invalid or stale receipt')
    return pub

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event'] not in ('pull_request','workflow_dispatch')
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['head_branch']!=BRANCH
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=WORKFLOW):raise ValueError('Unexpected source run or changed revision')
    aa=artifacts(repo,run,f"micro-intent-{run_id}-{run['run_attempt']}",16*1024*1024)
    if len(aa)!=1:raise ValueError('Missing unique receipt')
    a,z=download(repo,aa[0],run,rid,16*1024*1024)
    raw=members(z,{'snapshot.json':32*1024*1024,'prediction.json':512*1024})
    receipt={'published_at':utc(a['created_at']).timestamp()+1,'artifact_id':a['id'],'sha256':a['digest']}
    if receipt['published_at']<utc(run['run_started_at']).timestamp():raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),receipt

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',type=int);a=p.parse_args()
    root=Path('micro-fusion-output');root.mkdir(exist_ok=False)
    def write(name,x):(root/name).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if a.run_id is None:
        s=capture();pred=assemble(s,time.time())
        write('snapshot.json',s);write('prediction.json',pred)
        print('MICRO_INTENT '+json.dumps({**pred,'market_requests':s['market']['logical_requests'],
              'micro_requests':s['micro_requests'],'halted':s['halted']},allow_nan=False),flush=True)
    else:
        s,pred,receipt=restore(os.environ['GITHUB_REPOSITORY'],a.run_id)
        now=time.time();pub=validate(s,pred,receipt,now)
        result=assess(pred,pub,now,market_for=lambda m:m)
        result.update(mode='microstructure_matched_outcomes_v1',receipt=receipt,
                      competitive=pred['competitive'],rank_changed=pred['rank_changed'])
        result['limitations']+=['Compare domestic_common with flow_common only on identical verified flow support.',
            'Noncompetitive or unchanged ranks cannot show incremental ranking benefit.',
            'No book score; observed depth is not absorption or cancellation evidence.']
        write('outcomes.json',result)
        print('MICRO_OUTCOMES '+json.dumps(result,allow_nan=False),flush=True)
if __name__=='__main__':main()
