"""Matched Upbit spot and OKX instrument-level historical OI diagnostics.

Raw public evidence only. No rankings, production changes or orders.
"""
import json
import time
from pathlib import Path
from math import isfinite
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from surge.cross_venue import normalize,iso,STEP
from surge.altcoin_coverage import PROJECTS,listing,mapped
from surge.derivatives_venues import okx_contract,okx_funding

ASSETS=('LINK','UNI','AAVE','AVNT')
HOSTS={'upbit':'https://api.upbit.com/v1','okx':'https://openapi.okx.com'}
MAX_CALLS=1+5*len(ASSETS)
MAX_AGE=600
RESTRICTED={403,418,429,451}
OI_PATH='/api/v5/rubik/stat/contracts/open-interest-history'

def positive(v):
    if isinstance(v,bool):raise ValueError('Invalid quantity')
    x=float(v)
    if not isfinite(x) or x<=0:raise ValueError('Invalid quantity')
    return x

def fetch(venue,path,params):
    req=Request(HOSTS[venue]+path+'?'+urlencode(params),headers={'Accept':'application/json','User-Agent':'SurgeResearch/0.3'})
    with urlopen(req,timeout=12) as r:
        body=r.read(4*1024*1024+1)
    if len(body)>4*1024*1024:raise ValueError('Response too large')
    return json.loads(body)

class Client:
    def __init__(self,request=fetch,clock=time.time):
        self.request=request;self.clock=clock;self.calls=0;self.halted={}
    def get(self,venue,path,params,cutoff):
        r={'venue':venue,'path':path,'params':params}
        if venue in self.halted:return {**r,'status':'venue_halted'}
        if self.calls>=MAX_CALLS:return {**r,'status':'budget_exhausted'}
        if self.clock()>cutoff+MAX_AGE-45:return {**r,'status':'deadline'}
        self.calls+=1
        try:
            raw=self.request(venue,path,params);r.update(raw=raw,received_at=self.clock())
            if venue=='okx':
                if not isinstance(raw,dict) or raw.get('code')!='0':
                    code=raw.get('code') if isinstance(raw,dict) else None
                    if code in ('50011','50040','50013'):self.halted[venue]=code
                    return {**r,'status':'api_error'}
            return {**r,'status':'received'}
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted[venue]=e.code
            return {**r,'status':'http_error','http_status':e.code}
        except (OSError,ValueError,TypeError,KeyError):return {**r,'status':'unavailable'}
        finally:time.sleep(.25)

def data(r,venue,path,params,cutoff,now):
    if (r['venue'],r['path'],r['params'])!=(venue,path,params):raise ValueError('Request identity mismatch')
    if r['status']!='received':return None
    if not cutoff<=r['received_at']<=now:raise ValueError('Receipt chronology')
    raw=r['raw']
    if venue=='okx':
        if raw.get('code')!='0' or not isinstance(raw.get('data'),list):raise ValueError('Invalid OKX payload')
        return raw['data']
    return raw

def plan(a,t):
    symbol=a+'-USDT-SWAP';m='KRW-'+a
    return {
      'spot':('upbit','/candles/minutes/5',{'market':m,'count':48,'to':iso(t)}),
      'instrument':('okx','/api/v5/public/instruments',{'instType':'SWAP','instId':symbol}),
      'oi':('okx',OI_PATH,{'instId':symbol,'period':'5m','limit':100}),
      'perp':('okx','/api/v5/market/candles',{'instId':symbol,'bar':'5m','limit':100}),
      'funding':('okx','/api/v5/public/funding-rate-history',{'instId':symbol,'limit':20})}

def oi_history(rows,t):
    by={}
    for row in rows:
        if not isinstance(row,list) or len(row)!=4:raise ValueError('Unexpected OI history shape')
        ms=int(row[0])
        if ms%(STEP*1000) or ms in by:raise ValueError('Invalid OI history time')
        by[ms]=positive(row[2]) # base currency, never USD notional or contract counts
        positive(row[1]);positive(row[3])
    end=t*1000;current=by.get(end)
    return {'status':'observed' if current is not None else 'exact_cutoff_missing',
            'base_quantity':current,'changes':{str(h):current/by[end-h*3600000]-1
                  if current is not None and end-h*3600000 in by else None for h in (1,4)},
            'observed_at_or_before_cutoff':sum(k<=end for k in by),
            'later_rows_excluded':sum(k>end for k in by)}

def perp_bars(rows,t):
    by={};seen=set()
    for row in rows:
        if not isinstance(row,list) or len(row)!=9:raise ValueError('Unexpected candle shape')
        ms=int(row[0])
        if ms%(STEP*1000) or ms in seen:raise ValueError('Invalid perpetual candle time')
        seen.add(ms);ts=ms//1000
        if not t-4*3600<=ts<t or row[8]!='1':continue
        o,h,l,c=map(positive,row[1:5]);v=float(row[5])
        if not isfinite(v) or v<0 or l>min(o,c) or h<max(o,c):raise ValueError('Invalid OHLCV')
        if v>0:by[ts]=(o,c)
    return by

def returns(bars,t):
    out={}
    for h in (1,4):
        grid=range(t-h*3600,t,STEP)
        out[str(h)]=bars[t-STEP][1]/bars[t-h*3600][0]-1 if all(k in bars for k in grid) else None
    return out

def derive(s,now):
    t=s['cutoff']
    if type(t) is not int or t%STEP or t>now or set(s['rows'])!=set(ASSETS) or not 0<=s['calls']<=MAX_CALLS:
        raise ValueError('Invalid source')
    raw=data(s['listing'],'upbit','/market/all',{'is_details':'true'},t,now)
    entries=listing('upbit',raw) if raw is not None else None
    result={}
    for a in ASSETS:
        r=s['rows'][a];expected=plan(a,t);state=mapped(a,'upbit',entries)
        if set(r)!=set(expected):raise ValueError('Request universe mismatch')
        rr={k:data(r[k],*req,t,now) for k,req in expected.items()}
        symbol=a+'-USDT-SWAP'
        identity=state=='provisional_mapping' and rr['instrument'] is not None and okx_contract(rr['instrument'],a,symbol)
        row={'domestic_mapping':state,'contract_verified':identity,'spot_return':None,'perp_return':None,'oi':None,'settled_funding':None,'requests':{k:v['status'] for k,v in r.items()}}
        if state=='provisional_mapping' and rr['spot'] is not None:
            bars=normalize('upbit',rr['spot'],t-4*3600,t,'KRW-'+a)
            row['spot_return']=returns({k:(v.o,v.c) for k,v in bars.items()},t)
        if identity:
            if rr['oi'] is not None:row['oi']=oi_history(rr['oi'],t)
            if rr['perp'] is not None:row['perp_return']=returns(perp_bars(rr['perp'],t),t)
            if rr['funding'] is not None:row['settled_funding']=okx_funding(rr['funding'],symbol,t*1000)
        spot=(row['spot_return'] or {}).get('1')
        oi=((row['oi'] or {}).get('changes') or {}).get('4')
        row['flat_spot_oi_growth']=None if spot is None or oi is None else -.01<=spot<=.02 and oi>=.05
        result[a]=row
    return {'mode':'aligned_okx_history_diagnostic','cutoff':t,'generated_at':now,
            'status':'stale' if now-t>MAX_AGE else 'diagnostic',
            'rows':result,'requests':s['calls'],'halted':s['halted'],'promotion_allowed':False,
            'limitations':['Fixed four reviewed assets, not market-wide or candidate rankings.',
              'Instrument identity checked via Upbit name and OKX linear USDT perpetual metadata, not token-contract equivalence.',
              'Exact OI endpoints in base currency only; no interpolation, no aggregation across venues.',
              'Only closed observed 5m candles; incomplete price windows remain unknown.',
              'OI is unsigned and does not establish net long/short positioning; settled funding is not current forecast funding.',
              'Historical observations retrieved before this diagnostic, no predictive uplift or trade claim.']}

def collect():
    t=(int(time.time())-120)//STEP*STEP;client=Client()
    li=client.get('upbit','/market/all',{'is_details':'true'},t)
    entries=listing('upbit',li['raw']) if li['status']=='received' else None
    rows={}
    for a in ASSETS:
        state=mapped(a,'upbit',entries);r={};listed=False
        for k,(venue,path,params) in plan(a,t).items():
            if state!='provisional_mapping' or k in ('oi','perp','funding') and not listed:
                x={'venue':venue,'path':path,'params':params,'status':'identity_unconfirmed'}
            else:x=client.get(venue,path,params,t)
            r[k]=x
            if k=='instrument' and x['status']=='received':
                listed=okx_contract(x['raw']['data'],a,a+'-USDT-SWAP')
        rows[a]=r
    return {'cutoff':t,'listing':li,'rows':rows,'calls':client.calls,'halted':client.halted}

def main():
    root=Path('aligned-oi-output');root.mkdir(exist_ok=False)
    s=collect();r=derive(s,time.time())
    for name,obj in [('snapshot',s),('summary',r)]:
        (root/(name+'.json')).write_text(json.dumps(obj,allow_nan=False),encoding='utf-8')
    print('ALIGNED_OI '+json.dumps(r,allow_nan=False),flush=True)
if __name__=='__main__':main()
