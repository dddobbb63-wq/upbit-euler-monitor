"""Experimental, public-data-only cross-venue observations. No trade signals/orders."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
from statistics import median
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UTC = timezone.utc
STEP = 900
# Explicit pilot cohort; do not auto-join every market by ticker. Review identity
# and migrations before expanding. Missing/delisted pairs remain missing.
ASSETS = ('BTC','ETH','XRP','SOL','ADA','DOGE','LINK','AVAX','DOT','NEAR','AAVE','UNI','ARB','OP','SUI','EUL','AVNT',
          'LTC','BCH','XLM','ETC','HBAR','FIL','APT','ATOM','ALGO','INJ','ICP','TRX')
VENUES = ('upbit','bithumb','binance','coinbase')
HOST = {'upbit':'https://api.upbit.com','bithumb':'https://api.bithumb.com',
        'binance':'https://data-api.binance.vision','coinbase':'https://api.exchange.coinbase.com'}
KST = timezone(timedelta(hours=9))

def iso(t):
    return datetime.fromtimestamp(t, UTC).isoformat()

def pair(venue, asset):
    if asset not in ASSETS or venue not in VENUES:
        raise ValueError('Asset or venue outside pilot mapping')
    return {'upbit':'KRW-'+asset,'bithumb':'KRW-'+asset,
            'binance':asset+'USDT','coinbase':asset+'-USD'}[venue]

class Client:
    def __init__(self):
        self.blocked = set()
        self.last = {}
    def get(self, venue, path, params):
        if venue in self.blocked:
            raise RuntimeError('venue blocked for this run')
        for attempt in range(3):
            time.sleep(max(0, .35 - (time.monotonic()-self.last.get(venue,0))))
            self.last[venue] = time.monotonic()
            try:
                url = HOST[venue]+path+'?'+urlencode(params)
                with urlopen(Request(url,headers={'Accept':'application/json','User-Agent':'SurgeCrossMarket/0.1'}),timeout=12) as res:
                    data = json.load(res)
                    if not isinstance(data,list):
                        raise ValueError('Expected candle array')
                    return data
            except HTTPError as e:
                if e.code in (403,418,451):
                    self.blocked.add(venue)
                    raise RuntimeError('venue access restricted: HTTP '+str(e.code)) from e
                if e.code != 429 and e.code < 500:
                    raise
                if attempt == 2:
                    raise
                retry = e.headers.get('Retry-After','2')
                delay = float(retry) if retry.isdigit() else 2
                if delay > 30:
                    self.blocked.add(venue)
                    raise RuntimeError('rate limit requires longer retry') from e
                time.sleep(max(delay,2**attempt))
            except (OSError,ValueError):
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
        raise RuntimeError('unreachable')

def normalize(venue, rows, end, symbol):
    """Canonical [UTC open seconds, close, base volume, native quote volume or None]."""
    out = {}
    for r in rows:
        if venue in ('upbit','bithumb'):
            if r.get('market') != symbol:
                raise ValueError('market mismatch')
            dt = datetime.fromisoformat(r['candle_date_time_utc'])
            t = int((dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt).timestamp())
            c,v,q = r['trade_price'],r['candle_acc_trade_volume'],r['candle_acc_trade_price']
        elif venue == 'binance':
            t = int(r[0])//1000
            if int(r[6]) != (t+STEP)*1000-1:
                raise ValueError('invalid close time')
            c,v,q = r[4],r[5],r[7]
        elif venue == 'coinbase':
            t,c,v,q = int(r[0]),r[4],r[5],None
        else:
            raise ValueError('unknown venue')
        if t >= end or t+STEP > end or t < end-97*STEP:
            continue
        c,v = float(c),float(v)
        q = None if q is None else float(q)
        if t%STEP or not all(math.isfinite(x) for x in (c,v)) or c<=0 or v<0 or (q is not None and (not math.isfinite(q) or q<0)):
            raise ValueError('invalid candle')
        if t in out:
            raise ValueError('duplicate candle')
        out[t]=[t,c,v,q]
    return [out[t] for t in sorted(out)]

def fetch(client,venue,asset,end):
    s=pair(venue,asset)
    if venue in ('upbit','bithumb'):
        to=iso(end) if venue=='upbit' else datetime.fromtimestamp(end,KST).strftime('%Y-%m-%dT%H:%M:%S')
        data=client.get(venue,'/v1/candles/minutes/15',{'market':s,'count':98,'to':to})
    elif venue=='binance':
        data=client.get(venue,'/api/v3/klines',{'symbol':s,'interval':'15m','limit':97,'endTime':end*1000-1})
    else:
        data=client.get(venue,'/products/'+s+'/candles',{'granularity':STEP,'start':iso(end-97*STEP),'end':iso(end)})
    return normalize(venue,data,end,s)

def features(rows,end):
    by={r[0]:r for r in rows}
    expected=[end-i*STEP for i in range(97,0,-1)]
    missing=[t for t in expected if t not in by]
    # Every price comparison must use its exact time window; no forward fill.
    recent=expected[-17:]
    info={'observed':len(rows),'missing_24h_slots':len(missing),
          'missing_recent_4h_slots':sum(t not in by for t in recent),
          'last_observed_utc':iso(max(by)) if by else None}
    if any(t not in by for t in recent):
        return dict(info,status='missing',reason='recent_4h_gap_or_short')
    a=[by[t] for t in recent]
    c=a[-1][1]
    # Older gaps do not invalidate the recent return. For turnover, use only
    # complete, non-overlapping historical hours; require >=12 of 23.
    col=3 if all(r[3] is not None for r in rows) else 2
    groups=[expected[i:i+4] for i in range(1,97,4)]
    sums=[sum(by[t][col] for t in g) for g in groups[:-1] if all(t in by for t in g)]
    baseline=median(sums) if len(sums)>=12 else None
    current=sum(by[t][col] for t in groups[-1])
    return dict(info,status='ok',last_close=c,
                return_15m=c/a[-2][1]-1,return_1h=c/a[-5][1]-1,
                return_4h=c/a[-17][1]-1,
                prior_1h_return=a[-5][1]/a[-9][1]-1,
                volume_ratio_1h=current/baseline if baseline and baseline>0 else None,
                volume_baseline_hours=len(sums),
                volume_basis='native_quote' if col==3 else 'base')

def compare(venue,local,foreign,local_btc,foreign_btc):
    if any(f.get('status')!='ok' for f in (local,foreign,local_btc,foreign_btc)):
        return None
    l=local['return_1h']-local_btc['return_1h']
    f=foreign['return_1h']-foreign_btc['return_1h']
    return {'relative_return_gap_1h':f-l,
            'foreign_btc_relative_1h':f,'upbit_btc_relative_1h':l,
            'foreign_prior_1h_return':foreign['prior_1h_return'],
            'foreign_volume_ratio':foreign['volume_ratio_1h'],
            'krw_price_gap':foreign['last_close']/local['last_close']-1 if venue=='bithumb' else None}

def lead_scores(local_return,local_volume,foreign_return,foreign_volume,local_btc,foreign_btc):
    """Fixed benchmark rule shared by live research and retrospective replay."""
    if local_volume is None or foreign_volume is None or local_return>=.05:
        return None
    gap=(foreign_return-foreign_btc)-(local_return-local_btc)
    return (gap+.01*min(3,max(0,foreign_volume-1)),
            local_return-local_btc+.01*min(3,max(0,local_volume-1)))

def benchmark_rankings(records,limit=3):
    btc=records.get('BTC',{})
    lb=btc.get('upbit',{}).get('features',{})
    fb=btc.get('binance',{}).get('features',{})
    if lb.get('status')!='ok' or fb.get('status')!='ok':
        return {'foreign':[],'domestic':[],'eligible_count':0}
    rows=[]
    for asset,venues in records.items():
        if asset=='BTC': continue
        l=venues.get('upbit',{}).get('features',{})
        f=venues.get('binance',{}).get('features',{})
        if l.get('status')!='ok' or f.get('status')!='ok': continue
        scores=lead_scores(l['return_1h'],l.get('volume_ratio_1h'),f['return_1h'],f.get('volume_ratio_1h'),lb['return_1h'],fb['return_1h'])
        if scores is not None: rows.append({'market':'KRW-'+asset,'foreign_score':scores[0],'domestic_score':scores[1]})
    return {'foreign':sorted(rows,key=lambda r:(-r['foreign_score'],r['market']))[:limit],
            'domestic':sorted(rows,key=lambda r:(-r['domestic_score'],r['market']))[:limit],
            'eligible_count':len(rows)}

def scan(client,end):
    start=time.time()
    records={}
    for asset in ASSETS:
        records[asset]={}
        for venue in VENUES:
            try:
                bars=fetch(client,venue,asset,end)
                records[asset][venue]={'pair':pair(venue,asset),'features':features(bars,end),'candles':bars}
            except (OSError,RuntimeError,ValueError,KeyError,IndexError,TypeError) as exc:
                records[asset][venue]={'pair':pair(venue,asset),'features':{'status':'missing','reason':str(exc)[:200]},'candles':[]}
    btc={v:records['BTC'][v]['features'] for v in VENUES}
    ranked=[]
    for asset,venues in records.items():
        local=venues['upbit']['features']
        comparisons={}
        for venue in VENUES[1:]:
            f=venues[venue]['features']
            comp=compare(venue,local,f,btc['upbit'],btc[venue])
            if comp is not None:
                comparisons[venue]=comp
        overseas=[v for k,v in comparisons.items() if k in ('binance','coinbase')]
        if asset!='BTC' and overseas:
            ranked.append({'market':'KRW-'+asset,'comparisons':comparisons,
                           'overseas_venues':len(overseas),
                           'median_overseas_relative_gap_1h':median(v['relative_return_gap_1h'] for v in overseas)})
    ranked.sort(key=lambda r:(-r['median_overseas_relative_gap_1h'],r['market']))
    coverage={v:sum(records[a][v]['features']['status']=='ok' for a in ASSETS) for v in VENUES}
    return {'schema_version':'cross-market-0.3','status':'experimental_not_validated',
            'as_of_utc':iso(end),'collection_started_utc':iso(start),'available_at_utc':iso(time.time()),
            'coverage':coverage,'volume_coverage':{v:sum(records[a][v]['features'].get('volume_ratio_1h') is not None for a in ASSETS) for v in VENUES},'pilot_asset_count':len(ASSETS),'rankings':ranked,'benchmark_rankings':benchmark_rankings(records),'records':records,
            'notes':['Aligned completed 15m candles. Recent 4h must be contiguous; older incomplete volume hours excluded. No imputation.',
                     'Relative return gaps are contemporaneous observations, not evidence of predictive lead.',
                     'No conversion of USD/USDT into KRW; only Bithumb KRW price gap is computed.',
                     'Pilot symbol mappings require further identity review before expansion.',
                     'No modifications to existing Surge Score or production alerts.']}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('cross-output'))
    args=parser.parse_args()
    end=int(time.time())//STEP*STEP
    report=scan(Client(),end)
    args.output.mkdir(parents=True,exist_ok=True)
    path=args.output/'cross_latest.json'
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)
    print('Cross-market coverage:',report['coverage'])
    print('Volume baseline coverage:',report['volume_coverage'])
    for asset, venues in report['records'].items():
        for venue, row in venues.items():
            f=row['features']
            if f['status']!='ok' or f.get('volume_ratio_1h') is None:
                print('Data quality:', asset, venue, {k:v for k,v in f.items() if k in ('status','reason','observed','missing_24h_slots','missing_recent_4h_slots','last_observed_utc','volume_baseline_hours')})
    if report['coverage']['upbit']==0 or not report['rankings']:
        raise SystemExit('Insufficient comparable overseas data; see artifact, do not publish as a valid signal')

if __name__=='__main__':
    main()
