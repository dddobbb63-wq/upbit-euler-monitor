"""One-gate sparse shape ablation on authenticated historical windows.

Never relax reconciliation, liquidity, return limits or price-chase guards.
"""
from collections import Counter,defaultdict
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.label_quality import reconcile
from surge.native15_replay import covered
from surge.prebreakout_replay import restore_input,END
from surge.gate_ablation import gates
from surge.close_location_replay import active
from surge.second_leg_replay import STEP,HOUR,HORIZON,DELAY
from surge.research_audit import compare
from surge.market import utc
from research.sparse_event_replay import DAYS,sparse_features
from research.sparse_label_audit import verified_hours,observed_outcome,summarize
from research.sparse_cooldown import restore_prior

REMOVABLE=('base_range','base_return','up_closes','close_location')
MODELS=('original',)+tuple('without_'+k for k in REMOVABLE)

def decisions(f):
    g=gates(f);g['close_location']=f['close_location']>=.4
    failed=sorted(k for k,v in g.items() if not v)
    result={'original':not failed}
    if result['original']!=active(f)['close_040']:raise ValueError('Baseline gate parity')
    result.update({k:not any(x!=k.removeprefix('without_') for x in failed) for k in MODELS[1:]})
    return result,failed

def select(rows,start):
    chosen={k:[] for k in MODELS};allowed=dict.fromkeys(MODELS,start);last=None
    for t,flags in rows:
        if type(t) is not int or t%HOUR or t<start or (last is not None and t<=last):
            raise ValueError('Invalid grid chronology')
        if set(flags)!=set(MODELS) or any(type(v) is not bool for v in flags.values()):
            raise ValueError('Invalid flags')
        last=t
        for k in MODELS:
            if flags[k] and t>=allowed[k]:
                chosen[k].append(t);allowed[k]=t+DELAY+HORIZON
    return chosen

def delta(original,challenger,outcomes):
    a,b=set(original),set(challenger)
    return {k:[outcomes[t] for t in sorted(ts)] for k,ts in
            {'original':a,'challenger':b,'shared':a&b,'added':b-a,'removed':a-b}.items()}

def evaluate(archive,markets,start,end,prior):
    result={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        coverage=Counter();raw_counts=Counter();base_keys=[]
        groups={k:defaultdict(list) for k in MODELS[1:]}
        failed_positive=Counter();sole_positive=Counter()
        labels_by_state=defaultdict(list)
        for m in markets:
            _,good,_=reconcile(archive,m,'h1','m5',a,b)
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            parents=covered(archive.bars(m,'h1',a,b),archive.ranges(m,'h1'),HOUR)
            hours=verified_hours(raw,parents,good);rows=[];outcomes={}
            for t in range(a+2*HOUR,b-HORIZON-DELAY+1,HOUR):
                state,f=sparse_features(raw,parents,good,t);coverage[state]+=1
                if state!='sparse_ready':continue
                flags,failed=decisions(f);rows.append((t,flags))
                raw_counts.update(k for k,v in flags.items() if v)
                # Grade every sparse-ready opportunity separately from selection;
                # this is a decision-window denominator, not distinct events.
                o=observed_outcome(raw,hours,t+DELAY);outcomes[t]=o
                labels_by_state['sparse_ready'].append(o)
                if o['positive'] is True and failed:
                    failed_positive.update(failed)
                    if len(failed)==1:sole_positive[failed[0]]+=1
            picks=select(rows,a)
            base_keys.extend((m,t) for t in picks['original'])
            for k in MODELS[1:]:
                for group,rr in delta(picks['original'],picks[k],outcomes).items():groups[k][group].extend(rr)
        prev=prior['splits'][name]
        if set(base_keys)!={(r['market'],r['cutoff']) for r in prev['rows']}:
            raise ValueError('Original exact selection mismatch')
        reports={k:{g:summarize(rr) for g,rr in groups[k].items()} for k in MODELS[1:]}
        denom=summarize(labels_by_state['sparse_ready'])
        for k,v in reports.items():
            compare(prev['arms']['original']['retained'],v['original'])
            for g in ('original','challenger'):
                v[g]['known_opportunity_recall']=v[g]['positive']/denom['positive'] if denom['positive'] else None
        row={'coverage':dict(coverage),'raw_signals':dict(raw_counts),'sparse_ready_outcomes':denom,
             'known_positive_failed_gates':dict(failed_positive),'known_positive_sole_gate':dict(sole_positive),
             'comparison':reports,'exact_original_parity':True}
        result[name]=row
        print('SPARSE_GATE_ABLATION '+json.dumps({'split':name,**row},allow_nan=False),flush=True)
    return result

def main():
    root=Path('sparse-gate-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/'source.sqlite3';markets,source=restore_input(repo,p);prior=restore_prior(repo)
        if source!=prior['source']:raise ValueError('Source mismatch')
        with closing(read_only(p)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid archive')
            splits=evaluate(Archive(db),markets,start,end,prior)
    report={'mode':'sparse_shape_gate_ablation_research_only','source':source,'splits':splits,
            'logical_market_requests':0,'promotion_allowed':False,'limitations':[
                'Same already-reviewed final 14 days; not independent evidence.',
                'Remove exactly one shape condition; preserve liquidity, reconciliation, recent/hour return and proximity guards.',
                'Each arm has independent per-market cooldown; added/removed signals can reflect displacement.',
                'Known recall conditional on reconciled sparse-ready market-decision windows, not distinct events or whole market.',
                'Unknown outcomes retained; modeled returns not actual fills; no automatic tuning or promotion.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
