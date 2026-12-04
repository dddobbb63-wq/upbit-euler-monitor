"""Bounded, read-only 5-minute research pilot; no production alerts or orders."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
import json
from math import isfinite
import os
from pathlib import Path
import re
from statistics import median
import threading
import time
from urllib.error import HTTPError

from flow_book import LATE_TOLERANCE, MAX_SLOT_REQUESTS, POLL_MS, RESTRICTED, collect_book, load_screen
from flow_cadence import LOOKBACK, PRICE_MOVE, VOLUME_RATIO, triggered
from flow_ledger import canonical, digest
from surge.cross_venue import STEP, get, iso, normalize
from surge.readable_snapshot import STABLE

WATCH_COUNT = 8
CUTS = 3
MAX_PUBLISH_LAG = 45
EXIT_SECONDS = 4 * 3600
MIN_RECENT_TURNOVER = 20_000_000
PEGGED = STABLE | {'KRW-PAXG', 'KRW-XAUT', 'KRW-USDS', 'KRW-USDE', 'KRW-USD1'}


def universe(metadata, tickers, now):
    valid = {}
    for row in metadata:
        m = row.get('market', '')
        if not re.fullmatch(r'KRW-[A-Z0-9]+', m) or m in PEGGED or m == 'KRW-BTC':
            continue
        evt = row.get('market_event') or {}
        caution = evt.get('caution') or {}
        if evt.get('warning') is not False or caution.get('GLOBAL_PRICE_DIFFERENCES'):
            continue
        valid[m] = {k: v for k, v in caution.items() if v is True}
    pairs = {}
    for t in tickers:
        m, q, ts = t.get('market'), t.get('acc_trade_price_24h'), t.get('timestamp')
        if m in valid and type(q) in (float, int) and isfinite(q) and q > 0 and type(ts) is int and 0 <= now-ts/1000 <= 60:
            pairs[m] = q
    return [{'market': m, 'turnover_24h': pairs[m], 'caution': valid[m]}
            for m in islice(sorted(pairs, key=lambda m: (-pairs[m], m)), WATCH_COUNT)]


def decision(cutoff, watch, candles, generated, *, control=False):
    rows = []
    for w in watch:
        m = w['market']
        bars = candles.get(m, {})
        seq = [bars.get(t) for t in range(cutoff-LOOKBACK, cutoff, STEP)]
        hit = triggered(bars, cutoff)
        if hit is None:
            rows.append({'market': m, 'status': 'missing_completed_bars'})
            continue
        move = seq[-1].c/seq[-3].o-1
        q = sum(b.q for b in seq[-3:])
        vol = q/3/median(b.q for b in seq[:9])
        rows.append({'market': m, 'last_close': seq[-1].c, 'move_15m': move,
                     'relative_turnover': vol, 'turnover_15m': q,
                     'status': ('candidate' if hit and q >= MIN_RECENT_TURNOVER else
                                'low_turnover' if q < MIN_RECENT_TURNOVER else 'trigger_not_met')})
    eligible = sorted((r for r in rows if r['status']=='candidate'),
                      key=lambda r: (-r['move_15m'], -r['relative_turnover'], r['market']))
    fresh = cutoff <= generated <= cutoff+MAX_PUBLISH_LAG
    return {'mode': 'five_minute_paper_pilot_v1', 'cutoff':cutoff, 'generated_at':generated,
            'watch':watch, 'rows':rows, 'selected':[r['market'] for r in eligible[:1]] if fresh and not control else [],
            'status':'control_only' if control else 'recorded' if fresh else 'too_late',
            'live_alert_allowed':False, 'order_allowed':False}


def save(path, doc):
    with path.open('xb') as f:
        f.write(canonical(doc))
        f.flush()
        os.fsync(f.fileno())


class BookGate:
    """Serialize the bounded public orderbook endpoint across overlapping cohorts."""
    def __init__(self, getter=get):
        self.getter, self.lock, self.halted, self.last = getter, threading.Lock(), None, 0

    def __call__(self, *a, **kw):
        with self.lock:
            if self.halted:
                raise HTTPError('',self.halted,'Restricted public feed',None,None)
            time.sleep(max(0,self.last+.25-time.monotonic()))
            try:
                return self.getter(*a,**kw)
            except HTTPError as e:
                if e.code in RESTRICTED:
                    self.halted=e.code
                raise
            finally:
                self.last=time.monotonic()


def exit_snapshot(market, target, screen, getter, *, clock=lambda:time.time_ns()//1_000_000, sleep=time.sleep):
    first=target
    for _ in range(MAX_SLOT_REQUESTS):
        if first > target+LATE_TOLERANCE or clock()>target+LATE_TOLERANCE:
            break
        wait = first-clock()
        if wait > 0:
            sleep(wait/1000)
        if not target<=clock()<=target+LATE_TOLERANCE:
            break
        try:
            raw=getter('upbit','/orderbook',markets=market,level='0',count=30)
        except (OSError,ValueError):
            return {'reason':'exit_feed_failed'}
        now=clock()
        if now>target+LATE_TOLERANCE:
            break
        if isinstance(raw,list) and len(raw)==1 and isinstance(raw[0],dict):
            quote=raw[0]
            stamp=quote.get('timestamp')
            if type(stamp) is int and target<=stamp<=now:
                try:
                    screen.levels(quote,market,now)
                except ValueError:
                    pass
                else:
                    return {'observed_ms':now,'book':quote}
        first=now+POLL_MS
    return {'reason':'no_valid_exit_quote'}


def evaluate(report, market, exit_obs, screen):
    out={}
    for delay, slot in report['slots'].items():
        row=next(r for r in slot['rows'] if r['market']==market)
        if row['status']!='paper_pass':
            out[delay]={'status':row['status'], 'reasons':row['reasons']}
            continue
        if not exit_obs.get('book'):
            out[delay]={'status':'unknown','reasons':[exit_obs.get('reason','no_valid_exit_quote')]}
            continue
        # Same size held from each entry, same observed 4h exit, both taker fees.
        budget = screen.ORDER_KRW
        units = budget/(1+screen.FEE)/row['entry_vwap_krw']
        _, bids = screen.levels(exit_obs['book'],market,exit_obs['observed_ms'])
        gross = screen.sweep_bids(bids,units)
        out[delay] = ({'status':'unknown','reasons':['insufficient_exit_depth']} if gross is None else
                      {'status':'modeled','entry_vwap_krw':row['entry_vwap_krw'],
                       'exit_vwap_krw':gross/units,'net_return':gross*(1-screen.FEE)/budget-1})
    return out


def observe(root, intent, receipt, market, screen, getter):
    key = root / str(intent['cutoff'])
    ir = digest(intent)
    report = collect_book({'status':'same_pick','rankings':{'pilot':[market]},'prediction_sha256':ir,
                           'cutoff':intent['cutoff']},
                          receipt,screen,getter=getter)
    save(key/'books.json',report)


def paper_result(path, result, market, receipt, intent, report, screen, getter):
    ir=digest(intent)
    if (ir!=receipt['sha256'] or ir!=report['decision_sha256']
            or receipt!=report['source_decision_receipt'] or [market]!=report['markets']):
        raise ValueError('Decision or entry book evidence mismatch')
    target=int((receipt['published_at']+EXIT_SECONDS)*1000)
    passes=any(r['status']=='paper_pass' for slot in report['slots'].values() for r in slot['rows'])
    exit_obs=exit_snapshot(market,target,screen,getter) if passes else {'reason':'no_qualified_entries'}
    out={'mode':'displayed_depth_fixed_4h_paper_only','decision_sha256':ir,'cutoff':intent['cutoff'],
         'market':market,'exit_target_ms':target,'exit':exit_obs,'arms':evaluate(report,market,exit_obs,screen),
         'is_actual_fill':False,'promotion_allowed':False}
    save(result/(path.name+'.json'),out)
    return out


def grade_directory(root,result,screen,getter):
    result.mkdir(parents=True,exist_ok=False)
    reports=[]
    for path in sorted(root.iterdir()):
        if not path.is_dir() or not path.name.isdecimal():
            raise ValueError('Unexpected evidence path')
        read=lambda name:json.loads((path/name).read_bytes())
        intent,receipt=read('decision.json'),read('receipt.json')
        if (digest(intent)!=receipt['sha256'] or digest(read('candles.json'))!=intent['candles_sha256']
                or intent['cutoff']!=int(path.name)):
            raise ValueError('Intent evidence mismatch')
        if not intent['selected'] or receipt['published_at']>intent['cutoff']+MAX_PUBLISH_LAG:
            continue
        if not (path/'books.json').is_file():
            raise ValueError('Missing selected entry evidence')
        reports.append(paper_result(path,result,intent['selected'][0],receipt,intent,read('books.json'),screen,getter))
    summary={'mode':'five_minute_paper_pilot_v1','cohorts_evaluated':len(reports),
             'arms':[{'cutoff':r['cutoff'],'arms':{k:v['status'] for k,v in r['arms'].items()}} for r in reports],
             'actual_fills':False,'promotion_allowed':False}
    save(result/'summary.json',summary)
    print('FLOW_PAPER_RESULT '+json.dumps(summary),flush=True)


def candles_for(markets, cutoff, getter):
    candles, retained = {}, {}
    for w in markets:
        m = w['market']
        try:
            raw = getter('upbit','/candles/minutes/5',market=m,to=iso(cutoff),count=LOOKBACK//STEP)
            candles[m] = normalize('upbit',raw,cutoff-LOOKBACK,cutoff,m)
            retained[m] = raw
        except HTTPError as e:
            retained[m] = {'error':f'http_{e.code}'}
            if e.code in RESTRICTED:
                break
        except (OSError,KeyError,TypeError,ValueError):
            retained[m] = {'error':'candle_feed_unusable'}
    return candles, retained


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--screen-file',required=True,type=Path)
    p.add_argument('--smoke',action='store_true')
    p.add_argument('--grade-frozen',type=Path)
    a=p.parse_args()
    root=a.output
    screen=load_screen(a.screen_file)
    book=BookGate()
    if a.grade_frozen is not None:
        if a.smoke:
            p.error('--grade-frozen and --smoke are mutually exclusive')
        grade_directory(a.grade_frozen,root,screen,book)
        return
    root.mkdir(parents=True,exist_ok=False)
    meta=get('upbit','/market/all',is_details='true')
    ticks=get('upbit','/ticker/all',quote_currencies='KRW')
    watch=universe(meta,ticks,time.time())
    if len(watch)<2:
        raise RuntimeError('Incomplete public universe')
    start=int(time.time())//STEP*STEP
    work=[]
    with ThreadPoolExecutor(max_workers=CUTS) as pool:
        for i in range(0 if a.smoke else 1, 1 if a.smoke else CUTS+1):
            cutoff=start+i*STEP
            time.sleep(max(0,cutoff+2-time.time()))
            key=root/str(cutoff)
            key.mkdir()
            bars,raw=candles_for(watch,cutoff,get)
            save(key/'candles.json',raw)
            intent=decision(cutoff,watch,bars,time.time(),control=a.smoke)
            intent['candles_sha256']=digest(raw)
            save(key/'decision.json',intent)
            published=time.time()
            receipt={'published_at':published,'source':'local_pre_outcome_fsync','sha256':digest(intent)}
            save(key/'receipt.json',receipt)
            n_complete=sum(r['status']!='missing_completed_bars' for r in intent['rows'])
            print('FLOW_PAPER_DECISION '+json.dumps({'cutoff':cutoff,'status':intent['status'],
                  'watched':len(watch),'verified':n_complete,'selected':intent['selected']}),flush=True)
            if a.smoke:
                control=screen.capture({'KRW-BTC':None,'KRW-ETH':None},require_reference=False)
                if len(control['raw_books'])!=2 or any(row['status']=='unknown' for row in control['rows']) or n_complete<2:
                    raise RuntimeError('Could not verify public candles and books')
                save(key/'public-book-control.json',control)
            if intent['selected'] and published<=cutoff+MAX_PUBLISH_LAG:
                work.append(pool.submit(observe,root,intent,receipt,intent['selected'][0],screen,book))
        for f in work:
            f.result()


if __name__=='__main__':
    main()
