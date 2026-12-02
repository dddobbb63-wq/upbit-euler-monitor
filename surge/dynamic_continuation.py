"""Variable-duration continuation research, closed observed candles only.

Thresholds inherited from fixed classifier; only time partitions change.
No live eligibility or trading signal changes.
"""
from statistics import mean
from functools import lru_cache
from surge.continuation_research import (STEP,MIN_IMPULSE,MIN_RETRACE,MAX_RETRACE,
    MIN_RECOVERY,MIN_MEAN_VALUE,finite)

LOOKBACK=24
MAX_IMPULSE=12
MAX_PULLBACK=12
MAX_RECOVERY=6


def dynamic_pattern(bars,end):
    # Require a consecutive suffix ending at the decision cutoff. An older
    # missing slot cannot be spanned by a candidate or silently filled.
    if type(end) is not int or end%STEP:
        return {'status':'invalid_cutoff'}
    if not bars or bars[-1].t!=end-STEP:
        return {'status':'insufficient'}
    if len(bars)>LOOKBACK or [b.t for b in bars]!=list(range(end-len(bars)*STEP,end,STEP)):
        return {'status':'insufficient'}
    for b in bars:
        if (not all(finite(x) and x>0 for x in (b.open,b.high,b.low,b.close,b.volume))
            or not finite(b.value) or b.value<0 or b.low>min(b.open,b.close)
            or b.high<max(b.open,b.close)):
            return {'status':'invalid_candle'}
    if len(bars)<3:return {'status':'insufficient'}
    n=len(bars);last=bars[-1].close
    first_leg=False;reasons=set()
    @lru_cache(maxsize=None)
    def extrema(a,b):
        seq=bars[a:b]
        return min(x.low for x in seq),max(x.high for x in seq)
    @lru_cache(maxsize=None)
    def turnover(a,b):
        # Use the same statistics.mean as the reference to preserve exact thresholds.
        return mean(x.value for x in bars[a:b])
    # Peak must end the impulse; trough must end the pullback. All recovery
    # paths end at the latest fully closed candle, never at a future candle.
    for recovery_n in range(1,min(MAX_RECOVERY,n-2)+1):
        trough_i=n-recovery_n-1
        trough=bars[trough_i].low
        recovery=bars[trough_i+1:]
        recovery_low,recovery_high=extrema(trough_i+1,n)
        for pull_n in range(1,min(MAX_PULLBACK,trough_i)+1):
            peak_i=trough_i-pull_n
            peak=bars[peak_i].high
            pullback=bars[peak_i+1:trough_i+1]
            pull_low,pull_high=extrema(peak_i+1,trough_i+1)
            if pull_low!=trough:continue
            for impulse_n in range(1,min(MAX_IMPULSE,peak_i+1)+1):
                impulse=bars[peak_i-impulse_n+1:peak_i+1]
                base=impulse[0].open
                gain=peak/base-1
                if gain<MIN_IMPULSE or extrema(peak_i-impulse_n+1,peak_i+1)[1]!=peak:continue
                first_leg=True
                retrace=(peak-trough)/(peak-base)
                leg=turnover(peak_i-impulse_n+1,peak_i+1)
                pull=turnover(peak_i+1,trough_i+1)
                recover=turnover(trough_i+1,n)
                if min(leg,recover)<MIN_MEAN_VALUE:
                    reasons.add('turnover_floor');continue
                if recovery_low<trough or retrace>MAX_RETRACE:
                    reasons.add('support_or_retrace');continue
                if max(pull_high,recovery_high)>=peak*1.03:
                    reasons.add('already_broken_out');continue
                if pull_high>peak*1.005 or retrace<MIN_RETRACE:
                    reasons.add('structure_unclear');continue
                if pull>=leg and last<peak:
                    reasons.add('heavy_pullback');continue
                if (last/trough-1<MIN_RECOVERY or last<=pullback[-1].close
                    or last<=recovery[-1].open or not pull or recover<1.25*pull):
                    reasons.add('recovery_unconfirmed');continue
                # Loops already traverse the reference ranking in descending order.
                return {'status':'second_leg_research_watch','peak_t':bars[peak_i].t,
                    'trough_t':bars[trough_i].t,'impulse_bars':impulse_n,'pullback_bars':pull_n,
                    'recovery_bars':recovery_n,'impulse_return':gain,'retracement':retrace,
                    'recovery_return':last/trough-1,'recovery_value_ratio':recover/pull}
    return {'status':'first_leg_no_watch' if first_leg else 'not_first_leg','reasons':sorted(reasons)}
