"""Prospective cross-market benchmark using acknowledged artifact publications."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from surge.archive import read_only
from surge.backtest import TARGETS, HOUR, STEP, Signal, archived_label_bars, first_open_after, outcome
from surge.cross_market import ASSETS, VENUES, features, lead_scores, pair
from surge.event_dataset import Archive

K = 3
SCOPED_VENUES = VENUES[1:]


def stamp(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError('Publication times must have explicit timezone')
    return dt.timestamp()


def read_bundle(path):
    raw = (path/'cross_latest.json').read_bytes()
    receipt = json.loads((path/'publication_receipt.json').read_text())
    report = json.loads(raw)
    if receipt.get('report_sha256') != sha256(raw).hexdigest():
        raise ValueError('Report receipt checksum mismatch')
    if (receipt.get('status') != 'research_only' or receipt.get('scope') != 'branch-main'
            or receipt.get('event') not in ('schedule','workflow_dispatch')
            or not str(receipt.get('artifact_id','')).isdigit()
            or not str(receipt.get('run_id','')).isdigit()):
        raise ValueError('Not a scoped production receipt')
    if (report.get('schema_version') != 'cross-market-0.3'
            or receipt['as_of_utc'] != report['as_of_utc']):
        raise ValueError('Report identity mismatch')
    cutoff, available, published = map(stamp,(report['as_of_utc'],report['available_at_utc'],
                                             receipt['publication_confirmed_utc']))
    if (receipt.get('available_at_utc') != report['available_at_utc']
            or cutoff%STEP or not cutoff<=available<=published<=datetime.now(timezone.utc).timestamp()
            or not math.isclose(receipt['cutoff_to_publication_seconds'],published-cutoff,rel_tol=0,abs_tol=.001)):
        raise ValueError('Invalid publication chronology')
    return int(cutoff),published,report,receipt


def validated_features(record, venue, asset, cutoff):
    if record.get('pair') != pair(venue,asset):
        raise ValueError('Unexpected asset mapping')
    bars = record['candles']
    if not isinstance(bars,list) or len(bars)>97:
        raise ValueError('Invalid candle collection')
    times=set()
    for t,c,v,q in bars:
        if (type(t) is not int or t%STEP or not cutoff-97*STEP<=t<cutoff or t in times
                or not all(type(x) in (int,float) and math.isfinite(x) for x in (c,v))
                or c<=0 or v<0 or (q is not None and
                    (type(q) not in (int,float) or not math.isfinite(q) or q<0))):
            raise ValueError('Invalid archived candle')
        times.add(t)
    return features(bars,cutoff)


def rankings(report, cutoff):
    records=report['records']
    if set(records)!=set(ASSETS):
        raise ValueError('Unexpected pilot universe')
    data={}
    for asset, venues in records.items():
        if set(venues)!=set(VENUES):
            raise ValueError('Unexpected venue set')
        data[asset]={v:validated_features(venues[v],v,asset,cutoff) for v in VENUES}
    ranked={}
    for v in SCOPED_VENUES:
        rows=[]
        lb,fb=data['BTC']['upbit'],data['BTC'][v]
        if lb['status']=='ok' and fb['status']=='ok':
            for a,venues in data.items():
                if a in ('BTC','EUL'):
                    continue
                l,f=venues['upbit'],venues[v]
                if l['status']!='ok' or f['status']!='ok':
                    continue
                scores=lead_scores(l['return_1h'],l['volume_ratio_1h'],
                    f['return_1h'],f['volume_ratio_1h'],lb['return_1h'],fb['return_1h'])
                if scores is not None:
                    rows.append(('KRW-'+a,*scores))
        ranked[v]=rows
    return ranked


def verified_bars(archive,market,start,end):
    left=start//HOUR*HOUR
    bars=archived_label_bars(archive,market,left,end)
    parents={b.t for b in archive.bars(market,'h1',left,end)}
    ranges=[archive.ranges(market,f) for f in ('h1','m15')]
    valid={h for h in parents if all(any(a<=h and h+HOUR<=b for a,b in rr) for rr in ranges)}
    return {t:b for t,b in bars.items() if t//HOUR*HOUR in valid}


def score_cohort(rows,labels):
    """Rank before examining labels; unknown outcomes remain in the denominator."""
    if len(rows)<K:
        return None
    if len({r[0] for r in rows})!=len(rows) or set(labels)!={r[0] for r in rows} or any(x not in (0,1,None) for x in labels.values()):
        raise ValueError('Labels must match the unique candidate cohort')
    result={}
    for name,idx in [('cross',1),('domestic',2)]:
        picks=sorted(rows,key=lambda r:(-r[idx],r[0]))[:K]
        values=[labels[r[0]] for r in picks]
        result[name]={'hits':sum(x==1 for x in values),'unknown':sum(x is None for x in values)}
    result['random']={'hits':K*sum(x==1 for x in labels.values())/len(labels),
                      'unknown':K*sum(x is None for x in labels.values())/len(labels)}
    return result


def evaluate(bundles,archive,end):
    # Retain earliest acknowledged publication per candle cutoff, not best later revision.
    unique={}
    for cutoff,published,report,receipt in bundles:
        if published>=end:
            continue
        if cutoff not in unique or (published,receipt['artifact_id'])<(unique[cutoff][0],unique[cutoff][2]['artifact_id']):
            unique[cutoff]=(published,report,receipt)
    metrics={v:{k:{'cohorts':0,'selected':0,'pending_cohorts':0,
              **{n:{'hits':0,'unknown':0,'precision_bounds':None} for n in ('cross','domestic','random')}}
              for k in TARGETS} for v in SCOPED_VENUES}
    if not unique:
        return metrics,0
    start=min(p for p,_,_ in unique.values())
    bars={m:verified_bars(archive,m,int(start),end) for m in ('KRW-'+a for a in ASSETS if a not in ('BTC','EUL'))}
    for cutoff,(published,report,_) in sorted(unique.items()):
        venue_rows=rankings(report,cutoff)
        for v,rows in venue_rows.items():
            if len(rows)<K:
                continue
            for target,(hours,threshold) in TARGETS.items():
                m=metrics[v][target]
                if published+hours*HOUR>end:
                    m['pending_cohorts']+=1
                    continue
                labels={}
                for market,_,_ in rows:
                    signal=Signal(cutoff,market,{},False,first_open_after(published),published_at=published)
                    x=outcome(bars[market],signal,hours,threshold)
                    labels[market]=None if x is None else int(x.hit)
                stats=score_cohort(rows,labels)
                m['cohorts']+=1
                m['selected']+=K
                for n,s in stats.items():
                    for k,value in s.items():
                        m[n][k]+=value
    for venue in metrics.values():
        for m in venue.values():
            for n in ('cross','domestic','random'):
                s=m[n];total=m['selected']
                s['precision_bounds']=[s['hits']/total,(s['hits']+s['unknown'])/total] if total else None
    return metrics,len(unique)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bundle',type=Path,action='append',required=True,help='Trusted downloaded report and matching receipt directory')
    p.add_argument('--history',type=Path,required=True,help='Verified Upbit production history')
    p.add_argument('--end',required=True,help='Explicit UTC evaluation cutoff')
    p.add_argument('--output',type=Path,default=Path('research/cross_publication_eval.json'))
    a=p.parse_args()
    end=stamp(a.end)
    if end%HOUR or end>datetime.now(timezone.utc).timestamp():
        p.error('End must be a completed UTC hour')
    if not a.history.is_file() or a.output.resolve()==a.history.resolve():
        p.error('Existing distinct history required')
    if any(a.output.resolve()==(b/n).resolve() for b in a.bundle for n in ('cross_latest.json','publication_receipt.json')):
        p.error('Output must not overwrite input')
    bundles=[read_bundle(b) for b in a.bundle]
    with closing(read_only(a.history)) as db:
        db.execute('BEGIN')
        metrics,count=evaluate(bundles,Archive(db),int(end))
    report={'schema_version':1,'mode':'prospective_research_only','confirmed_cutoffs':count,
            'evaluation_end_utc':a.end,'metrics':metrics,
            'limitations':['Only trusted downloaded main-branch artifact pairs; receipt hash detects mismatch, not forgery.',
                           'Fixed pilot ticker mappings; not all markets and not a live eligibility filter.',
                           'Actual acknowledged publication time, strict next 15m open and existing Surge target/cost rules.',
                           'Per-venue matched candidate sets differ; compare each venue only against its own domestic/random baselines.',
                           'Precision bounds reflect unknown labels, not confidence intervals.',
                           'No proof of causality, executable returns, statistical significance or score changes.']}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as temp:
        out=Path(temp)/'report.json'
        out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
        out.replace(a.output)
    print(json.dumps({'confirmed_cutoffs':count}))


if __name__=='__main__':
    main()
