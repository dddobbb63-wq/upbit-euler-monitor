"""Read-only evaluation of independently timestamped shadow prediction artifacts."""
import argparse
from contextlib import closing
from hashlib import sha256
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import re
from collections import Counter,defaultdict

from surge.archive import read_only
from surge.backtest import HOUR,K,TARGETS,Signal,first_open_after,archived_label_bars,outcome
from surge.event_dataset import Archive
from surge.market import utc
from surge.ml_logistic import write
from surge.shadow import MAX_CANDLE_LAG,TARGET

MODEL_SHA='cfe73a6c180c5ef1817924194b259cefaaa36e6ee61efd216239a1d718ee7e4e'
NAMES=('baseline','logistic','lightgbm','xgboost','ensemble')

def finite(x):
    return type(x) in (int,float) and math.isfinite(x)

def hex64(x):
    return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None

def validate(report,receipt,now):
    # Receipt timestamp must be obtained from GitHub artifact metadata, never
    # from the report itself. Caller is responsible for API provenance.
    if (report.get('schema_version')!=1 or report.get('mode')!='shadow_prospective_research'
        or report.get('status')!='ready_for_receipt' or report.get('target')!=TARGET
        or report.get('candidate_sha256')!=MODEL_SHA or not hex64(report.get('source_sha256'))
        or not re.fullmatch('[0-9a-f]{40}',report.get('source_reference',''))):
        raise ValueError('Invalid prospective prediction provenance')
    t=report['as_of'];a=report['available_at'];f=report['inference_completed_at'];pub=receipt['published_at']
    if (not all(finite(x) for x in (t,a,f,pub,now)) or t%HOUR
        or not t<=a<=f<=pub<=now or pub-t>MAX_CANDLE_LAG):
        raise ValueError('Late or invalid publication')
    q=report.get('quality')
    if q is not None and (q.get('reasons') or int(pub//HOUR)*HOUR!=t or not finite(q.get('fresh_fraction')) or q['fresh_fraction']<.95):
        raise ValueError('New quality gate failed at publication')
    if type(receipt.get('artifact_id')) is not int or receipt['artifact_id']<=0 or not hex64(receipt.get('artifact_sha256')):
        raise ValueError('Missing remote artifact identity')
    rows=report['predictions']
    if len(rows)<K or len(rows)!=report['candidate_count'] or len({r['market'] for r in rows})!=len(rows):
        raise ValueError('Invalid common cohort')
    for r in rows:
        if not re.fullmatch('KRW-[A-Z0-9]+',r['market']) or r['market'] in ('KRW-BTC','KRW-EUL'):
            raise ValueError('Invalid market')
        if not all(finite(r.get(n)) and 0<=r[n]<=(100 if n=='baseline' else 1) for n in NAMES):
            raise ValueError('Invalid score')
        if abs(r['ensemble']-(r['logistic']+r['lightgbm']+r['xgboost'])/3)>1e-9:
            raise ValueError('Inconsistent ensemble')
    expected={n:[r['market'] for r in sorted(rows,key=lambda r:(-r[n],r['market']))[:K]] for n in NAMES}
    if expected!=report['rankings']:raise ValueError('Ranking mismatch')
    return t,pub,expected

def assess(archive,report,receipt,end):
    t,pub,rankings=validate(report,receipt,end)
    hours,target=TARGETS[TARGET]
    entry=first_open_after(pub)
    status={}
    for market in sorted(set(m for v in rankings.values() for m in v)):
        if pub+hours*HOUR>end:
            status[market]={'status':'pending','entry':entry,'exit':None,'net_return':None}
            continue
        left=entry//HOUR*HOUR
        bars=archived_label_bars(archive,market,left,end)
        parents={b.t for b in archive.bars(market,'h1',left,end)}
        rr=[archive.ranges(market,f) for f in ('h1','m15')]
        bars={k:b for k,b in bars.items() if k//HOUR*HOUR in parents and
              all(any(a<=k//HOUR*HOUR and k//HOUR*HOUR+HOUR<=z for a,z in ranges) for ranges in rr)}
        result=outcome(bars,Signal(t,market,{},False,entry,published_at=pub),hours,target)
        status[market]={'status':'unknown' if result is None else 'positive' if result.hit else 'negative',
                        'entry':entry,'exit':result.exit if result else None,'net_return':result.net_return if result else None}
    return {'as_of':t,'published_at':pub,'artifact_id':receipt['artifact_id'],
            'artifact_sha256':receipt['artifact_sha256'],'candidate_sha256':MODEL_SHA,
            'rankings':rankings,'outcomes':status}

def aggregate(assessed):
    seen=set();ids=set();counts=defaultdict(Counter);days=set()
    for r in assessed:
        if r['as_of'] in seen or r['artifact_id'] in ids:raise ValueError('Duplicate cohort or artifact')
        seen.add(r['as_of']);ids.add(r['artifact_id'])
        if any(x['status']=='pending' for x in r['outcomes'].values()):continue
        days.add(int(r['published_at']//86400))
        for n,picks in r['rankings'].items():
            for m in picks:counts[n][r['outcomes'][m]['status']]+=1
    return {'cohorts':len(seen),'mature_days':len(days),
        'models':{n:{'counts':dict(counts[n]),'selected':sum(counts[n].values()),
            'precision_bounds':[counts[n]['positive']/sum(counts[n].values()),
                (counts[n]['positive']+counts[n]['unknown'])/sum(counts[n].values())] if sum(counts[n].values()) else None}
            for n in NAMES}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--receipts',type=Path,required=True,help='Trusted externally verified receipt and report pairs')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--end',type=utc,required=True)
    a=p.parse_args()
    if len({x.resolve() for x in (a.source,a.receipts,a.output)})!=3 or not a.source.is_file():p.error('Distinct existing inputs required')
    end=a.end.timestamp()
    if end>datetime.now(timezone.utc).timestamp():p.error('Future cutoff')
    pairs=json.loads(a.receipts.read_text())
    with closing(read_only(a.source)) as db:
        db.execute('BEGIN')
        results=[assess(Archive(db),v['report'],v['receipt'],end) for v in pairs]
    write(a.output,{'mode':'shadow_evaluation_research_only','results':results,'summary':aggregate(results),
                    'limitations':['Receipts must be authenticated externally; local CLI cannot authenticate GitHub.',
                                   'Entry strictly after artifact creation; verified candles only.',
                                   'Unknown outcomes not negative; no portfolio or live model promotion.']})
if __name__=='__main__':main()
