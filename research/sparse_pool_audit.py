"""Full frozen-pool outcome audit for the fixed sparse prospective pilot.

Separate from the existing selected-only rolling report; no model edits.
"""
from collections import Counter
from pathlib import Path
import json
import os
import time
from research.sparse_forward import MODELS,Client,grade
from research.sparse_receipts import PINS,load,maturity,unique
from research.sparse_label_audit import summarize
from surge.second_leg_replay import TARGET,HORIZON

def metrics(pred,outcomes):
    markets=pred['markets'];states=pred['states'];ranks=pred['rankings']
    if len(set(markets))!=len(markets) or set(states)!=set(markets) or set(outcomes)!=set(markets):
        raise ValueError('Incomplete or duplicate frozen pool')
    if set(ranks)!=set(MODELS):raise ValueError('Unexpected models')
    original=set(ranks['original'])
    ready={m for m in markets if states[m]=='sparse_ready'}
    for k in MODELS:
        if len(set(ranks[k]))!=len(ranks[k]) or not set(ranks[k])<=original or not set(ranks[k])<=ready:
            raise ValueError('Invalid frozen selection')
    if not set(ranks['joint'])<=set(ranks['persistence']):raise ValueError('Invalid joint subset')
    for o in outcomes.values():
        if o['positive'] is not None and type(o['positive']) is not bool:raise ValueError('Invalid label')
        if o['positive'] is None and o['net_return'] is not None:raise ValueError('Unknown return')
    def report(scope,k):
        chosen=set(ranks[k])&scope
        rejected=scope-chosen
        selected=summarize([outcomes[m] for m in sorted(chosen)])
        missed=summarize([outcomes[m] for m in sorted(rejected)])
        tp,fn=selected['positive'],missed['positive']
        up,un=selected['unknown'],missed['unknown']
        return {'pool_size':len(scope),'selected':selected,'unselected':missed,
                'true_positive':tp,'false_positive':selected['negative'],
                'false_negative':fn,'true_negative':missed['negative'],
                'unknown_selected':up,'unknown_unselected':un,
                'known_recall':tp/(tp+fn) if tp+fn else None,
                'recall_bounds':[tp/(tp+fn+un) if tp+fn+un else (1.0 if up else None),
                                 (tp+up)/(tp+up+fn) if tp+up+fn else (0.0 if un else None)]
                    if tp+fn+up+un else None,
                'missed_rate_known':fn/(tp+fn) if tp+fn else None}
    result={}
    for k in MODELS:
        result[k]={'whole_frozen_pool':report(set(markets),k),'sparse_ready_pool':report(ready,k),
                   'original_candidate_pool':report(original,k)}
    by_state={}
    for state in sorted(set(states.values())):
        by_state[state]=summarize([outcomes[m] for m in markets if states[m]==state])
    return {'models':result,'source_states':by_state,
            'comparison_scope':'one 32-market frozen decision pool; not market-wide event recall',
            'promotion_allowed':False}

def assess(record,now,client,evaluator=grade):
    p=record['prediction'];pub=record['receipt']['published_at']
    row={'run':record['run'],'receipt':record['receipt'],'cutoff':p['cutoff'],
         'matures_at':maturity(pub),'markets':p['markets'],'states':p['states'],
         'rankings':p['rankings'],'metrics':None}
    if now<maturity(pub):
        row['status']='pending';return row
    # Request outcomes for the complete frozen universe, including no-pick
    # decisions and unready/dense markets. Never modify the saved prediction.
    if len(p['markets'])>32:raise ValueError('Pool exceeds fixed request budget')
    extended={**p,'rankings':dict.fromkeys(MODELS,list(p['markets']))}
    r=evaluator(extended,pub,now,client)
    row.update(status='mature_evaluated',metrics=metrics(p,r['outcomes']),
               outcomes=r['outcomes'],evidence=r.get('evidence',{}))
    return row

def main():
    root=Path('sparse-pool-audit-output');root.mkdir(exist_ok=False)
    now=time.time();repo=os.environ['GITHUB_REPOSITORY']
    records=unique([load(repo,p,now) for p in PINS])
    # One complete cohort per invocation. No outcome-dependent choice.
    record=records[0];client=Client()
    row=assess(record,now,client)
    report={'mode':'sparse_full_pool_audit_research_only','evaluated_at':now,
            'target':TARGET,'horizon_seconds':HORIZON,'row':row,
            'logical_market_requests':client.calls,'halted':client.halted,'promotion_allowed':False,
            'limitations':['First authenticated fixed cohort only, not all KRW markets or independent daily evidence.',
              'Recall is per market-decision opportunity, not deduplicated surge events.',
              'Whole-pool misses include structurally unready or dense markets; ready and baseline-candidate denominators separate.',
              'Unknown labels are not misses or negatives. Return coverage is independent of event coverage.',
              'Reconciled highs and modeled fees/slippage do not prove actual fills.',
              'No production scoring, new schedules or automatic promotion.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('SPARSE_POOL_AUDIT '+json.dumps({**report,'row':{k:v for k,v in row.items() if k not in ('evidence','outcomes')}},allow_nan=False),flush=True)
if __name__=='__main__':main()
