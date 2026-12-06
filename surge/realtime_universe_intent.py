"""Whole-universe research receipts; no orders or promotion."""
import argparse
import json
import os
from pathlib import Path
import time
from surge.market import utc
from surge.realtime_joint import combine,MAX_EVIDENCE_AGE
from surge.realtime_rotation import atomic,external,external_flags,grade,MAX_PUBLICATION_AGE
from surge.realtime_universe_joint import verification_plan
from surge.cross_venue import STEP
from surge.integrated_shadow import digest
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.realtime_cohort import aggregate
from surge.realtime_chain_context import fetch_context,context
from surge.evaluation_core import next_open
from surge.realtime_rotation import HORIZON

MODE='whole_universe_joint_intent_v5'
WORKFLOW='.github/workflows/realtime-universe-joint.yml'
LIMIT=32*1024*1024

def predict(snapshot,now):
    r=snapshot['report'];ext=snapshot['external']
    if r['mode']!='whole_universe_joint_research_v1' or r['status']!='diagnostic':raise ValueError('No complete capture')
    j=r['joint'];t=r['trade'];c=r['checked'];b=r['book'];obs=r['coverage']['rows']
    if b['termination']!='duration_limit' or j!=combine(t,c,b,j['available_at_ms']) or r['rows']!=j['rows']:
        raise ValueError('Joint reproduction mismatch')
    v=r['verification_plan']
    if v!=verification_plan(t,b,obs,v['limit'],v['slot']):raise ValueError('Verification selection mismatch')
    if not {x['market'] for x in c['rows']}<=set(v['selected']) or set(ext['rows'])!=set(v['selected']):
        raise ValueError('Unmatched REST/external selection')
    end=j['closed_end_ms']/1000
    if ext['cutoff']!=int(end//STEP)*STEP or not end<=j['available_at_ms']/1000<=now:
        raise ValueError('Invalid intent chronology')
    fresh=now-end<=MAX_PUBLICATION_AGE and now-j['original_trade_decision_ms']/1000<=MAX_EVIDENCE_AGE/1000
    # Recompute at actual intent generation; a wall that has aged out is not confirmation.
    current=combine(t,c,b,int(now*1000))
    rows={}
    for x in current['rows']:
        m=x['market'];status=x['status']
        flow=None if not fresh or status in ('stale_source','flow_unknown') else x['baseline_flow_watch']
        wall=None if flow is None or x['wall_flag'] is None else x['joint_research_watch']
        e=external_flags(ext,m,now) if m in ext['rows'] else None
        overseas=None if e is None or e['binance'] is None or e['coinbase'] is None else e['binance'] or e['coinbase']
        rows[m]={'status':status if fresh else 'stale_source','flow':flow,'joint':wall,'external':e,
                 'combined':None if wall is None or overseas is None else wall and overseas,
                 'chain':context(snapshot.get('chain',{'status':'not_collected'}),m,end,now) if m in ext['rows'] else None,
                 'signed_binance_joint':None if wall is None or e is None or e['binance'] is None else wall and e['binance']}
    if set(rows)!=set(obs):raise ValueError('Incomplete inventory')
    known=sum(x['flow'] is not None for x in rows.values())
    return {'mode':MODE,'cutoff':end,'generated_at':now,'status':'ready' if fresh and known else 'insufficient_or_stale',
            'source_sha256':digest(snapshot),'rows':rows,'known_flow_markets':known,'promotion_allowed':False}

def external_priority(report):
    selected=report['verification_plan']['selected']
    by_market={x['market']:x for x in report['rows']}
    # Prioritize usable confirmed local evidence, and rotate tied markets by plan order.
    order={m:i for i,m in enumerate(selected)}
    return sorted(selected,key=lambda m:(-int(by_market[m]['joint_research_watch']),
        -int(by_market[m]['baseline_flow_watch']),
        int(by_market[m]['status'] in ('flow_unknown','stale_source')),order[m]))

def create(report_path,root):
    r=json.loads(report_path.read_text())
    if r['status']!='diagnostic':raise ValueError('Capture incomplete')
    selected=external_priority(r)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as pool:
        future=pool.submit(fetch_context,selected)
        e=external(selected,r['joint']['closed_end_ms']//(STEP*1000)*STEP)
        chain=future.result()
    s={'report':r,'external':e,'chain':chain};p=predict(s,time.time())
    atomic(root/'snapshot.json',s);atomic(root/'prediction.json',p)
    print('WHOLE_INTENT '+json.dumps({'status':p['status'],'known_flow':p['known_flow_markets'],'markets':len(p['rows'])}),flush=True)
    if p['status']!='ready':raise RuntimeError('No fresh verified 1m/3m cohort')

def restore(repo,run_id,now):
    meta=api(f'repos/{repo}');rid=meta['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event'] not in ('workflow_dispatch','schedule') or run['run_attempt']!=1
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or (run['event']=='schedule' and run['head_branch']!=meta['default_branch'])
        or run['path'].split('@')[0]!=WORKFLOW):raise ValueError('Untrusted receipt revision')
    if run['head_sha']!=os.environ['GITHUB_SHA']:
        from research.universe_research_grade import verify_code
        verify_code(repo,run['head_sha'])
    aa=artifacts(repo,run,f'whole-intent-{run_id}-1',LIMIT)
    if len(aa)!=1:raise ValueError('Missing unique intent')
    a,z=download(repo,aa[0],run,rid,LIMIT)
    raw=members(z,{'snapshot.json':32*1024*1024,'prediction.json':4*1024*1024})
    s,p=[json.loads(raw[k]) for k in ('snapshot.json','prediction.json')]
    pub=utc(a['created_at']).timestamp()+1
    if (p!=predict(s,p['generated_at']) or p['status']!='ready' or not p['cutoff']<=p['generated_at']<=pub<=now
        or pub-p['cutoff']>MAX_PUBLICATION_AGE or pub<utc(run['run_started_at']).timestamp()):
        raise ValueError('Invalid or stale intent')
    return p,pub,a['id']

def auto_grade(repo,root,now):
    # Use the second preceding fixed slot so even late publications can mature.
    slot=int(now//21600)-2;start=slot*21600
    meta=api(f'repos/{repo}');branch=meta['default_branch']
    runs=api(f'repos/{repo}/actions/workflows/realtime-universe-joint.yml/runs?status=success&per_page=24')['workflow_runs']
    candidates=[];excluded=[]
    for r in runs:
        if r['event']!='schedule' or r['head_branch']!=branch or not start-3600<=utc(r['run_started_at']).timestamp()<start+21600:continue
        try:
            p,pub,aid=restore(repo,r['id'],now)
            if start<=pub<start+21600:candidates.append((pub,aid,p,r['id']))
        except (OSError,ValueError,KeyError,RuntimeError) as exc:excluded.append({'run_id':r['id'],'reason':type(exc).__name__})
    if not candidates:
        atomic(root/'cohort.json',{'status':'no_mature_verified_receipt','slot':slot,'excluded':excluded,'promotion_allowed':False});return
    pub,aid,p,source_run=min(candidates,key=lambda x:x[:2])
    if now<next_open(pub,STEP)+HORIZON+60:
        atomic(root/'cohort.json',{'status':'selected_receipt_pending','slot':slot,'artifact_id':aid,'promotion_allowed':False});return
    g=grade(p,pub,now)
    pair={'artifact_id':aid,'source_run':source_run,'prediction':p,'grade':g}
    atomic(root/'grade.json',pair);atomic(root/'cohort.json',{'status':'graded','slot':slot,'excluded':excluded,**aggregate([pair])})

def main():
    a=argparse.ArgumentParser();a.add_argument('--report',type=Path);a.add_argument('--output',type=Path,required=True)
    a.add_argument('--source-run',type=int);a.add_argument('--auto-grade',action='store_true');args=a.parse_args()
    if sum((args.report is not None,args.source_run is not None,args.auto_grade))!=1:a.error('Choose report, source run or automatic grade')
    if args.auto_grade:auto_grade(os.environ['GITHUB_REPOSITORY'],args.output,time.time())
    elif args.report is not None:create(args.report,args.output)
    else:
        now=time.time();p,pub,aid=restore(os.environ['GITHUB_REPOSITORY'],args.source_run,now)
        g=grade(p,pub,now);pair={'artifact_id':aid,'source_run':args.source_run,'prediction':p,'grade':g}
        atomic(args.output/'grade.json',pair)
        atomic(args.output/'cohort.json',aggregate([pair]))
if __name__=='__main__':main()
