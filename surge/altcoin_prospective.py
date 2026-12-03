"""One-off prospective altcoin research. Selection precedes all outcome retrieval."""
import argparse
import json
import os
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from surge.altcoin_coverage import PROJECTS,pair,probe,RESTRICTED
from surge.cross_venue import STEP,fetch_pair
from surge.integrated_shadow import market_observation,timestamp,digest,MAX_MARKET_AGE
from surge.prebreakout import features,flags,LOOKBACK
from surge.venue_volume import domestic_bars,anomaly
from surge.venue_fusion import domestic_score,overseas_bonus,OVERSEAS
from surge.evaluation_core import evaluate_path,next_open
from surge.second_leg_replay import HORIZON,TARGET
from surge.shadow_auto_eval import api,artifacts,download,members
from surge.market import utc

MODE='altcoin_prospective_v1'
WORKFLOW='.github/workflows/altcoin-prospective.yml'
TOP_K=3

def predict(snapshot,now):
    if snapshot['mode']!='altcoin_mapping_coverage_research_only' or set(snapshot['rows'])!=set(PROJECTS):
        raise ValueError('Unexpected source')
    cutoff=timestamp(snapshot['cutoff_utc'])
    if cutoff%STEP or cutoff>now:raise ValueError('Invalid cutoff')
    t=int(cutoff);rows=[]
    for asset,venues in sorted(snapshot['rows'].items()):
        status,bars=market_observation(venues.get('upbit'),t,now)
        if status!='ready':continue
        domestic=domestic_bars(bars)
        seq=[domestic.get(k) for k in range(t-LOOKBACK*STEP,t,STEP)]
        f=features(seq,t) if all(x is not None for x in seq) else None
        if not flags(f)['compression']:continue
        external={}
        for v in OVERSEAS:
            st,bs=market_observation(venues.get(v),t,now)
            external[v]=anomaly(bs,t) if st=='ready' else None
        bonus=overseas_bonus(external)
        score=domestic_score(f)
        rows.append({'asset':asset,'domestic_score':score,'bonus':bonus,
                     'fusion_score':score+bonus if bonus is not None else None})
    common=[r for r in rows if r['bonus'] is not None]
    def rank(rs,k):return [r['asset'] for r in sorted(rs,key=lambda r:(-r[k],r['asset']))[:TOP_K]]
    return {'mode':MODE,'source_sha256':digest(snapshot),'cutoff':t,'generated_at':now,
            'status':'ready' if now-t<=MAX_MARKET_AGE else 'stale',
            'rows':rows,'rankings':{'domestic_all':rank(rows,'domestic_score'),
                  'domestic_common':rank(common,'domestic_score'),'fusion_common':rank(common,'fusion_score')},
            'target':TARGET,'horizon_seconds':HORIZON,'promotion_allowed':False}

def validate(snapshot,pred,receipt,now):
    if pred!=predict(snapshot,pred['generated_at']):raise ValueError('Prediction reproduction mismatch')
    pub=receipt['published_at'];t=pred['cutoff'];g=pred['generated_at']
    if pred['status']!='ready' or not t<=g<=pub<=now or pub-t>MAX_MARKET_AGE:
        raise ValueError('Stale or invalid prospective publication')
    return pub

def assess(pred,pub,now,fetch=fetch_pair,market_for=lambda a:pair(a,'upbit')):
    entry=next_open(pub,STEP);end=pub+HORIZON
    if now<end+60:raise ValueError('Prediction has not matured')
    stop=int(end//STEP)*STEP
    outcomes={};halted=False
    for a in sorted({a for v in pred['rankings'].values() for a in v}):
        if halted:
            outcomes[a]={'status':'unknown','reason':'venue_halted'};continue
        try:
            bars=domestic_bars(fetch('upbit',market_for(a),entry,stop))
            o=evaluate_path(bars,pub,entry,stop,STEP,TARGET,missing_policy='full_horizon')
            outcomes[a]={'status':'unknown','reason':'incomplete_path'} if o is None else {
                'status':'positive' if o.hit else 'negative','entry':o.entry,'exit':o.exit,
                'net_return':o.net_return}
        except HTTPError as e:
            outcomes[a]={'status':'unknown','reason':'HTTP '+str(e.code)}
            if e.code in RESTRICTED:halted=True
        except (OSError,ValueError,KeyError,TypeError,IndexError):
            outcomes[a]={'status':'unknown','reason':'collection_error'}
        time.sleep(.25)
    groups={}
    for k,picks in pred['rankings'].items():
        p,n,u=[sum(outcomes[a]['status']==s for a in picks) for s in ('positive','negative','unknown')]
        total=len(picks)
        groups[k]={'selected':total,'positive':p,'negative':n,'unknown':u,
                   'precision_bounds':[p/total,(p+u)/total] if total else None}
    return {'mode':'altcoin_prospective_outcomes_v1','publication':pub,'outcomes':outcomes,'groups':groups,
            'promotion_allowed':False,'limitations':['Single receipt; not event recall or independent sample size.',
            'Raw observed Upbit 5m candles, no parent reconciliation or actual fill evidence.',
            'Overseas identity provisional; no onchain predictive score.']}

def restore(repo,run_id):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{run_id}')
    if (run['id']!=run_id or run['conclusion']!='success' or run['event']!='workflow_dispatch'
        or run['head_sha']!=os.environ['GITHUB_SHA'] or run['repository']['id']!=rid
        or run['head_repository']['id']!=rid or run['path'].split('@')[0]!=WORKFLOW):
        raise ValueError('Unexpected source run or changed code revision')
    pattern=f"altcoin-intent-{run_id}-{run['run_attempt']}"
    aa=artifacts(repo,run,pattern,4*1024*1024)
    if len(aa)!=1:raise ValueError('Missing or ambiguous intent artifact')
    a,z=download(repo,aa[0],run,rid,4*1024*1024)
    raw=members(z,{'snapshot.json':8*1024*1024,'prediction.json':128*1024})
    receipt={'published_at':utc(a['created_at']).timestamp()+1,'artifact_id':a['id'],'sha256':a['digest']}
    if receipt['published_at']<utc(run['run_started_at']).timestamp():raise ValueError('Receipt precedes run')
    return json.loads(raw['snapshot.json']),json.loads(raw['prediction.json']),receipt

def write(path,obj):path.write_text(json.dumps(obj,allow_nan=False),encoding='utf-8')

def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',type=int);a=p.parse_args()
    root=Path('altcoin-prospective-output');root.mkdir(exist_ok=False)
    if a.run_id is None:
        snapshot=probe();pred=predict(snapshot,time.time())
        write(root/'snapshot.json',snapshot);write(root/'prediction.json',pred)
        print('ALTCOIN_INTENT '+json.dumps(pred,allow_nan=False),flush=True)
    else:
        snapshot,pred,receipt=restore(os.environ['GITHUB_REPOSITORY'],a.run_id)
        now=time.time();pub=validate(snapshot,pred,receipt,now)
        result=assess(pred,pub,now);result['receipt']=receipt
        write(root/'outcomes.json',result)
        print('ALTCOIN_OUTCOMES '+json.dumps(result,allow_nan=False),flush=True)

if __name__=='__main__':main()
