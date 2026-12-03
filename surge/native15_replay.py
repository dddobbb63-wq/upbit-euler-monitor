"""Matched 14-day historical native15 research using independently retrieved parent candles."""
from collections import Counter,defaultdict
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.market import Upbit,Store,Blocked,fetch_frame,utc,iso
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.prebreakout_replay import restore_input,END
from surge.prebreakout import features,flags
from surge.native15_research import features15,candidate,PARENT,N
from surge.cross_venue import Bar
from surge.second_leg_replay import verified,label,stats,STEP,HOUR,HORIZON,DELAY
from surge.continuation_events import event_grid,summarize_events

DAYS=14
MAX_CALLS=320
STRATEGIES=('strict5_all','strict5_15m_grid','native15')

class ParentClient(Upbit):
    def __init__(self):
        super().__init__(spacing=.25)
        self.calls=0
    def get(self,path,**params):
        if self.calls>=MAX_CALLS:raise Blocked('Native15 logical request cap')
        self.calls+=1
        return super().get(path,**params)

def covered(bars,ranges,step):
    return {b.t:b for b in bars if any(a<=b.t and b.t+step<=z for a,z in ranges)}

def convert(b):
    return Bar(b.t,b.open,b.high,b.low,b.close,b.volume,b.value)

def evaluate_market(raw,parents,labels,a,b,trace=None):
    # Parent and child archive ranges are checked by the caller. Feature
    # reconciliation uses only closed 15m parents, not later hourly prices.
    children={t:convert(x) for t,x in raw.items()}
    pp={t:convert(x) for t,x in parents.items()}
    decisions=range(a+N*PARENT,b-HORIZON-DELAY+1,STEP)
    selections={k:[] for k in STRATEGIES};next_allowed=dict.fromkeys(STRATEGIES,a)
    results=defaultdict(list);counts=Counter()
    for t in decisions:
        counts['grid']+=1
        seq=[raw.get(k) for k in range(t-24*STEP,t,STEP)]
        f=features(seq,t) if all(x is not None for x in seq) else None
        counts['strict5_ready']+=int(f is not None)
        active={'strict5_all':flags(f)['compression']}
        readiness={'strict5_all':f is not None}
        if t%PARENT==0:
            counts['common_grid']+=1
            subset={k:children[k] for k in range(t-N*PARENT,t,STEP) if k in children}
            nf=features15(pp,subset,t)
            counts['strict5_common_grid_ready']+=int(f is not None)
            counts['native15_ready']+=int(nf is not None)
            counts['both_ready']+=int(nf is not None and f is not None)
            active['strict5_15m_grid']=active['strict5_all']
            active['native15']=candidate(nf)
            readiness.update(strict5_15m_grid=f is not None,native15=nf is not None)
        for k,yes in active.items():
            if trace is not None:
                trace[k][t]=('unready' if not readiness[k] else 'condition_rejected' if not yes else
                             'cooldown' if t<next_allowed[k] else 'selected')
            if not yes:continue
            counts[k+'_raw']+=1
            if t<next_allowed[k]:continue
            next_allowed[k]=t+DELAY+HORIZON
            selections[k].append(t);results[k].append(label(labels,t+DELAY))
    return counts,results,event_grid(labels,decisions,selections)

def evaluate(archive,parent_archive,markets,start,end):
    output={}
    mid=start+7*86400
    for name,a,b in [('first_seven_days',start,mid),('last_seven_days',mid,end)]:
        counts=Counter();results=defaultdict(list);events=[];per_market={}
        for m in markets:
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            parents=covered(parent_archive.bars(m,'m15',a,b),parent_archive.ranges(m,'m15'),PARENT)
            labels,_,_=verified(archive,m,a,b)
            c,r,e=evaluate_market(raw,parents,labels,a,b)
            counts.update(c);events.append(e)
            for k in STRATEGIES:results[k].extend(r[k])
            per_market[m]={'coverage':dict(c),'signals':{k:len(r[k]) for k in STRATEGIES}}
        output[name]={'start_utc':iso(a),'end_utc':iso(b),'coverage':dict(counts),
                      'strategies':{k:stats(results[k]) for k in STRATEGIES},
                      'event_comparison':summarize_events(events,STRATEGIES),'markets':per_market}
    return output

def main():
    root=Path('native15-replay-output');root.mkdir(exist_ok=False)
    end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as tmp:
        frozen=Path(tmp)/'source.sqlite3'
        markets,provenance=restore_input(os.environ['GITHUB_REPOSITORY'],frozen)
        client=ParentClient();parent_path=root/'native-parents.sqlite3'
        store=Store(parent_path);collection={}
        try:
            for m in markets:
                error=None
                try:
                    for bars,span in fetch_frame(client,m,'m15',end,start,store.ranges(m,'m15'),max_pages=10):
                        store.save_page(m,'m15',bars,span)
                except Blocked:raise
                except (OSError,RuntimeError,ValueError,KeyError) as e:error=str(e)[:200]
                collection[m]={'observed':len(store.bars(m,'m15',start,end)),'error':error}
                print('NATIVE15_PARENT '+json.dumps({'market':m,**collection[m],'calls':client.calls}),flush=True)
            store.db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        finally:store.close()
        with closing(read_only(frozen)) as db,closing(read_only(parent_path)) as pd:
            if any(x.execute('PRAGMA quick_check').fetchone()!=('ok',) for x in (db,pd)):
                raise ValueError('Invalid research database')
            splits=evaluate(Archive(db),Archive(pd),markets,start,end)
        report={'mode':'retrospective_native15_comparison_only','input':provenance,'markets':markets,
                'logical_requests':client.calls,'collection':collection,'splits':splits,'promotion_allowed':False,
                'limitations':['Final 14 days of previously reviewed 90-day sample; not independent validation.',
                 'Native15 parents independently requested from Upbit, historical receipt times unavailable.',
                 'Strict5 features use covered raw children; label paths use archived h1-verified full 5m observations.',
                 'Event recall conditional on observable full 5m outcome paths; sparse outcomes remain unknown.',
                 'Same decision delay, horizon, costs and per-strategy cooldown; 15m-grid strict comparator separates cadence.',
                 'No token selection fitting, live score change, actual fills or future publication claims.']}
        (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
        for name,row in splits.items():
            print('NATIVE15_REPLAY '+json.dumps({'split':name,**{k:v for k,v in row.items() if k!='markets'}},allow_nan=False),flush=True)
        if not any(x['coverage'].get('native15_ready',0) for x in splits.values()):
            raise RuntimeError('No usable reconciled historical parent coverage')

if __name__=='__main__':main()
