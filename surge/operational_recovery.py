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
from surge.report_source import resolve, read, SUMMARY
from surge.split_publication_reader import is_split, confirmed
from surge.ml_logistic import write
from surge.shadow_quality import recovery_needed, RECOVERY_AGE

COOLDOWN=60*60
SCHEDULE_GRACE=15*60
ROLLOVER_MIN_INTERVAL=15*60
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

def rollover_candidate(report,now,run):
    """A successful prior-hour refresh may not block the next hour's refresh.

    The ordinary one-hour cooldown remains for failures, missing evidence,
    same-hour retries and data-quality-only recovery.
    """
    if not run or run.get('event')!='workflow_dispatch' or run.get('status')!='completed' or run.get('conclusion')!='success':
        return False
    try:
        t=ts(report['as_of_utc']);a=ts(report['available_at_utc'])
        created=ts(run['created_at']);started=ts(run['run_started_at']);updated=ts(run['updated_at'])
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
        return False
    current=int(now//3600)*3600
    return (t==current-3600 and int(created//3600)*3600==t
            and t<=created<=started<=a<=updated<=now
            and now-t>=RECOVERY_AGE
            and ROLLOVER_MIN_INTERVAL<=now-created<COOLDOWN)

def published_report_matches_run(report,run,jobs):
    """Require the successful production publish step and matching time window."""
    try:
        steps=[s for j in jobs if j['name']=='scan' for s in j.get('steps',[])
               if s['name']=='Publish fresh Surge report']
        if len(steps)!=1 or steps[0]['conclusion']!='success':return False
        step=steps[0]
        return (ts(run['run_started_at'])<=ts(report['available_at_utc'])
                <=ts(step['completed_at'])<=ts(run['updated_at']))
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
        return False

def context(repo):
    m=api(f'repos/{repo}');branch=m['default_branch']
    if not re.fullmatch('[A-Za-z0-9_.-]+',branch):raise ValueError('Invalid default branch')
    return branch,m['id']

def snapshot(repo,branch):
    ref=resolve(repo,branch,api)
    raw=read(repo,ref,SUMMARY,api)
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
    last_dispatch_run=max((r for r in attempts if r['event']=='workflow_dispatch'),
                          key=lambda r:ts(r['created_at']),default=None)
    last_dispatch=ts(last_dispatch_run['created_at']) if last_dispatch_run is not None else None
    last_schedule=max((ts(r['created_at']) for r in attempts if r['event']=='schedule'),default=None)
    age=report_age(report,now)
    waiver=False
    if (not any(active.values()) and (last_schedule is None or now-last_schedule>=SCHEDULE_GRACE)
        and rollover_candidate(report,now,last_dispatch_run)):
        # Any missing/ambiguous remote evidence retains the ordinary cooldown.
        try:
            r=last_dispatch_run
            j=api(f"repos/{repo}/actions/runs/{r['id']}/attempts/{r['run_attempt']}/jobs?per_page=50")
            waiver=(confirmed(repo,branch,r,j['jobs'],ref,report,now,api) if is_split(j['jobs'])
                    else published_report_matches_run(report,r,j['jobs']))
        except (KeyError,TypeError,ValueError,RuntimeError,OSError,subprocess.SubprocessError):
            waiver=False
    return {'mode':'operational_recovery_only','branch':branch,'source_ref':ref,
        'checked_at_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
        'report_as_of_utc':report['as_of_utc'],'candle_age_seconds':round(age,1),
        'active_run_counts':active,'last_attempt_age_seconds':round(now-last,1) if last is not None else None,
        'last_dispatch_age_seconds':None if last_dispatch is None else round(now-last_dispatch,1),
        'last_schedule_age_seconds':None if last_schedule is None else round(now-last_schedule,1),
        'scheduled_grace_seconds':SCHEDULE_GRACE,
        'decision':decide(age,any(active.values()),None if last_dispatch is None or waiver else now-last_dispatch,recovery_needed(report,age),None if last_schedule is None else now-last_schedule),
        'prior_hour_success_cooldown_waiver':waiver,'rollover_min_interval_seconds':ROLLOVER_MIN_INTERVAL,
        'dispatch_requested':False,'cooldown_seconds':COOLDOWN,
        'limitations':['Same GitHub scheduler and API; not independent failover.',
                       'A dispatch is a request, not evidence that fresh data was produced.',
                       'Collector concurrency and execution-time freshness guard handle races.',
                       'Prior-hour successful publication can waive cooldown only after the next-hour grace and 15-minute minimum interval.']}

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
