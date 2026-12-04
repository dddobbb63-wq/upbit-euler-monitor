"""Authenticate pinned sparse-forward receipts, then grade mature cohorts only."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import time
from surge.shadow_auto_eval import api,download,members
from surge.market import utc
from surge.second_leg_replay import STEP,HOUR,HORIZON
from research.sparse_forward import MODELS,WORKFLOW,BRANCH,validate,grade,Client
from research.sparse_label_audit import summarize

PINS=(
    {'run':47286528879,'artifact':15818281693,
     'head':'1d65c3f83096ec6a8dc86c830d65fb190023adda',
     'digest':'sha256:6235ba3f4cc820a5cc79325ecb6ff8dee9b6e48ab2dbb468d9ea0c2f19414a53'},
)
DEPENDENCIES=('surge/','research/sparse_forward.py','research/sparse_event_replay.py',
              'research/sparse_selectivity.py','research/sparse_label_audit.py')

def code_parity(head):
    subprocess.run(['git','diff','--exit-code',head,'HEAD','--',*DEPENDENCIES],
                   check=True,capture_output=True)

def load(repo,pin,now):
    code_parity(pin['head'])
    rid=api(f'repos/{repo}')['id'];run=api(f"repos/{repo}/actions/runs/{pin['run']}")
    if (run['id']!=pin['run'] or run['conclusion']!='success'
        or run['event'] not in ('pull_request','workflow_dispatch')
        or run['head_sha']!=pin['head'] or run['head_branch']!=BRANCH
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=WORKFLOW):
        raise ValueError('Unexpected receipt source')
    a,z=download(repo,{'id':pin['artifact'],'name':f"sparse-forward-intent-{pin['run']}-1"},run,rid,8*1024*1024)
    if a['digest']!=pin['digest']:raise ValueError('Pinned receipt digest mismatch')
    raw=members(z,{'snapshot.json':16*1024*1024,'prediction.json':512*1024})
    s=json.loads(raw['snapshot.json']);p=json.loads(raw['prediction.json'])
    pub=utc(a['created_at']).timestamp()+1
    jobs=api(f"repos/{repo}/actions/runs/{pin['run']}/attempts/1/jobs?per_page=100")['jobs']
    capture=[j for j in jobs if j['name']=='capture' and j['conclusion']=='success']
    if (len(capture)!=1 or not utc(capture[0]['started_at']).timestamp()<=pub
            <=utc(capture[0]['completed_at']).timestamp()+1
            or pub<utc(run['run_started_at']).timestamp()):
        raise ValueError('Receipt outside successful original capture')
    validate(s,p,pub,now)
    return {'run':pin['run'],'receipt':{'artifact_id':a['id'],'digest':a['digest'],'published_at':pub},'prediction':p}

def maturity(pub):
    stop=int(pub//STEP)*STEP+HORIZON
    return ((stop-1)//HOUR+1)*HOUR+60

def unique(records):
    ids=set();out={}
    for r in sorted(records,key=lambda r:(r['receipt']['published_at'],r['receipt']['artifact_id'])):
        aid=r['receipt']['artifact_id']
        if aid in ids:raise ValueError('Duplicate artifact')
        ids.add(aid)
        out.setdefault(r['prediction']['cutoff'],r)
    return list(out.values())

def evaluate_one(r,now,client,evaluator=grade):
    p=r['prediction'];pub=r['receipt']['published_at']
    ranks=p['rankings']
    row={'run':r['run'],'receipt':r['receipt'],'cutoff':p['cutoff'],'matures_at':maturity(pub),
         'counts':p['counts'],'rankings':ranks,'outcomes':None,'groups':None,
         'shared_persistence':sorted(set(ranks['original'])&set(ranks['persistence'])),
         'shared_joint':sorted(set(ranks['original'])&set(ranks['joint']))}
    if now<maturity(pub):
        row['status']='pending'
    elif not any(ranks.values()):
        row.update(status='mature_no_selection',outcomes={},groups={k:summarize([]) for k in MODELS})
    else:
        result=evaluator(p,pub,now,client)
        row.update(status='mature_evaluated',outcomes=result['outcomes'],groups=result['groups'],
                   evidence=result.get('evidence',{}))
    return row

def aggregate(rows):
    groups={k:[] for k in MODELS};states=Counter();days=set();seen=set()
    for r in rows:
        if r['cutoff'] in seen:raise ValueError('Duplicate cutoff')
        seen.add(r['cutoff']);states[r['status']]+=1
        if r['status']=='pending':continue
        if r['status'] not in ('mature_no_selection','mature_evaluated'):raise ValueError('Unknown status')
        outcomes=r['outcomes'];rank=r['rankings']
        if set(outcomes)!=set().union(*map(set,rank.values())):raise ValueError('Outcome universe mismatch')
        if any(rank.values()):days.add(int(r['receipt']['published_at']//86400))
        for k in MODELS:
            rr=[outcomes[m] for m in rank[k]]
            if summarize(rr)!=r['groups'][k]:raise ValueError('Group outcome mismatch')
            groups[k].extend(rr)
    return {'cohorts':len(rows),'states':dict(states),'mature_selected_days':len(days),
            'models':{k:summarize(v) for k,v in groups.items()},'promotion_allowed':False}

def main():
    root=Path('sparse-receipt-output');root.mkdir(exist_ok=False)
    now=time.time();repo=os.environ['GITHUB_REPOSITORY']
    # Authenticate every pin before any market outcome is requested.
    records=unique([load(repo,p,now) for p in PINS])
    client=Client()
    rows=[evaluate_one(r,now,client) for r in records]
    report={'mode':'sparse_fixed_receipt_audit_research_only','evaluated_at':now,
            'rows':rows,'summary':aggregate(rows),'logical_market_requests':client.calls,
            'halted':client.halted,'promotion_allowed':False,'limitations':[
              'Explicit pinned subset, not an automatic lifetime ledger or independent samples.',
              'Earliest valid receipt per cutoff, regardless of outcome.',
              'All pins share one bounded API client; budget exhaustion remains unknown.',
              'Only mature containing hours are graded; no synthetic prices or actual fills.',
              'Shared picks do not establish uplift; absent picks are abstentions, not misses.',
              'No production changes or new schedule.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('SPARSE_RECEIPTS '+json.dumps({**report,'rows':[{k:v for k,v in r.items() if k!='evidence'} for r in rows]},allow_nan=False),flush=True)
if __name__=='__main__':main()
