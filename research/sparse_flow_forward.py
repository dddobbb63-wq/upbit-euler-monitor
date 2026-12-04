"""Fresh prospective sparse flow-rescue comparison, isolated from production."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from surge.market import utc
from surge.marketwide_auto import context,guard as collector_guard,trusted,jobs
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.integrated_shadow import digest
from surge.microstructure_research import Client as TapeClient
from research.sparse_forward import collect,predict,Client,grade,MAX_AGE
from research.sparse_receipts import maturity,DEPENDENCIES
from research.sparse_auto import first_in_slot,utc_iso
from research.sparse_miss_attribution import decisions
from research.sparse_signed_flow import pool,MAX_CALLS
from research.sparse_tape import capture as tape_capture,verify

MODE='sparse_flow_forward_v1'
WORKFLOW='.github/workflows/sparse-flow-forward.yml'
FILE='sparse-flow-forward.yml'
ARMS=('original','flow_rescue','distributed_rescue')
# Offset the existing sparse-auto six-hour slots by three hours.
def slot(now):
    t=int(now//3600)*3600
    return t if t//3600%6==3 and 60<=now-t<=420 else None

def guard(repo,trigger,now):
    t=slot(now)
    if t is None or not collector_guard(repo,trigger,now):return None
    rid,branch=context(repo)
    q=urlencode({'branch':branch,'event':'workflow_run','created':'>='+utc_iso(t),'per_page':100})
    result=api(f'repos/{repo}/actions/workflows/{FILE}/runs?{q}')
    if result['total_count']>100:return None
    rows=[r for r in result['workflow_runs'] if trusted(r,rid,branch,WORKFLOW,('workflow_run',))]
    return t if first_in_slot(rows,int(os.environ['GITHUB_RUN_ID']),t,now) else None

def assemble(s,now):
    base=s['base'];p=s['baseline'];t=p['cutoff']
    if s['mode']!=MODE or p!=predict(base,p['generated_at']) or not t<=p['generated_at']<=now:
        raise ValueError('Baseline reproduction or chronology')
    candidates=pool(decisions(base,p)) if p['status']=='ready' else {'control':[],'rescue':[],'rescue_total':0}
    required=set(candidates['control']+candidates['rescue'])
    if set(s['tape'])!=required or not 0<=s['tape_requests']<=MAX_CALLS:
        raise ValueError('Tape universe or budget')
    ranks={k:list(p['rankings']['original']) for k in ARMS};rows={}
    for m in sorted(required):
        r=s['tape'][m]
        if r['status']=='received' and not p['generated_at']<=r['received_at']<=now:
            raise ValueError('Tape receipt chronology')
        v=verify(r,base,m,t,now)
        rows[m]=v
        if m in candidates['rescue'] and v['status']=='verified' and v['confirmation']=='confirmed':
            ranks['flow_rescue'].append(m)
            if v['distribution_confirmation']:ranks['distributed_rescue'].append(m)
    for k in ARMS:ranks[k]=sorted(ranks[k])
    status='stale' if now-t>MAX_AGE else 'ready' if p['status']=='ready' else 'diagnostic'
    return {'mode':MODE,'source_sha256':digest(s),'cutoff':t,'generated_at':now,'status':status,
            'pool':candidates,'rows':rows,'rankings':ranks,'baseline_counts':p['counts'],
            'unprobed_rescue_count':candidates['rescue_total']-len(candidates['rescue']),
            'unverified_rescue_count':sum(rows[m]['status']!='verified' for m in candidates['rescue']),
            'promotion_allowed':False}

def capture(expected,now):
    if slot(now)!=expected or expected is None:raise ValueError('Outside fixed capture slot')
    base=collect();p=predict(base,time.time())
    if p['cutoff']!=expected:raise ValueError('Cutoff moved')
    selected=pool(decisions(base,p)) if p['status']=='ready' else {'control':[],'rescue':[]}
    client=TapeClient();client.halted=base['halted'];rows={}
    for m in selected['rescue']+selected['control']:
        if client.halted is not None:r={'status':'venue_halted'}
        elif client.calls>=MAX_CALLS-8:r={'status':'budget_not_collected'}
        elif time.time()>=expected+MAX_AGE-45:r={'status':'deadline'}
        else:
            try:r=tape_capture(client,m,expected)
            except HTTPError as e:r={'status':'http_error','http_status':e.code}
            except (OSError,ValueError,TypeError,KeyError,IndexError):r={'status':'unavailable'}
        rows[m]=r
    s={'mode':MODE,'base':base,'baseline':p,'tape':rows,'tape_requests':client.calls,'halted':client.halted}
    return s,assemble(s,time.time())

def validate(s,p,pub,now):
    if p!=assemble(s,p['generated_at']):raise ValueError('Prediction reproduction failed')
    if p['status']!='ready' or not p['cutoff']<=p['generated_at']<=pub<=now or pub-p['cutoff']>MAX_AGE:
        raise ValueError('Stale or invalid publication')
    return pub

def restore(repo,run_id,now):
    rid,branch=context(repo);run=api(f'repos/{repo}/actions/runs/{run_id}')
    if run['id']!=run_id or run['conclusion']!='success' or not trusted(run,rid,branch,WORKFLOW,('workflow_run',)):
        raise ValueError('Unexpected source run')
    deps=(*DEPENDENCIES,'research/sparse_miss_attribution.py','research/sparse_signed_flow.py',
          'research/sparse_tape.py','research/sparse_flow_forward.py',WORKFLOW)
    subprocess.run(['git','diff','--exit-code',run['head_sha'],'HEAD','--',*deps],check=True,capture_output=True)
    aa=artifacts(repo,run,f'sparse-flow-intent-{run_id}-1',16*1024*1024)
    jj=[j for j in jobs(repo,run,1) if j['name']=='capture' and j['conclusion']=='success']
    if len(aa)!=1 or len(jj)!=1:raise ValueError('Missing unique original receipt')
    a,z=download(repo,aa[0],run,rid,16*1024*1024)
    raw=members(z,{'snapshot.json':32*1024*1024,'prediction.json':2*1024*1024})
    s=json.loads(raw['snapshot.json']);p=json.loads(raw['prediction.json'])
    pub=utc(a['created_at']).timestamp()+1
    if not utc(jj[0]['started_at']).timestamp()<=pub<=utc(jj[0]['completed_at']).timestamp()+1:
        raise ValueError('Receipt outside capture')
    validate(s,p,pub,now)
    return p,{'artifact_id':a['id'],'digest':a['digest'],'published_at':pub,'run_id':run_id}

def assess(p,receipt,now,client,evaluator=grade):
    pub=receipt['published_at']
    if now<maturity(pub):return {'status':'pending','matures_at':maturity(pub),'receipt':receipt}
    # Reuse the existing verified outcome evaluator, not its original arm names.
    mapped={**p,'rankings':dict(zip(('original','persistence','joint'),(p['rankings'][k] for k in ARMS)))}
    r=evaluator(mapped,pub,now,client)
    groups=dict(zip(ARMS,(r['groups'][k] for k in ('original','persistence','joint'))))
    return {'status':'mature_evaluated','receipt':receipt,'groups':groups,'outcomes':r['outcomes'],
            'evidence':r.get('evidence',{}),'added_flow':sorted(set(p['rankings']['flow_rescue'])-set(p['rankings']['original'])),
            'added_distributed':sorted(set(p['rankings']['distributed_rescue'])-set(p['rankings']['original'])),
            'requests':client.calls,'promotion_allowed':False}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('guard','capture','grade'))
    parser.add_argument('--trigger',type=int);parser.add_argument('--slot',type=int);parser.add_argument('--run-id',type=int);a=parser.parse_args()
    repo=os.environ['GITHUB_REPOSITORY'];now=time.time()
    if a.mode=='guard':
        t=guard(repo,a.trigger,now)
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:
            f.write('allowed='+str(t is not None).lower()+'\n')
            if t is not None:f.write('slot='+str(t)+'\n')
        print('SPARSE_FLOW_GUARD '+json.dumps({'slot':t}),flush=True);return
    root=Path('sparse-flow-forward-output');root.mkdir(exist_ok=False)
    def write(n,x):(root/n).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    if a.mode=='capture':
        s,p=capture(a.slot,now);write('snapshot.json',s);write('prediction.json',p)
        print('SPARSE_FLOW_INTENT '+json.dumps({**p,'base_requests':s['base']['requests'],'tape_requests':s['tape_requests']},allow_nan=False),flush=True)
    else:
        p,r=restore(repo,a.run_id,now);report=assess(p,r,now,Client())
        write('outcomes.json',report)
        print('SPARSE_FLOW_GRADE '+json.dumps({k:v for k,v in report.items() if k!='evidence'},allow_nan=False),flush=True)
if __name__=='__main__':main()
