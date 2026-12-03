"""V10.7 closed-window signed trades and observed orderbook change.
Public REST diagnostic only; not an orderbook reconstruction or prediction.
"""
from collections import Counter
from datetime import datetime,timezone
from math import fsum,isclose,isfinite
from pathlib import Path
from urllib.error import HTTPError
import json
import time
from surge.cross_venue import get,normalize,iso,STEP

MARKETS=('KRW-BTC','KRW-LINK','KRW-BIGTIME','KRW-XPL')
PAGES=8
COUNT=500
BOOK_SAMPLES=3
MAX_CALLS=len(MARKETS)*(1+PAGES+BOOK_SAMPLES)
RESTRICTED={403,418,429,451}

class Client:
    def __init__(self,fetch=get):
        self.fetch=fetch;self.calls=0;self.halted=None
    def get(self,path,**params):
        if self.halted is not None or self.calls>=MAX_CALLS:
            raise OSError('Request budget or venue halt')
        self.calls+=1
        try:return self.fetch('upbit',path,**params)
        except HTTPError as e:
            if e.code in RESTRICTED:self.halted=e.code
            raise
        finally:time.sleep(.25)

def normalize_ticks(pages,market,start,end,received):
    seen=set();last=None;rows=[]
    if not pages or len(pages)>PAGES:raise ValueError('Invalid page count')
    for page in pages:
        if not isinstance(page,list) or len(page)>COUNT:raise ValueError('Invalid page')
        for r in page:
            seq=r['sequential_id'];t=r['timestamp']
            if (type(seq) is not int or seq<0 or seq in seen or type(t) is not int
                or t>received*1000 or (last is not None and t>last) or r['market']!=market):
                raise ValueError('Invalid tick identity or time')
            seen.add(seq);last=t
            p=float(r['trade_price']);v=float(r['trade_volume']);side=r['ask_bid']
            if side not in ('BID','ASK') or not all(isfinite(x) and x>0 for x in (p,v,p*v)):
                raise ValueError('Invalid tick')
            if start*1000<=t<end*1000:
                rows.append({'seq':seq,'t':t,'price':p,'volume':v,'side':side})
    covered=last is not None and last<start*1000 or len(pages[-1])<COUNT
    return rows,covered

def reconcile(rows,bars,start,end):
    if set(bars)!=set(range(start,end,STEP)):return False
    for t in range(start,end,STEP):
        b=bars[t];group=[r for r in rows if t*1000<=r['t']<(t+STEP)*1000]
        if not group or b.q is None:return False
        if not (isclose(fsum(r['volume'] for r in group),b.v,rel_tol=1e-12,abs_tol=1e-8)
                and isclose(fsum(r['price']*r['volume'] for r in group),b.q,rel_tol=1e-12,abs_tol=1e-7)
                and isclose(max(r['price'] for r in group),b.h,rel_tol=1e-12)
                and isclose(min(r['price'] for r in group),b.l,rel_tol=1e-12)):
            return False
        # Millisecond ties cannot prove exact ordering: require open/close
        # among trades at the oldest/newest timestamp, without inventing order.
        for stamp,price in ((min(r['t'] for r in group),b.o),(max(r['t'] for r in group),b.c)):
            if not any(r['t']==stamp and isclose(r['price'],price,rel_tol=1e-12) for r in group):
                return False
    return True

def window(rows,start,end):
    group=[r for r in rows if start*1000<=r['t']<end*1000]
    buy=fsum(r['price']*r['volume'] for r in group if r['side']=='BID')
    sell=fsum(r['price']*r['volume'] for r in group if r['side']=='ASK')
    return {'count':len(group),'buy_krw':buy,'sell_krw':sell,'turnover_krw':buy+sell,
            'buy_share':buy/(buy+sell) if buy+sell else None,'cvd_krw':buy-sell,
            'largest_buy_krw':max((r['price']*r['volume'] for r in group if r['side']=='BID'),default=0)}

def trade_metrics(rows,end):
    out={}
    for minutes in (1,3,5):
        n=minutes*60
        recent=window(rows,end-n,end);prior=window(rows,end-2*n,end-n)
        out[str(minutes)]={'recent':recent,'prior':prior,
            'buy_acceleration':recent['buy_krw']/prior['buy_krw'] if prior['buy_krw']>0 else None,
            'turnover_acceleration':recent['turnover_krw']/prior['turnover_krw'] if prior['turnover_krw']>0 else None}
    return out

def collect_trades(client,market,end):
    start=end-600
    a=datetime.fromtimestamp(start,timezone.utc);b=datetime.fromtimestamp(end,timezone.utc)
    if a.date()!=b.date():return {'status':'utc_day_boundary_unsupported'}
    candles=client.get('/candles/minutes/5',market=market,count=2,to=iso(end))
    bars=normalize('upbit',candles,start,end,market)
    if len(bars)!=2:return {'status':'parent_missing','candles':candles}
    params={'market':market,'count':COUNT,'to':b.strftime('%H:%M:%S')}
    days=(datetime.now(timezone.utc).date()-a.date()).days
    if not 0<=days<=7:return {'status':'outside_retention'}
    if days:params['days_ago']=days
    pages=[]
    for _ in range(PAGES):
        raw=client.get('/trades/ticks',**params)
        pages.append(raw)
        if not isinstance(raw,list):raise ValueError('Invalid tick response')
        if len(raw)<COUNT or raw[-1]['timestamp']<start*1000:break
        params['cursor']=str(raw[-1]['sequential_id'])
    received=time.time()
    rows,covered=normalize_ticks(pages,market,start,end,received)
    result={'status':'page_budget_or_boundary_unknown','cutoff_utc':iso(end),'received_at_utc':iso(received),
            'candles':candles,'pages':pages,'observed_trades':len(rows)}
    if not covered:return result
    if not reconcile(rows,bars,start,end):
        result['status']='reconciliation_failed';return result
    result.update(status='verified',metrics=trade_metrics(rows,end))
    return result

def book(raw,market,received):
    if not isinstance(raw,list) or len(raw)!=1 or raw[0]['market']!=market:
        raise ValueError('Invalid orderbook identity')
    r=raw[0];t=r['timestamp']
    if type(t) is not int or not 0<=received-t/1000<=10:raise ValueError('Stale or future book')
    levels=r['orderbook_units']
    if not isinstance(levels,list) or len(levels)<5:raise ValueError('Insufficient depth')
    asks=[];bids=[]
    for u in levels:
        ap,az,bp,bz=map(float,(u['ask_price'],u['ask_size'],u['bid_price'],u['bid_size']))
        if not all(isfinite(x) and x>0 for x in (ap,az,bp,bz)):raise ValueError('Invalid level')
        asks.append((ap,az));bids.append((bp,bz))
    if asks[0][0]<=bids[0][0] or any(x[0]>=y[0] for x,y in zip(asks,asks[1:])) or any(x[0]<=y[0] for x,y in zip(bids,bids[1:])):
        raise ValueError('Crossed or unsorted book')
    ask=fsum(p*q for p,q in asks[:5]);bid=fsum(p*q for p,q in bids[:5])
    mid=(asks[0][0]+bids[0][0])/2
    return {'timestamp_ms':t,'received_at':received,'spread_bps':(asks[0][0]-bids[0][0])/mid*1e4,
            'top5_ask_krw':ask,'top5_bid_krw':bid,'imbalance':(bid-ask)/(bid+ask),
            'best_ask':asks[0][0],'best_bid':bids[0][0]}

def book_change(samples):
    if len(samples)!=BOOK_SAMPLES:return None
    if any(a['timestamp_ms']>=b['timestamp_ms'] for a,b in zip(samples,samples[1:])):return None
    a,b=samples[0],samples[-1];dt=(b['timestamp_ms']-a['timestamp_ms'])/1000
    if not 2<=dt<=20:return None
    return {'elapsed_seconds':dt,'top5_ask_change':b['top5_ask_krw']/a['top5_ask_krw']-1,
            'top5_bid_change':b['top5_bid_krw']/a['top5_bid_krw']-1,
            'imbalance_change':b['imbalance']-a['imbalance'],
            'spread_bps_change':b['spread_bps']-a['spread_bps']}

def collect_books(client,market):
    samples=[];raws=[]
    for i in range(BOOK_SAMPLES):
        raw=client.get('/orderbook',markets=market);received=time.time()
        raws.append({'raw':raw,'received_at':received})
        samples.append(book(raw,market,received))
        if i+1<BOOK_SAMPLES:time.sleep(2)
    change=book_change(samples)
    return {'status':'observed' if change is not None else 'insufficient_distinct_snapshots',
            'samples':samples,'raw_samples':raws,'change':change}

def collect():
    client=Client();end=(int(time.time())-60)//STEP*STEP;rows={}
    for m in MARKETS:
        row={}
        for key,fn in (('trades',lambda:collect_trades(client,m,end)),('book',lambda:collect_books(client,m))):
            if client.halted is not None:row[key]={'status':'venue_halted'};continue
            try:row[key]=fn()
            except HTTPError as e:row[key]={'status':'http_error','http_status':e.code}
            except (OSError,ValueError,TypeError,KeyError,IndexError):row[key]={'status':'unavailable'}
        rows[m]=row
    return {'mode':'microstructure_diagnostic_research_only','cutoff_utc':iso(end),'rows':rows,
            'requests':client.calls,'budget':MAX_CALLS,'halted':client.halted,'promotion_allowed':False,
            'limitations':['Fixed diagnostic cohort, not a candidate selection or prospective prediction.',
                           'Trade metrics require complete bounded tick pagination and two independently observed 5m candles.',
                           'BID/ASK denotes exchange-reported aggressor side; not wallet identity.',
                           'Top-five book depth changes can reflect price movement, execution, cancellations or new orders; no cause attribution.',
                           'REST samples do not reconstruct intervening events or simultaneous cross-market state.',
                           'No live score change, execution or predictive performance claim.']}

def main():
    root=Path('microstructure-output');root.mkdir(exist_ok=False)
    report=collect();(root/'snapshot.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    compact={m:{k:{n:v for n,v in r.items() if n not in ('candles','pages','raw_samples')} for k,r in row.items()} for m,row in report['rows'].items()}
    print('MICROSTRUCTURE '+json.dumps({**report,'rows':compact},allow_nan=False),flush=True)
    if not any(r['trades']['status']=='verified' for r in report['rows'].values()) or not any(r['book']['status']=='observed' for r in report['rows'].values()):
        raise RuntimeError('No verified trade or observed book coverage')
if __name__=='__main__':main()
