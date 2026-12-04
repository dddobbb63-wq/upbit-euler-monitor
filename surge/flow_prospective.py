"""Candidate-linked prospective flow confirmation; both arms share support and receipt."""
import argparse
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from surge.marketwide_close import collect as collect_market,predict as candle_predict
from surge.microstructure_research import Client,collect_trades,collect_books,normalize_ticks,reconcile,trade_metrics,book,book_change
from surge.microstructure_audit import flow_gate
from surge.cross_venue import normalize,STEP
from surge.integrated_shadow import digest,timestamp,MAX_MARKET_AGE
from surge.research_audit import compare
from surge.altcoin_prospective import assess
from surge.second_leg_replay import TARGET,HORIZON
from surge.shadow_auto_eval import api,artifacts,download,members

MODE='flow_confirmation_prospective_v1'
BRANCH='research/v10-7-2-flow-prospective'
WORKFLOW='.github/workflows/flow-prospective.yml'
LIMIT=4
MARGIN=45
MODELS=('candle_common','flow_confirmed')

def candidates(p):
    if p['status']!='ready':return []
    return sorted((r for r in p['rows'] if r['accepted']['close_040']),
                  key=lambda r:(-r['score'],r['asset']))[:LIMIT]

def rank(rows):
    common=[r for r in rows if r['flow_gate'] in ('positive_confirmation','not_confirmed')]
    common=sorted(common,key=lambda r:(-r['score'],r['asset']))
    return {'candle_common':[r['asset'] for r in common[:1]],
            'flow_confirmed':[r['asset'] for r in common if r['flow_gate']=='positive_confirmation'][:1]}

def verify_trade(m,tr,source,t,now):
    if tr['status']!='verified':return 'unavailable',None
    received=timestamp(tr['received_at_utc'])
    if not t<=received<=now or timestamp(tr['cutoff_utc'])!=t:raise ValueError('Trade chronology')
    b=normalize('upbit',tr['candles'],t-600,t,m)
    prior={r['t']:r for r in source['bars'] if t-600<=r['t']<t}
    from dataclasses import asdict
    compare(prior,{k:asdict(v) for k,v in b.items()})
    rows,covered=normalize_ticks(tr['pages'],m,t-600,t,received)
    if not covered or not reconcile(rows,b,t-600,t):raise ValueError('Unverified trade path')
    metrics=trade_metrics(rows,t)
    compare(tr['metrics'],metrics);compare(tr['observed_trades'],len(rows))
    return flow_gate(metrics['3']),metrics['3']

def verify_book(m,b,t,now):
    if b['status'] not in ('observed','insufficient_distinct_snapshots'):return None
    raw=b['raw_samples']
    if any(not t<=x['received_at']<=now for x in raw):raise ValueError('Book chronology')
    if any(a['received_at']>=z['received_at'] for a,z in zip(raw,raw[1:])):raise ValueError('Book receipt order')
    samples=[book(x['raw'],m,x['received_at']) for x in raw]
    change=book_change(samples)
    compare(b['samples'],samples);compare(b['change'],change)
    if b['status']!=('observed' if change is not None else 'insufficient_distinct_snapshots'):
        raise ValueError('Book status mismatch')
    return change

def predict(snapshot,now):
    s=snapshot['market'];at=snapshot['candle_generated_at']
    if at>now:raise ValueError('Future candle decision')
    p=candle_predict(s,at);t=p['cutoff']
    chosen=candidates(p);observed=snapshot['microstructure']
    if set(observed)!={r['asset'] for r in chosen}:raise ValueError('Candidate universe mismatch')
    rows=[]
    for r in chosen:
        m=r['asset'];raw=observed[m]
        for key in ('trades','book'):
            x=raw[key]
            if x['status']=='verified' and timestamp(x['received_at_utc'])<at:raise ValueError('Trade receipt precedes selection')
            if key=='book' and any(z['received_at']<at for z in x.get('raw_samples',[])):raise ValueError('Book receipt precedes selection')
        gate,metrics=verify_trade(m,raw['trades'],s['rows'][m],t,now)
        change=verify_book(m,raw['book'],t,now)
        rows.append({'asset':m,'score':r['score'],'flow_gate':gate,'flow_3m':metrics,'book_change':change})
    ranks=rank(rows)
    status='stale' if now-t>MAX_MARKET_AGE else 'diagnostic' if p['status']!='ready' else 'no_candidates' if not chosen else 'ready' if ranks['candle_common'] else 'no_common_support'
    return {'mode':MODE,'source_sha256':digest(snapshot),'cutoff':t,'generated_at':now,'status':status,
            'candle_ready_count':p['ready_count'],'candle_candidate_count':len(chosen),
            'rows':rows,'rankings':ranks,'target':TARGET,'horizon_seconds':HORIZON,
            'promotion_allowed':False}

def capture():
    s=collect_market();at=time.time();p=candle_predict(s,at);t=p['cutoff'];client=Client();out={}
    for r in candidates(p):
        m=r['asset'];row={}
        for key,fn in (('trades',lambda:collect_trades(client,m,t)),('book',lambda:collect_books(client,m))):
            if client.halted is not None:row[key]={'status':'venue_halted'};continue
            if time.time()>=t+MAX_MARKET_AGE-MARGIN:row[key]={'status':'deadline_not_collected'};continue
            try:row[key]=fn()
            except HTTPError as e:row[key]={'status':'http_error','http_status':e.code}
            except (OSError,ValueError,TypeError,KeyError,IndexError):row[key]={'status':'unavailable'}
        out[m]=row
    return {'market':s,'candle_generated_at':at,'microstructure':out,
            'micro_requests':client.calls,'micro_halted':client.halted}

def validate(s,p,r,now):
    if p!=predict(s,p['generated_at']):raise ValueError('Prediction mismatch')
    pub=r['published_at']
    if p['status'] not in ('ready','no_candidates','no_common_support') or not p['cutoff']<=p['generated_at']<=pub<=now or pub-p['cutoff']>MAX_MARKET_AGE:
        raise ValueError('Invalid or stale receipt')
    return pub

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];r=api(f'repos/{repo}/actions/runs/{run_id}')
    if (r['id']!=run_id or r['conclusion']!='success' or r['event'] not in ('pull_request','workflow_dispatch')
        or r['head_sha']!=os.environ['GITHUB_SHA'] or r['head_branch']!=BRANCH
        or r['repository']['id']!=rid or r['head_repository']['id']!=rid or r['path'].split('@')[0]!=WORKFLOW):
        raise ValueError('Unexpected source run')
    aa=artifacts(repo,r,f"flow-intent-{run_id}-{r['run_attempt']}",16*1024*1024)
    if len(aa)!=1:raise ValueError('Missing unique receipt')
    a,z=download(repo,aa[0],r,rid,16*1024*1024)
    raw=members(z,{'snapshot.json':32*1024*1024,'prediction.json':256*1024})
    receipt={'published_at':timestamp(a['created_at'])+1,'artifact_id':a['id'],'sha256':a['digest']}
    if receipt['published_at']<timestamp(r['run_started_at']):raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),receipt

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',type=int);a=p.parse_args()
    root=Path('flow-prospective-output');root.mkdir(exist_ok=False)
    def write(n,v):(root/n).write_text(json.dumps(v,allow_nan=False),encoding='utf-8')
    if a.run_id is None:
        s=capture();pred=predict(s,time.time())
        write('snapshot.json',s);write('prediction.json',pred)
        print('FLOW_INTENT '+json.dumps({**pred,'market_requests':s['market']['logical_requests'],'micro_requests':s['micro_requests']},allow_nan=False),flush=True)
    else:
        s,pred,r=restore(os.environ['GITHUB_REPOSITORY'],a.run_id)
        now=time.time();pub=validate(s,pred,r,now)
        if now<pub+HORIZON+60:raise ValueError('Pending maturity')
        out=assess(pred,pub,now,market_for=lambda m:m)
        out.update(mode='flow_confirmation_outcomes_v1',receipt=r)
        out['limitations']+=['Same supported cohort and publication; confirmation arm can abstain.',
                             'Three-minute flow gate chosen from prior diagnostic, prospective benefit unproven.',
                             'Book observations retained but not used for ranking. No actual fills.']
        write('outcomes.json',out);print('FLOW_OUTCOMES '+json.dumps(out,allow_nan=False),flush=True)
if __name__=='__main__':main()
