"""Descriptive within-publication feature comparisons; no model or live ranking changes."""
import argparse
from collections import defaultdict
from contextlib import closing
from itertools import groupby
import json
import math
from pathlib import Path
from statistics import mean, median

from surge.archive import read_only
from surge.backtest import TARGETS
from surge.event_dataset import VERSION

COMPONENTS = ('volume','trend','accumulation','compression','euler','relative')
FRAMES = ('m15','h1','h4','day')
METRICS = ('return_1','rvol20','rsi','cmf','obv_trend20','btc_relative_strength',
           'bb_prior_width_percentile','breakout20','bb_squeeze_release')
NAMES = ('score','risk_penalty','last_24h_closed_return','buy_value_share','cvd_to_turnover') + tuple(
    'component.'+k for k in COMPONENTS) + tuple(
    frame+'.'+key for frame in FRAMES for key in (*METRICS,'atr_pct','vwap_gap','macd_pct'))
# CVD raw KRW magnitude is not comparable across markets. Normalized CVD is
# intentionally missing until a verified turnover denominator is archived.


def number(value):
    if type(value) not in (int,float,bool):
        return None
    v=float(value)
    return v if math.isfinite(v) else None


def ratio(a,b,offset=0):
    a,b=number(a),number(b)
    return number(a/b-offset) if a is not None and b is not None and b>0 else None


def features(row):
    research=row.get('research_features') or {}
    flow=research.get('trade_flow') or {}
    result={'score':number(row.get('score')), 'risk_penalty':number(row.get('risk_penalty')),
            'last_24h_closed_return':number(research.get('last_24h_closed_return')),
            'buy_value_share':number(flow.get('buy_value_share')) if flow.get('status')=='verified' else None,
            'cvd_to_turnover':None}
    for k in COMPONENTS:
        result['component.'+k]=number((row.get('components') or {}).get(k))
    # The archived score's zero Euler contribution also represents missing
    # historical inputs; report that ambiguity rather than interpreting it as a raw indicator.
    for frame in FRAMES:
        f=(research.get('frames') or {}).get(frame) or {}
        q=(research.get('quality') or {}).get(frame) or {}
        usable=not q.get('api_error') and (number(q.get('contiguous')) or 0)>= (21 if frame=='day' else 41)
        vals={k:number(f.get(k)) for k in METRICS}
        vals.update(atr_pct=ratio(f.get('atr'),f.get('close')),
                    vwap_gap=ratio(f.get('close'),f.get('vwap20'),1),
                    macd_pct=ratio(f.get('macd_hist'),f.get('close')))
        result.update({frame+'.'+k:v if usable else None for k,v in vals.items()})
    return result


def auc(pos,neg):
    """Pairwise superiority with half credit for ties, O(n log n)."""
    if not pos or not neg:
        return None
    ranked=sorted([(x,1) for x in pos]+[(x,0) for x in neg])
    seen_neg=0
    wins=0.0
    for _,g in groupby(ranked,key=lambda x:x[0]):
        values=list(g)
        p=sum(v[1] for v in values)
        n=len(values)-p
        wins+=p*(seen_neg+n/2)
        seen_neg+=n
    return wins/(len(pos)*len(neg))


def compare(db,target):
    if target not in TARGETS:
        raise ValueError('Unknown target')
    sql="""SELECT o.as_of,o.market,o.features,l.status FROM observations o
           JOIN labels l ON o.market=l.market AND o.as_of=l.as_of
           WHERE l.target=? ORDER BY o.as_of,o.market"""
    counts=defaultdict(int)
    per_feature={n:{'positive_present':0,'negative_present':0,'positive_total':0,'negative_total':0,
                    'cohorts':0,'matched_positive':0,'matched_negative':0,'days':defaultdict(list),'diff_days':defaultdict(list)} for n in NAMES}
    for t,group in groupby(db.execute(sql,(target,)),key=lambda r:r[0]):
        samples=[]
        for _,market,payload,status in group:
            row=json.loads(payload)
            if market=='KRW-EUL' or row.get('signal_eligible') is not True:
                counts['excluded_ineligible_or_eul']+=1
                continue
            counts[status]+=1
            if status in ('positive','negative'):
                samples.append((status,features(row)))
        if not samples:
            continue
        if {s for s,_ in samples}=={'positive','negative'}:
            counts['mixed_cohorts']+=1
        for name,d in per_feature.items():
            pos=[f[name] for s,f in samples if s=='positive' and f[name] is not None]
            neg=[f[name] for s,f in samples if s=='negative' and f[name] is not None]
            d['positive_present']+=len(pos);d['negative_present']+=len(neg)
            d['positive_total']+=sum(s=='positive' for s,_ in samples)
            d['negative_total']+=sum(s=='negative' for s,_ in samples)
            if pos and neg:
                d['cohorts']+=1
                d['matched_positive']+=len(pos);d['matched_negative']+=len(neg)
                day=t//86400
                d['days'][day].append(auc(pos,neg))
                d['diff_days'][day].append(median(pos)-median(neg))
    results={}
    for name,d in per_feature.items():
        days=d.pop('days');diff=d.pop('diff_days')
        pc=d['positive_present']/d['positive_total'] if d['positive_total'] else None
        nc=d['negative_present']/d['negative_total'] if d['negative_total'] else None
        # Equal weight per day and then per mixed cohort within the day.
        # Minimum counts are reporting guards, not statistical significance.
        ready=(len(days)>=30 and d['cohorts']>=100 and d['matched_positive']>=100
               and d['matched_negative']>=100 and pc is not None and nc is not None
               and min(pc,nc)>=.7)
        results[name]=dict(d,positive_coverage=pc,negative_coverage=nc,matched_days=len(days),
            status='descriptive_only' if ready else 'insufficient_data',
            matched_auc=mean(mean(v) for v in days.values()) if ready else None,
            matched_median_difference=mean(mean(v) for v in diff.values()) if ready else None)
    return {'counts':dict(counts),'features':results}


def report(source):
    source=Path(source)
    if not source.is_file():
        raise ValueError('Dataset missing')
    with closing(read_only(source)) as db:
        db.execute('BEGIN')
        meta={k:json.loads(v) for k,v in db.execute('SELECT key,value FROM metadata')}
        if meta.get('schema_version')!=VERSION or meta.get('mode')!='research_only_confirmed_git_push':
            raise ValueError('Unexpected dataset version or source')
        targets={k:compare(db,k) for k in TARGETS}
        leads=[dict(zip(('target','lead_hours','events','available'),r)) for r in db.execute(
            'SELECT target,lead_hours,count(*),count(observation_as_of) FROM event_leads GROUP BY target,lead_hours')]
        size=db.execute('SELECT count(*), coalesce(sum(length(CAST(features AS BLOB))),0) FROM observations').fetchone()
    return {'schema_version':1,'mode':'descriptive_research_only',
            'status':'descriptive_only' if any(f['status']=='descriptive_only' for t in targets.values()
                                               for f in t['features'].values()) else 'insufficient_data',
            'source_start':meta['start'],'source_end':meta['end'],'observations':size[0],
            'feature_json_bytes':size[1],'dataset_file_bytes':source.stat().st_size,
            'targets':targets,'event_lead_coverage':leads,
            'limitations':['Same publication cohort, eligible markets only; EUL excluded.',
                           'AUC is directional pairwise superiority, not a probability or out-of-sample prediction.',
                           'Equal day weighting; repeated events and market regimes remain dependent.',
                           '30 matched days, 100 mixed cohorts, 100 present samples per class and 70% feature coverage per class are descriptive reporting guards, not significance.',
                           'No p-values, feature selection, probability calibration or changes to live weights.',
                           'Euler score contribution conflates unavailable input with zero; raw CVD is not normalized.',
                           'Event lead coverage is descriptive only, not a feature or matched case-control estimate.']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('research/event_dataset.sqlite3'))
    p.add_argument('--output',type=Path,default=Path('research/feature_comparison.json'))
    args=p.parse_args()
    if args.dataset.resolve()==args.output.resolve():
        p.error('Output must differ from dataset')
    result=report(args.dataset)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=args.output.parent) as temp:
        path=Path(temp)/'report.json'
        path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        path.replace(args.output)
    print(json.dumps({'status':result['status'],'observations':result['observations']}))


if __name__=='__main__':
    main()
