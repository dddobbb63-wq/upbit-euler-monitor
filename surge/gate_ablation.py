"""Fixed one-gate ablations on already reviewed data; no production changes."""
from collections import Counter,defaultdict
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.prebreakout import features,flags,LOOKBACK
from surge.prebreakout_replay import restore_input,END
from surge.native15_replay import covered,DAYS
from surge.native15_miss_audit import restore_parent
from surge.second_leg_replay import STEP,HORIZON,DELAY,verified,label,stats
from surge.continuation_events import event_grid,summarize_events
from surge.research_audit import compare
from surge.market import utc,iso

# Only shape/confirmation gates can be ablated. Absolute liquidity,
# recent/hour price limits and proximity to the previous high stay fixed.
REMOVABLE=('up_closes','close_location','base_range','base_return','relative_turnover')
MODELS=('baseline',)+tuple('without_'+k for k in REMOVABLE)

def gates(f):
    return {'turnover':f['turnover']>=1e6,
            'recent_return':0<=f['recent_return']<=.025,
            'hour_return':-.03<=f['hour_return']<=.035,
            'close_vs_base_high':-.025<=f['close_vs_base_high']<=.015,
            'up_closes':f['up_closes']>=2,
            'close_location':f['close_location']>=.6,
            'base_range':f['base_range']<=.045,
            'base_return':abs(f['base_return'])<=.025,
            'relative_turnover':f['relative_turnover']>=1.5}

def decisions_for(f):
    if f is None:return dict.fromkeys(MODELS,False),()
    failed=tuple(k for k,v in gates(f).items() if not v)
    active={'baseline':not failed}
    for k in REMOVABLE:active['without_'+k]=not any(x!=k for x in failed)
    if active['baseline']!=flags(f)['compression']:raise ValueError('Gate parity failure')
    return active,failed

def evaluate_market(raw,labels,a,b):
    grid=range(a+LOOKBACK*STEP,b-HORIZON-DELAY+1,STEP)
    counts=Counter();failures={k:Counter() for k in ('positive','negative','unknown')}
    sole={k:Counter() for k in failures};combos={k:Counter() for k in failures}
    outcomes=defaultdict(list);selected={k:[] for k in MODELS};allowed=dict.fromkeys(MODELS,a)
    for t in grid:
        seq=[raw.get(k) for k in range(t-LOOKBACK*STEP,t,STEP)]
        f=features(seq,t) if all(x is not None for x in seq) else None
        counts['grid']+=1
        if f is None:continue
        counts['ready']+=1
        active,failed=decisions_for(f)
        o=label(labels,t+DELAY)
        status='unknown' if o is None else 'positive' if o['positive'] else 'negative'
        counts['ready_'+status]+=1
        failures[status].update(failed)
        if len(failed)==1:sole[status].update(failed)
        if failed:combos[status]['+'.join(failed)]+=1
        for k,yes in active.items():
            if not yes:continue
            counts[k+'_raw']+=1
            if t<allowed[k]:continue
            allowed[k]=t+DELAY+HORIZON
            selected[k].append(t);outcomes[k].append(o)
    return counts,failures,sole,combos,outcomes,event_grid(labels,grid,selected)

def evaluate(archive,markets,start,end,prior):
    result={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        counts=Counter();outcomes=defaultdict(list);events=[]
        allfails={k:Counter() for k in ('positive','negative','unknown')}
        allsole={k:Counter() for k in allfails};allcombos={k:Counter() for k in allfails}
        for m in markets:
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            labels,_,_=verified(archive,m,a,b)
            c,f,s,co,o,e=evaluate_market(raw,labels,a,b)
            counts.update(c);events.append(e)
            for k in MODELS:outcomes[k].extend(o[k])
            for k in allfails:
                allfails[k].update(f[k]);allsole[k].update(s[k]);allcombos[k].update(co[k])
        strategies={k:stats(outcomes[k]) for k in MODELS}
        event=summarize_events(events,MODELS)
        old=prior['splits'][name]
        compare(old['strategies']['strict5_all'],strategies['baseline'])
        compare(old['event_comparison']['strategies']['strict5_all'],event['strategies']['baseline'])
        if old['event_comparison']['known_events']!=event['known_events']:raise ValueError('Event denominator changed')
        if old['coverage']['strict5_ready']!=counts['ready']:raise ValueError('Readiness changed')
        result[name]={'start_utc':iso(a),'end_utc':iso(b),'coverage':dict(counts),
                      'failed_gates':{k:dict(v) for k,v in allfails.items()},
                      'sole_failed_gates':{k:dict(v) for k,v in allsole.items()},
                      'top_failure_combinations':{k:v.most_common(20) for k,v in allcombos.items()},
                      'strategies':strategies,'event_comparison':event,'baseline_parity':True}
        print('GATE_ABLATION '+json.dumps({'split':name,**result[name]},allow_nan=False),flush=True)
    return result

def main():
    root=Path('gate-ablation-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as d:
        path=Path(d)/'source.sqlite3'
        markets,source=restore_input(repo,path);prior=restore_parent(repo,Path(d)/'parent.sqlite3')
        if prior['markets']!=markets or prior['input']!=source:raise ValueError('Source mismatch')
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid archive')
            splits=evaluate(Archive(db),markets,start,end,prior)
    report={'mode':'single_gate_ablation_research_only','input':source,'markets':markets,'splits':splits,
            'promotion_allowed':False,
            'limitations':['Already reviewed 14-day data, exploratory ablations, not independent validation.',
                           'Gate frequencies describe ready windows, not distinct events; multiple failures overlap.',
                           'Each arm removes exactly one shape gate; liquidity and no-chase guards unchanged.',
                           'Each arm has its own chronological cooldown; removal can displace later signals.',
                           'Unknown label paths remain unknown; event recall conditional on observed labels.',
                           'No fitting, automatic winner selection, live changes or additional market requests.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')

if __name__=='__main__':main()
