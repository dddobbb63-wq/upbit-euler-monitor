"""Bounded read-only public spot feeds. Quote currencies are never conflated."""
from dataclasses import dataclass,asdict
from pathlib import Path
from datetime import datetime,timezone,timedelta
from math import isfinite
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
import json
import time
from statistics import median
from collections import Counter

STEP=300
# Explicit conservative identity allowlist; no automatic ticker-only joining.
ASSETS=('BTC','ETH','SOL','LINK','XRP','AVAX','DOT','ADA')
BASE={'upbit':'https://api.upbit.com/v1','bithumb':'https://api.bithumb.com/v1',
      'binance':'https://data-api.binance.vision/api/v3','coinbase':'https://api.exchange.coinbase.com'}
QUOTE={'upbit':'KRW','bithumb':'KRW','binance':'USDT','coinbase':'USD'}

def iso(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()

def get(venue,path,**params):
    req=Request(BASE[venue]+path+'?'+urlencode(params),headers={'User-Agent':'surge-research/9.8','Accept':'application/json'})
    with urlopen(req,timeout=15) as response:
        body=response.read(4*1024*1024+1)
        if len(body)>4*1024*1024:raise ValueError('Response too large')
        return json.loads(body)

@dataclass(frozen=True)
class Bar:
    t:int
    o:float
    h:float
    l:float
    c:float
    v:float
    q:float|None

def normalize(venue,rows,start,end,market):
    if not isinstance(rows,list):
        error=rows.get('error',{}) if isinstance(rows,dict) else {}
        code=error.get('name','unknown') if isinstance(error,dict) else 'unknown'
        raise ValueError('Expected array; error code='+str(code)[:80])
    out={}
    for x in rows:
        if venue in ('upbit','bithumb'):
            if x['market']!=market:raise ValueError('Wrong market')
            t=int(datetime.fromisoformat(x['candle_date_time_utc'].replace('Z','+00:00')).replace(tzinfo=timezone.utc).timestamp())
            b=Bar(t,*map(float,(x['opening_price'],x['high_price'],x['low_price'],x['trade_price'],x['candle_acc_trade_volume'],x['candle_acc_trade_price'])))
        elif venue=='binance':
            if x[0]%1000 or x[6]!=x[0]+STEP*1000-1:raise ValueError('Wrong Binance interval')
            b=Bar(x[0]//1000,*map(float,(x[1],x[2],x[3],x[4],x[5],x[7])))
        else:
            if type(x[0]) is not int:raise ValueError('Invalid Coinbase time')
            b=Bar(x[0],*map(float,(x[3],x[2],x[1],x[4],x[5])),None)
        if b.t%STEP:raise ValueError('Unaligned bar')
        if not start<=b.t<end:continue
        if b.t in out:raise ValueError('Duplicate bar')
        if (not all(isfinite(y) and y>0 for y in (b.o,b.h,b.l,b.c))
            or not isfinite(b.v) or b.v<0 or b.l>min(b.o,b.c) or b.h<max(b.o,b.c)
            or b.q is not None and (not isfinite(b.q) or b.q<0)):
            raise ValueError('Invalid OHLCV')
        # Zero-trade buckets cannot confirm an observed price.
        if b.v>0:out[b.t]=b
    return out

def fetch(venue,asset,start,end):
    if asset not in ASSETS:raise ValueError('Unmapped asset')
    market='KRW-'+asset if venue in ('upbit','bithumb') else asset+'USDT' if venue=='binance' else asset+'-USD'
    return fetch_pair(venue,market,start,end)

def fetch_pair(venue,market,start,end):
    # Caller must supply an explicitly reviewed market identity.
    if venue not in BASE or type(start) is not int or type(end) is not int or start%STEP or end%STEP or not 0<end-start<=200*STEP:
        raise ValueError('Invalid bounded candle request')
    if venue in ('upbit','bithumb'):
        cutoff=(datetime.fromtimestamp(end,timezone(timedelta(hours=9))).strftime('%Y-%m-%dT%H:%M:%S')
                if venue=='bithumb' else iso(end))
        rows=get(venue,'/candles/minutes/5',market=market,count=200,to=cutoff)
    elif venue=='binance':
        rows=get(venue,'/klines',symbol=market,interval='5m',startTime=start*1000,endTime=end*1000-1,limit=200)
    else:
        rows=get(venue,'/products/'+market+'/candles',granularity=STEP,start=iso(start),end=iso(end))
    return normalize(venue,rows,start,end,market)

def features(bars,end):
    seq=[bars.get(t) for t in range(end-24*STEP,end,STEP)]
    if any(b is None for b in seq):return None
    # Base-volume ratios are comparable as dimensionless changes, not raw units.
    baseline=median(b.v for b in seq[:-3])
    if baseline<=0:return None
    q=None
    if all(b.q is not None for b in seq):
        ref=median(b.q for b in seq[:-3])
        if ref>0:q=sum(b.q for b in seq[-3:])/3/ref
    return {'return_15m':seq[-1].c/seq[-3].o-1,
            'return_1h':seq[-1].c/seq[-12].o-1,
            'relative_base_volume':sum(b.v for b in seq[-3:])/3/baseline,
            'relative_quote_turnover':q}

def probe(assets=ASSETS):
    end=(int(time.time())-60)//STEP*STEP;start=end-48*STEP
    rows={};halted={};attempts=0
    for asset in assets:
        record={}
        for venue in BASE:
            if venue in halted:
                record[venue]={'status':'venue_halted','reason':halted[venue]};continue
            try:
                attempts+=1
                bars=fetch(venue,asset,start,end)
                f=features(bars,end)
                record[venue]={'status':'ready' if f is not None else 'insufficient',
                    'quote':QUOTE[venue],'observed_bars':len(bars),'features':f,
                    'received_at_utc':iso(time.time()),
                    'bars':[asdict(bars[t]) for t in sorted(bars)]}
            except HTTPError as e:
                record[venue]={'status':'http_error','http_status':e.code}
                if e.code in (403,418,429,451):halted[venue]=e.code
            except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
                record[venue]={'status':'unavailable','reason':str(e)[:200]}
            time.sleep(.25)
        rows[asset]=record
    return {'mode':'cross_venue_snapshot_research_only','cutoff_utc':iso(end),'attempts':attempts,
            'rows':rows,'halted_venues':halted,'promotion_allowed':False,
            'limitations':['Explicit limited identity mapping; no market-wide coverage.',
                           'Dimensionless returns and relative activity only; USD, USDT and KRW not treated as equal.',
                           'Coinbase quote turnover unavailable; never estimated from close times volume.',
                           'One bounded snapshot, not evidence of temporal predictive lead or execution.',
                           'Public endpoint access may be restricted; no bypass or live score changes.']}

def main():
    root=Path('cross-venue-output');root.mkdir(exist_ok=False)
    report=probe()
    (root/'snapshot.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    for asset,record in report['rows'].items():
        print('CROSS_VENUE '+json.dumps({'asset':asset,'venues':{v:{k:x for k,x in r.items() if k!='bars'} for v,r in record.items()}},allow_nan=False),flush=True)
    counts={v:dict(Counter(r[v]['status'] for r in report['rows'].values())) for v in BASE}
    print('CROSS_VENUE_SUMMARY '+json.dumps({'cutoff_utc':report['cutoff_utc'],'attempts':report['attempts'],
                                            'counts':counts,'halted_venues':report['halted_venues']}),flush=True)
    if not any(r['upbit']['status']=='ready' for r in report['rows'].values()):
        raise RuntimeError('No usable Upbit reference')
    if not any(r[v]['status']=='ready' for r in report['rows'].values() for v in BASE if v!='upbit'):
        raise RuntimeError('No usable comparison venue')

if __name__=='__main__':main()
