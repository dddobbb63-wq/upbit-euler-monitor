"""Fixed-rule retrospective Binance spot / Upbit lead-lag benchmark."""
import argparse,json,math,time
from pathlib import Path
from statistics import median
from datetime import datetime,timezone
from surge.cross_market import ASSETS,Client,STEP,iso,pair

HORIZONS={'1h_3pct':(4,.03),'4h_5pct':(16,.05),'24h_10pct':(96,.10),'24h_20pct':(96,.20)}
LAG=STEP
COST=.003
K=3

def parse(venue,rows,symbol):
    out={}
    for r in rows:
        if venue=='upbit':
            if r['market']!=symbol: raise ValueError('market mismatch')
            dt=datetime.fromisoformat(r['candle_date_time_utc'])
            t=int((dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt).timestamp())
            o,h,c,q=map(float,(r['opening_price'],r['high_price'],r['trade_price'],r['candle_acc_trade_price']))
        else:
            t=int(r[0])//1000
            if int(r[6])!=(t+STEP)*1000-1: raise ValueError('invalid close time')
            o,h,c,q=map(float,(r[1],r[2],r[4],r[7]))
        if t%STEP or not all(map(math.isfinite,(o,h,c,q))) or min(o,h,c)<=0 or h<max(o,c) or q<0 or t in out:
            raise ValueError('invalid candle')
        out[t]=(o,h,c,q)
    return out

def history(client,venue,asset,start,end):
    symbol=pair(venue,asset);result={};cursor=end
    for _ in range(100):
        if cursor<=start: break
        if venue=='upbit':
            rows=client.get(venue,'/v1/candles/minutes/15',{'market':symbol,'count':200,'to':iso(cursor)})
        else:
            rows=client.get(venue,'/api/v3/klines',{'symbol':symbol,'interval':'15m','limit':1000,'endTime':cursor*1000-1})
        page=parse(venue,rows,symbol)
        if not page: break
        if max(page)>=cursor: raise ValueError('pagination did not respect cutoff')
        for t,r in page.items():
            if start<=t<end: result[t]=r
        cursor=min(page)
    else: raise RuntimeError('history pagination limit')
    return result

def feat(bars,t):
    # t is decision cutoff; all feature candles opened strictly before it.
    needed=[t-i*STEP for i in range(97,0,-1)]
    if any(k not in bars for k in needed[-5:]): return None
    last=bars[needed[-1]][2]
    ret=last/bars[needed[-5]][2]-1
    groups=[needed[i:i+4] for i in range(1,97,4)]
    prev=[sum(bars[k][3] for k in g) for g in groups[:-1] if all(k in bars for k in g)]
    base=median(prev) if len(prev)>=12 else 0
    volume=sum(bars[k][3] for k in groups[-1])/base if base>0 else None
    return ret,volume

def outcome(bars,t,n,target):
    # Simulated publication lag, then enter at next observed bar open.
    entry=t+LAG
    window=[entry+i*STEP for i in range(n)]
    if any(k not in bars for k in window): return None
    buy=bars[entry][0]
    # Target is intrabar high net of round-trip cost; not an executable profit claim.
    return int(max(bars[k][1] for k in window)/buy*(1-COST)-1>=target)

def outcome_partial(bars,t,n,target):
    """Known entry and observed high can prove a hit; incomplete misses stay unknown."""
    entry=t+LAG
    if entry not in bars: return None
    window=[entry+i*STEP for i in range(n)]
    highs=[bars[k][1] for k in window if k in bars]
    if max(highs)/bars[entry][0]*(1-COST)-1>=target: return 1
    return 0 if len(highs)==n else None

def evaluate(data,start,end):
    metrics={key:{'hours':0,'selected':0,'hits':0,'universe_hits':0,'universe_n':0,'random_expected_hits':0.0,
                  'domestic_hits':0,'domestic_selected':0, 'all_hours':0,'all_selected':0,
                  'all_hits':0,'all_unknown':0,'all_domestic_hits':0,'all_domestic_unknown':0,
                  'all_random_hits_lower':0.0,'all_random_hits_upper':0.0} for key in HORIZONS}
    for t in range(start,end,4*STEP):
        b1=feat(data.get('BTC',{}).get('upbit',{}),t)
        b2=feat(data.get('BTC',{}).get('binance',{}),t)
        if b1 is None or b2 is None: continue
        rows=[]
        for a,venues in data.items():
            if a=='BTC': continue
            l=feat(venues.get('upbit',{}),t);f=feat(venues.get('binance',{}),t)
            if l is None or f is None or f[1] is None or l[1] is None or l[0]>=.05: continue
            gap=(f[0]-b2[0])-(l[0]-b1[0])
            score=gap+.01*min(3,max(0,f[1]-1))
            domestic=(l[0]-b1[0])+.01*min(3,max(0,l[1]-1))
            rows.append((a,score,domestic))
        for key,(n,target) in HORIZONS.items():
            if t+LAG+n*STEP>end or len(rows)<K: continue
            ranked=sorted(rows,key=lambda r:(-r[1],r[0]))[:K]
            local=sorted(rows,key=lambda r:(-r[2],r[0]))[:K]
            m=metrics[key]
            partial={a:outcome_partial(data[a]['upbit'],t,n,target) for a,_,_ in rows}
            m['all_hours']+=1
            m['all_selected']+=K
            m['all_hits']+=sum(partial[a]==1 for a,_,_ in ranked)
            m['all_unknown']+=sum(partial[a] is None for a,_,_ in ranked)
            m['all_domestic_hits']+=sum(partial[a]==1 for a,_,_ in local)
            m['all_domestic_unknown']+=sum(partial[a] is None for a,_,_ in local)
            m['all_random_hits_lower']+=K*sum(v==1 for v in partial.values())/len(partial)
            m['all_random_hits_upper']+=K*sum(v!=0 for v in partial.values())/len(partial)
            labels={a:outcome(data[a]['upbit'],t,n,target) for a,_,_ in rows}
            # Do not re-rank based on future missing outcomes. Skip matched hour
            # if any universe label is unavailable, and disclose reduced coverage.
            if any(v is None for v in labels.values()): continue
            m=metrics[key];m['hours']+=1;m['selected']+=K
            m['hits']+=sum(labels[a] for a,_,_ in ranked)
            m['domestic_hits']+=sum(labels[a] for a,_,_ in local);m['domestic_selected']+=K
            m['universe_hits']+=sum(labels.values());m['universe_n']+=len(labels)
            m['random_expected_hits']+=K*sum(labels.values())/len(labels)
    for m in metrics.values():
        n=m['selected']
        m['precision_at_3']=m['hits']/n if n else None
        m['domestic_precision_at_3']=m['domestic_hits']/n if n else None
        m['random_expected_precision_at_3']=m['random_expected_hits']/n if n else None
        a=m['all_selected']
        m['all_precision_bounds']=[m['all_hits']/a,(m['all_hits']+m['all_unknown'])/a] if a else None
        m['all_domestic_precision_bounds']=[m['all_domestic_hits']/a,(m['all_domestic_hits']+m['all_domestic_unknown'])/a] if a else None
        m['all_random_precision_bounds']=[m['all_random_hits_lower']/a,m['all_random_hits_upper']/a] if a else None
        m['complete_case_hour_share']=m['hours']/m['all_hours'] if m['all_hours'] else None
    return metrics

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--days',type=int,choices=range(7,31),default=7)
    p.add_argument('--output',type=Path,default=Path('cross-output'))
    a=p.parse_args()
    end=int(time.time())//3600*3600;start=end-a.days*86400
    c=Client();data={};errors={}
    for asset in ASSETS:
        data[asset]={}
        for v in ('upbit','binance'):
            try: data[asset][v]=history(c,v,asset,start-97*STEP,end)
            except (OSError,RuntimeError,ValueError,TypeError,KeyError,IndexError) as e:
                errors[asset+':'+v]=str(e)[:200]
    report={'schema_version':'cross-backtest-0.2','status':'exploratory_retrospective',
        'start_utc':iso(start),'end_utc':iso(end),'days':a.days,'publication_lag_assumed_seconds':LAG,
        'round_trip_cost_assumed':COST,'metrics':evaluate(data,start,end),
        'coverage':{a:{v:len(rows) for v,rows in d.items()} for a,d in data.items()},'errors':errors,
        'limitations':['Fixed present-day pilot cohort; survivorship and historical listing/notice bias.',
          'Retrospective candles with assumed lag, not actual published signals.',
          'Intrabar target hit does not guarantee executable fills. Overlapping horizons are correlated.',
          'Complete-case results retained; all-selection bounds include missing labels without re-ranking. Bounds are not confidence intervals.',
          'Binance-only foreign benchmark; no funding, CVD, OI or on-chain historical claims.']}
    a.output.mkdir(parents=True,exist_ok=True)
    path=a.output/'cross_backtest.json';tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');tmp.replace(path)
    print('Cross-backtest metrics:',json.dumps(report['metrics']))
    if not any(m['all_selected'] for m in report['metrics'].values()): raise SystemExit('No evaluable candidate selections')
if __name__=='__main__': main()
