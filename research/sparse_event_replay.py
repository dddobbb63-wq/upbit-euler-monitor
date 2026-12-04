"""Hourly aligned sparse observed-bar research on the frozen 32-market archive.

Isolated from surge/ to avoid resetting ongoing fixed-version research cohorts.
No synthetic OHLC, no live scoring, no new market requests.
"""
from collections import Counter,defaultdict
from contextlib import closing
from math import fsum,isclose,isfinite
from statistics import median
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.label_quality import reconcile
from surge.native15_replay import covered
from surge.prebreakout import features
from surge.close_location_replay import active
from surge.prebreakout_replay import restore_input,END
from surge.second_leg_replay import STEP,HOUR,HORIZON,DELAY,label,stats
from surge.continuation_events import event_grid,summarize_events
from surge.market import utc,iso

DAYS=14
MODELS=('strict_hour','sparse_only','strict_plus_sparse')
MIN_BASE_OBSERVED=8

def valid(b):
    return (all(isfinite(x) and x>0 for x in (b.open,b.high,b.low,b.close,b.volume,b.value))
            and b.low<=min(b.open,b.close) and b.high>=max(b.open,b.close))

def parent_matches(parent,children):
    if parent is None or not valid(parent) or parent.t%HOUR:return False
    rows=sorted(children,key=lambda b:b.t)
    if not rows or len({b.t for b in rows})!=len(rows):return False
    if any(not valid(b) or b.t%STEP or not parent.t<=b.t<parent.t+HOUR for b in rows):return False
    pairs=((parent.open,rows[0].open),(parent.close,rows[-1].close),
           (parent.high,max(b.high for b in rows)),(parent.low,min(b.low for b in rows)),
           (parent.volume,fsum(b.volume for b in rows)),(parent.value,fsum(b.value for b in rows)))
    return all(isclose(a,b,rel_tol=1e-10,abs_tol=1e-8) for a,b in pairs)

def sparse_features(raw,parents,good,t):
    if t%HOUR:return 'unaligned',None
    hours=(t-2*HOUR,t-HOUR)
    if any(h not in good or not parent_matches(parents.get(h),[raw[k] for k in range(h,h+HOUR,STEP) if k in raw]) for h in hours):
        return 'unreconciled',None
    seq=[raw[k] for k in range(t-2*HOUR,t,STEP) if k in raw]
    if len(seq)==24:return 'dense',features(seq,t)
    base=[b for b in seq if b.t<t-3*STEP]
    recent=[b for b in seq if b.t>=t-3*STEP]
    hour=[b for b in seq if b.t>=t-HOUR]
    if (len(base)<MIN_BASE_OBSERVED or len(recent)<2 or recent[-1].t!=t-STEP
        or base[0].t>=t-2*HOUR+900 or not hour or hour[0].t>=t-HOUR+900):
        return 'insufficient_observed_support',None
    ref=median(b.value for b in base)
    # Divide by elapsed clock slots, not observed count. An absent slot is
    # never assigned OHLC. Aggregate parity supports absence of material
    # unmatched turnover, not independent proof of every missing trade.
    turnover=fsum(b.value for b in recent)/3
    high=max(b.high for b in base);low=min(b.low for b in base);last=recent[-1]
    f={'base_range':high/low-1,'base_return':base[-1].close/base[0].open-1,
       'recent_return':last.close/recent[0].open-1,'hour_return':last.close/hour[0].open-1,
       'relative_turnover':turnover/ref,'turnover':turnover,'close_vs_base_high':last.close/high-1,
       'up_closes':sum(b.close>b.open for b in recent),
       'close_location':(last.close-last.low)/(last.high-last.low) if last.high>last.low else .5}
    return 'sparse_ready',f

def evaluate_market(raw,parents,good,labels,a,b,trace=None):
    full_grid=range(a+2*HOUR,b-HORIZON-DELAY+1,STEP)
    grid=range(a+2*HOUR,b-HORIZON-DELAY+1,HOUR)
    counts=Counter();selected={k:[] for k in MODELS};out={k:[] for k in MODELS}
    allowed=dict.fromkeys(MODELS,a)
    for t in grid:
        counts['hourly_grid']+=1
        state,f=sparse_features(raw,parents,good,t);counts[state]+=1
        dense=state=='dense' and f is not None
        sparse=state=='sparse_ready' and f is not None
        yes=active(f)['close_040'] if f is not None else False
        decisions={'strict_hour':dense and yes,'sparse_only':sparse and yes,
                   'strict_plus_sparse':(dense or sparse) and yes}
        for k,v in decisions.items():
            if not v:continue
            counts[k+'_raw']+=1
            if t<allowed[k]:continue
            allowed[k]=t+DELAY+HORIZON
            selected[k].append(t);out[k].append(label(labels,t+DELAY))
    if trace is not None:trace.update(selected)
    return counts,out,event_grid(labels,full_grid,selected)

def evaluate(archive,markets,start,end):
    result={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        counts=Counter();out=defaultdict(list);events=[];per_market={}
        for m in markets:
            labels,good,_=reconcile(archive,m,'h1','m5',a,b)
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            parents=covered(archive.bars(m,'h1',a,b),archive.ranges(m,'h1'),HOUR)
            c,o,e=evaluate_market(raw,parents,good,labels,a,b)
            counts.update(c);events.append(e)
            for k in MODELS:out[k].extend(o[k])
            per_market[m]={'coverage':dict(c),'strategies':{k:stats(o[k]) for k in MODELS}}
        row={'coverage':dict(counts),'strategies':{k:stats(out[k]) for k in MODELS},
             'event_comparison':summarize_events(events,MODELS),'markets':per_market}
        result[name]=row
        print('SPARSE_EVENT '+json.dumps({'split':name,**{k:v for k,v in row.items() if k!='markets'}},allow_nan=False),flush=True)
    return result

def main():
    root=Path('sparse-event-output');root.mkdir(exist_ok=False)
    end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as d:
        source=Path(d)/'source.sqlite3'
        markets,provenance=restore_input(os.environ['GITHUB_REPOSITORY'],source)
        with closing(read_only(source)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid archive')
            splits=evaluate(Archive(db),markets,start,end)
    report={'mode':'sparse_observed_bar_research_only','source':provenance,'markets':markets,
            'start_utc':iso(start),'end_utc':iso(end),'splits':splits,'promotion_allowed':False,
            'logical_market_requests':0,'limitations':[
                'Previously reviewed final 14 days; exploratory only.',
                'All arms use same reconciled hourly decision cadence and close_040 gates.',
                'Sparse arm requires two closed hour parents, at least eight base bars and two recent bars, final slot observed.',
                'Recent turnover is per clock slot; base median uses observed bars only. Returns use observed opens, not synthetic prices.',
                'Parent parity cannot prove individual absent slot causes; no signed trade evidence.',
                'Full observed 5m labels only; same five-minute event denominator, unknown outcomes retained.',
                'Independent cooldown per arm; sparse signals may displace later dense signals.',
                'No historical orderbook, actual fills, live ranking or independent validation.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
