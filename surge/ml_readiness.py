"""Read-only production publication and rich-feature coverage audit."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
from surge.archive import read_only
from surge.event_dataset import observations
from surge.feature_comparison import features,NAMES
from surge.ml_logistic import write

DAY=86400
def audit(db,start,end):
    if start>=end:raise ValueError('Invalid range')
    days=set();rich_days=set();cohorts=set();eligible=0;rich=0
    coverage=Counter();markets=set()
    for t,m,pub,available,ref,row in observations(db,start,end):
        if pub<start:continue
        cohorts.add(t);days.add(int(pub//DAY))
        if m in ('KRW-BTC','KRW-EUL') or row.get('signal_eligible') is not True:continue
        eligible+=1;markets.add(m)
        if row.get('research_features'):
            rich+=1;rich_days.add(int(pub//DAY))
        for k,v in features(row).items():
            if v is not None:coverage[k]+=1
    return {'schema_version':1,'mode':'coverage_only_no_training','start':start,'end':end,
            'confirmed_cohorts':len(cohorts),'confirmed_days':len(days),
            'eligible_rows':eligible,'eligible_markets':len(markets),'rich_rows':rich,
            'rich_days':len(rich_days),'feature_coverage':{k:coverage[k]/eligible if eligible else None for k in NAMES},
            'status':'insufficient_rich_history' if len(rich_days)<30 else 'label_audit_required',
            'limitations':['No labels read or constructed; class support and holdout readiness not established.',
                           'Rich row means payload present, not complete indicators.',
                           'PR artifact publications excluded. No live scoring changes.']}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--days',type=int,choices=range(1,366),default=90)
    a=p.parse_args()
    if not a.source.is_file() or a.source.resolve()==a.output.resolve():p.error('Distinct existing source required')
    end=int(datetime.now(timezone.utc).timestamp()//3600)*3600
    with closing(read_only(a.source)) as db:
        db.execute('BEGIN')
        result=audit(db,end-a.days*DAY,end)
    write(a.output,result)
    print(json.dumps(result))
if __name__=='__main__':main()
