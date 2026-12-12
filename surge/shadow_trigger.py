"""Request read-only shadow inference after a successful production collector."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time
from surge.market import utc
from surge.ml_logistic import write
from surge.operational_recovery import context,snapshot,ACTIVE_STATES
from surge.shadow_auto_eval import api,COLLECT_PATH,PRED_PATH
from surge.shadow import MAX_CANDLE_LAG
from surge.split_publication_reader import is_split, confirmed

MIN_HEADROOM=120

def parent_ok(run,branch,repo_id):
    return (run.get('conclusion')=='success' and run.get('status')=='completed'
        and run.get('event') in ('schedule','workflow_dispatch')
        and run.get('head_branch')==branch and (run.get('repository') or {}).get('id')==repo_id
        and (run.get('head_repository') or {}).get('id')==repo_id
        and run.get('path','').split('@')[0]==COLLECT_PATH
        and type(run.get('id')) is int and run['id']>0)

def decide(report,parent,jobs,active,now,split_confirmed=False):
    t=utc(report['as_of_utc']).timestamp();a=utc(report['available_at_utc']).timestamp()
    if t%3600 or not t<=a<=now:raise ValueError('Invalid report chronology')
    if now-t>MAX_CANDLE_LAG-MIN_HEADROOM:return 'stale_or_insufficient_headroom'
    if is_split(jobs):
        if not split_confirmed:return 'split_publication_not_confirmed'
        return 'shadow_active' if active else 'dispatch_shadow'
    scan=[j for j in jobs if j['name']=='scan' and j.get('conclusion')=='success']
    if len(scan)!=1:return 'scan_not_confirmed'
    steps=scan[0].get('steps',[])
    publish=[s for s in steps if s['name']=='Publish fresh Surge report' and s.get('conclusion')=='success']
    if len(publish)!=1:return 'publication_not_confirmed'
    # An available_at timestamp outside the scan/publication interval cannot
    # prove that this parent generated the current snapshot.
    collect=[s for s in steps if s['name']=='Collect and score Surge' and s.get('conclusion')=='success']
    if len(collect)!=1:return 'scan_not_confirmed'
    if not utc(collect[0]['started_at']).timestamp()<=a<=utc(publish[0]['completed_at']).timestamp()+1:
        return 'snapshot_not_from_parent'
    if active:return 'shadow_active'
    return 'dispatch_shadow'

def plan(repo,parent_id=None):
    branch,repo_id=context(repo)
    endpoint=f'repos/{repo}/actions/workflows/collect.yml/runs?branch={branch}&status=success&per_page=30'
    if parent_id is None:
        parents=[r for r in api(endpoint)['workflow_runs'] if parent_ok(r,branch,repo_id)]
        parent=max(parents,key=lambda r:utc(r['updated_at']).timestamp()) if parents else None
    else:
        parent=api(f'repos/{repo}/actions/runs/{parent_id}')
    result={'mode':'shadow_publication_trigger','branch':branch,'parent_run_id':parent_id,
            'decision':'no_trusted_parent','dispatch_requested':False}
    if parent is None or not parent_ok(parent,branch,repo_id):return result
    if parent_id is not None and parent['id']!=parent_id:raise ValueError('Parent ID mismatch')
    jobs=api(f"repos/{repo}/actions/runs/{parent['id']}/attempts/{parent['run_attempt']}/jobs?per_page=50")['jobs']
    active={}
    for status in ACTIVE_STATES:
        d=api(f'repos/{repo}/actions/workflows/shadow-prospective.yml/runs?branch={branch}&status={status}&per_page=1')
        n=d.get('total_count')
        if type(n) is not int or n<0:raise ValueError('Invalid run count')
        active[status]=n
    report,ref=snapshot(repo,branch)
    now=time.time()
    result.update(parent_run_id=parent['id'],source_ref=ref,report_as_of_utc=report['as_of_utc'],
                  candle_age_seconds=now-utc(report['as_of_utc']).timestamp(),
                  active_shadow_counts=active,decision=decide(report,parent,jobs,any(active.values()),now,
                                  confirmed(repo,branch,parent,jobs,ref,report,now,api) if is_split(jobs) else False),
                  checked_at_utc=datetime.fromtimestamp(now,timezone.utc).isoformat())
    return result

def dispatch(repo,result,event):
    if result['decision']!='dispatch_shadow':return
    parent=event.get('workflow_run') or {}
    if (os.environ.get('GITHUB_EVENT_NAME')!='workflow_run'
        or os.environ.get('GITHUB_REF')!='refs/heads/'+result['branch']
        or parent.get('id')!=result['parent_run_id']):
        raise ValueError('Dispatch requires matching production completion event')
    # Do not retry ambiguous POST. Prediction validation and cohort deduplication
    # remain authoritative; a successful request is not a successful prediction.
    subprocess.run(['gh','api','--method','POST',f'repos/{repo}/actions/workflows/shadow-prospective.yml/dispatches','--input','-'],
        input=json.dumps({'ref':result['branch']}).encode(),capture_output=True,timeout=30,check=True)
    result['dispatch_requested']=True

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--dispatch',action='store_true')
    a=p.parse_args()
    repo=os.environ['GITHUB_REPOSITORY']
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    parent_id=None
    if a.dispatch:
        branch,repo_id=context(repo)
        parent=event.get('workflow_run') or {}
        if os.environ.get('GITHUB_EVENT_NAME')!='workflow_run' or not parent_ok(parent,branch,repo_id):
            p.error('Untrusted collector completion event')
        parent_id=parent['id']
    result=plan(repo,parent_id)
    if a.dispatch:dispatch(repo,result,event)
    write(a.output,result)
    print(json.dumps(result,allow_nan=False))
if __name__=='__main__':main()
