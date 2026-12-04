"""Explain fixed sparse decisions from authenticated pre-outcome candles.

Decision diagnosis, not causal explanations of price moves.
"""
from collections import Counter
from pathlib import Path
import json
import os
import time
from surge.shadow_auto_eval import api,download,members
from surge.gate_ablation import gates
from surge.close_location_replay import active
from surge.integrated_shadow import digest
from research.sparse_forward import MODELS,STEP,HOUR,candles,predict,Client
from research.sparse_receipts import PINS,load
from research.sparse_event_replay import sparse_features
from research.sparse_selectivity import describe,screens
from research.sparse_pool_audit import assess

def source(repo,pin,now):
    record=load(repo,pin,now)
    rid=api(f'repos/{repo}')['id']
    run=api(f"repos/{repo}/actions/runs/{pin['run']}")
    a,z=download(repo,{'id':pin['artifact'],'name':f"sparse-forward-intent-{pin['run']}-1"},run,rid,8*1024*1024)
    if a['digest']!=pin['digest']:raise ValueError('Source digest mismatch')
    files=members(z,{'snapshot.json':16*1024*1024,'prediction.json':512*1024})
    s=json.loads(files['snapshot.json'])
    if json.loads(files['prediction.json'])!=record['prediction']:raise ValueError('Source prediction changed')
    return record,s

def decisions(s,p):
    if digest(s)!=p['source_sha256'] or predict(s,p['generated_at'])!=p:
        raise ValueError('Original prediction reproduction failed')
    t=p['cutoff'];rows={}
    for m in p['markets']:
        rr=s['rows'][m];state=p['states'][m]
        f=None;failed=[];screen_failed=[];g={};flags={}
        if rr['status']=='received':
            raw=candles(rr['m5'],m,t-2*HOUR,t,STEP)
            parents=candles(rr['h1'],m,t-2*HOUR,t,HOUR)
            st,base=sparse_features(raw,parents,set(parents),t)
            if st!=state:raise ValueError('State mismatch')
            if st=='sparse_ready':
                f=describe(raw,parents,set(parents),t)
                g=gates(base);g['close_location']=base['close_location']>=.4
                if all(g.values())!=active(base)['close_040']:raise ValueError('Base gate parity')
                failed=sorted(k for k,v in g.items() if not v)
                flags=screens(f)
                screen_failed=sorted(k for k in ('persistence','response','coverage') if not flags[k])
        reasons={}
        for k in MODELS:
            if state!='sparse_ready':reason='not_sparse_scope' if state=='dense' else 'source_'+state
            elif failed:reason='base_gate_rejected'
            elif k=='persistence' and not flags[k]:reason='persistence_rejected'
            elif k=='joint' and not flags[k]:reason='joint_rejected'
            else:reason='selected'
            if (reason=='selected')!=(m in p['rankings'][k]):raise ValueError('Selection parity')
            reasons[k]=reason
        rows[m]={'state':state,'features':f,'base_failed':failed,'screen_failed':screen_failed,'reasons':reasons}
    return rows

def attribute(rows,outcomes=None):
    if outcomes is not None and set(rows)!=set(outcomes):raise ValueError('Outcome pool mismatch')
    report={}
    for k in MODELS:
        counts=Counter();by_outcome={x:Counter() for x in ('positive','negative','unknown','pending')}
        misses=Counter();sole=Counter();combos=Counter()
        for m,r in rows.items():
            reason=r['reasons'][k];counts[reason]+=1
            value=None if outcomes is None else outcomes[m]['positive']
            if value is not None and type(value) is not bool:raise ValueError('Invalid label')
            label='pending' if outcomes is None else 'unknown' if value is None else 'positive' if value else 'negative'
            by_outcome[label][reason]+=1
            if label!='positive' or reason=='selected':continue
            failed=r['base_failed'] if reason=='base_gate_rejected' else (
                ['persistence'] if reason=='persistence_rejected' else r['screen_failed'] if reason=='joint_rejected' else [])
            misses.update(failed)
            if len(failed)==1:sole[failed[0]]+=1
            if failed:combos['+'.join(failed)]+=1
        report[k]={'decision_counts':dict(counts),'outcomes_by_reason':{n:dict(v) for n,v in by_outcome.items()},
                   'known_missed_gate_counts':dict(misses),'known_missed_sole_gate':dict(sole),
                   'known_missed_gate_combinations':dict(combos)}
    return report

def main():
    root=Path('sparse-attribution-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];now=time.time()
    record,s=source(repo,PINS[0],now);p=record['prediction']
    rows=decisions(s,p);client=Client();evaluation=assess(record,now,client)
    outcomes=evaluation.get('outcomes')
    report={'mode':'sparse_miss_attribution_research_only','receipt':record['receipt'],
            'cutoff':p['cutoff'],'status':evaluation['status'],'matures_at':evaluation['matures_at'],
            'summary':attribute(rows,outcomes),'rows':rows,'evaluation':evaluation,
            'logical_market_requests':client.calls,'promotion_allowed':False,
            'limitations':['One frozen 32-market cohort, not all Upbit markets.',
              'Reasons describe the model decision, not causes of future price changes.',
              'Multiple failed gates overlap; no automatic relaxation or counterfactual performance claim.',
              'Pending and unknown outcomes are not misses. Dense markets are outside sparse scope.',
              'No model weights, collector, schedule or trading changes.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('SPARSE_ATTRIBUTION '+json.dumps({k:v for k,v in report.items() if k not in ('rows','evaluation')},allow_nan=False),flush=True)
if __name__=='__main__':main()
