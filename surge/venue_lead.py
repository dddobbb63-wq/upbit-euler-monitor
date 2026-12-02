"""Seven-day bounded historical lead/lag diagnostics, not a live receipt."""
from collections import Counter
from math import sqrt
from statistics import mean
from pathlib import Path
import json
import time
from urllib.error import HTTPError
from dataclasses import asdict
from surge.cross_venue import ASSETS,BASE,STEP,fetch,features,iso
from surge.venue_volume import evaluate as evaluate_volume

DAYS=7
CHUNK=180*STEP
LAGS=(-3,-2,-1,0,1,2,3)
MAX_REQUESTS=416

def pearson(xs,ys):
    if len(xs)<30:return None
    a,b=mean(xs),mean(ys)
    xx=sum((x-a)**2 for x in xs);yy=sum((y-b)**2 for y in ys)
    if not xx or not yy:return None
    return sum((x-a)*(y-b) for x,y in zip(xs,ys))/sqrt(xx*yy)

def ret(bars,t):
    b=bars.get(t)
    return b.c/b.o-1 if b else None

def compare(up,external,start,end):
    # Use the identical observations for all lags, including zero and reverse.
    # No interpolation, no close-to-close return across missing slots.
    support=[]
    for t in range(start+3*STEP,end-3*STEP,STEP):
        x=ret(external,t)
        ys=[ret(up,t+k*STEP) for k in LAGS]
        if x is not None and all(y is not None for y in ys):
            support.append((t,x,ys))
    result={}
    for name,a,b in [('first_five_days',start,start+5*86400),('last_two_days',start+5*86400,end)]:
        # Both endpoints of every lag must be inside the same split.
        rows=[r for r in support if a+3*STEP<=r[0]<b-3*STEP]
        xs=[r[1] for r in rows]
        result[name]={'common_pairs':len(rows),'expected_slots':max(0,(b-a)//STEP-6),
                      'correlations':{str(k):pearson(xs,[r[2][i] for r in rows]) for i,k in enumerate(LAGS)}}
    return result

def collect(assets,start,end):
    data={};errors={};halted={};attempts=0
    for asset in assets:
        data[asset]={}
        for venue in BASE:
            bars={};issues=[]
            for a in range(start,end,CHUNK):
                if venue in halted:
                    issues.append('venue_halted');break
                if attempts>=MAX_REQUESTS:raise RuntimeError('Request budget exceeded')
                b=min(end,a+CHUNK);attempts+=1
                try:
                    page=fetch(venue,asset,a,b)
                    if set(page)&set(bars):raise ValueError('Overlapping page')
                    bars.update(page)
                except HTTPError as e:
                    issues.append(f'{iso(a)}:HTTP {e.code}')
                    if e.code in (403,418,429,451):halted[venue]=e.code
                except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
                    issues.append(f'{iso(a)}:{str(e)[:120]}')
                time.sleep(.25)
            data[asset][venue]=bars
            if issues:errors[asset+':'+venue]=issues
            print('VENUE_HISTORY '+json.dumps({'asset':asset,'venue':venue,'observed':len(bars),
                'expected':(end-start)//STEP,'errors':len(issues),'attempts':attempts}),flush=True)
    return data,errors,halted,attempts

def main():
    root=Path('venue-lead-output');root.mkdir(exist_ok=False)
    end=(int(time.time())-60)//STEP*STEP;start=end-DAYS*86400
    data,errors,halted,attempts=collect(ASSETS,start,end)
    report={'mode':'retrospective_cross_venue_diagnostic_only','start_utc':iso(start),'end_utc':iso(end),
            'attempts':attempts,'errors':errors,'halted':halted,'rows':{},
            'promotion_allowed':False,
            'limitations':['Positive lag means external return precedes Upbit return by the indicated number of 5m slots.',
                           'Common support within each split; no missing candle interpolation.',
                           'Historical exchange candles lack original receipt timestamps; not real-time predictive evidence.',
                           'Correlation is not causality or incremental forecast accuracy; no significance or optimization claims.',
                           'Eight explicitly mapped liquid assets are not the full altcoin universe.',
                           'Returns in different quote currencies retain FX/stablecoin effects.']}
    for asset,venues in data.items():
        report['rows'][asset]={v:compare(venues['upbit'],bars,start,end) for v,bars in venues.items() if v!='upbit'}
        print('VENUE_LEAD '+json.dumps({'asset':asset,'comparison':report['rows'][asset]},allow_nan=False),flush=True)
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False))
    (root/'candles.json').write_text(json.dumps({a:{v:[asdict(bars[t]) for t in sorted(bars)] for v,bars in vs.items()} for a,vs in data.items()},allow_nan=False))
    volume=evaluate_volume(data,start,end)
    (root/'volume-comparison.json').write_text(json.dumps(volume,allow_nan=False),encoding='utf-8')
    for name,row in volume['splits'].items():
        print('VENUE_VOLUME '+json.dumps({'split':name,**row},allow_nan=False),flush=True)
    print('VENUE_LEAD_SUMMARY '+json.dumps({'attempts':attempts,'errors':len(errors),'halted':halted,
      'pairs_with_30_plus':sum(r['last_two_days']['common_pairs']>=30 for vs in report['rows'].values() for r in vs.values())}),flush=True)
    if not any(r['last_two_days']['common_pairs']>=30 for vs in report['rows'].values() for r in vs.values()):
        raise RuntimeError('No sufficient common-support comparison')

if __name__=='__main__':main()
