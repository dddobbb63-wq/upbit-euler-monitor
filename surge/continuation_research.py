"""Second-leg research diagnostics on verified closed five-minute bars.

A separate watch, never an override of live eligibility or evidence of accumulation.
"""
import argparse
from collections import Counter
from contextlib import closing
import json
import math
from pathlib import Path
from statistics import mean
import time

from surge.archive import read_only
from surge.market import Candle, utc

STEP = 300
COUNT = 12
MIN_IMPULSE = .05
MIN_RETRACE = .20
MAX_RETRACE = .60
MIN_RECOVERY = .01
MIN_MEAN_VALUE = 1_000_000
MAX_AGE = 75 * 60
EXCLUDED = {'KRW-BTC','KRW-USDT','KRW-USDC','KRW-USD1','KRW-DAI',
            'KRW-USDS','KRW-TUSD','KRW-USDP'}
SURVEILLANCE = {'DEPOSIT_AMOUNT_SOARING','GLOBAL_PRICE_DIFFERENCES',
                'CONCENTRATION_OF_SMALL_ACCOUNTS'}


def finite(x):
    return type(x) in (int,float) and math.isfinite(x)


def load_bars(db,market,end):
    start=end-COUNT*STEP
    # Only use full verified coverage and actual observed bars. A missing candle
    # is not assumed to be no trade, and is never filled for this research path.
    coverage=db.execute(
        "SELECT 1 FROM coverage WHERE market=? AND frame='m5' AND start<=? AND end>=? LIMIT 1",
        (market,start,end)).fetchone()
    if coverage is None:
        return None
    rows=db.execute(
        "SELECT t,o,h,l,c,v,q FROM candles WHERE market=? AND frame='m5' AND t>=? AND t<? ORDER BY t",
        (market,start,end)).fetchall()
    return [Candle(*r) for r in rows]


def diagnose(row,bars,end,decision):
    """Fixed 20/25/15-minute partition; no fitted threshold or future outcomes."""
    market=row['market']
    result={'market':market,'baseline_score':row.get('score'),
            'original_eligible':row.get('signal_eligible') is True,'research_only':True}
    def done(status,*reasons):
        return dict(result,status=status,reasons=list(reasons))

    if type(end) is not int or end%STEP or type(decision) is not int:
        return done('blocked','invalid_cutoff')
    try:
        asof=utc(row['as_of_utc']).timestamp()
        available=utc(row['available_at_utc']).timestamp()
    except (KeyError,ValueError,TypeError):
        return done('blocked','unknown_snapshot_time')
    if not asof==end or not end<=available<=decision or decision-end>MAX_AGE:
        return done('blocked','snapshot_stale_or_unavailable')
    if market in EXCLUDED or not market.startswith('KRW-'):
        return done('blocked','excluded_market')
    if row.get('trade_warning') is not False or set(row.get('market_alerts') or [])&SURVEILLANCE:
        return done('risk_blocked','market_warning_or_surveillance')
    if row.get('aggregate_mismatches') or (row.get('data_quality') or {}).get('m5',{}).get('api_error'):
        return done('blocked','candle_quality')
    if (row.get('filters') or {}).get('liquidity')!='pass':
        return done('risk_blocked','liquidity_not_passed')
    return candle_pattern(bars,end,result)


def candle_pattern(bars,end,result=None):
    """Pure candle-only pattern; caller must establish coverage and risk context."""
    result=dict(result or {})
    def done(status,*reasons):
        return dict(result,status=status,reasons=list(reasons))
    if bars is None or [b.t for b in bars]!=list(range(end-COUNT*STEP,end,STEP)):
        return done('insufficient','missing_or_unverified_m5_bars')
    for b in bars:
        if (not all(finite(x) and x>0 for x in (b.open,b.high,b.low,b.close,b.volume))
                or not finite(b.value) or b.value<0 or b.low>min(b.open,b.close)
                or b.high<max(b.open,b.close)):
            return done('blocked','invalid_candle')
    impulse,pullback,recovery=bars[:4],bars[4:9],bars[9:]
    base=impulse[0].open
    peak=max(b.high for b in impulse)
    gain=peak/base-1
    result['impulse_return']=gain
    if gain<MIN_IMPULSE:
        return done('not_first_leg','initial_impulse_below_threshold')
    trough=min(b.low for b in pullback)
    retrace=(peak-trough)/(peak-base)
    pull_value=mean(b.value for b in pullback)
    leg_value=mean(b.value for b in impulse)
    recover_value=mean(b.value for b in recovery)
    last=recovery[-1].close
    bounce=last/trough-1
    result.update(retracement=retrace,recovery_return=bounce,
                  close_vs_first_peak=last/peak-1,
                  impulse_mean_value_krw=leg_value,
                  pullback_mean_value_krw=pull_value,
                  recovery_mean_value_krw=recover_value,
                  pullback_value_ratio=pull_value/leg_value if leg_value else None,
                  recovery_value_ratio=recover_value/pull_value if pull_value else None)
    if leg_value<MIN_MEAN_VALUE or recover_value<MIN_MEAN_VALUE:
        return done('risk_blocked','absolute_turnover_too_low')
    if min(b.low for b in recovery)<trough or retrace>MAX_RETRACE:
        return done('distribution_risk','support_failed_or_deep_retracement')
    if max(b.high for b in pullback+recovery)>=peak*1.03:
        return done('late_confirmation','second_breakout_already_observed')
    if max(b.high for b in pullback)>peak*1.005:
        return done('structure_unclear','pullback_made_new_high')
    if retrace<MIN_RETRACE:
        return done('structure_unclear','retracement_too_shallow')
    # Turnover is not side-specific. High-turnover pullbacks are risk flags,
    # not proof of distribution or the identity of any market participant.
    if pull_value>=leg_value and last<peak:
        return done('distribution_risk','heavy_pullback_turnover')
    if bounce<MIN_RECOVERY or last<=pullback[-1].close or recovery[-1].close<=recovery[-1].open:
        return done('pullback_watch','recovery_not_confirmed')
    if not pull_value or recover_value<1.25*pull_value:
        return done('pullback_watch','recovery_turnover_not_confirmed')
    return done('second_leg_research_watch','controlled_retracement','recovering_price_and_turnover')


def run(rows,db,decision):
    if len({r['market'] for r in rows})!=len(rows):
        raise ValueError('Duplicate snapshot market')
    results=[]
    for r in rows:
        try:
            t=utc(r['as_of_utc']).timestamp()
            end=int(t) if t==int(t) else -1
        except (ValueError,KeyError,TypeError,OverflowError):
            end=-1
        bars=load_bars(db,r['market'],end) if 0<end<=decision and end%STEP==0 else None
        results.append(diagnose(r,bars,end,decision))
    return {'mode':'second_leg_research_only','decision_cutoff':decision,
            'computed_at_ms':time.time_ns()//1000000,
            'counts':dict(Counter(r['status'] for r in results)),
            'rows':results,
            'limitations':['Fixed pattern thresholds are provisional and unvalidated.',
                           'Archived bars may have later revisions; retrospective diagnostic only.',
                           'Turnover cannot identify buying, selling, or participant intent.',
                           'No calibrated probability, orders, or live eligibility changes.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--snapshot',type=Path,required=True)
    p.add_argument('--history',type=Path,required=True)
    p.add_argument('--decision',required=True,help='UTC timestamp at which snapshot was available')
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    decision=int(utc(args.decision).timestamp())
    if decision>time.time():
        p.error('Future decision not allowed')
    rows=json.loads(args.snapshot.read_text(encoding='utf-8'))
    with closing(read_only(args.history)) as db:
        report=run(rows,db,decision)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    temp=args.output.with_suffix('.tmp')
    temp.write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    temp.replace(args.output)


if __name__=='__main__':
    main()
