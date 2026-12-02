"""Compact timestamped research shortlist for log-only access; not a prediction receipt."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path
from surge.market import utc

STABLE={'KRW-USDT','KRW-USDC','KRW-USD1','KRW-DAI','KRW-USDS','KRW-USDE',
        'KRW-USDG','KRW-PYUSD','KRW-RLUSD','KRW-EURC','KRW-JPYC','KRW-XAUT'}
MAX_AGE=75*60
LIMIT=8

def finite(x):
    return type(x) in (int,float) and math.isfinite(x)

def compact(row):
    tf=row.get('timeframes') or {};flow=row.get('trade_flow') or {}
    ticker=row.get('ticker_timestamp_ms')
    values={}
    for n in ('m15','h1','h4','day'):
        f=tf.get(n) or {}
        values[n]={k:f.get(k) for k in ('return_1','rvol20','cmf','close','rsi')}
    return {'market':row['market'],'name':row.get('name'),'score':row.get('score'),
            'forecast_4h':(row.get('forecast') or {}).get('surge_4h'),
            'ticker_price_at_collection':row.get('price'),'ticker_timestamp_ms':ticker,
            'last_closed_price':row.get('last_closed_price'),'return_24h':row.get('last_24h_closed_return'),
            'filters':row.get('filters'),'eligible':row.get('signal_eligible') is True,
            'signal':row.get('signal') is True,'frames':values,
            'flow':{'status':flow.get('status'),'reason':flow.get('reason'),
                    'start_utc':flow.get('start_utc'),'end_utc':flow.get('end_utc'),
                    'buy_share':flow.get('buy_value_share') if flow.get('status')=='verified' else None,
                    'cvd_krw':flow.get('cvd_krw') if flow.get('status')=='verified' else None}}

def rank(rows,key):
    return sorted((r for r in rows if finite(key(r))),key=lambda r:(-key(r),r['market']))[:LIMIT]

def summarize(rows,now,source_sha256):
    if not rows or len({r['market'] for r in rows})!=len(rows):
        raise ValueError('Empty or duplicate market snapshot')
    stamps={(r['as_of_utc'],r['available_at_utc']) for r in rows}
    if len(stamps)!=1:raise ValueError('Mixed snapshot chronology')
    t,a=next(iter(stamps));t=utc(t).timestamp();a=utc(a).timestamp()
    if not t<=a<=now or t%3600:raise ValueError('Invalid snapshot chronology')
    fresh=sum((r.get('data_quality') or {}).get('h1',{}).get('contiguous',0)>0
        and not (r.get('data_quality') or {}).get('h1',{}).get('api_error') for r in rows)
    reasons=[]
    if now-t>MAX_AGE or int(now//3600)*3600!=t:reasons.append('not_current_hour')
    if fresh/len(rows)<.95:reasons.append('fresh_coverage_below_95pct')
    research=[r for r in rows if r['market'] not in STABLE|{'KRW-BTC','KRW-EUL'}]
    eligible=[r for r in research if r.get('signal_eligible') is True]
    signals=[r for r in eligible if r.get('signal') is True]
    blocked=[r for r in research if not r.get('signal_eligible')]
    # Do not call watch candidates signals or treat missing indicators as zero.
    def rv(r,n):
        return ((r.get('timeframes') or {}).get(n) or {}).get('rvol20')
    def forecast(r):return (r.get('forecast') or {}).get('surge_4h')
    lists={'eligible_score':rank(eligible,lambda r:r.get('score')),
           'eligible_forecast':rank(eligible,forecast),
           'verified_positive_flow':rank([r for r in eligible if (r.get('trade_flow') or {}).get('status')=='verified'
              and finite(r['trade_flow'].get('cvd_krw')) and r['trade_flow']['cvd_krw']>0],
              lambda r:r['trade_flow'].get('buy_value_share')),
           'blocked_abnormal_h1':rank(blocked,lambda r:rv(r,'h1')),
           'blocked_abnormal_m15':rank(blocked,lambda r:rv(r,'m15'))}
    if not reasons:
        lists['production_signals']=rank(signals,lambda r:r.get('score'))
    else:lists['production_signals']=[]
    return {'mode':'log_snapshot_diagnostic_only','source_sha256':source_sha256,
            'as_of_utc':datetime.fromtimestamp(t,timezone.utc).isoformat(),
            'available_at_utc':datetime.fromtimestamp(a,timezone.utc).isoformat(),
            'rendered_at_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
            'age_seconds':now-t,'market_count':len(rows),'fresh_h1':fresh,'quality_reasons':reasons,
            'source_signal_count':len(signals),'current_signal_count':None if reasons else len(signals),
            'filter_counts':dict(Counter(f'{k}:{v}' for r in research for k,v in (r.get('filters') or {}).items())),
            'rankings':{k:[compact(r) for r in v] for k,v in lists.items()},
            'limitations':['Snapshot prices are not live quotes at log-read time.',
                           'PR outputs are diagnostics, not authenticated production predictions.',
                           'No scoring or eligibility change. No cross-exchange/on-chain verification.']}

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=a.source.read_bytes();result=summarize(json.loads(raw),datetime.now(timezone.utc).timestamp(),hashlib.sha256(raw).hexdigest())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    # Separate bounded lines for log retrieval rather than a giant JSON blob.
    print('SURGE_READABLE_META '+json.dumps({k:v for k,v in result.items() if k!='rankings'}),flush=True)
    for name,rows in result['rankings'].items():
        for i,row in enumerate(rows,1):
            print('SURGE_READABLE_ROW '+json.dumps({'group':name,'rank':i,**row},allow_nan=False),flush=True)

if __name__=='__main__':main()
