"""Independent public derivatives venues; no access-control bypass or orders."""
import argparse,json,time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from surge.cross_market import ASSETS
from surge.futures import STEP, iso, num, funding_features

HOSTS={'bybit':'https://api.bybit.com','okx':'https://www.okx.com'}
class PublicClient:
    def __init__(self,venue):
        self.venue=venue
        self.blocked=False
        self.last=0
    def get(self,path,params):
        if self.blocked: raise RuntimeError('venue restricted for this run')
        for i in range(3):
            time.sleep(max(0,.45-(time.monotonic()-self.last)))
            self.last=time.monotonic()
            try:
                with urlopen(Request(HOSTS[self.venue]+path+'?'+urlencode(params),
                             headers={'Accept':'application/json','User-Agent':'SurgeResearch/0.2'}),timeout=12) as r:
                    d=json.load(r)
                if self.venue=='bybit':
                    code=d['retCode']
                    if code==0: return d['result']
                    if code in (10006,429):
                        time.sleep(2**(i+1));continue
                else:
                    code=d['code']
                    if code=='0': return d['data']
                    if code in ('50011','50040'):
                        time.sleep(2**(i+1));continue
                raise RuntimeError('venue response error '+str(code))
            except HTTPError as e:
                if e.code in (403,418,451):
                    self.blocked=True
                    raise RuntimeError('HTTP '+str(e.code)+' venue access restricted') from e
                if (e.code!=429 and e.code<500) or i==2: raise
                retry=e.headers.get('Retry-After','2')
                delay=float(retry) if retry.isdigit() else 2
                if delay>30:
                    self.blocked=True
                    raise RuntimeError('rate limit requires longer retry') from e
                time.sleep(max(delay,2**i))
            except OSError:
                if i==2: raise
                time.sleep(2**i)
        raise RuntimeError('rate limit exhausted')

def safe(fn):
    try: return fn()
    except (OSError,RuntimeError,ValueError,TypeError,KeyError,IndexError) as e:
        return {'status':'missing','reason':str(e)[:200]}

def bybit_oi(data,symbol,end):
    if data['symbol']!=symbol or data['category']!='linear': raise ValueError('OI identity mismatch')
    by={}
    for r in data['list']:
        t=int(r['timestamp'])
        if t>end: continue
        if t%STEP or t in by: raise ValueError('invalid OI time')
        by[t]=num(r['openInterest'],True)
    t=max(by,default=None)
    if t is None or end-t>STEP: return {'status':'missing','reason':'stale_or_empty_oi'}
    return {'status':'ok','timestamp_utc':iso(t),'open_interest_base':by[t],
            **{f'oi_change_{h}h':by[t]/by[t-n*STEP]-1 if t-n*STEP in by else None
               for h,n in ((1,4),(4,16),(24,96))}}

def bybit_funding(data,symbol,end):
    if data['category']!='linear': raise ValueError('funding category mismatch')
    return funding_features([{'symbol':r['symbol'],'fundingTime':r['fundingRateTimestamp'],
                              'fundingRate':r['fundingRate']} for r in data['list']],symbol,end)

def okx_oi(rows,symbol,observed):
    if len(rows)!=1 or rows[0]['instId']!=symbol or rows[0]['instType']!='SWAP':
        raise ValueError('OI identity mismatch')
    r=rows[0];t=int(r['ts'])
    if t>observed or observed-t>300000: return {'status':'missing','reason':'stale_or_future_oi'}
    return {'status':'ok','timestamp_utc':iso(t),'open_interest_contracts':num(r['oi'],True),
            'open_interest_base':num(r['oiCcy'],True) if r.get('oiCcy') else None,
            'open_interest_notional_usd':num(r['oiUsd'],True) if r.get('oiUsd') else None,
            'oi_change_1h':None,'oi_change_4h':None,'oi_change_24h':None}

def okx_funding(rows,symbol,end):
    if any(r['instId']!=symbol or r['instType']!='SWAP' for r in rows):
        raise ValueError('funding identity mismatch')
    # Only realizedRate is a verified settlement; never replace with an estimate.
    return funding_features([{'symbol':symbol,'fundingTime':r['fundingTime'],
                              'fundingRate':r['realizedRate']} for r in rows if r.get('realizedRate') not in (None,'')],symbol,end)

def bybit_contract(data,asset,symbol):
    return data.get('category')=='linear' and any(
        r.get('symbol')==symbol and r.get('baseCoin')==asset and r.get('quoteCoin')=='USDT'
        and r.get('settleCoin')=='USDT' and r.get('contractType')=='LinearPerpetual'
        and r.get('status')=='Trading' for r in data['list'])

def okx_contract(rows,asset,symbol):
    return any(r.get('instId')==symbol and r.get('instType')=='SWAP'
               and r.get('settleCcy')=='USDT' and r.get('ctType')=='linear'
               and r.get('state')=='live' and r.get('uly')==asset+'-USDT' for r in rows)

def collect(venue,client,end,assets=ASSETS):
    records={}
    for a in assets:
        if client.blocked:
            records[a]={'status':'missing','reason':'venue_restricted'}
            continue
        s=a+'USDT' if venue=='bybit' else a+'-USDT-SWAP'
        def check():
            if venue=='bybit':
                return bybit_contract(client.get('/v5/market/instruments-info',{'category':'linear','symbol':s}),a,s)
            return okx_contract(client.get('/api/v5/public/instruments',{'instType':'SWAP','instId':s}),a,s)
        listed=safe(check)
        if listed is not True:
            records[a]=listed if isinstance(listed,dict) else {'status':'missing','reason':'no_verified_perpetual'}
            continue
        if venue=='bybit':
            common={'category':'linear','symbol':s}
            o=safe(lambda:bybit_oi(client.get('/v5/market/open-interest',
                   {**common,'intervalTime':'15min','limit':100,'endTime':end}),s,end))
            f=safe(lambda:bybit_funding(client.get('/v5/market/funding/history',
                   {**common,'limit':20,'endTime':end}),s,end))
        else:
            def oi():
                rows=client.get('/api/v5/public/open-interest',{'instType':'SWAP','instId':s})
                return okx_oi(rows,s,int(time.time()*1000))
            o=safe(oi)
            f=safe(lambda:okx_funding(client.get('/api/v5/public/funding-rate-history',
                   {'instId':s,'limit':20}),s,end))
        records[a]={'symbol':s,'oi':o,'funding':f}
    coverage={k:sum(r.get(k,{}).get('status')=='ok' for r in records.values()) for k in ('oi','funding')}
    coverage['oi_change_4h']=sum(r.get('oi',{}).get('oi_change_4h') is not None for r in records.values())
    return {'venue':venue,'status':'experimental_not_validated' if coverage['oi'] else 'unavailable',
            'as_of_utc':iso(end),'available_at_utc':iso(int(time.time()*1000)),
            'coverage':coverage,'records':records}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path('cross-output'))
    args=p.parse_args()
    end=int(time.time()*1000)//STEP*STEP
    reports={v:collect(v,PublicClient(v),end) for v in HOSTS}
    args.output.mkdir(parents=True,exist_ok=True)
    path=args.output/'derivatives_venues.json';tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps({'schema_version':'derivatives-0.1','venues':reports,
         'notes':['No cross-venue OI summation; units differ. OKX OI is a live snapshot; historical changes unavailable.',
                  'Historical cutoff and live snapshot timestamps differ. No predictive or production score claims.']},
         ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)
    for v,r in reports.items():
        print(v,'coverage:',r['coverage'])
        if not r['coverage']['oi']:
            print(v,'unavailable sample:',next(iter(r['records'].values()),{}))
    if not any(r['coverage']['oi'] for r in reports.values()):
        raise SystemExit('No verified alternative OI data')
if __name__=='__main__': main()
