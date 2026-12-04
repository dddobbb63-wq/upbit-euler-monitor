"""Prospective five-minute A/B/C study; no user alerts or real orders."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from math import isfinite
from pathlib import Path
import threading
import time
from urllib.error import HTTPError

from flow_book import RESTRICTED
from flow_cadence import LOOKBACK, WINDOW
from flow_ledger import digest
from flow_paper_pilot import MAX_PUBLISH_LAG, candles_for, decision, save, universe
from flow_pilot_recall import SETTLE_SECONDS, classify, window
from surge.cross_venue import STEP, fetch_pair, get

MODE='five_minute_abc_research_v1'
ARMS=('A','B','C')
STRATA=('upper','middle')
CUTS=3
MAX_PAGES=5
QUOTE_TOLERANCE=.005


def stratified(metadata,tickers,now):
    liquid=[t for t in tickers if type(t.get('acc_trade_price_24h')) in (int,float)
            and t['acc_trade_price_24h']>=500_000_000]
    top=universe(metadata,liquid,now)
    used={r['market'] for r in top}
    second=universe(metadata,[t for t in liquid if t['market'] not in used],now)
    return ([dict(x,stratum='upper') for x in top[:4]]+
            [dict(x,stratum='middle') for x in second[4:8]])


class TradeGate:
    """Separate public trade quota; spread calls among bounded worker threads."""
    def __init__(self, getter=get):
        self.getter,self.next,self.halted,self.lock=getter,0,None,threading.Lock()

    def __call__(self,*a,**kw):
        with self.lock:
            if self.halted:
                raise HTTPError('',self.halted,'Public endpoint restricted',None,None)
            time.sleep(max(0,self.next-time.monotonic()))
            self.next=time.monotonic()+.18
        try:
            return self.getter(*a,**kw)
        except HTTPError as e:
            if e.code in RESTRICTED:
                with self.lock:
                    self.halted=e.code
            raise


def flow_evidence(market, bars, cutoff, getter, *, max_pages=MAX_PAGES):
    lower=cutoff-3*STEP
    if lower//86400!=cutoff//86400:
        return {'status':'utc_rollover_tape_not_supported'}
    seq=[bars.get(t) for t in range(lower,cutoff,STEP)]
    if any(b is None or b.q is None or b.q<=0 for b in seq):
        return {'status':'missing_candle_reference'}
    amounts=[[0.,0.] for _ in seq]
    seen=set()
    first={'to':datetime.fromtimestamp(cutoff,timezone.utc).strftime('%H:%M:%S')}
    for page in range(1,max_pages+1):
        try:
            data=getter('upbit','/trades/ticks',market=market,count=500,**first)
            if not isinstance(data,list) or len(data)>500:
                raise ValueError('Invalid trade page')
            outside=False
            for t in data:
                if t['market']!=market or type(t['timestamp']) is not int or type(t['sequential_id']) is not int:
                    raise ValueError('Invalid trade identity or timestamp')
                ms=t['timestamp']
                if ms>=cutoff*1000:
                    continue
                if ms<lower*1000:
                    outside=True
                    continue
                i=(ms//1000-lower)//STEP
                seq_id=t['sequential_id']
                p,v=t['trade_price'],t['trade_volume']
                if (seq_id in seen or t['ask_bid'] not in ('BID','ASK') or type(p) not in (int,float)
                        or type(v) not in (int,float) or not isfinite(p*v) or p<=0 or v<=0):
                    raise ValueError('Invalid or duplicated trade')
                seen.add(seq_id)
                amounts[i][t['ask_bid']=='ASK']+=p*v
            covered=[sum(q)/b.q for q,b in zip(amounts,seq)]
            if all(abs(x-1)<=QUOTE_TOLERANCE for x in covered):
                net=[b-a for b,a in amounts]
                return {'status':'verified','net_buy_krw':net,'coverage':covered,
                        'positive_bars':sum(n>0 for n in net),'pages':page}
            if outside or not data:
                break
            first={'cursor':data[-1]['sequential_id']}
        except HTTPError as e:
            return {'status':f'http_{e.code}'}
        except (KeyError,TypeError,ValueError,OSError):
            return {'status':'invalid_or_unavailable_tape'}
    return {'status':'unreconciled_tape','coverage':covered,'pages':page}


def build_record(cutoff, watch, bars, trades, generated, *, control=False):
    base=decision(cutoff,watch,bars,generated)
    by={w['market']:w['stratum'] for w in watch}
    ranked=sorted((r for r in base['rows'] if r['status']=='candidate'),
                  key=lambda r:(-r['move_15m'],-r['relative_turnover'],r['market']))
    chosen={a:[] for a in ARMS}
    details=[]
    for r in base['rows']:
        m=r['market']; f=trades.get(m,{'status':'not_base_candidate'})
        s=[bars.get(m,{}).get(t) for t in range(cutoff-LOOKBACK,cutoff,STEP)]
        breakout=None if any(b is None for b in s) else s[-1].c>max(b.h for b in s[:-1])
        details.append(dict(r,stratum=by[m],flow=f,breakout=breakout))
    by_market={r['market']:r for r in details}
    full=[r['market'] for r in ranked]
    common=[m for m in full if by_market[m]['flow']['status']=='verified']
    sustained=[m for m in common if by_market[m]['flow']['positive_bars']>=2]
    breakout=[m for m in sustained if by_market[m]['breakout']]
    status='control_only' if control else base['status']
    if status=='recorded':
        for arm, eligible in zip(ARMS,(common,sustained,breakout)):
            chosen[arm]=eligible[:1]
    return {'mode':MODE,'cutoff':cutoff,'generated_at':generated,'status':status,
            'watch':watch,'rows':details,'unfiltered_A_reference':full[:1] if status=='recorded' else [],
            'eligible_counts':dict(zip(ARMS,map(len,(common,sustained,breakout)))),
            'selected':chosen,'promotion_allowed':False}


def collect(root, control=False):
    root.mkdir(exist_ok=False,parents=True)
    meta=get('upbit','/market/all',is_details='true')
    ticks=get('upbit','/ticker/all',quote_currencies='KRW')
    watch=stratified(meta,ticks,time.time())
    if {w['stratum'] for w in watch}!=set(STRATA):
        raise ValueError('Incomplete stratified watch list')
    start=int(time.time())//STEP*STEP
    trade=TradeGate()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for offset in range(0 if control else 1,1 if control else CUTS+1):
            cutoff=start+offset*STEP
            time.sleep(max(0,cutoff+2-time.time()))
            dest=root/str(cutoff)
            dest.mkdir()
            bars,raw=candles_for(watch,cutoff,get)
            base=decision(cutoff,watch,bars,time.time())
            todo=[r['market'] for r in base['rows'] if r['status']=='candidate']
            if control:  # Exercise the real 15-minute tape even on no-signal days.
                todo=[w['market'] for w in watch if w['stratum']=='middle'][:2]
            pending={m:pool.submit(flow_evidence,m,bars[m],cutoff,trade) for m in todo if m in bars}
            ev={m:f.result() for m,f in pending.items()}
            save(dest/'candles.json',raw)
            out=build_record(cutoff,watch,bars,ev,time.time(),control=control)
            out['candles_sha256']=digest(raw)
            save(dest/'decision.json',out)
            pub=time.time()
            save(dest/'receipt.json',{'published_at':pub,'decision_sha256':digest(out)})
            status='too_late' if not control and pub>cutoff+MAX_PUBLISH_LAG else out['status']
            print('FLOW_ABC_RECORD '+json.dumps({'cutoff':cutoff,'status':status,'watched':len(watch),
                  'base':sum(x['status']=='candidate' for x in out['rows']),'verified_tape':sum(x['status']=='verified' for x in ev.values()),
                  'selected':out['selected'] if status=='recorded' else {a:[] for a in ARMS}},allow_nan=False),flush=True)
            if control and not any(x['status']=='verified' for x in ev.values()):
                raise RuntimeError('No public tape reconciled with its three completed candles')


def load_records(root):
    paths=sorted(root.iterdir())
    if len(paths)!=CUTS:
        raise ValueError('Expected complete three-cut session')
    entries=[]
    for p in paths:
        read=lambda name:json.loads((p/name).read_bytes())
        d,r=read('decision.json'),read('receipt.json')
        cutoff=d['cutoff'];pub=r['published_at']
        y=set(d['selected'])
        watch=[w['market'] for w in d['watch']]
        if (str(cutoff)!=p.name or type(cutoff) is not int or cutoff%STEP or len(watch)>8
                or set(watch)!={row['market'] for row in d['rows']} or len(watch)!=len(set(watch))
                or d['mode']!=MODE or digest(d)!=r['decision_sha256']
                or digest(read('candles.json'))!=d['candles_sha256'] or y!=set(ARMS)
                or any(len(picks)>1 or not set(picks)<=set(watch) for picks in d['selected'].values())
                or not isfinite(pub) or not cutoff<=d['generated_at']<=pub<=cutoff+STEP
                or (entries and (cutoff!=entries[-1]['cutoff']+STEP or d['watch']!=entries[0]['watch']))):
            raise ValueError('Invalid frozen A/B/C data')
        entries.append(dict(d,published_at=pub,
                            recorded=d['status']=='recorded' and pub<=cutoff+MAX_PUBLISH_LAG))
    return entries


def summary(entries, fetch=fetch_pair, *, now=None):
    now=time.time() if now is None else now
    if now<max(e['published_at'] for e in entries)+WINDOW+SETTLE_SECONDS:
        raise ValueError('Unmatured A/B/C cohort')
    watch=entries[0]['watch']
    span=[window(e['published_at']) for e in entries]
    start,end=min(x[0] for x in span),max(x[1] for x in span)
    data={}; halted=None
    for w in watch:
        if halted:break
        m=w['market']
        try:data[m]=fetch('upbit',m,start,end)
        except HTTPError as err:
            if err.code in RESTRICTED:halted=err.code
        except (OSError,ValueError,KeyError,TypeError):pass
    pairs={}
    for l,r in (('A','B'),('A','C'),('B','C')):
        pairs[l+r]=Counter()
    totals={a:Counter() for a in ARMS}
    strata=defaultdict(Counter)
    details=[]
    for e in entries:
        pub=e['published_at']
        labels={w['market']:classify(data.get(w['market'],{}),pub) for w in watch}
        picks=e['selected'] if e['recorded'] else {a:[] for a in ARMS}
        coverage=[x['market'] for x in e['rows']
                  if x['status']!='missing_completed_bars' and
                  (x['status']!='candidate' or x['flow']['status']=='verified')]
        for w in watch:
            m=w['market']; label=labels[m]['event']
            strata[w['stratum']]['observations']+=1
            strata[w['stratum']]['known_hits']+=label=='hit'
            strata[w['stratum']]['outcome_unknown']+=label=='unknown'
            strata[w['stratum']]['comparable_input']+=e['recorded'] and m in coverage
        for a,pp in picks.items():
            tt=totals[a]
            tt['alerts']+=len(pp); tt['silent_valid_cutoffs']+=e['recorded'] and not pp
            for m in pp:
                tt[labels[m]['event']]+=1
            for m in coverage if e['recorded'] else []:
                if m not in pp and labels[m]['event']=='hit':tt['missed_known_hit']+=1
            for m in (set(labels)-set(coverage) if e['recorded'] else labels):
                tt['unscorable_known_hit']+=labels[m]['event']=='hit'
        for name,p in pairs.items():
            a,b=name
            if not picks[a] or not picks[b]:continue
            x,y=picks[a][0],picks[b][0];u,v=labels[x],labels[y]
            if 'unknown' in (u['event'],v['event']):
                p['unknown']+=1
                continue
            p['equal_count_known']+=1
            p['changed_pick']+=x!=y
            p['first_hits']+=u['event']=='hit'
            p['second_hits']+=v['event']=='hit'
            if u['event']==v['event']=='hit':
                p['second_hit_earlier']+=v['first_hit_bar_utc']<u['first_hit_bar_utc']
                p['first_hit_earlier']+=u['first_hit_bar_utc']<v['first_hit_bar_utc']
        details.append({'cutoff':e['cutoff'],'published_at':pub,'picks':picks,'labels':labels})
    return {'mode':MODE,'cohorts':len(entries),'timely_cutoffs':sum(e['recorded'] for e in entries),
            'totals_same_max_one':{k:dict(c) for k,c in totals.items()},
            'equal_count_pairs':{k:dict(c) for k,c in pairs.items()},
            'strata':{k:dict(c) for k,c in strata.items()},'venue_halted':halted,'rows':details,
            'promotion_allowed':False,'simulated_return_included':False,
            'limitations':['Equal-count pairs are conditional, so silence and missed hits are also reported.',
                           'Lead has 5-minute resolution. Overlapping cutoffs are not independent.',
                           'A is restricted to verified shared support; A without that restriction is archived separately.',
                           'This covers eight markets, not venue-wide. No fee or execution performance is claimed.']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--smoke',action='store_true')
    p.add_argument('--grade',type=Path)
    a=p.parse_args()
    if a.grade is None:
        collect(a.output,a.smoke)
        return
    if a.smoke:p.error('--grade and --smoke are mutually exclusive')
    entries=load_records(a.grade)
    wait=max(e['published_at'] for e in entries)+WINDOW+SETTLE_SECONDS-time.time()
    if wait>WINDOW+SETTLE_SECONDS:raise ValueError('Future publication')
    time.sleep(max(0,wait+.25))
    result=summary(entries)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    save(a.output,result)
    print('FLOW_ABC_SUMMARY '+json.dumps({k:v for k,v in result.items() if k not in ('rows','limitations')}),flush=True)


if __name__=='__main__':
    main()
