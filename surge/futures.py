"""Read-only USD-M perpetual futures research. Never submits orders."""
from datetime import datetime,timezone
import argparse,json,math,time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from surge.cross_market import ASSETS

BASE='https://fapi.binance.com'
STEP=900000
def iso(ms): return datetime.fromtimestamp(ms/1000,timezone.utc).isoformat()
def num(x,positive=False):
    v=float(x)
    if not math.isfinite(v) or (positive and v<=0): raise ValueError('invalid numeric field')
    return v

class FuturesClient:
    def __init__(self): self.blocked=False; self.last=0
    def get(self,path,params=None):
        if self.blocked: raise RuntimeError('venue blocked this run')
        for i in range(3):
            time.sleep(max(0,.4-(time.monotonic()-self.last)))
            self.last=time.monotonic()
            try:
                with urlopen(Request(BASE+path+'?'+urlencode(params or {}),
                     headers={'Accept':'application/json','User-Agent':'SurgeFuturesResearch/0.1'}),timeout=12) as r:
                    return json.load(r)
            except HTTPError as e:
                if e.code in (403,418,451):
                    self.blocked=True
                    raise RuntimeError('futures endpoint restricted: HTTP '+str(e.code)) from e
                if e.code!=429 and e.code<500 or i==2: raise
                retry=e.headers.get('Retry-After','2')
                wait=float(retry) if retry.isdigit() else 2
                if wait>30:
                    self.blocked=True
                    raise RuntimeError('rate limit requires longer retry') from e
                time.sleep(max(wait,2**i))
            except (OSError,ValueError):
                if i==2: raise
                time.sleep(2**i)
        raise RuntimeError('unreachable')

def contracts(info):
    out={}
    for r in info['symbols']:
        a=r.get('baseAsset')
        if a in ASSETS and r.get('symbol')==a+'USDT' and r.get('quoteAsset')=='USDT' and r.get('contractType')=='PERPETUAL' and r.get('status')=='TRADING':
            out[a]=r['symbol']
    return out

def oi_features(rows,symbol,end):
    by={}
    for r in rows:
        if r['symbol']!=symbol: raise ValueError('OI symbol mismatch')
        t=int(r['timestamp'])
        if t>end: continue
        if t%STEP or t in by: raise ValueError('invalid OI timestamp')
        by[t]=(num(r['sumOpenInterest'],True),num(r['sumOpenInterestValue'],True))
    t=max(by,default=None)
    if t is None or end-t>STEP:
        return {'status':'missing','reason':'stale_or_empty_oi'}
    f={'status':'ok','timestamp_utc':iso(t),'open_interest_base':by[t][0],'open_interest_notional_usdt':by[t][1]}
    for h,n in ((1,4),(4,16),(24,96)):
        prev=by.get(t-n*STEP)
        # Base quantity changes avoid conflating price appreciation with added positions.
        f[f'oi_change_{h}h']=by[t][0]/prev[0]-1 if prev else None
        f[f'notional_change_{h}h']=by[t][1]/prev[1]-1 if prev else None
    return f

def funding_features(rows,symbol,observed):
    by={}
    for r in rows:
        if r['symbol']!=symbol: raise ValueError('funding symbol mismatch')
        t=int(r['fundingTime'])
        if t>observed: continue
        if t in by: raise ValueError('duplicate funding timestamp')
        by[t]=num(r['fundingRate'])
    times=sorted(by)
    if not times or observed-times[-1]>24*3600000:
        return {'status':'missing','reason':'stale_or_empty_funding'}
    t=times[-1]
    return {'status':'ok','last_settled_rate':by[t],'settled_at_utc':iso(t),
            'last_interval_hours':(t-times[-2])/3600000 if len(times)>1 else None,
            'settled_history':[{'time_utc':iso(k),'rate':by[k]} for k in times]}

def premium_features(row,symbol,observed):
    if row['symbol']!=symbol: raise ValueError('premium symbol mismatch')
    t=int(row['time'])
    if t>observed or observed-t>5*60000:
        return {'status':'missing','reason':'stale_or_future_mark'}
    mark,index=num(row['markPrice'],True),num(row['indexPrice'],True)
    return {'status':'ok','timestamp_utc':iso(t),'mark_price':mark,'index_price':index,
            'mark_index_premium':mark/index-1,'reported_funding_rate':num(row['lastFundingRate']),
            'next_funding_time_utc':iso(int(row['nextFundingTime']))}

def collect(client,end):
    def now(): return int(time.time()*1000)
    def safe(fn):
        try: return fn()
        except (OSError,RuntimeError,ValueError,TypeError,KeyError,IndexError) as e:
            return {'status':'missing','reason':str(e)[:200]}
    try: listed=contracts(client.get('/fapi/v1/exchangeInfo'))
    except (OSError,RuntimeError,ValueError,TypeError,KeyError) as e:
        return {'status':'unavailable','reason':str(e)[:200],'as_of_utc':iso(end),'records':{},'coverage':{}}
    records={}
    for asset in ASSETS:
        if asset not in listed:
            records[asset]={'status':'missing','reason':'no_verified_trading_perpetual'}
            continue
        s=listed[asset]
        def funding():
            data=client.get('/fapi/v1/fundingRate',{'symbol':s,'limit':20,'endTime':end})
            return funding_features(data,s,end)
        def premium():
            row=client.get('/fapi/v1/premiumIndex',{'symbol':s})
            return premium_features(row,s,now())
        records[asset]={'symbol':s,
            'oi':safe(lambda:oi_features(client.get('/futures/data/openInterestHist',
                   {'symbol':s,'period':'15m','limit':100,'endTime':end}),s,end)),
            'funding':safe(funding),'premium':safe(premium)}
    coverage={k:sum(r.get(k,{}).get('status')=='ok' for r in records.values()) for k in ('oi','funding','premium')}
    return {'schema_version':'futures-0.1','status':'experimental_not_validated',
            'as_of_utc':iso(end),'available_at_utc':iso(now()),'coverage':coverage,'records':records,
            'notes':['OI measures outstanding contracts, not long versus short direction.',
                     'Negative settled funding indicates shorts paid longs at settlement, not proof of a short squeeze.',
                     'Mark/index premium is not an Upbit price premium. Snapshot timestamp differs from historical OI cutoff.',
                     'No liquidation estimates, trading orders, or production score changes.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path('cross-output'))
    args=p.parse_args()
    end=int(time.time()*1000)//STEP*STEP
    r=collect(FuturesClient(),end)
    args.output.mkdir(parents=True,exist_ok=True)
    path=args.output/'futures_latest.json';tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(r,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8');tmp.replace(path)
    print('Futures research coverage:',r.get('coverage'),r.get('reason',''))
    if not r.get('coverage',{}).get('oi'): raise SystemExit('No verified OI data; research unavailable')
if __name__=='__main__': main()
