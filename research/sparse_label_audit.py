"""Audit sparse outcome paths, preserving original full-grid labels separately.
No synthetic prices, no changed selection, no execution claim.
"""
from collections import Counter,defaultdict
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import mean
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.label_quality import reconcile
from surge.native15_replay import covered
from surge.prebreakout_replay import restore_input,END
from surge.second_leg_replay import STEP,HOUR,HORIZON,DELAY,TARGET,label,stats
from surge.evaluation_core import next_open,net_return
from surge.shadow_auto_eval import api,download,members
from surge.research_audit import compare
from surge.market import utc
from research.sparse_event_replay import DAYS,MODELS,parent_matches,evaluate_market

RUN=47281815631
ARTIFACT=15815946816
HEAD='f51e3d7e2bef98c6a479ac99e7368cc4d50bc04d'
DIGEST='529a4b77ff418048aa00881cc001409aeb117bc5e1a872c024fb4b9d25441ad1'

def restore_previous(repo):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{RUN}')
    if (run['id']!=RUN or run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v10-9-sparse-event-replay'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/sparse-event-replay.yml'):
        raise ValueError('Unexpected source run')
    _,z=download(repo,{'id':ARTIFACT,'name':'sparse-observed-bar-research'},run,rid,4*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Prior digest mismatch')
    return json.loads(members(z,{'summary.json':4*1024*1024})['summary.json'])

def verified_hours(raw,parents,good):
    return {h for h in good if parent_matches(parents.get(h),
            [raw[k] for k in range(h,h+HOUR,STEP) if k in raw])}

def observed_outcome(raw,hours,publication):
    entry=next_open(publication,STEP);end=publication+HORIZON
    if entry>=end or end%STEP:raise ValueError('Invalid outcome horizon')
    required=range(entry//HOUR*HOUR,((end-1)//HOUR+1)*HOUR,HOUR)
    # Entire containing hours are used retrospectively for validation only.
    if any(h not in hours for h in required):return {'status':'unreconciled_hour','positive':None,'net_return':None}
    first=raw.get(entry)
    if first is None:return {'status':'entry_missing','positive':None,'net_return':None}
    price=first.open;threshold=price*(1+TARGET)
    path=[raw[t] for t in range(entry,end,STEP) if t in raw]
    for b in path:
        if b.high>=threshold:
            return {'status':'hit','positive':True,'net_return':net_return(price,threshold),
                    'entry':entry,'exit':b.t+STEP}
    final=raw.get(end-STEP)
    if final is None:return {'status':'no_hit_exit_missing','positive':False,'net_return':None,'entry':entry}
    return {'status':'no_hit','positive':False,'net_return':net_return(price,final.close),'entry':entry,'exit':end}

def summarize(rows):
    n=len(rows);p=sum(x['positive'] is True for x in rows);neg=sum(x['positive'] is False for x in rows)
    returns=[x['net_return'] for x in rows if x['net_return'] is not None]
    return {'selected':n,'positive':p,'negative':neg,'unknown':n-p-neg,
            'event_coverage':(p+neg)/n if n else None,'known_precision':p/(p+neg) if p+neg else None,
            'precision_bounds':[p/n,(n-neg)/n] if n else None,
            'return_coverage':len(returns)/n if n else None,'mean_modeled_return':mean(returns) if returns else None,
            'statuses':dict(Counter(x['status'] for x in rows))}

def evaluate(archive,markets,start,end,prior):
    splits={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        all_old=defaultdict(list);all_new=defaultdict(list);all_recovered=defaultdict(list);counts=Counter()
        for m in markets:
            labels,good,_=reconcile(archive,m,'h1','m5',a,b)
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            parents=covered(archive.bars(m,'h1',a,b),archive.ranges(m,'h1'),HOUR)
            hours=verified_hours(raw,parents,good);trace={}
            _,old,_=evaluate_market(raw,parents,good,labels,a,b,trace)
            for k in MODELS:
                all_old[k].extend(old[k])
                if len(trace[k])!=len(old[k]):raise ValueError('Selection mismatch')
                for t,o in zip(trace[k],old[k]):
                    new=observed_outcome(raw,hours,t+DELAY)
                    all_new[k].append(new)
                    if o is None and new['positive'] is not None:
                        all_recovered[k].append(new);counts[k+'_recovered']+=1
                    elif o is not None:
                        if new['positive'] is None:counts[k+'_strict_known_new_unknown']+=1
                        else:
                            if new['positive']!=o['positive']:raise ValueError('Known label disagreement')
                            if new['net_return'] is None:raise ValueError('Known return lost')
                            compare(new['net_return'],o['net_return'])
                            counts[k+'_known_parity']+=1
        old_stats={k:stats(all_old[k]) for k in MODELS}
        compare(prior['splits'][name]['strategies'],old_stats)
        row={'original':old_stats,'reconciled_observed':{k:summarize(all_new[k]) for k in MODELS},
             'recovered_original_unknown':{k:summarize(all_recovered[k]) for k in MODELS},
             'parity_counts':dict(counts),'original_selection_stats_parity':True}
        splits[name]=row
        print('SPARSE_LABEL_AUDIT '+json.dumps({'split':name,**row},allow_nan=False),flush=True)
    return splits

def main():
    root=Path('sparse-label-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as d:
        path=Path(d)/'source.sqlite3';markets,source=restore_input(repo,path);prior=restore_previous(repo)
        if prior['markets']!=markets or prior['source']!=source:raise ValueError('Source mismatch')
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid database')
            splits=evaluate(Archive(db),markets,start,end,prior)
    report={'mode':'sparse_label_diagnostic_research_only','source':source,'splits':splits,
            'promotion_allowed':False,'logical_market_requests':0,
            'limitations':['Original strict labels retained, not overwritten.',
              'All containing hourly parents and archive coverage must reconcile retrospectively, including partial edge hours.',
              'Exact next-open entry required. No observed entry means unknown, not a delayed fill.',
              'No target hit with absent terminal bar is a known price event miss but unknown modeled exit return.',
              'Observed high target touch does not prove fill or executable liquidity.',
              'No expanded event recall denominator, independent validation or live score changes.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
