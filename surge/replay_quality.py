"""Audit replay eligibility without reading any outcome rows or weakening filters."""
import argparse
from collections import Counter,defaultdict
from contextlib import closing
import json
from pathlib import Path
from surge.archive import read_only
from surge.backtest import History,HOUR
from surge.event_dataset import Archive
from surge.replay_dataset import MODE,REQUIRED,eligible
from surge.scoring import evaluate
from surge.ml_logistic import write

MINIMUM={'m15':41,'h1':41,'h4':41,'day':21}

def reasons(row,views,btc,issues,btc_issues,unavailable):
    out=[]
    if unavailable:out.append('no_required_candle_history')
    if issues:out.append('asset_aggregate_mismatch')
    if btc_issues:out.append('btc_aggregate_mismatch')
    for name in REQUIRED:
        v=views[name]
        if v.quality['unverified_intervals']:out.append('asset_unverified_'+name)
        if btc[name].quality['unverified_intervals']:out.append('btc_unverified_'+name)
        if len(v.bars)<MINIMUM[name]:out.append('asset_short_contiguous_'+name)
    for f in ('liquidity','chase','reliability'):
        if row['filters'][f]!='pass':out.append(f+'_'+row['filters'][f])
    return out

def audit(db,archive):
    meta={k:json.loads(v) for k,v in db.execute("SELECT key,value FROM metadata WHERE key IN ('schema_version','mode','start','end','markets','collection_errors')")}
    if meta.get('schema_version')!=1 or meta.get('mode')!=MODE:
        raise ValueError('Expected retrospective dataset')
    start,end=meta['start'],meta['end'];markets=sorted(meta['markets'])
    if start%HOUR or end%HOUR or not 0<end-start<=180*86400 or not 1<=len(markets)<=12 or len(set(markets))!=len(markets):
        raise ValueError('Invalid cohort')
    if 'KRW-BTC' in markets or 'KRW-EUL' in markets:raise ValueError('Invalid reference cohort')
    h={m:History(Archive(archive),m,start,end) for m in markets+['KRW-BTC']}
    unavailable={m:not any(h[m].frames[f][1] for f in REQUIRED) for m in markets}
    counts=defaultdict(Counter);all_reasons=defaultdict(Counter);primary=defaultdict(Counter)
    cursor=iter(db.execute('SELECT as_of,market,candle_eligible FROM replay_samples ORDER BY as_of,market'))
    for t in range(start,end,HOUR):
        btc=h['KRW-BTC'].views(t);bi=h['KRW-BTC'].issues(t)
        for m in markets:
            saved=next(cursor,None)
            if saved is None or saved[:2]!=(t,m) or saved[2] not in (0,1):raise ValueError('Missing or invalid replay row')
            v=h[m].views(t);i=h[m].issues(t)
            row=evaluate(m,v,btc,t,issues=i+bi)
            ok=eligible(row,v,btc)
            counts[m]['rows']+=1
            counts[m]['eligible']+=int(ok)
            counts[m]['saved_eligible']+=saved[2]
            if ok!=bool(saved[2]):raise ValueError('Eligibility mismatch against frozen source')
            if not ok:
                rs=reasons(row,v,btc,i,bi,unavailable[m])
                if not rs:raise ValueError('Unexplained rejection')
                all_reasons[m].update(rs)
                primary[m][rs[0]]+=1
    if next(cursor,None) is not None:raise ValueError('Unexpected replay rows')
    merged=Counter();main=Counter()
    for m in markets:merged.update(all_reasons[m]);main.update(primary[m])
    return {'schema_version':1,'mode':'retrospective_quality_only','start':start,'end':end,
       'rows':sum(c['rows'] for c in counts.values()),'eligible':sum(c['eligible'] for c in counts.values()),
       'primary_reasons':dict(main),'overlapping_reasons':dict(merged),
       'markets':{m:{**counts[m],'primary_reasons':dict(primary[m]),'overlapping_reasons':dict(all_reasons[m]),
                    'collection_errors':meta.get('collection_errors',{}).get(m,{})} for m in markets},
       'limitations':['No outcome rows read; eligibility exactly reproduced against frozen replay.',
        'Primary reason is first in fixed diagnostic order, not causal attribution.',
        'Overlapping reasons can exceed rejected rows. No missing candles imputed or filters changed.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('dataset','candles','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    if len({x.resolve() for x in (a.dataset,a.candles,a.output)})!=3:p.error('Separate paths required')
    with closing(read_only(a.dataset)) as db,closing(read_only(a.candles)) as archive:
        db.execute('BEGIN');archive.execute('BEGIN')
        result=audit(db,archive)
    write(a.output,result)
    print(json.dumps(result,allow_nan=False))
if __name__=='__main__':main()
