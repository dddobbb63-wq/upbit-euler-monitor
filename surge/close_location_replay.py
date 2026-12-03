"""Explore partial relaxation of close-location gate, on already reviewed data."""
from collections import Counter,defaultdict
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.gate_ablation import gates
from surge.prebreakout import features,LOOKBACK
from surge.prebreakout_replay import restore_input,END
from surge.native15_replay import covered,DAYS
from surge.second_leg_replay import STEP,HORIZON,DELAY,verified,label,stats
from surge.continuation_events import event_grid,summarize_events
from surge.research_audit import compare
from surge.shadow_auto_eval import api,download,members
from surge.market import utc

RUN=47006432967
ARTIFACT=15672885795
HEAD='f040ee85a28723ea21f4c2621fe4cdb2afccd81c'
DIGEST='487dcce6e3ed039ca6383c3890b021defab8e5ba279a8aede877255cbfa429a4'
THRESHOLDS={'baseline':.6,'close_050':.5,'close_040':.4,'without_close_location':None}
MODELS=tuple(THRESHOLDS)

def active(f):
    if f is None:return dict.fromkeys(MODELS,False)
    common=all(v for k,v in gates(f).items() if k!='close_location')
    return {k:common and (v is None or f['close_location']>=v) for k,v in THRESHOLDS.items()}

def evaluate_market(raw,labels,a,b):
    grid=range(a+LOOKBACK*STEP,b-HORIZON-DELAY+1,STEP)
    picks={k:[] for k in MODELS};allowed=dict.fromkeys(MODELS,a)
    outcomes={k:{} for k in MODELS};counts=Counter()
    for t in grid:
        seq=[raw.get(i) for i in range(t-LOOKBACK*STEP,t,STEP)]
        f=features(seq,t) if all(x is not None for x in seq) else None
        counts['grid']+=1;counts['ready']+=int(f is not None)
        accepted=active(f)
        o=None;loaded=False
        for k,yes in accepted.items():
            if not yes:continue
            counts[k+'_raw']+=1
            if t<allowed[k]:continue
            allowed[k]=t+DELAY+HORIZON
            if not loaded:o=label(labels,t+DELAY);loaded=True
            picks[k].append(t);outcomes[k][t]=o
    return counts,outcomes,event_grid(labels,grid,picks)

def selection_delta(base,other):
    shared=base.keys()&other.keys()
    added=other.keys()-base.keys();removed=base.keys()-other.keys()
    return {'shared':[base[t] for t in sorted(shared)],
            'added':[other[t] for t in sorted(added)],
            'removed':[base[t] for t in sorted(removed)]}

def restore_prior(repo):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{RUN}')
    if (run['id']!=RUN or run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v10-4-4-gate-ablation'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/gate-ablation.yml'):
        raise ValueError('Unexpected baseline provenance')
    _,z=download(repo,{'id':ARTIFACT,'name':'gate-ablation-research'},run,rid,4*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Frozen baseline digest mismatch')
    return json.loads(members(z,{'summary.json':4*1024*1024})['summary.json'])

def evaluate(archive,markets,start,end,prior):
    splits={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        counts=Counter();outcomes=defaultdict(list);events=[]
        deltas={k:defaultdict(list) for k in MODELS if k!='baseline'}
        for m in markets:
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            labels,_,_=verified(archive,m,a,b)
            c,o,e=evaluate_market(raw,labels,a,b)
            counts.update(c);events.append(e)
            for k in MODELS:outcomes[k].extend(o[k].values())
            for k,d in deltas.items():
                for part,rows in selection_delta(o['baseline'],o[k]).items():d[part].extend(rows)
        strategies={k:stats(outcomes[k]) for k in MODELS}
        event=summarize_events(events,MODELS);old=prior['splits'][name]
        for k in ('baseline','without_close_location'):
            compare(old['strategies'][k],strategies[k])
            compare(old['event_comparison']['strategies'][k],event['strategies'][k])
            compare(old['coverage'][k+'_raw'],counts[k+'_raw'])
        compare(old['coverage']['ready'],counts['ready'])
        compare(old['event_comparison']['known_events'],event['known_events'])
        splits[name]={'coverage':dict(counts),'strategies':strategies,'event_comparison':event,
                      'selection_delta':{k:{part:stats(rows) for part,rows in d.items()} for k,d in deltas.items()},
                      'baseline_parity':True}
        print('CLOSE_LOCATION '+json.dumps({'split':name,**splits[name]},allow_nan=False),flush=True)
    return splits

def main():
    root=Path('close-location-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as d:
        path=Path(d)/'source.sqlite3';markets,source=restore_input(repo,path);prior=restore_prior(repo)
        if prior['markets']!=markets or prior['input']!=source:raise ValueError('Source mismatch')
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid database')
            splits=evaluate(Archive(db),markets,start,end,prior)
    report={'mode':'close_location_sensitivity_research_only','input':source,'markets':markets,
            'thresholds':THRESHOLDS,'splits':splits,'promotion_allowed':False,
            'limitations':['Thresholds chosen after inspecting earlier results; no independent validation.',
                           'Identical protected gates, separate chronological cooldown per arm.',
                           'Added and displaced selections compared at market/decision identity; not paired trades.',
                           'Unknown outcomes remain unknown; observed event recall is conditional.',
                           'No automatic winner selection, execution, live scoring or extra exchange requests.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
