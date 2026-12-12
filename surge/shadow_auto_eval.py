"""Bounded read-only GitHub artifact retrieval and prospective evaluation."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
import time
import zipfile

from surge.archive import read_only,restore
from surge.backtest import HOUR
from surge.event_dataset import Archive
from surge.market import utc
from surge.ml_logistic import write
from surge.shadow_receipts import validate,assess,aggregate

PRED_PATH='.github/workflows/shadow-prospective.yml'
COLLECT_PATH='.github/workflows/collect.yml'

def api(path,raw=False):
    cmd=['gh','api',path]
    if raw:cmd+=['-H','Accept: application/vnd.github.raw+json']
    result=subprocess.run(cmd,check=True,capture_output=True,timeout=90).stdout
    return result if raw else json.loads(result)

def runs(repo,workflow,branch,repo_id,path,limit):
    data=api(f'repos/{repo}/actions/workflows/{workflow}/runs?branch={branch}&status=success&per_page={limit}')
    return [r for r in data['workflow_runs'] if r['conclusion']=='success'
            and r['event'] in ('schedule','workflow_dispatch')
            and r['head_branch']==branch and r['repository']['id']==repo_id
            and r['head_repository']['id']==repo_id and r['path'].split('@')[0]==path]

def artifacts(repo,run,pattern,max_bytes):
    result=api(f"repos/{repo}/actions/runs/{run['id']}/artifacts?per_page=100")
    return [a for a in result['artifacts'] if not a['expired'] and re.fullmatch(pattern,a['name'])
            and a['size_in_bytes']<=max_bytes]

def download(repo,artifact,run,repo_id,max_bytes):
    a=api(f"repos/{repo}/actions/artifacts/{artifact['id']}")
    p=a.get('workflow_run') or {}
    if (a['id']!=artifact['id'] or a['expired'] or p.get('id')!=run['id']
        or p.get('repository_id')!=repo_id or p.get('head_repository_id')!=repo_id
        or p.get('head_sha')!=run['head_sha'] or p.get('head_branch')!=run['head_branch']
        or a['name']!=artifact['name'] or a['size_in_bytes']>max_bytes
        or not re.fullmatch('sha256:[0-9a-f]{64}',a.get('digest',''))):
        raise ValueError('Artifact provenance mismatch')
    z=api(f"repos/{repo}/actions/artifacts/{a['id']}/zip",raw=True)
    if len(z)>max_bytes or sha256(z).hexdigest()!=a['digest'][7:]:
        raise ValueError('Artifact content checksum mismatch')
    return a,z

def members(z,limits):
    with zipfile.ZipFile(BytesIO(z)) as archive:
        if len(archive.infolist())!=len(limits) or set(archive.namelist())!=set(limits):
            raise ValueError('Unexpected artifact members')
        return {n:archive.read(n) for n,lim in limits.items() if bounded(archive,n,lim)}

def bounded(archive,n,limit):
    if archive.getinfo(n).file_size>limit:raise ValueError('Artifact member too large')
    return True

def choose_earliest(pairs):
    # Choose before labels are read. No replacement based on future outcomes.
    unique={}
    for pair in sorted(pairs,key=lambda p:(p['receipt']['published_at'],p['receipt']['artifact_id'])):
        unique.setdefault(pair['report']['as_of'],pair)
    return list(unique.values())

def collect(repo,branch,repo_id,now):
    pairs=[];excluded=Counter()
    for run in runs(repo,'shadow-prospective.yml',branch,repo_id,PRED_PATH,48):
        pattern=f"shadow-prediction-{run['id']}-{run['run_attempt']}"
        aa=artifacts(repo,run,pattern,1024*1024)
        if len(aa)!=1:excluded['missing_or_ambiguous_artifact']+=1;continue
        a,z=download(repo,aa[0],run,repo_id,1024*1024)
        report=json.loads(members(z,{'prediction.json':2*1024*1024})['prediction.json'])
        if report.get('status')!='ready_for_receipt':
            excluded['diagnostic_or_stale']+=1;continue
        receipt={'artifact_id':a['id'],'artifact_sha256':a['digest'][7:],'published_at':utc(a['created_at']).timestamp()+1}
        try:
            validate(report,receipt,now)
            if receipt['published_at']<utc(run['run_started_at']).timestamp():
                raise ValueError('Artifact precedes workflow')
        except (ValueError,KeyError,TypeError):
            excluded['invalid_receipt']+=1;continue
        ref=report['source_reference']
        from surge.report_source import read, SCORES
        source=read(repo,ref,SCORES,api)
        if sha256(source).hexdigest()!=report['source_sha256']:
            raise ValueError('Original production snapshot checksum mismatch')
        pairs.append({'report':report,'receipt':receipt})
    unique=choose_earliest(pairs)
    excluded['duplicate_cohort']=len(pairs)-len(unique)
    return unique,dict(excluded)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--workdir',type=Path,required=True)
    p.add_argument('--ledger',action='store_true')
    a=p.parse_args()
    repo=os.environ['GITHUB_REPOSITORY']
    meta=api(f'repos/{repo}');branch=meta['default_branch'];repo_id=meta['id']
    if not re.fullmatch('[A-Za-z0-9_.-]+',branch):raise ValueError('Unsupported default branch')
    now=time.time()
    pairs,excluded=collect(repo,branch,repo_id,now)
    output={'mode':'authenticated_shadow_evaluation_research_only','status':'no_eligible_prospective_receipts',
        'window':'last 48 successful shadow runs, not lifetime performance',
        'eligible_receipts':len(pairs),'excluded':excluded,
        'summary':aggregate([]),'limitations':['No live model promotion. Daily backups may lag; later receipts are pending.',
            'No portfolio execution model; missing outcomes are unknown. Retained artifacts expire.']}
    if a.ledger:
        from surge.shadow_ledger_eval import collect_ledger
        saved,ledger_excluded,ref,n=collect_ledger(repo,branch,repo_id,now)
        # Preserve earliest record across both sources, without consulting outcomes.
        combined={}
        for v in saved+pairs:
            key=v['receipt']['artifact_id']
            if key in combined and combined[key]!=v:raise ValueError('Remote and ledger evidence differ')
            combined[key]=v
        pairs=choose_earliest(list(combined.values()))
        output.update(window='all preserved records plus latest 48 successful runs',ledger_commit=ref,
                      ledger_records=n,ledger_excluded=ledger_excluded,eligible_receipts=len(pairs),
                      status='awaiting_mature_backup' if pairs else 'no_eligible_prospective_receipts',
                      limitations=['Archived receipt metadata trusted at ingestion, not independently authenticated after expiration.',
                                   'Ledger history depends on repository integrity; bounded full read may require partitioning.',
                                   'No live promotion; daily backup lag and historical candle retention can leave unknowns.'])
    for run in runs(repo,'collect.yml',branch,repo_id,COLLECT_PATH,30):
        aa=artifacts(repo,run,r'surge-history-verified-\d+',250*1024*1024)
        if not aa:continue
        art,z=download(repo,max(aa,key=lambda x:x['id']),run,repo_id,250*1024*1024)
        bundle=a.workdir/'verified';bundle.mkdir(parents=True,exist_ok=True)
        for n,data in members(z,{'history.sqlite3':1024*1024*1024,'manifest.json':65536}).items():
            (bundle/n).write_bytes(data)
        dest=a.workdir/'history.sqlite3'
        m=restore(bundle,dest,'branch-'+branch)
        cutoff=min(int(now//HOUR)*HOUR,int(m['latest_score_ts'] or 0))
        eligible=[v for v in pairs if v['receipt']['published_at']<=cutoff]
        with closing(read_only(dest)) as db:
            db.execute('BEGIN')
            results=[assess(Archive(db),v['report'],v['receipt'],cutoff) for v in eligible]
            from surge.shadow_miss_audit import review
            missed=[]
            mature=[v for v in eligible if v['receipt']['published_at']+4*HOUR<=cutoff]
            from surge.frozen_hypothesis_comparison import select_audit_cohorts
            for v in select_audit_cohorts(mature):
                from surge.report_source import read, SCORES
                p=v['report'];raw=read(repo,p['source_reference'],SCORES,api)
                if sha256(raw).hexdigest()!=p['source_sha256']:raise ValueError('Audit source checksum mismatch')
                missed.append(review(Archive(db),p,v['receipt'],json.loads(raw),cutoff))
            output['miss_audit']={'cohorts':missed,'mature_total':len(mature),'limit':24,'selection':'latest_12_then_distinct_prior_utc_days_then_fill'}
            from surge.frozen_hypothesis_comparison import aggregate as aggregate_hypotheses
            output['frozen_hypothesis_comparison']=aggregate_hypotheses(missed)
            print('FROZEN_HYPOTHESIS_COMPARISON '+json.dumps(output['frozen_hypothesis_comparison'],allow_nan=False),flush=True)
            from surge.filter_outcomes import aggregate as filter_outcomes
            from surge.setup_trigger_risk import aggregate as aggregate_timing
            output['setup_trigger_risk']=aggregate_timing(missed)
            print('SETUP_TRIGGER_RISK '+json.dumps(output['setup_trigger_risk'],allow_nan=False),flush=True)
            forward=[c for c in missed if c['v3_forward_verified']]
            output['v3_forward']=aggregate_timing(forward)
            output['v3_forward'].update(mode='authenticated_v3_forward_research_only',
                audited_mature_receipts=len(forward),promotion_allowed=False,
                limitations=['Only originally frozen V3 comparisons in authenticated mature receipts.',
                             'Bounded audit sample, not all hours; missing or insufficient support excluded.',
                             'Overlapping horizons; no calibrated probability, actual fills or promotion.'])
            print('V3_FORWARD '+json.dumps(output['v3_forward'],allow_nan=False),flush=True)
            output['filter_outcomes']=filter_outcomes(missed)
            print('FILTER_OUTCOME_AUDIT '+json.dumps(output['filter_outcomes'],allow_nan=False),flush=True)
            print('Miss audit: '+json.dumps([{'artifact_id':v['artifact_id'],'counts':v['counts'],'missed_by_all':v['missed_by_all']} for v in missed]))
            for v in missed:
                print('MISS_STAGE_AUDIT '+json.dumps({k:v[k] for k in ('artifact_id','as_of','published_at','failure_stages','exclusion_outcomes','filter_outcomes','candidate_expansion')}),flush=True)
        output.update(status='research_evaluation' if results else 'awaiting_mature_backup' if pairs else output['status'],
            backup_artifact_id=art['id'],backup_sha256=m['sha256'],backup_created_at=m['created_at_utc'],
            cutoff=cutoff,awaiting_backup=len(pairs)-len(eligible),results=results,summary=aggregate(results))
        break
    else:output['status']='no_verified_production_backup'
    from surge.operational_integrity import performance
    from surge.shadow_paired_robustness import compare as paired_robustness
    output['paired_robustness']=paired_robustness(output.get('results',[]))
    print('PAIRED_ROBUSTNESS '+json.dumps(output['paired_robustness'],allow_nan=False),flush=True)
    output['performance_diagnostic']=performance(output['summary'])
    write(a.output,output)
    print(json.dumps({k:v for k,v in output.items() if k not in ('results','miss_audit')},allow_nan=False))
if __name__=='__main__':main()
