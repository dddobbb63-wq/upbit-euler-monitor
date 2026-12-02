"""Independent oversold rebound research; not an executable signal or calibrated probability."""
import argparse
import json
import math
import time
from contextlib import closing
from pathlib import Path

from surge.archive import read_only
from surge.market import utc

DAY=86400
MAX_SNAPSHOT_AGE=75*60*1000
MAX_TRADE_AGE=15000
MAX_BOOK_AGE=5000
STABLE={'KRW-USDT','KRW-USDC','KRW-USD1','KRW-DAI','KRW-USDS','KRW-TUSD','KRW-USDP'}
SURVEILLANCE={'DEPOSIT_AMOUNT_SOARING','GLOBAL_PRICE_DIFFERENCES','CONCENTRATION_OF_SMALL_ACCOUNTS'}


def finite(x):
    return type(x) in (int,float) and math.isfinite(x)


def daily_context(db,market,asof_ms):
    end=asof_ms//(DAY*1000)*DAY
    start=end-31*DAY
    rows=db.execute("SELECT t,c FROM candles WHERE market=? AND frame='day' AND t>=? AND t<? ORDER BY t",
                    (market,start,end)).fetchall()
    if [r[0] for r in rows]!=list(range(start,end,DAY)) or not all(finite(r[1]) and r[1]>0 for r in rows):
        return None
    closes=[r[1] for r in rows]
    return {'return_30d':closes[-1]/closes[-31]-1,
            'return_7d':closes[-1]/closes[-8]-1,
            'return_3d':closes[-1]/closes[-4]-1,
            'day_end_ms':end*1000}


def last_trade(db,market,capture):
    decision=capture['decision_at_ms']
    r=db.execute("""SELECT ts,received,price FROM trades WHERE session=? AND market=?
            AND ts<=? AND received<=? ORDER BY ts DESC,sid DESC LIMIT 1""",
            (capture['session'],market,decision,decision)).fetchone()
    if r is None:return None
    ts,received,price=r
    if not (0<=decision-ts<=MAX_TRADE_AGE and -1000<=received-ts<=5000
            and finite(price) and price>0):
        return None
    return price


def pressure(window,width):
    if not isinstance(window,dict) or window.get('status')!='observed_unreconciled':
        return None
    value,buy,cvd,growth,acc,count=(window.get(k) for k in
        ('value_krw','buy_value_share','cvd_krw','value_growth','growth_acceleration','trade_count'))
    if not all(finite(x) for x in (value,buy,cvd,growth,acc,count)) or not 0<=buy<=1 or value<=0 or count<1:
        return None
    if not math.isclose(cvd,value*(2*buy-1),rel_tol=1e-7,abs_tol=.01):
        return None
    return (value>=1000000*width and count>=3*width and buy>=.58
            and cvd>0 and growth>=.25 and acc>0)


def book_context(row,book,decision):
    # Separate stream/session: optional corroboration only, never causal evidence.
    if not book or book.get('mode')!='orderbook_research_only':return None
    t=book.get('decision_at_ms')
    if type(t) is not int or not 0<=decision-t<=MAX_BOOK_AGE:return None
    matches=[x for x in book.get('rows',[]) if x.get('market')==row['market']]
    if len(matches)!=1:return None
    b=matches[0];d=b.get('depth') or {};age=b.get('age_ms')
    if (b.get('status')!='observed_unreconciled' or not finite(age)
            or not 0<=age+decision-t<=MAX_BOOK_AGE):
        return None
    imbalance=d.get('imbalance');spread=d.get('spread_bps')
    if not all(finite(x) for x in (imbalance,spread)) or not -1<=imbalance<=1 or spread<0:
        return None
    return {'imbalance':imbalance,'spread_bps':spread,
            'corroborates':imbalance>=.15 and spread<=100,
            'independent_session':True}


def diagnose(row, daily, tape_row, price, decision, book=None):
    market=row['market'];reasons=[];risks=[]
    result={'market':market,'baseline_score':row.get('score'),
            'original_eligible':row.get('signal_eligible') is True,'research_only':True}
    def finish(status):
        return dict(result,status=status,reasons=reasons,risks=risks)
    try:
        asof=int(utc(row['as_of_utc']).timestamp()*1000)
        available=int(utc(row['available_at_utc']).timestamp()*1000)
    except (KeyError,ValueError,TypeError):
        reasons.append('missing_snapshot_time');return finish('blocked')
    if not asof<=available<=decision or decision-asof>MAX_SNAPSHOT_AGE:
        reasons.append('snapshot_not_available_or_stale');return finish('blocked')
    if market in STABLE|{'KRW-BTC'} or not market.startswith('KRW-'):
        reasons.append('excluded_market_type');return finish('blocked')
    if row.get('trade_warning') is not False or set(row.get('market_alerts') or [])&SURVEILLANCE:
        reasons.append('market_warning_or_surveillance');return finish('blocked')
    if row.get('aggregate_mismatches'):
        reasons.append('candle_aggregate_mismatch');return finish('blocked')
    q=row.get('data_quality') or {};tf=row.get('timeframes') or {};f=row.get('filters') or {}
    for n,minimum in [('day',31),('h1',25)]:
        z=q.get(n) or {}
        if z.get('api_error') or type(z.get('contiguous')) is not int or z['contiguous']<minimum:
            reasons.append(n+'_history_unverified')
    if reasons:return finish('blocked')
    if not daily or daily.get('day_end_ms')!=asof//(DAY*1000)*DAY*1000:
        reasons.append('daily_history_unavailable');return finish('insufficient')
    r30,r7,r3=(daily.get(k) for k in ('return_30d','return_7d','return_3d'))
    if not all(finite(x) and x>-1 for x in (r30,r7,r3)):
        reasons.append('invalid_returns');return finish('insufficient')
    result['daily']=daily
    # Pre-registered heuristic, not fitted to UP2's outcome.
    if not (r30<=-.20 and r7<=-.08 and r3<=-.03):
        return finish('not_drawdown_setup')
    for n in ('liquidity','reliability','long_trend'):
        if f.get(n)!='pass':risks.append(n+':'+str(f.get(n,'unknown')))
    if f.get('liquidity')!='pass':
        reasons.append('liquidity_not_passed');return finish('risk_blocked')
    h=tf.get('h1') or {};ret=h.get('return_1');daymove=row.get('last_24h_closed_return')
    close=row.get('last_closed_price')
    if not all(finite(x) for x in (ret,daymove,close,price)) or close<=0 or price<=0:
        reasons.append('current_price_or_timing_unverified');return finish('timing_unknown')
    drift=price/close-1
    result['price']=price;result['price_drift']=drift
    if f.get('chase')=='already_moved' or ret>=.04 or daymove>=.10 or drift>=.03:
        reasons.append('already_moved');return finish('late_confirmation')
    if f.get('chase')!='pass':
        reasons.append('chase_unverified');return finish('timing_unknown')
    if drift<-.03:
        reasons.append('fresh_downside_break');return finish('risk_blocked')
    w=(tape_row or {}).get('windows') or {}
    p={str(n):pressure(w.get(str(n)),n) for n in (1,3,5)}
    result['pressure']=p
    result['book_context']=book_context(row,book,decision)
    if any(p[str(n)] is None for n in (1,3)):
        reasons.append('fast_flow_unverified');return finish('setup_only')
    if p['1'] and p['3']:
        if p['5'] is False:risks.append('5m_flow_not_confirmed')
        elif p['5'] is None:risks.append('5m_flow_unknown')
        # A watch is explicitly unreconciled; no promotion to production.
        reasons.append('1m_and_3m_observed_buy_acceleration')
        return finish('early_research_watch')
    reasons.append('buy_acceleration_not_confirmed')
    return finish('setup_only')


def run(rows,history,tape,capture,book=None):
    if capture.get('mode')!='research_only' or capture.get('status')!='observed_unreconciled':
        raise ValueError('Unexpected capture mode')
    decision=capture['decision_at_ms'];end=capture['closed_end_ms']
    if (type(decision) is not int or type(end) is not int or end%60000
            or not 0<=decision-end<=120000
            or not isinstance(capture.get('session'),str)):
        raise ValueError('Stale or invalid capture')
    if len({r['market'] for r in rows})!=len(rows):raise ValueError('Duplicate snapshot market')
    raw=capture['rows']
    if len({r['market'] for r in raw})!=len(raw):raise ValueError('Duplicate tape market')
    fast={r['market']:r for r in raw};output=[]
    for row in rows:
        try:asof=int(utc(row['as_of_utc']).timestamp()*1000)
        except (ValueError,TypeError,KeyError):asof=None
        d=daily_context(history,row['market'],asof) if asof is not None and asof<=decision else None
        price=last_trade(tape,row['market'],capture)
        output.append(diagnose(row,d,fast.get(row['market']),price,decision,book))
    from collections import Counter
    return {'mode':'oversold_rebound_research_only','capture_decision_at_ms':decision,
            'computed_at_ms':time.time_ns()//1000000,
            'counts':dict(Counter(r['status'] for r in output)),'rows':output,
            'limitations':['Retrospective diagnostic; not an authenticated publication.',
                           'Archived daily candles may have later revisions; no prospective claim.',
                           'Fast trade aggregates are unreconciled; book is optional and independent.',
                           'Thresholds provisional; no calibrated probability or eligibility changes.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--snapshot',type=Path,required=True)
    p.add_argument('--history',type=Path,required=True)
    p.add_argument('--tape',type=Path,required=True)
    p.add_argument('--capture',type=Path,required=True)
    p.add_argument('--book',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    read=lambda path:json.loads(path.read_text(encoding='utf-8'))
    with closing(read_only(a.history)) as history,closing(read_only(a.tape)) as tape:
        result=run(read(a.snapshot),history,tape,read(a.capture),read(a.book) if a.book else None)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    tmp.replace(a.output)


if __name__=='__main__':
    main()
