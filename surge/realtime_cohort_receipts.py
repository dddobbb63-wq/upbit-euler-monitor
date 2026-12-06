"""Bounded aggregation of authenticated scheduled whole-universe grades."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import time
from zipfile import BadZipFile
from surge.market import utc
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.realtime_universe_intent import WORKFLOW,MODE,restore
from surge.realtime_rotation import atomic
from surge.realtime_cohort import aggregate
from research.universe_research_grade import verify_code

MAX_RUNS=160
MAX_BYTES=16*1024*1024
WINDOW_DAYS=40
SLOT=21600

def trusted(run,rid,branch):
    return (run['conclusion']=='success' and run['event']=='schedule' and run['run_attempt']==1
            and run['head_branch']==branch and run['repository']['id']==rid
            and run['head_repository']['id']==rid and run['path'].split('@')[0]==WORKFLOW)

def validate_pair(pair,cohort,created,run_started,source,now):
    p,g=pair['prediction'],pair['grade']
    expected,pub,aid=source
    if (p!=expected or p['mode']!=MODE or pair['artifact_id']!=aid or g['publication']!=pub
        or cohort['status']!='graded' or cohort['slot']!=int(pub//SLOT)
        or not pub<=g['entry']<g['end'] or not g['end']+60<=created<=now
        or not run_started<=created):
        raise ValueError('Grade receipt mismatch')
    # The grade artifact is trusted as a workflow output, not independent price proof.
    aggregate([pair])
    return pair

def canonical(rows):
    # Deduplicate identical re-grades without replacing labels. Conflicts fail closed.
    by_id={};by_slot={}
    for x in sorted(rows,key=lambda r:(r['grade']['publication'],r['artifact_id'])):
        aid=x['artifact_id'];slot=int(x['grade']['publication']//SLOT)
        if aid in by_id:
            if by_id[aid]!=x:raise ValueError('Conflicting grades for original intent')
            continue
        if slot in by_slot:raise ValueError('Multiple different scheduled intents graded for same slot')
        by_id[aid]=x;by_slot[slot]=aid
    return list(by_id.values())

def collect(repo,now):
    meta=api(f'repos/{repo}');rid=meta['id'];branch=meta['default_branch']
    rows=[];seen=set();excluded=Counter();revisions=set()
    oldest=now-WINDOW_DAYS*86400;scanned=0;truncated=False;version_excluded=Counter()
    for page in (1,2):
        runs=api(f'repos/{repo}/actions/workflows/realtime-universe-joint.yml/runs?event=schedule&status=success&per_page=100&page={page}')['workflow_runs']
        for run in runs:
            if scanned>=MAX_RUNS:
                truncated=True;break
            if run['id'] in seen:continue
            seen.add(run['id'])
            started=utc(run['run_started_at']).timestamp()
            if started<oldest:continue
            scanned+=1
            try:
                if not trusted(run,rid,branch):raise ValueError('Untrusted grade run')
                if run['head_sha'] not in revisions:
                    try:verify_code(repo,run['head_sha'])
                    except ValueError:
                        version_excluded[run['head_sha']]+=1;continue
                    revisions.add(run['head_sha'])
                aa=artifacts(repo,run,f"whole-grade-{run['id']}",MAX_BYTES)
                if len(aa)!=1:
                    excluded['missing_or_ambiguous_grade']+=1;continue
                a,z=download(repo,aa[0],run,rid,MAX_BYTES)
                created=utc(a['created_at']).timestamp()+1
                # Pending/empty cohort artifacts contain only cohort.json.
                try:raw=members(z,{'grade.json':12*1024*1024,'cohort.json':4*1024*1024})
                except ValueError:
                    empty=json.loads(members(z,{'cohort.json':4*1024*1024})['cohort.json'])
                    if empty['status'] not in ('no_mature_verified_receipt','selected_receipt_pending'):
                        raise ValueError('Unexpected missing grade')
                    excluded[empty['status']]+=1;continue
                pair,cohort=[json.loads(raw[k]) for k in ('grade.json','cohort.json')]
                source_run=pair['source_run']
                if type(source_run) is not int or source_run<=0:raise ValueError('Invalid source run')
                source_meta=api(f'repos/{repo}/actions/runs/{source_run}')
                if not trusted(source_meta,rid,branch):raise ValueError('Untrusted original intent run')
                original=restore(repo,source_run,created)
                rows.append(validate_pair(pair,cohort,created,started,original,now))
            except (OSError,RuntimeError,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,BadZipFile,subprocess.SubprocessError) as exc:
                excluded[type(exc).__name__]+=1
        if truncated or len(runs)<100:break
    unique=canonical(rows)
    return {'status':'authenticated_recent_grades' if unique else 'no_eligible_grades',
            'scanned_grade_runs':scanned,'verified_grade_artifacts':len(rows),'unique_original_intents':len(unique),
            'window_days':WINDOW_DAYS,'run_cap':MAX_RUNS,'truncated':truncated,'excluded':dict(excluded),
            'summary':aggregate(unique),'promotion_allowed':False,
            'incompatible_revision_run_counts':dict(version_excluded),
            'compatible_grade_revisions':sorted(revisions),
            'limitations':['Only retained scheduled default-branch artifacts under identical code trees.',
                           'Grade workflow provenance is checked; candle outcomes are not independently refetched.',
                           'Not lifetime performance. Missing receipts remain missing; no automatic trading or promotion.']}

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    r=collect(os.environ['GITHUB_REPOSITORY'],time.time());atomic(a.output,r)
    print('REALTIME_COHORT '+json.dumps(r,allow_nan=False),flush=True)
if __name__=='__main__':main()
