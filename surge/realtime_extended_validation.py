"""Strict long-capture diagnostic; no claims about predictive precision."""
import argparse
from collections import Counter
import json
from pathlib import Path

def assess(report,summary):
    if report['mode']!='whole_universe_joint_research_v1' or report['status']!='diagnostic':
        raise ValueError('Capture not complete')
    t=report['trade'];b=report['book'];c=report['checked'];j=report['joint']
    def ledger(rows):
        names=[r['market'] for r in rows]
        if len(set(names))!=len(names):raise ValueError('Duplicate market')
        return set(names)
    markets=ledger(t['rows']);n=len(markets);coverage=report['coverage']
    if not n or n!=summary['market_count'] or markets!=set(coverage['rows']) or markets!=ledger(j['rows']) or markets!=ledger(b['rows']):
        raise ValueError('Incomplete market ledger')
    states=Counter();events=0;trade_observed=0
    for row in coverage['rows'].values():
        tr=row['trade_events'];bk=row['book_events']
        if any(type(x) is not int or x<0 for x in (tr,bk)):raise ValueError('Invalid event count')
        state='both_observed' if tr and bk else 'book_only' if bk else 'trade_only' if tr else 'unobserved'
        if row['state']!=state:raise ValueError('Observation state mismatch')
        states[state]+=1;events+=tr+bk;trade_observed+=bool(tr)
    if dict(states)!=coverage['states'] or dict(states)!=summary['observations'] or events!=coverage['event_count'] or events!=summary['event_count'] or events!=b['event_count']:
        raise ValueError('Observation totals mismatch')
    checked_names=ledger(c['rows']);unchecked=c['unchecked_markets']
    selected=report['verification_plan']['selected']
    if len(set(unchecked))!=len(unchecked) or len(set(selected))!=len(selected) or checked_names & set(unchecked) or checked_names | set(unchecked)!=markets or not checked_names<=set(selected)<=markets:
        raise ValueError('Invalid REST verification partition')
    checks=[r for r in c['rows'] if r['status']=='checked']
    duration=t['closed_end_ms']-((t['first_received_ms']+59999)//60000)*60000
    verified={w:sum(r.get('accumulation_research',{}).get(w,{}).get('status')=='aggregate_checked_research' for r in checks) for w in ('1','3','5','15')}
    joint_counts=dict(Counter(r['status'] for r in j['rows']))
    if len(checks)!=summary['rest_checked'] or verified['15']!=summary['checked_15m_windows'] or joint_counts!=j['counts'] or joint_counts!=summary['joint_counts'] or b['termination']!=summary['termination']:
        raise ValueError('Verification totals mismatch')
    book_fraction=(states['both_observed']+states['book_only'])/n
    result={'mode':'extended_live_validation','closed_baseline_minutes':duration//60000,'market_count':n,
            'book_observation_fraction':book_fraction,'trade_observation_fraction':trade_observed/n,
            'checked_markets':len(checks),'rest_checked_fraction':len(checks)/n,
            'unchecked_or_failed_markets':n-len(checks),'verified_windows':verified,
            'verified_15m_fraction':verified['15']/n,
            'joint_counts':joint_counts,'transport_ok':b['termination']=='duration_limit',
            'complete_trade_coverage_proven':False,'promotion_allowed':False}
    result['passed']=bool(result['transport_ok'] and duration>=45*60000 and book_fraction>=.95 and verified['15']>0)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args()
    r=assess(json.loads((a.root/'report.json').read_text()),json.loads((a.root/'summary.json').read_text()))
    (a.root/'extended-validation.json').write_text(json.dumps(r,allow_nan=False))
    print('EXTENDED_VALIDATION '+json.dumps(r),flush=True)
    if not r['passed']:raise RuntimeError('Extended capture acceptance conditions not met')
if __name__=='__main__':main()
