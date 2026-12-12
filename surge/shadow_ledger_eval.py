"""Read all preserved prediction evidence at one pinned ledger commit.

Git is durable storage, not an independent timestamp authority. Archived
metadata was authenticated at ingestion; after artifact expiry its provenance
depends on the trusted repository and ingestion workflow.
"""
import base64
from collections import Counter
from hashlib import sha256
import json
import re
from surge.shadow_auto_eval import api,members,choose_earliest,PRED_PATH
from surge.shadow_ledger import BRANCH,PREFIX,prediction_record
from surge.shadow_receipts import validate
from surge.market import utc

MAX_RECORDS=20000
MAX_RECORD_BYTES=2*1024*1024

def ledger_entries(repo):
    ref=api(f'repos/{repo}/git/ref/heads/{BRANCH}')['object']['sha']
    if not re.fullmatch('[0-9a-f]{40}',ref):raise ValueError('Invalid ledger commit')
    root=api(f'repos/{repo}/git/trees/{ref}?recursive=1')
    if root.get('truncated'):raise ValueError('Ledger tree truncated; partition reader required')
    entries=[]
    for e in root['tree']:
        path=e['path']
        if not path.startswith(PREFIX+'/predictions/'):continue
        if not re.fullmatch(re.escape(PREFIX)+r'/predictions/[1-9][0-9]*\.json',path):
            raise ValueError('Unexpected ledger path')
        if e['type']!='blob' or e.get('mode')!='100644' or not 0<e['size']<=MAX_RECORD_BYTES:
            raise ValueError('Invalid ledger entry')
        entries.append(e)
    if len(entries)>MAX_RECORDS:raise ValueError('Ledger capacity exceeded; partition reader required')
    return ref,sorted(entries,key=lambda e:e['path'])

def parse_record(data,artifact_id,branch,repo_id,now):
    d=json.loads(data);a=d['artifact'];run=d['run'];p=a['workflow_run']
    if (d.get('schema_version')!=1 or d.get('mode')!='remote_artifact_evidence'
        or a['id']!=artifact_id or run['conclusion']!='success'
        or run['event'] not in ('schedule','workflow_dispatch')
        or run['head_branch']!=branch or run['path'].split('@')[0]!=PRED_PATH
        or p['id']!=run['id'] or p['repository_id']!=repo_id or p['head_repository_id']!=repo_id
        or p['head_branch']!=branch or p['head_sha']!=run['head_sha']
        or a['name']!=f"shadow-prediction-{run['id']}-{run['run_attempt']}"
        or not re.fullmatch('sha256:[0-9a-f]{64}',a['digest'])):
        raise ValueError('Archived provenance mismatch')
    z=base64.b64decode(d['zip_base64'],validate=True)
    if len(z)>1024*1024 or prediction_record(a,run,z)!=data:raise ValueError('Archived content mismatch')
    report=json.loads(members(z,{'prediction.json':2*1024*1024})['prediction.json'])
    if report.get('status')!='ready_for_receipt':return None
    receipt={'artifact_id':a['id'],'artifact_sha256':a['digest'][7:],
             'published_at':utc(a['created_at']).timestamp()+1}
    if receipt['published_at']<utc(run['run_started_at']).timestamp():raise ValueError('Artifact precedes run')
    try:
        validate(report,receipt,now)
    except ValueError as e:
        if str(e) in ('Late or invalid publication','New quality gate failed at publication'):return None
        raise
    return {'report':report,'receipt':receipt}

def collect_ledger(repo,branch,repo_id,now):
    ref,entries=ledger_entries(repo)
    pairs=[];excluded=Counter()
    for e in entries:
        blob=api(f"repos/{repo}/git/blobs/{e['sha']}")
        if blob['encoding']!='base64':raise ValueError('Unexpected blob encoding')
        data=base64.b64decode(blob['content'])
        if len(data)!=e['size']:raise ValueError('Blob size mismatch')
        # Git object identity includes the type and byte count.
        import hashlib
        if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=e['sha']:
            raise ValueError('Blob identity mismatch')
        artifact_id=int(e['path'].rsplit('/',1)[-1][:-5])
        pair=parse_record(data,artifact_id,branch,repo_id,now)
        if pair is None:excluded['diagnostic_or_stale']+=1;continue
        r=pair['report']
        from surge.report_source import read, SCORES
        source=read(repo,r['source_reference'],SCORES,api)
        if sha256(source).hexdigest()!=r['source_sha256']:raise ValueError('Archived source mismatch')
        pairs.append(pair)
    unique=choose_earliest(pairs)
    excluded['duplicate_cohort']=len(pairs)-len(unique)
    return unique,dict(excluded),ref,len(entries)
