"""Append-only research archive on a separate Git branch; no live scoring writes."""
import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from collections import Counter
from surge.shadow_auto_eval import api,runs,artifacts,download,members,PRED_PATH
from surge.shadow_receipts import MODEL_SHA
from surge.ml_logistic import write

BRANCH='shadow-ledger-v1'
PREFIX='ledger/v1'
MODEL_ID=15474435749
MODEL_ZIP_SHA='7173c3fcf6a094de4292601a5478390de9917d4479bcb935b47075de3970f71f'
MODEL_PATH=f'{PREFIX}/models/{MODEL_SHA}.json'

def canonical(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def read(repo,path):
    try:return api(f'repos/{repo}/contents/{path}?ref={BRANCH}',raw=True)
    except subprocess.CalledProcessError as e:
        if b'HTTP 404' in (e.stderr or b''):return None
        raise

def append(repo,path,data,persist=False):
    prior=read(repo,path)
    if prior is not None:
        if prior!=data:raise ValueError('Append-only ledger conflict: '+path)
        return 'already_preserved'
    if not persist:return 'verified_not_written'
    payload={'branch':BRANCH,'message':'Archive research evidence '+path,
             'content':base64.b64encode(data).decode()}
    # No blob SHA: GitHub must create, not overwrite. A conflicting writer fails.
    subprocess.run(['gh','api','--method','PUT',f'repos/{repo}/contents/{path}','--input','-'],
                   input=canonical(payload),capture_output=True,timeout=90,check=True)
    if read(repo,path)!=data:raise ValueError('Ledger read-back mismatch')
    return 'preserved'

def model_record(z):
    if len(z)>2*1024*1024 or sha256(z).hexdigest()!=MODEL_ZIP_SHA:raise ValueError('Pinned model bundle checksum mismatch')
    # The original archive also contains a dry-run report, which is not a prospective receipt.
    files=members(z,{'shadow_candidate.json':8*1024*1024,'shadow_dry_run.json':2*1024*1024})
    if sha256(files['shadow_candidate.json']).hexdigest()!=MODEL_SHA:raise ValueError('Frozen candidate checksum mismatch')
    return canonical({'schema_version':1,'artifact_id':MODEL_ID,'zip_sha256':MODEL_ZIP_SHA,
                      'candidate_sha256':MODEL_SHA,'zip_base64':base64.b64encode(z).decode()}),files['shadow_candidate.json']

def candidate(repo,persist=False):
    existing=read(repo,MODEL_PATH)
    if existing is not None:
        d=json.loads(existing)
        record,model=model_record(base64.b64decode(d['zip_base64'],validate=True))
        if record!=existing:raise ValueError('Invalid preserved model record')
        return model,'already_preserved'
    z=api(f'repos/{repo}/actions/artifacts/{MODEL_ID}/zip',raw=True)
    record,model=model_record(z)
    return model,append(repo,MODEL_PATH,record,persist)

def prediction_record(a,run,z):
    p=members(z,{'prediction.json':2*1024*1024})['prediction.json']
    report=json.loads(p)
    if sha256(z).hexdigest()!=a['digest'][7:]:raise ValueError('Prediction archive mismatch')
    # Preserve stale and insufficient reports too. Storage is not acceptance.
    return canonical({'schema_version':1,'mode':'remote_artifact_evidence',
        'artifact':{k:a[k] for k in ('id','name','created_at','digest','workflow_run')},
        'run':{k:run[k] for k in ('id','run_attempt','event','head_sha','head_branch','path','conclusion','run_started_at')},
        'report_sha256':sha256(p).hexdigest(),'report_status':report.get('status'),
        'zip_base64':base64.b64encode(z).decode()})

def preserve(repo,branch,repo_id,persist=False):
    counts=Counter();statuses=Counter()
    for run in runs(repo,'shadow-prospective.yml',branch,repo_id,PRED_PATH,48):
        pattern=f"shadow-prediction-{run['id']}-{run['run_attempt']}"
        aa=artifacts(repo,run,pattern,1024*1024)
        if len(aa)!=1:
            counts['missing_or_ambiguous_artifact']+=1;continue
        a,z=download(repo,aa[0],run,repo_id,1024*1024)
        record=prediction_record(a,run,z)
        path=f"{PREFIX}/predictions/{a['id']}.json"
        counts[append(repo,path,record,persist)]+=1
        statuses[json.loads(record)['report_status'] or 'missing']+=1
    return dict(counts),dict(statuses)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('candidate','archive'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--persist',action='store_true')
    a=p.parse_args()
    repo=os.environ['GITHUB_REPOSITORY']
    meta=api(f'repos/{repo}');branch=meta['default_branch']
    if a.persist and (a.mode!='archive' or os.environ.get('GITHUB_REF')!='refs/heads/'+branch
                      or os.environ.get('GITHUB_EVENT_NAME') not in ('schedule','workflow_dispatch')):
        p.error('Ledger writes require default-branch scheduled/manual archive')
    model,state=candidate(repo,a.persist)
    if a.mode=='candidate':
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_bytes(model)
        print('Pinned model verified:',state)
    else:
        counts,statuses=preserve(repo,branch,meta['id'],a.persist)
        result={'mode':'research_evidence_archive','persist':a.persist,'branch':BRANCH,
                'model_sha256':MODEL_SHA,'model':state,'prediction_counts':counts,'prediction_statuses':statuses,
                'limitations':['Append-only by workflow convention, not immutable against repository administrators.',
                   'Latest 48 successful main workflow runs scanned; downtime and failed/expired runs can leave gaps.',
                   'Preserved evidence is not a validated prediction; evaluation still rolling until ledger reader is enabled.']}
        write(a.output,result)
        print(json.dumps(result))
if __name__=='__main__':main()
