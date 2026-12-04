"""Bounded collector-triggered sparse research, frozen model and rolling receipts."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.parse import urlencode
from surge.market import utc
from surge.marketwide_auto import context,guard as collector_guard,trusted,jobs
from surge.shadow_auto_eval import api,artifacts,download,members
from research.sparse_forward import collect,predict,validate,Client
from research.sparse_receipts import PINS,code_parity,load,unique,evaluate_one,aggregate

WORKFLOW='.github/workflows/sparse-auto.yml'
FILE='sparse-auto.yml'
PAGE_SIZE=100
MAX_PAGES=4
ROLLING_DAYS=14
HOUR=3600
PERIOD=6*HOUR
MODEL_HEAD=PINS[0]['head']
WRAPPER=('research/sparse_auto.py',WORKFLOW)

def slot(now):
    t=int(now//HOUR)*HOUR
    return t if t%PERIOD==0 and 60<=now-t<=480 else None

def first_in_slot(runs,current,t,now):
    if type(current) is not int:return False
    candidates=[]
    for r in runs:
        created=utc(r['created_at']).timestamp()
        if t<=created<=now:candidates.append((created,r['id']))
    return bool(candidates and min(candidates)[1]==current)

def guard(repo,trigger,now):
    t=slot(now)
    if t is None:return None
    try:code_parity(MODEL_HEAD)
    except subprocess.CalledProcessError:return None
    if not collector_guard(repo,trigger,now):return None
    rid,branch=context(repo)
    query=urlencode({'branch':branch,'event':'workflow_run','created':'>='+utc_iso(t),'per_page':100})
    result=api(f'repos/{repo}/actions/workflows/{FILE}/runs?{query}')
    if result['total_count']>100:return None
    rows=[r for r in result['workflow_runs'] if trusted(r,rid,branch,WORKFLOW,('workflow_run',))]
    if not first_in_slot(rows,int(os.environ['GITHUB_RUN_ID']),t,now):return None
    return t


def audit_bucket(now):
    return int(now//PERIOD)*PERIOD

def audit_due(repo,trigger,now):
    # Grade old receipts independently of fresh capture. Serialize via the
    # workflow concurrency group; at most one published summary per 6h bucket.
    try:code_parity(MODEL_HEAD)
    except subprocess.CalledProcessError:return False
    if not collector_guard(repo,trigger,now):return False
    rid,branch=context(repo);current=int(os.environ['GITHUB_RUN_ID']);t=audit_bucket(now)
    query=urlencode({'branch':branch,'event':'workflow_run','created':'>='+utc_iso(t),'per_page':100})
    rs=api(f'repos/{repo}/actions/workflows/{FILE}/runs?{query}')
    if rs['total_count']>100:return False
    rr=[r for r in rs['workflow_runs'] if trusted(r,rid,branch,WORKFLOW,('workflow_run',))
        and t<=utc(r['created_at']).timestamp()<=now]
    if not any(r['id']==current for r in rr):return False
    for r in rr:
        if r['id']==current or r.get('status')!='completed':continue
        # A skipped guard/job is not an audit. Only a retained summary from
        # a successful original audit job suppresses another evaluation.
        aa=artifacts(repo,r,f"sparse-auto-summary-{r['id']}-1",8*1024*1024)
        if not aa:continue
        jj=[j for j in jobs(repo,r,1) if j['name']=='audit' and j['conclusion']=='success']
        if len(aa)==1 and len(jj)==1:return False
    return True

def utc_iso(t):
    from datetime import datetime,timezone
    return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def capture(expected,now):
    if slot(now)!=expected or expected is None:raise ValueError('Outside fixed capture slot')
    code_parity(MODEL_HEAD)
    s=collect();p=predict(s,time.time())
    if p['cutoff']!=expected:raise ValueError('Capture cutoff moved')
    return s,p

def discover(repo,now):
    code_parity(MODEL_HEAD)
    rid,branch=context(repo);excluded=Counter();records=[]
    rs=[]
    for page in range(1,MAX_PAGES+1):
        query=urlencode({'branch':branch,'event':'workflow_run','status':'completed',
                         'created':'>='+utc_iso(now-ROLLING_DAYS*86400),'per_page':PAGE_SIZE,'page':page})
        batch=api(f'repos/{repo}/actions/workflows/{FILE}/runs?{query}')['workflow_runs']
        rs.extend(batch)
        if len(batch)<PAGE_SIZE:break
    else:excluded['metadata_page_cap_reached']+=1
    for r in rs:
        if not trusted(r,rid,branch,WORKFLOW,('workflow_run',)) or r['conclusion']!='success':
            excluded['untrusted_or_failed']+=1;continue
        created=utc(r['created_at']).timestamp();t=int(created//HOUR)*HOUR
        if t%PERIOD or not 0<=created-t<=480:
            excluded['outside_slot']+=1;continue
        try:
            code_parity(r['head_sha'])
            subprocess.run(['git','diff','--exit-code',r['head_sha'],'HEAD','--',*WRAPPER],check=True,capture_output=True)
        except subprocess.CalledProcessError:
            excluded['different_revision']+=1;continue
        aa=artifacts(repo,r,f"sparse-auto-intent-{r['id']}-1",8*1024*1024)
        if len(aa)!=1:excluded['missing_or_ambiguous_artifact']+=1;continue
        jj=[j for j in jobs(repo,r,1) if j['name']=='capture' and j['conclusion']=='success']
        if len(jj)!=1:excluded['capture_not_successful']+=1;continue
        a,z=download(repo,aa[0],r,rid,8*1024*1024)
        raw=members(z,{'snapshot.json':16*1024*1024,'prediction.json':512*1024})
        s=json.loads(raw['snapshot.json']);p=json.loads(raw['prediction.json'])
        pub=utc(a['created_at']).timestamp()+1
        if not utc(jj[0]['started_at']).timestamp()<=pub<=utc(jj[0]['completed_at']).timestamp()+1:
            raise ValueError('Receipt outside capture job')
        if p.get('cutoff')!=t or p.get('status')!='ready':
            excluded['not_ready_or_wrong_slot']+=1;continue
        try:validate(s,p,pub,now)
        except (ValueError,KeyError,TypeError):excluded['invalid_receipt']+=1;continue
        records.append({'run':r['id'],'receipt':{'artifact_id':a['id'],'digest':a['digest'],'published_at':pub},'prediction':p})
    return records,dict(excluded)

def audit(repo,now):
    # Fixed original receipt is preserved independently of the rolling window.
    original=[load(repo,p,now) for p in PINS]
    records,excluded=discover(repo,now)
    rr=unique(original+records)
    excluded['duplicate_cutoff']=len(original)+len(records)-len(rr)
    client=Client();rows=[evaluate_one(r,now,client) for r in rr]
    return {'mode':'sparse_auto_rolling_research_only','evaluated_at':now,'rows':rows,
            'excluded':excluded,'summary':aggregate(rows),'logical_market_requests':client.calls,
            'halted':client.halted,'promotion_allowed':False,
            'limitations':['Existing successful collector trigger only, no new cron; slots may be missed.',
              'Audit runs independently of new capture, at most one retained successful summary per UTC six-hour bucket.' ,
              'At most one attempted capture per eligible UTC six-hour slot; earlier skipped run may block later run.',
              'Fixed model dependency parity fails closed on changed surge tree; no silent model substitution.',
              'Original pin plus rolling 14 days, at most 400 run metadata rows; older receipts remain archived.',
              'Current capture excluded until completed; 65 shared grading requests, oldest first, budget gaps remain unknown. Not lifetime statistics.',
              'No actual fills, independence or live scoring claim.']}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('guard','audit-guard','capture','audit'))
    parser.add_argument('--trigger',type=int);parser.add_argument('--slot',type=int);a=parser.parse_args()
    repo=os.environ['GITHUB_REPOSITORY']
    if a.mode=='audit-guard':
        if a.trigger is None:parser.error('Trigger required')
        allowed=audit_due(repo,a.trigger,time.time())
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('allowed='+str(allowed).lower()+'\n')
        print('SPARSE_AUTO_AUDIT_GUARD '+json.dumps({'allowed':allowed}),flush=True);return
    if a.mode=='guard':
        if a.trigger is None:parser.error('Trigger required')
        t=guard(repo,a.trigger,time.time())
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:
            f.write('allowed='+str(t is not None).lower()+'\n')
            if t is not None:f.write('slot='+str(t)+'\n')
        print('SPARSE_AUTO_GUARD '+json.dumps({'slot':t}),flush=True);return
    root=Path('sparse-auto-output');root.mkdir(exist_ok=False)
    def write(n,x):(root/n).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if a.mode=='capture':
        s,p=capture(a.slot,time.time());write('snapshot.json',s);write('prediction.json',p)
        print('SPARSE_AUTO_INTENT '+json.dumps(p,allow_nan=False),flush=True)
    else:
        r=audit(repo,time.time());write('summary.json',r)
        print('SPARSE_AUTO_SUMMARY '+json.dumps({k:r[k] for k in ('summary','excluded','logical_market_requests','halted')},allow_nan=False),flush=True)
if __name__=='__main__':main()
