"""Read exact prior venue-history artifact, no new API collection."""
import json
import os
from pathlib import Path
from hashlib import sha256
from surge.cross_venue import ASSETS,BASE,Bar,STEP
from surge.market import utc
from surge.shadow_auto_eval import api,download,members
from surge.venue_fusion import evaluate
from math import isfinite

RUN_ID=46873278141
ARTIFACT_ID=15598463232
HEAD='dfa3fcb02ac8bb6cad612636e844bc9d375dfc73'
DIGEST='eaaea858e057fef3ee8350717ea177cf5082dd0c407879ed03d9691a7e43c278'

def restore(repo):
    rid=api(f'repos/{repo}')['id']
    run=api(f'repos/{repo}/actions/runs/{RUN_ID}')
    if (run['conclusion']!='success' or run['event']!='pull_request' or run['head_sha']!=HEAD
        or run['head_branch']!='research/v9-8-3-venue-volume'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/venue-lead.yml'):
        raise ValueError('Unexpected source run')
    _,z=download(repo,{'id':ARTIFACT_ID,'name':'venue-lead-history'},run,rid,16*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Frozen source digest mismatch')
    raw=members(z,{'summary.json':1024*1024,'candles.json':32*1024*1024,'volume-comparison.json':2*1024*1024})
    summary=json.loads(raw['summary.json'])
    start=int(utc(summary['start_utc']).timestamp());end=int(utc(summary['end_utc']).timestamp())
    if end-start!=7*86400 or start%STEP or end%STEP:raise ValueError('Invalid frozen interval')
    candles=json.loads(raw['candles.json'])
    if set(candles)!=set(ASSETS):raise ValueError('Unexpected asset universe')
    data={}
    for a,venues in candles.items():
        if set(venues)!=set(BASE):raise ValueError('Unexpected venue universe')
        data[a]={}
        for v,rows in venues.items():
            bars={}
            for row in rows:
                b=Bar(**row)
                if (type(b.t) is not int or b.t%STEP or not start<=b.t<end or b.t in bars
                    or not all(isfinite(x) and x>0 for x in (b.o,b.h,b.l,b.c,b.v))
                    or b.l>min(b.o,b.c) or b.h<max(b.o,b.c)
                    or b.q is not None and (not isfinite(b.q) or b.q<0)):
                    raise ValueError('Invalid frozen observation')
                bars[b.t]=b
            data[a][v]=bars
    return data,start,end

def main():
    root=Path('venue-fusion-output');root.mkdir(exist_ok=False)
    data,start,end=restore(os.environ['GITHUB_REPOSITORY'])
    report=evaluate(data,start,end)
    report['source']={'artifact_id':ARTIFACT_ID,'sha256':DIGEST,'start':start,'end':end}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    for name,row in report['splits'].items():
        print('VENUE_FUSION '+json.dumps({'split':name,**row},allow_nan=False),flush=True)

if __name__=='__main__':main()
