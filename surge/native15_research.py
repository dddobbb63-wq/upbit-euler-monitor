"""Separate native 15-minute research hypothesis; no synthetic 5m candles."""
from dataclasses import asdict
from math import isclose,isfinite
from statistics import mean,median
from datetime import datetime,timezone
from pathlib import Path
from urllib.error import HTTPError
import json
import time
from surge.altcoin_coverage import PROJECTS,probe,pair,RESTRICTED
from surge.cross_venue import get,normalize,Bar,STEP,iso
from surge.integrated_shadow import timestamp,digest
from surge.altcoin_prospective import predict

PARENT=900
N=8
MAX_AGE=1200
MIN_TURNOVER=3e6

def reconcile(parent,children):
    # A native observed parent can account for a subset of 5m trades.
    # No fabricated OHLC, no zero-filled candles, no inference of precise gap causes.
    if parent.t%PARENT:return False
    seq=sorted((b for b in children if parent.t<=b.t<parent.t+PARENT),key=lambda b:b.t)
    if not seq or len({b.t for b in seq})!=len(seq) or any(b.t%STEP for b in seq):return False
    if parent.q is None or any(b.q is None for b in seq):return False
    values=[(parent.o,seq[0].o),(parent.c,seq[-1].c),(parent.h,max(b.h for b in seq)),
            (parent.l,min(b.l for b in seq)),(parent.v,sum(b.v for b in seq)),(parent.q,sum(b.q for b in seq))]
    return all(isfinite(a) and isfinite(b) and isclose(a,b,rel_tol=1e-8,abs_tol=1e-8) for a,b in values)

def features15(parents,children,end):
    seq=[parents.get(t) for t in range(end-N*PARENT,end,PARENT)]
    if any(b is None or not reconcile(b,children.values()) for b in seq):return None
    base=seq[:-2];recent=seq[-2:]
    ref=median(b.q for b in base)
    if ref<=0:return None
    high=max(b.h for b in base);low=min(b.l for b in base);last=recent[-1].c
    if low<=0 or high<=0:return None
    return {'base_range':high/low-1,'base_return':base[-1].c/base[0].o-1,
            'recent_return':last/recent[0].o-1,'hour_return':last/seq[-4].o-1,
            'relative_turnover':mean(b.q for b in recent)/ref,
            'turnover_15m':mean(b.q for b in recent),'close_vs_base_high':last/high-1,
            'up_closes':sum(b.c>b.o for b in recent),
            'close_location':(last-recent[-1].l)/(recent[-1].h-recent[-1].l) if recent[-1].h>recent[-1].l else .5}

def candidate(f):
    return bool(f is not None and f['base_range']<=.045 and abs(f['base_return'])<=.025
                and f['relative_turnover']>=1.5 and f['turnover_15m']>=MIN_TURNOVER
                and 0<=f['recent_return']<=.025 and -.03<=f['hour_return']<=.035
                and -.025<=f['close_vs_base_high']<=.015 and f['up_closes']==2 and f['close_location']>=.6)

def collect_native(snapshot):
    end=int(timestamp(snapshot['cutoff_utc']))//PARENT*PARENT;start=end-N*PARENT
    rows={};halted=snapshot['halted'].get('upbit');calls=0
    for asset,venues in snapshot['rows'].items():
        r=venues['upbit']
        if r['mapping_status']!='provisional_mapping' or r['status'] not in ('ready','insufficient'):
            rows[asset]={'status':'mapping_or_source_unavailable'};continue
        if halted:
            rows[asset]={'status':'venue_halted'};continue
        try:
            calls+=1
            market=pair(asset,'upbit')
            raw=get('upbit','/candles/minutes/15',market=market,count=16,to=iso(end))
            parents=normalize('upbit',raw,start,end,market)
            if any(t%PARENT for t in parents):raise ValueError('Unaligned parent')
            rows[asset]={'status':'collected','received_at_utc':iso(time.time()),
                         'bars':[asdict(parents[t]) for t in sorted(parents)]}
        except HTTPError as e:
            rows[asset]={'status':'http_error','http_status':e.code}
            if e.code in RESTRICTED:halted=e.code
        except (ValueError,OSError,KeyError,TypeError,IndexError):
            rows[asset]={'status':'unavailable'}
        time.sleep(.25)
    return {'cutoff_utc':iso(end),'rows':rows,'calls':calls,'halted':halted}

def analyze(snapshot,native,now):
    cutoff=int(timestamp(snapshot['cutoff_utc']));end=int(timestamp(native['cutoff_utc']))
    if end!=cutoff//PARENT*PARENT or not end<=cutoff<=now:raise ValueError('Invalid chronology')
    rows={};ready=[]
    for asset in PROJECTS:
        r=native['rows'].get(asset,{})
        source=snapshot['rows'][asset]['upbit']
        state=r.get('status','unavailable');f=None
        if state=='collected':
            if now-end>MAX_AGE:state='stale'
            elif not cutoff<=timestamp(source['received_at_utc'])<=now or not end<=timestamp(r['received_at_utc'])<=now:
                state='invalid_chronology'
            else:
                parents={b['t']:Bar(**b) for b in r['bars']}
                children={b['t']:Bar(**b) for b in source['bars'] if b['t']<end}
                if len(parents)!=len(r['bars']) or len(children)!=sum(b['t']<end for b in source['bars']):
                    state='duplicate'
                else:
                    f=features15(parents,children,end)
                    state='ready' if f is not None else 'unreconciled_or_sparse'
        yes=candidate(f)
        rows[asset]={'status':state,'candidate':yes if f is not None else None,'features':f}
        if yes:ready.append(asset)
    # Reuse score only as a fixed experimental ordering, not trained performance.
    from surge.venue_fusion import domestic_score
    ranking=sorted(ready,key=lambda a:(-domestic_score(rows[a]['features']),a))[:3]
    return {'mode':'native15_reconciled_research_only','generated_at':now,
            'native_cutoff':end,'source_sha256':digest(snapshot),'native_sha256':digest(native),
            'rows':rows,'ranking':ranking,'ready_count':sum(r['status']=='ready' for r in rows.values()),
            'strict5':predict(snapshot,now),'promotion_allowed':False,
            'limitations':['Separate 15m hypothesis, not relaxation of strict 5m model.',
                           'Eight observed native parents with matched OHLC, volume and turnover of observed 5m children.',
                           'No synthetic candles; reconciliation is not proof of individual missing slot cause.',
                           'Fixed 30m recent/90m base and uncalibrated thresholds; no validated benefit.',
                           'No overseas bonus on native15, no onchain score, no live orders or score changes.',
                           'PR capture is diagnostic; no authenticated prospective outcome assessment yet.']}

def main():
    root=Path('native15-output');root.mkdir(exist_ok=False)
    snapshot=probe();native=collect_native(snapshot);report=analyze(snapshot,native,time.time())
    for name,obj in [('snapshot',snapshot),('native',native),('summary',report)]:
        (root/(name+'.json')).write_text(json.dumps(obj,allow_nan=False),encoding='utf-8')
    print('NATIVE15_SUMMARY '+json.dumps({'strict5_ready':snapshot['counts']['upbit'].get('ready',0),
          'strict5_candidates':report['strict5']['rankings'],'native15_ready':report['ready_count'],
          'native15_candidates':report['ranking'],'calls':snapshot['attempts']+native['calls'],
          'statuses':{a:r['status'] for a,r in report['rows'].items()}},allow_nan=False),flush=True)
    if not report['ready_count']:raise RuntimeError('No reconciled native15 observations')

if __name__=='__main__':main()
