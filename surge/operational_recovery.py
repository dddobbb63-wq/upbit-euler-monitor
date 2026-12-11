"""Bounded production recovery dispatch. No trading or scoring changes."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time

from surge.operational_health import MAX_AGE,ts
from surge.shadow_auto_eval import api
from surge.ml_logistic import write
from surge.shadow_quality import recovery_needed

COOLDOWN=60*60
SCHEDULE_GRACE=15*60
ACTIVE_STATES=('queued','in_progress','requested','waiting','pending')
COLLECT='.github/workflows/collect.yml'

def report_age(report,now):
    t=ts(report['as_of_utc']);a=ts(report['available_at_utc'])
    if t%3600 or not t<=a<=now:
        raise ValueError('Invalid production chronology')
    return now-t

def decide(age,active,latest_attempt_age,needed=None,latest_scheduled_age=None):
    if not (age>MAX_AGE if needed is None else needed):return 'fresh_enough'
    if active:return 'collector_active'
    if latest_attempt_age is not None and latest_attempt_age<COOLDOWN:return 'cooldown'
    if latest_scheduled_age is not None and latest_scheduled_age<SCHEDULE_GRACE:return 'scheduled_grace'
    return 'dispatch_recovery'

def context(repo):
    m=api(f'repos/{repo}');branch=m['default_branch']
    if not re.fullmatch('[A-Za-z0-9_.-]+',branch):raise ValueError('Invalid default branch')
    return branch,m['id']

def snapshot(repo,branch):
    ref=api(f'repos/{repo}/commits/{branch}')['sha']
    if not re.fullmatch('[0-9a-f]{40}',ref):raise ValueError('Invalid report commit')
    raw=api(f'repos/{repo}/contents/output/surge_latest.json?ref={ref}',raw=True)
    return json.loads(raw),ref

def plan(repo):
    branch,repo_id=context(repo)
    endpoint=f'repos/{repo}/actions/workflows/collect.yml/runs?branch={branch}'
    active={}
    # Query each state independently rather than assuming the first page of
    # recent completed runs proves that no collector is running or queued.
    for status in ACTIVE_STATES:
        d=api(endpoint+f'&status={status}&per_page=1')
        if type(d.get('total_count')) is not int or d['total_count']<0:raise ValueError('Invalid active-run response')
        active[status]=d['total_count']
    data=api(endpoint+'&per_page=100')
    attempts=[r for r in data['workflow_runs'] if r['event'] in ('schedule','workflow_dispatch')
        and r['head_branch']==branch and r['repository']['id']==repo_id
        and r['head_repository']['id']==repo_id and r['path'].split('@')[0]==COLLECT]
    # The newest 100 runs should cover the cooldown; fail closed if not.
    report,ref=snapshot(repo,branch)
    now=time.time()
    if data.get('total_count',0)>100 and not attempts:
        raise ValueError('Unable to establish production cooldown')
    last=max((ts(r['created_at']) for r in attempts),default=None)
    if last is not None and last>now:raise ValueError('Future run timestamp')
    last_dispatch=max((ts(r['created_at']) for r in attempts if r['event']=='workflow_dispatch'),default=None)
    last_schedule=max((ts(r['created_at']) for r in attempts if r['event']=='schedule'),default=None)
    age=report_age(report,now)
    return {'mode':'operational_recovery_only','branch':branch,'source_ref':ref,
        'checked_at_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
        'report_as_of_utc':report['as_of_utc'],'candle_age_seconds':round(age,1),
        'active_run_counts':active,'last_attempt_age_seconds':round(now-last,1) if last is not None else None,
        'last_dispatch_age_seconds':None if last_dispatch is None else round(now-last_dispatch,1),
        'last_schedule_age_seconds':None if last_schedule is None else round(now-last_schedule,1),
        'scheduled_grace_seconds':SCHEDULE_GRACE,
        'decision':decide(age,any(active.values()),None if last_dispatch is None else now-last_dispatch,recovery_needed(report,age),None if last_schedule is None else now-last_schedule),
        'dispatch_requested':False,'cooldown_seconds':COOLDOWN,
        'limitations':['Same GitHub scheduler and API; not independent failover.',
                       'A dispatch is a request, not evidence that fresh data was produced.',
                       'Collector concurrency and execution-time freshness guard handle races.']}

REQUEST_TITLE='[surge] refresh production report'

def authorized_issue(event,repo):
    """Only a newly opened issue from this personal repo owner, exact command."""
    try:
        repository=event['repository']
        issue=event['issue']
        owner=repository['owner']
        sender=event['sender']
        return (event['action']=='opened' and repository['full_name']==repo
                and owner['type']=='User' and type(owner['id']) is int
                and sender['id']==owner['id']==issue['user']['id']
                and sender['type']=='User' and issue['title']==REQUEST_TITLE
                and 'pull_request' not in issue)
    except (KeyError,TypeError,AttributeError):
        return False

def dispatch(repo,result):
    if result['decision']!='dispatch_recovery':return
    event=os.environ.get('GITHUB_EVENT_NAME')
    permitted=event in ('schedule','workflow_dispatch')
    if event=='issues':
        event_path=os.environ.get('GITHUB_EVENT_PATH')
        if event_path:
            permitted=authorized_issue(json.loads(Path(event_path).read_text()),repo)
    if os.environ.get('GITHUB_REF')!='refs/heads/'+result['branch'] or not permitted:
        raise ValueError('Recovery dispatch requires trusted default branch event')
    payload={'ref':result['branch'],'inputs':{'recovery_scan':'true','backtest_markets':''}}
    # Never retry a POST with an ambiguous response: it might have succeeded.
    subprocess.run(['gh','api','--method','POST',f'repos/{repo}/actions/workflows/collect.yml/dispatches','--input','-'],
                   input=json.dumps(payload).encode(),capture_output=True,check=True,timeout=30)
    result['dispatch_requested']=True

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--dispatch',action='store_true')
    p.add_argument('--guard',action='store_true')
    a=p.parse_args()
    repo=os.environ['GITHUB_REPOSITORY']
    if a.guard:
        if a.dispatch:p.error('Distinct modes')
        branch,_=context(repo)
        report,ref=snapshot(repo,branch)
        age=report_age(report,time.time())
        result={'mode':'recovery_execution_guard','source_ref':ref,'candle_age_seconds':age,
                'needed':recovery_needed(report,age)}
    else:
        result=plan(repo)
        if a.dispatch:dispatch(repo,result)
    write(a.output,result)
    print(json.dumps(result,allow_nan=False))
if __name__=='__main__':main()
