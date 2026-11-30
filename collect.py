"""Read-only Upbit hourly scanner. Python 3.11+. No keys or trading endpoints."""
import argparse, csv, json, math, statistics as st, time, threading, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
UTC=timezone.utc
KST=timezone(timedelta(hours=9))
ROOT=Path(__file__).resolve().parent
BASE='https://api.upbit.com/v1/'
P=[.03646,.01275,-.03855,-.06702,-.02946,-.09781,-.06991,-.09781,-.16877,-.18978,-.20127,-.21876,-.21625,-.20045,-.30379,-.26345,-.27405,-.24862,-.25296,-.26345,-.30288,-.32319,-.33256,-.33162,-.36316,-.3651,-.39472,-.39673,-.47068,-.46636]
V=[-.8664,.6459,-1.2608,-.5067,-1.1072,-.8833,-1.2722,-1.4807,-1.0146,-.8843,-1.4776,-.8271,-.9377,-1.6924,-1.1154,-1.0249,-1.3593,-1.5904,-1.4994,-1.6909,-.3689,-1.3402,-2.2171,-.9929,-1.2195,-.6329,-1.7615,-2.4573,-1.0787,-.8804]
WATCH={'KRW-'+x for x in 'KAITO PENDLE 1INCH PLUME DOT ENS BFC QUID AZTEC ONDO ORDER ARKM VANA JTO IN EUL BTC'.split()}
lock=threading.Lock(); next_request=0.; halted=threading.Event()
def api(path, **params):
    global next_request
    url=BASE+path+'?'+urllib.parse.urlencode(params)
    for attempt in range(4):
        if halted.is_set(): raise RuntimeError('API halted after HTTP 418')
        with lock:
            time.sleep(max(0,next_request-time.monotonic())); next_request=time.monotonic()+.25
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'EulerPatternMonitor/1.0'}),timeout=15) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code==418: halted.set(); raise RuntimeError('HTTP 418: API blocked; stop run') from e
            if e.code==429:
                with lock: next_request=max(next_request,time.monotonic()+max(3, float(e.headers.get('Retry-After','3')) if e.headers.get('Retry-After','3').isdigit() else 3))
            elif e.code<500: raise
        except (OSError, ValueError): pass
        time.sleep(2**attempt)
    raise RuntimeError(f'API retries exhausted: {path}')
def dt(s): return datetime.fromisoformat(s.replace('Z','+00:00')).replace(tzinfo=UTC) if '+' not in s and not s.endswith('Z') else datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(UTC)
def closed(rows,now,minutes):
    span=timedelta(minutes=minutes)
    return sorted([r for r in rows if dt(r['candle_date_time_utc'])+span<=now],key=lambda r:r['candle_date_time_utc'])
def contiguous(rows,now,minutes,count):
    rows=closed(rows,now,minutes)[-count:]; span=timedelta(minutes=minutes)
    last=datetime.fromtimestamp(math.floor(now.timestamp()/(minutes*60))*minutes*60,UTC)-span
    if len(rows)<count or dt(rows[-1]['candle_date_time_utc'])!=last or any(dt(b['candle_date_time_utc'])-dt(a['candle_date_time_utc'])!=span for a,b in zip(rows,rows[1:])): raise ValueError(f'{minutes}m: missing or stale completed candles')
    return rows
def rmse(a,b): return math.sqrt(st.mean((x-y)**2 for x,y in zip(a,b)))
def score(rows, now):
    rows=contiguous(rows,now,1440,61)
    p=[float(r['trade_price']) for r in rows]; v=[float(r['candle_acc_trade_price']) for r in rows]
    path=[math.log(x/p[-31]) for x in p[-30:]]; path7=[x-path[-8] for x in path[-7:]]; ref7=[x-P[-8] for x in P[-7:]]
    rel=[math.log(x/st.median(v[-60:-30])) for x in v[-30:]]
    r30=p[-1]/p[-31]-1; r7=p[-1]/p[-8]-1; r3=p[-1]/p[-4]-1; ratio=st.mean(v[-2:])/st.mean(v[-9:-2]); vol=st.pstdev(math.log(b/a) for a,b in zip(p[-31:-1],p[-30:]))
    terms=[(rmse(path7,ref7),.065,.20),(rmse(path,P),.16,.20),(rmse(rel,V),1.2,.25),(abs(r30+.37272),.15,.10),(abs(math.log(ratio)-.36966),.9,.15),(abs(vol-.033918),.035,.10)]
    s=100*sum(w*math.exp(-d/k) for d,k,w in terms)
    return {'daily_score':round(s,2),'r30_pct':round(100*r30,2),'r7_pct':round(100*r7,2),'r3_pct':round(100*r3,2),'daily_value_ratio':round(ratio,3),'daily_close':p[-1],'last_day_utc':rows[-1]['candle_date_time_utc']}
def intraday(rows,now,minutes):
    n=25 if minutes==60 else 97
    rows=contiguous(rows,now,minutes,n); p=[float(r['trade_price']) for r in rows]; v=[float(r['candle_acc_trade_price']) for r in rows]; prev=st.mean(v[-n:-1]); high=max(float(r['high_price']) for r in rows[:-1]); low=min(float(r['low_price']) for r in rows[:-1]); return {'return_pct':round(100*(p[-1]/p[-2]-1),2),'value_ratio':round(v[-1]/prev,3) if prev else None,'close_above_prior_high':p[-1]>high,'distance_from_prior_low_pct':round(100*(p[-1]/low-1),2),'last_completed_utc':rows[-1]['candle_date_time_utc']}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--offline-csv'); ap.add_argument('--output',default=str(ROOT/'output')); args=ap.parse_args(); out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    now=datetime.now(UTC); errors={}; raw={}; markets={}; tickers={}; books={}
    if args.offline_csv:
        with open(args.offline_csv,encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                m=r['market']; markets[m]={'korean_name':r.get('korean_name')}; raw.setdefault(m,{ 'day':[]})['day'].append(r)
        now=max(dt(r['candle_date_time_utc']) for x in raw.values() for r in x['day'])+timedelta(days=1)
    else:
        markets={r['market']:r for r in api('market/all',is_details='true') if r['market'].startswith('KRW-')}
        tickers={r['market']:r for r in api('ticker/all',quote_currencies='KRW')}
        keys=sorted(markets)
        for i in range(0,len(keys),50):
            try: books.update({r['market']:r for r in api('orderbook',markets=','.join(keys[i:i+50]))})
            except Exception as e: errors['orderbook:'+str(i)]=str(e)
        def fetch(m):
            result={}; err={}
            for name,path,count in [('day','candles/days',62),('h1','candles/minutes/60',26),('m15','candles/minutes/15',98)]:
                try: result[name]=api(path,market=m,count=count,to=now.strftime('%Y-%m-%dT%H:%M:%SZ'))
                except Exception as e: err[name]=str(e)
            return m,result,err
        with ThreadPoolExecutor(max_workers=6) as pool:
            for m,result,err in pool.map(fetch,keys):
                raw[m]=result
                if err: errors[m]=err
    allrows=[]; exclusions={}
    for m,meta in markets.items():
        r={'market':m,'name':meta.get('korean_name'),'market_event':meta.get('market_event'),'market_warning':meta.get('market_warning')}; series=raw.get(m,{})
        try: r.update(score(series.get('day',[]),now))
        except Exception as e: exclusions[m]=str(e); continue
        for key,mins in [('h1',60),('m15',15)]:
            try: r[key]=intraday(series.get(key,[]),now,mins)
            except Exception: r[key]=None
        t=tickers.get(m,{}); b=books.get(m,{}); r['price']=t.get('trade_price'); r['ticker_timestamp_ms']=t.get('timestamp'); r['day_change_pct']=round(100*t['signed_change_rate'],2) if 'signed_change_rate' in t else None
        r['orderbook_timestamp_ms']=b.get('timestamp'); a=b.get('total_ask_size',0); bid=b.get('total_bid_size',0); r['book_bid_ask_ratio']=round(bid/a,3) if a else None
        # Order book is a snapshot, not executed demand. No fabricated trade strength.
        r['trade_strength']=None
        ch=r['day_change_pct']; h=r['h1']; ratio=r['daily_value_ratio']; s=r['daily_score']
        if m=='KRW-EUL': phase='reference'
        elif ch is None: phase='offline_unverified'
        elif ch>=10 or (h and h['return_pct']>=5): phase='already_moved'
        elif h and s>=65 and ratio>=1.2 and h['return_pct']>0 and h['value_ratio'] is not None and h['value_ratio']>=1.5: phase='early_candidate'
        elif s>=65 and ratio>=1.2: phase='daily_watch'
        else: phase='other'
        r['phase']=phase; allrows.append(r)
    allrows.sort(key=lambda r:r['daily_score'],reverse=True)
    if not args.offline_csv:
        sample_markets={r['market'] for r in allrows[:20]} | {r['market'] for r in allrows if r['phase'] in ('early_candidate','daily_watch')}
        for r in allrows:
            m=r['market']
            if m not in sample_markets: continue
            try:
                trades=api('trades/ticks',market=m,count=200)
                raw[m]['trades']=trades
                bid=sum(float(t['trade_price'])*float(t['trade_volume']) for t in trades if t['ask_bid']=='BID')
                ask=sum(float(t['trade_price'])*float(t['trade_volume']) for t in trades if t['ask_bid']=='ASK')
                times=[t['timestamp'] for t in trades]
                if times and bid+ask>0:
                    r['trade_strength']={'sample_count':len(trades),'first_ms':min(times),'last_ms':max(times),'buy_value_share_pct':round(100*bid/(bid+ask),2),'buy_sell_value_ratio':round(bid/ask,3) if ask else None}
            except Exception as e: errors['trades:'+m]=str(e)
    eligible=[r for r in allrows if r['market']!='KRW-EUL']; early=[r for r in eligible if r['phase']=='early_candidate']; watch=[r for r in eligible if r['phase']=='daily_watch']; moved=[r for r in eligible if r['phase']=='already_moved']
    report={'mode':'offline_csv' if args.offline_csv else 'live_api','as_of_utc':now.isoformat(),'as_of_kst':now.astimezone(KST).isoformat(),'market_count':len(markets),'scored_count':len(allrows),'h1_count':sum(r['h1'] is not None for r in allrows),'m15_count':sum(r['m15'] is not None for r in allrows),'ticker_count':len(tickers),'orderbook_count':len(books),'exclusions':exclusions,'api_errors':errors,'reference':next((r for r in allrows if r['market']=='KRW-EUL'),None),'btc':next((r for r in allrows if r['market']=='KRW-BTC'),None),'top_daily':eligible[:15],'early_candidates':early,'daily_watch':watch,'already_moved_top10':sorted(moved,key=lambda r:r['day_change_pct'],reverse=True)[:10],'tracked':[r for r in allrows if r['market'] in WATCH],'notes':['Daily similarity is not a probability. Intraday stage thresholds are heuristic, not backtested.','Recent 200-trade sample only for top 20 and flagged candidates; not full-hour strength. Exchange inflow not measured. Orderbook imbalance is a snapshot.','Completed candles only; missing intervals excluded; no forward filling.','Already moved: daily +10% or latest completed 1h +5%; early: daily score >=65, value ratio >=1.2, 1h return >0 and 1h value ratio >=1.5.']}
    def save(name,obj): (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    report['finished_at_utc']=datetime.now(UTC).isoformat(); save('latest.json',report); save('all_scores.json',allrows); save('raw.json',{'as_of_utc':now.isoformat(),'markets':markets,'candles':raw,'tickers':tickers,'orderbooks':books,'errors':errors})
    lines=['# Euler 급등 탐색','',f"- 기준: {report['as_of_kst']} / {report['mode']}",f"- 일봉 분석: {len(allrows)}/{len(markets)} / 1시간봉: {report['h1_count']} / 15분봉: {report['m15_count']}",f"- 초기 후보: {len(early)} / 일봉 관찰: {len(watch)} / 이미 상승: {len(moved)}",'','| 종목 | 점수 | 30일 % | 7일 % | 거래대금 배율 | 현재가 | 1시간 % | 단계 |','|---|---:|---:|---:|---:|---:|---:|---|']
    for r in eligible[:15]: lines.append(f"| {r['market']} | {r['daily_score']} | {r['r30_pct']} | {r['r7_pct']} | {r['daily_value_ratio']} | {r['price']} | {(r['h1'] or {}).get('return_pct')} | {r['phase']} |")
    lines+=['','점수는 확률이 아닙니다. 세부 수치 및 조회 실패는 latest.json 참조.']
    (out/'latest.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('\n'.join(lines));
    if not args.offline_csv and not allrows: raise RuntimeError('No fresh completed daily scores; do not publish stale report')
if __name__=='__main__': main()
