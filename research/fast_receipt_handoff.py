"""Read a recent domestic-fast research receipt without promoting it to a production signal."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from zipfile import BadZipFile
from surge.market import utc
from surge.shadow_auto_eval import api, artifacts, download, members
from research.domestic_fast import MODE, MAX_LAG, predict, readable_alerts
from research.domestic_fast_grade import trusted, WORKFLOW, MAX_ARCHIVE
from research.universe_research_grade import verify_code

def validate(snapshot,prediction,published,now):
    if prediction.get('mode')!=MODE or prediction.get('status')!='ready':
        raise ValueError('Not a complete research capture')
    t=prediction['cutoff'];g=prediction['generated_at']
    if not t<=g<=published<=now or now-t>MAX_LAG:
        raise ValueError('Stale or invalid receipt')
    if prediction!=predict(snapshot,g):
        raise ValueError('Prediction replay mismatch')
    if prediction['received_markets']!=prediction['markets'] or prediction['halted'] is not None:
        raise ValueError('Incomplete market ledger')
    return readable_alerts(prediction,now)

def coverage_diagnostics(prediction):
    """Distinguish API response, feature readiness and eligibility."""
    n=prediction['markets'];received=prediction['received_markets']
    states=prediction['data_states'];ready=states.get('ready',0)
    eligible=prediction['eligible']
    values=[n,received,ready,eligible,*states.values()]
    if (any(type(v) is not int or v<0 for v in values) or n==0
            or sum(states.values())!=n or not eligible<=ready<=received<=n
            or received!=ready+states.get('insufficient',0)):
        raise ValueError('Inconsistent fast coverage counts')
    return {'market_count':n,'response_count':received,'feature_ready_count':ready,
            'eligible_count':eligible,'response_fraction':received/n,
            'feature_ready_fraction':ready/n,'eligible_fraction':eligible/n,
            'data_states':dict(states)}


def inspect(repo,clock=time.time):
    meta=api(f'repos/{repo}');branch=meta['default_branch'];rid=meta['id']
    data=api(f'repos/{repo}/actions/workflows/domestic-fast.yml/runs?branch={branch}&per_page=8')
    now=clock()
    out={'mode':'domestic_fast_handoff_research_only','checked_at':now,'status':'hold',
         'research_alerts':None,'production_signal':None,'promotion_allowed':False,
         'recent_runs':[],'rejected':[],
         'limitations':['Research alerts are not production rankings or probabilities.',
                        'Freshness must be rechecked at consumption; missing receipt is not zero alerts.',
                        'GitHub scheduling may miss a five-minute slot. No replacement with web rankings.']}
    for r in data['workflow_runs']:
        if r['head_branch']!=branch or r['repository']['id']!=rid or r['head_repository']['id']!=rid or r['path'].split('@')[0]!=WORKFLOW:continue
        out['recent_runs'].append({k:r.get(k) for k in ('id','event','status','conclusion','created_at','run_started_at')})
    candidates=[]
    for r in data['workflow_runs']:
        try:
            if not trusted(r,rid,branch,WORKFLOW):continue
            if not 0<=now-utc(r['run_started_at']).timestamp()<=MAX_LAG:continue
            aa=artifacts(repo,r,f"domestic-fast-intent-{r['id']}-1",MAX_ARCHIVE)
            if len(aa)!=1:continue
            pub=utc(aa[0]['created_at']).timestamp()+1
            if not 0<=now-pub<=MAX_LAG:continue
            candidates.append((pub,aa[0]['id'],r,aa[0]))
        except (KeyError,ValueError,TypeError,OSError,RuntimeError,subprocess.SubprocessError) as e:
            out['rejected'].append({'run':r.get('id'),'reason':type(e).__name__})
    for pub,aid,r,a in sorted(candidates,key=lambda x:x[:2],reverse=True):
        try:
            verify_code(repo,r['head_sha'])
            a,z=download(repo,a,r,rid,MAX_ARCHIVE)
            files=members(z,{'snapshot.json':64*1024*1024,'prediction.json':8*1024*1024})
            s,p=[json.loads(files[k]) for k in ('snapshot.json','prediction.json')]
            now=clock()
            if pub<utc(r['run_started_at']).timestamp():raise ValueError('Publication precedes runner')
            alerts=validate(s,p,pub,now)
            out.update(status='research_ready',checked_at=now,cutoff=p['cutoff'],generated_at=p['generated_at'],
                       published_at=pub,run_id=r['id'],artifact_id=aid,source_ref=r['head_sha'],
                       artifact_digest=a['digest'],market_count=p['markets'],received_markets=p['received_markets'],
                       eligible=p['eligible'],alert_counts=p['alerts'],research_alerts=alerts,
                       coverage=coverage_diagnostics(p))
            return out
        except (KeyError,ValueError,TypeError,OSError,RuntimeError,subprocess.SubprocessError,BadZipFile) as e:
            out['rejected'].append({'run':r['id'],'reason':type(e).__name__})
    out['checked_at']=clock()
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=inspect(os.environ['GITHUB_REPOSITORY'])
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,allow_nan=False),encoding='utf-8')
    print('FAST_HANDOFF '+json.dumps(out,allow_nan=False),flush=True)
if __name__=='__main__':main()
