"""Research-only signed turnover windows with independently checked no-trade slots."""
import math
from surge.realtime_trades import MINUTE, MAX_LAG

WIDTHS=(1,3,5,15)
MIN_TRADES=10
MIN_TURNOVER=3_000_000

def accumulation_windows(states,usable,end):
    """No synthetic prices. REST-covered inactivity implies zero turnover only.
    Missing, mismatched and late minutes are never treated as zero.
    """
    if type(end) is not int or end%MINUTE:raise ValueError('Invalid cutoff')
    def block(width,offset):
        keys=range(end-(offset+1)*width*MINUTE,end-offset*width*MINUTE,MINUTE)
        values=[];empty=0
        for t in keys:
            st=states.get(t)
            if st=='rest_no_trade' and t not in usable:
                empty+=1
                continue
            if st!='aggregate_match' or t not in usable:return None
            v,b,n,bn,lag=usable[t]
            if (not all(type(x) in (int,float) and math.isfinite(x) for x in (v,b,n,bn,lag))
                or not 0<v or not 0<=b<=v or type(n) is not int or type(bn) is not int
                or not 0<=bn<=n or n<=0 or lag>MAX_LAG):raise ValueError('Invalid matched minute')
            values.append((v,b,n))
        value=sum(x[0] for x in values);buy=sum(x[1] for x in values)
        return {'turnover_krw':value,'buy_turnover_krw':buy,'cvd_krw':2*buy-value,
                'buy_share':buy/value if value else None,'trade_count':sum(x[2] for x in values),
                'no_trade_minutes':empty,'active_minutes':len(values)}
    result={}
    for width in WIDTHS:
        blocks=[block(width,i) for i in range(3)]
        if any(b is None for b in blocks):
            result[str(width)]={'status':'unknown_window','research_flag':False}
            continue
        a,b,c=blocks
        delta=a['cvd_krw']-b['cvd_krw']
        accel=delta-(b['cvd_krw']-c['cvd_krw'])
        # No division by zero and no signal on a dormant baseline or a tiny print.
        ratio=a['turnover_krw']/b['turnover_krw'] if b['turnover_krw'] else None
        flag=(a['trade_count']>=MIN_TRADES and a['turnover_krw']>=MIN_TURNOVER
              and a['buy_share'] is not None and a['buy_share']>=.60
              and a['cvd_krw']>0 and delta>0 and accel>0
              and ratio is not None and ratio>=1.5 and b['trade_count']>=MIN_TRADES)
        result[str(width)]={'status':'aggregate_checked_research','recent':a,'prior':b,'prior2':c,
                            'cvd_delta_krw':delta,'cvd_acceleration_krw':accel,
                            'turnover_ratio':ratio,'research_flag':flag}
    return result
