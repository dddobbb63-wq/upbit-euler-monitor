"""V10.6 bounded automatic prospective research, triggered by a completed collector."""
import argparse
from collections import Counter
from pathlib import Path
import json
import os
import re
import subprocess
import time
from urllib.error import HTTPError
from surge.marketwide_close import collect,predict,validate
from surge.marketwide_receipt_batch import evaluate_one,aggregate
from surge.altcoin_prospective import assess
from surge.cross_venue import fetch_pair
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

WORKFLOW='.github/workflows/marketwide-auto.yml'
COLLECTOR='.github/workflows/collect.yml'
LIMIT=24
MAX_LABEL_CALLS=LIMIT*6
MAX_TRIGGER_AGE=1200
RESTRICTED={403,418,429,451}

def trusted(run,rid,branch,path,events):
    return (run.get('head_branch')==branch and run.get('event') in events
            and run.get('path','').split('@')[0]==path
            and (run.get('repository') or {}).get('id')==rid
            and (run.get('head_repository') or {}).get('id')==rid)

def context(repo):
    meta=api(f'repos/{repo}');branch=meta['default_branch']
    if not re.fullmatch('[A-Za-z0-9_.-]+',branch):raise ValueError('Invalid default branch')
    return meta['id'],branch

def jobs(repo,run,attempt):
    return api(f"repos/{repo}/actions/runs/{run['id']}/attempts/{attempt}/jobs?per_page=100")['jobs']

def trigger_allowed(run,rows,rid,branch,now):
    if not trusted(run,rid,branch,COLLECTOR,('schedule','workflow_dispatch')) or run.get('conclusion')!='success':
        return False
    scan=[j for j in rows if j['name']=='scan' and j['conclusion']=='success']
    if len(scan)!=1:return False
    ss=scan[0]
    if not 0<=now-utc(ss['completed_at']).timestamp()<=MAX_TRIGGER_AGE:return False
    step={s['name']:s['conclusion'] for s in ss.get('steps',[])}
    return step.get('Collect and score Surge')=='success' and step.get('Publish fresh Surge report')=='success'

def guard(repo,trigger_id,now):
    rid,branch=context(repo)
    if os.environ.get('GITHUB_REF')!='refs/heads/'+branch:return False
    run=api(f'repos/{repo}/actions/runs/{trigger_id}')
    if run.get('id')!=trigger_id:return False
    return trigger_allowed(run,jobs(repo,run,run['run_attempt']),rid,branch,now)

def tree(head):
    if not re.fullmatch('[a-f0-9]{40}',head):raise ValueError('Invalid revision')
    return subprocess.run(['git','rev-parse',head+':surge'],check=True,capture_output=True,text=True).stdout.strip()

def unique(records):
    # Earliest eligible receipt per cutoff, selected without consulting outcomes.
    out={}
    for r in sorted(records,key=lambda r:(r['publication'],r['receipt']['artifact_id'])):
        out.setdefault(r['prediction']['cutoff'],r)
    return list(out.values())

def discover(repo,now):
    rid,branch=context(repo);current=tree(os.environ['GITHUB_SHA'])
    rs=api(f'repos/{repo}/actions/workflows/marketwide-auto.yml/runs?branch={branch}&event=workflow_run&status=completed&per_page={LIMIT}')
    excluded=Counter();records=[]
    for run in rs['workflow_runs']:
        if not trusted(run,rid,branch,WORKFLOW,('workflow_run',)):
            excluded['unexpected_run']+=1;continue
        try:compatible=tree(run['head_sha'])==current
        except subprocess.CalledProcessError:compatible=False
        if not compatible:
            excluded['different_code_tree']+=1;continue
        # Only original attempt can capture, even if a later audit is retried.
        aa=artifacts(repo,run,f"marketwide-auto-intent-{run['id']}-1",8*1024*1024)
        if len(aa)!=1:
            excluded['missing_or_ambiguous_artifact']+=1;continue
        jj=[j for j in jobs(repo,run,1) if j['name']=='capture' and j['conclusion']=='success']
        if len(jj)!=1:
            excluded['capture_not_successful']+=1;continue
        a,z=download(repo,aa[0],run,rid,8*1024*1024)
        raw=members(z,{'snapshot.json':16*1024*1024,'prediction.json':512*1024})
        s=json.loads(raw['snapshot.json']);p=json.loads(raw['prediction.json'])
        pub=utc(a['created_at']).timestamp()+1
        if not utc(jj[0]['started_at']).timestamp()<=pub<=utc(jj[0]['completed_at']).timestamp()+1:
            raise ValueError('Artifact outside successful capture job')
        receipt={'published_at':pub,'artifact_id':a['id'],'sha256':a['digest']}
        if p.get('status')!='ready':
            excluded['diagnostic_not_ready']+=1;continue
        try:validate(s,p,receipt,now)
        except (ValueError,KeyError,TypeError):
            excluded['invalid_receipt']+=1;continue
        records.append({'run':run['id'],'receipt':receipt,'prediction':p,'publication':pub})
    result=unique(records)
    excluded['duplicate_cutoff']=len(records)-len(result)
    return result,dict(excluded)

class LabelBudget:
    def __init__(self,fetch=fetch_pair):
        self.fetch=fetch;self.calls=0;self.halted=None
    def __call__(self,*args):
        if self.halted is not None or self.calls>=MAX_LABEL_CALLS:
            raise OSError('Global label request budget or venue halt')
        self.calls+=1
        try:return self.fetch(*args)
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted=e.code
            raise

def audit(repo,now):
    records,excluded=discover(repo,now)
    budget=LabelBudget()
    def evaluator(p,pub,n,market_for):
        return assess(p,pub,n,fetch=budget,market_for=market_for)
    rows=[evaluate_one(r,now,evaluator) for r in records]
    return {'mode':'marketwide_automatic_rolling_research_only','evaluated_at':now,
            'window':'latest 24 completed collector-triggered workflow runs; current run excluded',
            'excluded':excluded,'label_requests':budget.calls,'label_halted':budget.halted,
            'rows':rows,'summary':aggregate(rows),'promotion_allowed':False,
            'limitations':['Rolling retained artifacts only; not a lifetime ledger.',
                           'Historical manual/PR receipts remain separate in pinned batch audit.',
                           'Changed surge source tree starts a separate comparison cohort.',
                           'Pending and no-selection receipts are not misses; missing candles stay unknown.',
                           'No market-wide recall, independent sample, fills or live trading claim.']}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('guard','capture','audit'))
    p.add_argument('--trigger',type=int);a=p.parse_args();repo=os.environ['GITHUB_REPOSITORY']
    if a.mode=='guard':
        if a.trigger is None:p.error('Trigger run required')
        ok=guard(repo,a.trigger,time.time())
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('allowed='+str(ok).lower()+'\n')
        print('AUTO_GUARD '+str(ok),flush=True);return
    root=Path('marketwide-auto-output');root.mkdir(exist_ok=False)
    def write(name,value):(root/name).write_text(json.dumps(value,allow_nan=False),encoding='utf-8')
    if a.mode=='capture':
        s=collect();pred=predict(s,time.time())
        write('snapshot.json',s);write('prediction.json',pred)
        print('AUTO_INTENT '+json.dumps({k:v for k,v in pred.items() if k!='ready_assets'},allow_nan=False),flush=True)
    else:
        result=audit(repo,time.time());write('summary.json',result)
        print('AUTO_SUMMARY '+json.dumps({'summary':result['summary'],'excluded':result['excluded'],
                                          'label_requests':result['label_requests']},allow_nan=False),flush=True)
if __name__=='__main__':main()
