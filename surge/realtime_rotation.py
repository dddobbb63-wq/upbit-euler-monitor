"""Bounded rotating whole-universe research, authenticated forward evaluation.
Never place orders; a shard is not simultaneous whole-market coverage.
"""
import argparse
import asyncio
from collections import Counter
from dataclasses import asdict
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError
from surge.market import Upbit,utc
from surge.orderbook_research import capture,MAX_MARKETS
from surge.realtime_trades import Tape,report
from surge.realtime_reconcile import reconcile
from surge.realtime_joint import combine
from surge.cross_venue import ASSETS,STEP,fetch,fetch_pair,Bar
from surge.venue_volume import anomaly,domestic_bars
from surge.integrated_shadow import digest
from surge.evaluation_core import next_open,evaluate_path
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.realtime_external_signed import signed_metrics,fetch_raw

MODE='rotating_joint_intent_v3'
WORKFLOW='.github/workflows/realtime-rotation.yml'
HORIZON=4*3600
TARGET=.05
MAX_PUBLICATION_AGE=180
RESTRICTED={401,403,418,429,451}
VENUES=('bithumb','binance','coinbase')

def plan(markets,slot):
    if type(slot) is not int or slot<0 or not markets or len(set(markets))!=len(markets) or any(not isinstance(m,str) or not m.startswith('KRW-') for m in markets):
        raise ValueError('Invalid rotation inventory')
    universe=sorted(markets)
    shards=[universe[i:i+MAX_MARKETS] for i in range(0,len(universe),MAX_MARKETS)]
    return {'universe':universe,'inventory_hash':digest(universe),'slot':slot,
            'shard_index':slot%len(shards),'shard_count':len(shards),'selected':shards[slot%len(shards)]}

def atomic(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj,allow_nan=False),encoding='utf-8')
    temp.replace(path)

def external(selected,cutoff,fetcher=fetch,clock=time.time,signed_fetch=fetch_raw):
    # Fixed six-call research budget: preserve two paired overseas slots,
    # prefer a third signed Binance observation over a second unsigned domestic slot.
    if len(set(selected))!=len(selected) or any(not isinstance(m,str) or not m.startswith('KRW-') for m in selected):
        raise ValueError('Invalid external selection')
    mapped=[m for m in selected if m[4:] in ASSETS]
    plan=[]
    for m in mapped[:2]:plan.extend(((m,'binance'),(m,'coinbase')))
    if len(mapped)>2:plan.append((mapped[2],'binance'))
    plan.extend((m,'bithumb') for m in mapped[:2])
    # For two mapped assets this retains all six prior requests.
    plan=plan[:6]
    out={m:{v:{'status':'budget_or_deadline' if m in mapped else 'unmapped'} for v in VENUES} for m in selected}
    halt=set();calls=0;deadline=clock()+30
    for m,v in plan:
        a=m[4:]
        if v in halt:
            out[m][v]={'status':'venue_halted'};continue
        if clock()>=deadline:break
        calls+=1
        try:
            if v=='binance':
                raw=signed_fetch(a,cutoff)
                r={'status':'received_signed','received_at':clock(),'raw':raw}
            else:
                bars=fetcher(v,a,cutoff-24*STEP,cutoff)
                r={'status':'received','received_at':clock(),'bars':[asdict(bars[t]) for t in sorted(bars)]}
        except HTTPError as e:
            if e.code in RESTRICTED:halt.add(v)
            r={'status':'http_error','http_status':e.code}
        except (OSError,ValueError,KeyError,TypeError,IndexError,OverflowError):
            r={'status':'unavailable'}
        out[m][v]=r
        time.sleep(.25)
    return {'cutoff':cutoff,'calls':calls,'rows':out,'allocation_policy':'signed_priority_v1',
            'planned_requests':[{ 'market':m,'venue':v} for m,v in plan]}

def external_flags(ext,m,now):
    cutoff=ext['cutoff'];result={}
    for v in VENUES:
        r=ext['rows'][m][v];flag=None
        try:
            flag=_external_flag(r,v,m,cutoff,now)
        except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError):flag=None
        result[v]=flag
    return result

def _external_flag(r,v,m,cutoff,now):
        flag=None
        if v=='binance' and r['status']=='received_signed' and m[4:] in ASSETS and cutoff<=r['received_at']<=now and now-cutoff<=600:
            f=signed_metrics(r['raw'],m[4:],cutoff)
            if f is not None:flag=f['research_flag']
        elif v!='binance' and r['status']=='received' and m[4:] in ASSETS and cutoff<=r['received_at']<=now and now-cutoff<=600:
            bars={}
            for x in r['bars']:
                b=Bar(**x)
                if b.t in bars or not cutoff-24*STEP<=b.t<cutoff or b.t%STEP:raise ValueError('Invalid external bar')
                bars[b.t]=b
            f=anomaly(bars,cutoff)
            if f is not None:flag=f['positive_confirmation']
        return flag

def predict(snapshot,now):
    p=snapshot['plan'];joint=snapshot['joint'];ext=snapshot['external']
    if p!=plan(p['universe'],p['slot']) or joint['mode']!='aligned_accumulation_book_research_v1':
        raise ValueError('Invalid source')
    if set(ext['rows'])!=set(p['selected']) or ext['cutoff']!=joint['closed_end_ms']//(STEP*1000)*STEP:
        raise ValueError('Mismatched external source')
    if 'trade' in snapshot or 'checked' in snapshot or 'book' in snapshot:
        if joint!=combine(snapshot['trade'],snapshot['checked'],snapshot['book'],joint['available_at_ms']):
            raise ValueError('Joint reproduction mismatch')
    jr={r['market']:r for r in joint['rows']}
    if len(jr)!=len(joint['rows']) or set(jr)!=set(p['selected']) or joint['available_at_ms']/1000>now:
        raise ValueError('Mismatched local shard')
    rows={}
    fresh=0<=now-joint['closed_end_ms']/1000<=MAX_PUBLICATION_AGE
    for m in p['universe']:
        if m not in jr:
            rows[m]={'status':'not_sampled','flow':None,'joint':None,'external':None,'combined':None}
            continue
        r=jr[m];status=r['status']
        if status not in ('stale_source','flow_unknown','flow_not_confirmed','flow_only_book_unknown','flow_only_book_not_confirmed','joint_research_watch'):
            raise ValueError('Invalid joint status')
        flow=None if status in ('stale_source','flow_unknown') or not fresh else r['baseline_flow_watch']
        wall=None if r['wall_flag'] is None or flow is None else r['joint_research_watch']
        e=external_flags(ext,m,now)
        overseas=None if e['binance'] is None or e['coinbase'] is None else e['binance'] or e['coinbase']
        combined=None if wall is None or overseas is None else wall and overseas
        rows[m]={'status':status if fresh else 'stale_source','flow':flow,'joint':wall,'external':e,'combined':combined}
    return {'mode':MODE,'source_sha256':digest(snapshot),'generated_at':now,'cutoff':joint['closed_end_ms']/1000,
            'status':'ready' if fresh else 'stale','rows':rows,'inventory_hash':p['inventory_hash'],
            'shard_index':p['shard_index'],'shard_count':p['shard_count'],'promotion_allowed':False}

def capture_cycle(root,slot,seconds):
    if not 600<=seconds<=900:raise ValueError('Capture requires 10..15 minutes')
    p=plan(list(Upbit().markets()),slot)
    root.mkdir(parents=True,exist_ok=False)
    atomic(root/'heartbeat.json',{'status':'capturing','started_at':time.time(),'plan':p})
    markets=set(p['selected'])
    with (root/'events.jsonl').open('x',encoding='utf-8') as raw:
        book=asyncio.run(capture(markets,seconds,raw))
    if book['termination']!='duration_limit':raise RuntimeError('Incomplete capture: '+book['termination'])
    tape=Tape(root/'tape.sqlite3')
    first=last=None
    try:
        with (root/'events.jsonl').open(encoding='utf-8') as raw:
            for line in raw:
                event=json.loads(line)
                if event['type']=='trade':
                    trade=tuple(event['trade'])
                    if tape.add(trade,'rotation'):
                        first=trade[3] if first is None else min(first,trade[3])
                        last=trade[3] if last is None else max(last,trade[3])
        if first is None:raise RuntimeError('No trade observations')
        tr=report(tape,markets,'rotation',first,last,book['decision_at_ms'])
        checked=reconcile(Upbit(),tape.db,tr,limit=len(markets))
        joint=combine(tr,checked,book,time.time_ns()//1_000_000)
    finally:tape.close()
    ext=external(p['selected'],joint['closed_end_ms']//(STEP*1000)*STEP)
    snapshot={'plan':p,'joint':joint,'external':ext,'trade':tr,'checked':checked,'book':book}
    pred=predict(snapshot,time.time())
    atomic(root/'snapshot.json',snapshot);atomic(root/'prediction.json',pred)
    atomic(root/'heartbeat.json',{'status':'completed','completed_at':time.time(),'plan':p,'counts':dict(Counter(r['status'] for r in pred['rows'].values()))})
    print('ROTATION '+json.dumps({'status':pred['status'],'shard':p['shard_index'],'shards':p['shard_count'],'markets':len(p['universe']),
                                  'sampled':len(markets),'counts':dict(Counter(r['status'] for r in pred['rows'].values()))}),flush=True)
    return pred

def metrics(pred,outcomes,pub):
    if set(pred['rows'])!=set(outcomes):raise ValueError('Incomplete outcome ledger')
    if any(r['status'] not in ('positive','negative','unknown') for r in outcomes.values()):raise ValueError('Invalid outcome state')
    rows=pred['rows'];groups={}
    def measure(names):
        c=Counter(outcomes[m]['status'] for m in names);n=len(names);p=c['positive'];u=c['unknown'];neg=c['negative']
        return {'n':n,'positive':p,'negative':neg,'unknown':u,'coverage':(p+neg)/n if n else None,
                'precision_bounds':[p/n,(p+u)/n] if n else None}
    lanes=('flow','joint','combined')+ (('signed_binance_joint',) if any('signed_binance_joint' in r for r in rows.values()) else ())
    for k in lanes:
        selected={m for m,r in rows.items() if r.get(k) is True}
        misses={m for m in rows if m not in selected}
        a=measure(selected);b=measure(misses)
        groups[k]={**a,'known_missed':b['positive'],'unselected_unknown':b['unknown'],
            'recall_bounds':[a['positive']/(a['positive']+b['positive']+b['unknown']) if a['positive']+b['positive']+b['unknown'] else None,
                             (a['positive']+a['unknown'])/(a['positive']+a['unknown']+b['positive']) if a['positive']+a['unknown']+b['positive'] else None],
            'hit_latency_seconds':[outcomes[m]['exit']-pub for m in sorted(selected) if outcomes[m]['status']=='positive']}
    support={m for m,r in rows.items() if r['flow'] is not None and r['joint'] is not None}
    support2={m for m in support if rows[m]['combined'] is not None}
    signed={m for m in support if rows[m].get('signed_binance_joint') is not None}
    # Classify each known missed hit using only the frozen signal states.
    audit={}
    for lane in lanes:
        reasons=Counter()
        for m,r in rows.items():
            if outcomes[m]['status']!='positive' or r.get(lane) is True:continue
            if r['status']=='not_sampled':reason='not_sampled'
            elif r['status']=='stale_source':reason='stale_source'
            elif r.get('flow') is None:reason='flow_unknown'
            elif not r['flow']:reason='flow_rule_rejected'
            elif lane=='flow':raise ValueError('Inconsistent flow')
            elif r.get('joint') is None:reason='book_unknown'
            elif not r['joint']:reason='book_rule_rejected'
            elif r.get(lane) is None:reason='external_unknown'
            else:reason='external_rule_rejected'
            reasons[reason]+=1
        audit[lane]=dict(reasons)
    return {'lane_miss_attribution':audit,'groups':groups,'signed_support':len(signed),'matched_joint_signed':measure({m for m in signed if rows[m]['joint']}),
            'matched_signed_binance':measure({m for m in signed if rows[m]['signed_binance_joint']}),'common_support':len(support),'matched_flow':measure({m for m in support if rows[m]['flow']}),
            'matched_joint':measure({m for m in support if rows[m]['joint']}),
            'matched_external_support':len(support2),'matched_joint_external':measure({m for m in support2 if rows[m]['joint']}),
            'matched_combined':measure({m for m in support2 if rows[m]['combined']}),
            'miss_attribution':{m:rows[m]['status'] for m in rows if outcomes[m]['status']=='positive' and rows[m]['joint'] is not True},
            'promotion_allowed':False,'sample_gate':'Requires independent prospective cohorts, >=30 days, >=300 resolved selections and >=95% outcome coverage; not evaluated here.'}

def grade(pred,pub,now,fetcher=fetch_pair):
    entry=next_open(pub,STEP);end=entry+HORIZON
    if now<end+60:raise ValueError('Outcome pending')
    outcomes={};halt=False
    for m in sorted(pred['rows']):
        o={'status':'unknown','reason':'venue_halted' if halt else 'incomplete_path'}
        if not halt:
            try:
                x=evaluate_path(domestic_bars(fetcher('upbit',m,entry,end)),pub,entry,end,STEP,TARGET,missing_policy='full_horizon')
                if x is not None:o={'status':'positive' if x.hit else 'negative','exit':x.exit,'net_return':x.net_return,'mae':x.mae}
            except HTTPError as e:
                if e.code in RESTRICTED:halt=True
                o={'status':'unknown','reason':'http_error'}
            except (OSError,ValueError,KeyError,TypeError):o={'status':'unknown','reason':'collection_error'}
            time.sleep(.25)
        outcomes[m]=o
    return {'entry':entry,'end':end,'publication':pub,'prediction_sha256':digest(pred),'outcomes':outcomes,'metrics':metrics(pred,outcomes,pub)}

def restore(repo,run_id,now):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event']!='workflow_dispatch' or run['run_attempt']!=1
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=WORKFLOW):raise ValueError('Untrusted or changed source revision')
    aa=artifacts(repo,run,f'rotation-intent-{run_id}-1',8*1024*1024)
    if len(aa)!=1:raise ValueError('Missing unique intent')
    a,z=download(repo,aa[0],run,rid,8*1024*1024)
    raw=members(z,{'snapshot.json':8*1024*1024,'prediction.json':2*1024*1024})
    s,p=[json.loads(raw[k]) for k in ('snapshot.json','prediction.json')]
    pub=utc(a['created_at']).timestamp()+1
    if (not {'trade','checked','book'}<=set(s) or p!=predict(s,p['generated_at']) or p['status']!='ready' or not p['cutoff']<=p['generated_at']<=pub<=now
        or pub-p['cutoff']>MAX_PUBLICATION_AGE or pub<utc(run['run_started_at']).timestamp()):
        raise ValueError('Invalid frozen intent')
    return p,pub

def main():
    a=argparse.ArgumentParser();a.add_argument('--slot',type=int);a.add_argument('--seconds',type=int,default=720)
    a.add_argument('--output',type=Path,required=True);a.add_argument('--state',type=Path);a.add_argument('--source-run',type=int);args=a.parse_args()
    if args.source_run is not None:
        now=time.time();p,pub=restore(os.environ['GITHUB_REPOSITORY'],args.source_run,now)
        atomic(args.output/'grade.json',grade(p,pub,now));return
    if args.state is not None:
        if args.slot is not None:a.error('Use state or slot')
        import fcntl
        args.state.parent.mkdir(parents=True,exist_ok=True)
        with args.state.with_suffix('.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            slot=json.loads(args.state.read_text())['next_slot'] if args.state.exists() else 0
            root=args.output/f'{slot}-{time.time_ns()}'
            try:capture_cycle(root,slot,args.seconds)
            except Exception as exc:
                atomic(root/'heartbeat.json',{'status':'failed','failed_at':time.time(),'reason':type(exc).__name__})
                raise
            atomic(args.state,{'next_slot':slot+1,'last_completed_at':time.time(),'last_output':str(root)})
    else:
        if args.slot is None:a.error('Specify slot')
        capture_cycle(args.output,args.slot,args.seconds)
if __name__=='__main__':main()
