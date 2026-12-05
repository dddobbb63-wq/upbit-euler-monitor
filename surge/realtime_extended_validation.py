"""Strict long-capture diagnostic; no claims about predictive precision."""
import argparse
import json
from pathlib import Path

def assess(report,summary):
    if report['mode']!='whole_universe_joint_research_v1' or report['status']!='diagnostic':
        raise ValueError('Capture not complete')
    t=report['trade'];b=report['book'];c=report['checked'];j=report['joint']
    markets={r['market'] for r in t['rows']}
    if len(markets)!=summary['market_count'] or markets!=set(report['coverage']['rows']) or markets!={r['market'] for r in j['rows']}:
        raise ValueError('Incomplete market ledger')
    duration=t['closed_end_ms']-((t['first_received_ms']+59999)//60000)*60000
    checks=[r for r in c['rows'] if r['status']=='checked']
    verified={w:sum(r.get('accumulation_research',{}).get(w,{}).get('status')=='aggregate_checked_research' for r in checks) for w in ('1','3','5','15')}
    states=report['coverage']['states'];n=len(markets)
    book_fraction=(states.get('both_observed',0)+states.get('book_only',0))/n
    result={'mode':'extended_live_validation','closed_baseline_minutes':duration//60000,'market_count':n,
            'book_observation_fraction':book_fraction,'checked_markets':len(checks),'verified_windows':verified,
            'joint_counts':j['counts'],'transport_ok':b['termination']=='duration_limit',
            'promotion_allowed':False}
    result['passed']=bool(result['transport_ok'] and duration>=45*60000 and book_fraction>=.95 and verified['15']>0)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args()
    r=assess(json.loads((a.root/'report.json').read_text()),json.loads((a.root/'summary.json').read_text()))
    (a.root/'extended-validation.json').write_text(json.dumps(r,allow_nan=False))
    print('EXTENDED_VALIDATION '+json.dumps(r),flush=True)
    if not r['passed']:raise RuntimeError('Extended capture acceptance conditions not met')
if __name__=='__main__':main()
