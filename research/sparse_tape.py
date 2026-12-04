"""Reconciled sparse tape and concentration diagnostic; no live rescue claim."""
from datetime import datetime,timezone
from math import fsum
from pathlib import Path
import json
import os
import time
from urllib.error import HTTPError
from surge.cross_venue import normalize,iso,STEP
from surge.microstructure_research import Client,COUNT,PAGES,normalize_ticks,reconcile,trade_metrics,window
from research.sparse_miss_attribution import source,decisions
from research.sparse_receipts import PINS
from research.sparse_signed_flow import pool,confirmation,MAX_CALLS

def sparse_reconcile(rows,bars,start,end):
    if not bars or not set(bars)<=set(range(start,end,STEP)):return False
    if any(not start*1000<=r['t']<end*1000 for r in rows):return False
    for t in range(start,end,STEP):
        group=[r for r in rows if t*1000<=r['t']<(t+STEP)*1000]
        if t not in bars:
            if group:return False
        elif not reconcile(group,{t:bars[t]},t,t+STEP):return False
    return True

def concentration(rows,end):
    start=end-300
    recent=[r for r in rows if start*1000<=r['t']<end*1000 and r['side']=='BID']
    values=sorted((r['price']*r['volume'] for r in recent),reverse=True)
    total=fsum(values)
    mins=[window(rows,t,t+60) for t in range(start,end,60)]
    if not total:return {'status':'insufficient_buy','largest_share':None,'top3_share':None,'buy_minutes':0,
                         'positive_cvd_minutes':sum(r['cvd_krw']>0 for r in mins),'minute_buy_krw':[r['buy_krw'] for r in mins]}
    largest=values[0]/total;active=sum(r['buy_krw']>0 for r in mins);positive=sum(r['cvd_krw']>0 for r in mins)
    # Fixed diagnostic cutoffs, chosen after seeing IOST; not validated.
    status='concentrated' if largest>.5 else 'distributed' if active>=3 and positive>=3 else 'mixed'
    return {'status':status,'largest_share':largest,'top3_share':fsum(values[:3])/total,
            'buy_minutes':active,'positive_cvd_minutes':positive,'minute_buy_krw':[r['buy_krw'] for r in mins]}

def capture(client,m,end):
    start=end-600
    a=datetime.fromtimestamp(start,timezone.utc);b=datetime.fromtimestamp(end,timezone.utc)
    if a.date()!=b.date():return {'status':'utc_day_boundary_unsupported'}
    days=(datetime.now(timezone.utc).date()-a.date()).days
    if not 0<=days<=7:return {'status':'outside_retention'}
    candles=client.get('/candles/minutes/5',market=m,count=2,to=iso(end))
    params={'market':m,'count':COUNT,'to':b.strftime('%H:%M:%S')}
    if days:params['days_ago']=days
    pages=[]
    for _ in range(PAGES):
        page=client.get('/trades/ticks',**params);pages.append(page)
        if not isinstance(page,list):raise ValueError('Invalid page')
        if len(page)<COUNT or page[-1]['timestamp']<start*1000:break
        params['cursor']=str(page[-1]['sequential_id'])
    return {'status':'received','candles':candles,'pages':pages,'received_at':time.time()}

def verify(record,s,m,t,now):
    if record['status']!='received':return {'status':record['status'],'confirmation':None,'concentration':None}
    received=record['received_at'];start=t-600
    if not t<=received<=now:raise ValueError('Invalid chronology')
    original=normalize('upbit',s['rows'][m]['m5'],start,t,m)
    parents=normalize('upbit',record['candles'],start,t,m)
    if not original or original!=parents:return {'status':'parent_mismatch','confirmation':None,'concentration':None}
    rows,covered=normalize_ticks(record['pages'],m,start,t,received)
    if not covered or not sparse_reconcile(rows,parents,start,t):
        return {'status':'unverified_tape','confirmation':None,'concentration':None}
    metrics=trade_metrics(rows,t);c=concentration(rows,t)
    return {'status':'verified','observed_parent_slots':len(parents),'observed_ticks':len(rows),
            'confirmation':confirmation(metrics),'concentration':c,'metrics':metrics,
            'distribution_confirmation':confirmation(metrics)=='confirmed' and c['status']=='distributed'}

def main():
    root=Path('sparse-tape-output');root.mkdir(exist_ok=False)
    now=time.time();record,s=source(os.environ['GITHUB_REPOSITORY'],PINS[0],now)
    p=record['prediction'];t=p['cutoff'];selected=pool(decisions(s,p));client=Client()
    evidence={};rows={}
    for role in ('control','rescue'):
        for m in selected[role]:
            if client.halted is not None:r={'status':'venue_halted'}
            elif client.calls>=MAX_CALLS-8:r={'status':'budget_not_collected'}
            else:
                try:r=capture(client,m,t)
                except HTTPError as e:r={'status':'http_error','http_status':e.code}
                except (OSError,ValueError,KeyError,TypeError,IndexError):r={'status':'unavailable'}
            evidence[m]=r;rows[m]={'role':role,**verify(r,s,m,t,time.time())}
    if client.calls>MAX_CALLS:raise ValueError('Budget exceeded')
    report={'mode':'sparse_tape_retrospective_research_only','receipt':record['receipt'],'cutoff':t,
            'pool':selected,'rows':rows,'evidence':evidence,'logical_market_requests':client.calls,
            'halted':client.halted,'promotion_allowed':False,'limitations':[
                'Same frozen cohort, tape retrieved after publication; no prospective performance evidence.',
                'Missing five-minute price slot accepted only with matching independent observed parents and complete bounded tape containing no ticks in that slot.',
                'Original two-hour parent reconciliation and sole-gate scope retained.',
                'Trade concentration describes individual executions, not wallets or unique orders.',
                'Distribution screen chosen after observing IOST; no historical fill, causal or live score claim.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('SPARSE_TAPE '+json.dumps({k:v for k,v in report.items() if k!='evidence'},allow_nan=False),flush=True)
if __name__=='__main__':main()
