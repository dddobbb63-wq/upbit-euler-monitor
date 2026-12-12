"""Read-only operational monitoring, independently of trading signals."""
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
from surge.market import utc
from surge.ml_logistic import write
from surge.shadow_auto_eval import api
from surge.report_source import resolve, read, SUMMARY, SCORES
from surge.split_publication_reader import is_split, confirmed

MAX_AGE=90*60
MAX_RUN_AGE=100*60
MIN_FRESH=.95

def ts(s):
    return utc(s).timestamp()

def diagnose(report,runs,now):
    t=ts(report['as_of_utc']);a=ts(report['available_at_utc'])
    total=report['market_count'];fresh=report['fresh_h1_count']
    if not t<=a<=now or t%3600 or type(total)!=int or type(fresh)!=int or not 0<=fresh<=total or total<=0:
        raise ValueError('Invalid report chronology or counts')
    stale=now-t>MAX_AGE
    findings=[]
    if stale:findings.append('stale_report')
    if fresh/total<MIN_FRESH:findings.append('low_candle_coverage')
    ordered=sorted(runs,key=lambda r:ts(r['created_at']),reverse=True)
    latest=ordered[0] if ordered else None
    scheduled=[r for r in ordered if r['event']=='schedule']
    if not scheduled or now-ts(scheduled[0]['created_at'])>MAX_RUN_AGE:
        findings.append('scheduled_run_absent_or_delayed')
    if latest:
        if latest['status']!='completed':
            if now-ts(latest['created_at'])>MAX_RUN_AGE:findings.append('run_overdue')
            else:findings.append('run_in_progress')
        elif latest['conclusion']!='success':
            findings.append('latest_run_unsuccessful')
        else:
            steps=[s for j in latest.get('jobs',[]) if j['name']=='scan' for s in j.get('steps',[])]
            published=[s for s in steps if s['name']=='Publish fresh Surge report']
            collected=[s for s in steps if s['name']=='Collect and score Surge']
            if is_split(latest.get('jobs',[])):
                if latest.get('split_publication_confirmed') is not True:
                    findings.append('split_publication_not_confirmed')
                elif stale:
                    findings.append('stale_despite_successful_publish_step')
            elif not collected or collected[0].get('conclusion')!='success':
                findings.append('scan_not_confirmed')
            elif not published or published[0].get('conclusion')!='success':
                findings.append('publication_not_confirmed')
            elif stale:
                findings.append('stale_despite_successful_publish_step')
    severe=set(findings)-{'run_in_progress'}
    return {'schema_version':1,'mode':'operational_health_only',
        'status':'degraded' if severe else 'healthy','findings':findings,
        'report_as_of_utc':report['as_of_utc'],'report_available_at_utc':report['available_at_utc'],
        'candle_age_seconds':round(now-t,1),'generation_lag_seconds':round(a-t,1),
        'market_count':total,'fresh_h1_count':fresh,'fresh_fraction':fresh/total,
        'latest_run':latest,'latest_schedule_created_at':scheduled[0]['created_at'] if scheduled else None,
        'thresholds':{'max_candle_age_seconds':MAX_AGE,'max_run_age_seconds':MAX_RUN_AGE,'min_fresh_fraction':MIN_FRESH},
        'limitations':['Run creation time is not the intended cron time. Findings are diagnostics, not proof of cause.',
                       'A successful publication step does not prove a new report was pushed.',
                       'No automatic reruns, writes, or trading signal changes.']}

def collect(repo,now):
    meta=api(f'repos/{repo}');branch=meta['default_branch'];repo_id=meta['id']
    if not re.fullmatch('[A-Za-z0-9_.-]+',branch):raise ValueError('Invalid branch')
    ref=resolve(repo,branch,api)
    raw=read(repo,ref,SUMMARY,api)
    data=api(f'repos/{repo}/actions/workflows/collect.yml/runs?branch={branch}&per_page=20')
    runs=[]
    original={}
    for r in data['workflow_runs']:
        if (r['event'] not in ('schedule','workflow_dispatch') or r['head_branch']!=branch
            or r['head_repository']['id']!=repo_id or r['repository']['id']!=repo_id
            or r['path'].split('@')[0]!='.github/workflows/collect.yml'):continue
        original[r['id']]=r
        runs.append({k:r[k] for k in ('id','event','status','conclusion','created_at','run_started_at','updated_at','run_attempt')})
    runs.sort(key=lambda r:ts(r['created_at']),reverse=True)
    if runs:
        r=runs[0]
        js=api(f"repos/{repo}/actions/runs/{r['id']}/attempts/{r['run_attempt']}/jobs?per_page=50")
        r['jobs']=[{'name':j['name'],'status':j['status'],'conclusion':j['conclusion'],
            'steps':[{k:s.get(k) for k in ('name','status','conclusion','started_at','completed_at')} for s in j.get('steps',[])]}
            for j in js['jobs'] if j['name']=='scan' or is_split([j])]
        if is_split(r['jobs']):
            r['split_publication_confirmed']=confirmed(repo,branch,original[r['id']],r['jobs'],ref,json.loads(raw),now,api)
    from surge.operational_integrity import publication_integrity
    scores=read(repo,ref,SCORES,api)
    report=json.loads(raw)
    result=diagnose(report,runs,now)
    integrity=publication_integrity(report,json.loads(scores),now)
    result['publication_integrity']=integrity
    result['scores_sha256']=sha256(scores).hexdigest()
    if integrity['status']!='consistent':
        result['status']='degraded'
        result['findings'].extend(integrity['findings'])
    result.update(source_branch=branch,source_ref=ref,source_sha256=sha256(raw).hexdigest(),
                  checked_at_utc=datetime.fromtimestamp(now,timezone.utc).isoformat())
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    result=collect(os.environ['GITHUB_REPOSITORY'],datetime.now(timezone.utc).timestamp())
    write(a.output,result)
    print(json.dumps(result,allow_nan=False))
if __name__=='__main__':main()
