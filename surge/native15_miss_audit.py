"""Attribute observed missed early events, not unknown market-wide events."""
from bisect import bisect_right
from collections import Counter
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive,cluster
from surge.evaluation_core import evaluate_path,next_open
from surge.native15_replay import evaluate_market,covered,STRATEGIES,DAYS,PARENT
from surge.prebreakout_replay import restore_input,END
from surge.second_leg_replay import verified,STEP,HORIZON,DELAY,TARGET
from surge.shadow_auto_eval import api,download
from surge.market import utc

RUN=47002496473
ARTIFACT=15670736695
HEAD='24cd0e89362112629844eb471173445964bf264e'
DIGEST='9bb1d6654f62b4e624dddc56ad7a985c6b73c7d7e85329870ce57b1cb75189a6'
REASONS=('early_captured','cooldown','condition_rejected','unready','no_early_positive_on_grid')

def reason(states):
    for s in ('selected','cooldown','condition_rejected','unready'):
        if s in states:return 'early_captured' if s=='selected' else s
    return 'no_early_positive_on_grid'

def attribute(labels,decisions,trace):
    windows=[];positive=[]
    for t in decisions:
        pub=t+DELAY
        o=evaluate_path(labels,pub,next_open(pub,STEP),pub+HORIZON,STEP,TARGET,missing_policy='full_horizon')
        if o is not None and o.hit:
            windows.append((o.entry,o.exit));positive.append((t,o.entry,o.exit))
    events=cluster(windows);starts=[x[0] for x in events]
    states=[{k:set() for k in STRATEGIES} for _ in events]
    for t,entry,exit in positive:
        i=bisect_right(starts,entry)-1
        if i<0 or not events[i][0]<=entry<exit<=events[i][2]:raise ValueError('Event assignment mismatch')
        if events[i][1]-STEP-(t+DELAY)<=0:continue
        for k in STRATEGIES:
            if t in trace[k]:states[i][k].add(trace[k][t])
    return {k:dict(Counter(reason(x[k]) for x in states)) for k in STRATEGIES}

def restore_parent(repo,path):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{RUN}')
    if (run['id']!=RUN or run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v10-4-2-native15-replay'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/native15-replay.yml'):
        raise ValueError('Unexpected parent source run')
    _,z=download(repo,{'id':ARTIFACT,'name':'native15-historical-comparison'},run,rid,16*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Frozen parent digest mismatch')
    required={'summary.json':2*1024*1024,'native-parents.sqlite3':64*1024*1024}
    optional={'native-parents.sqlite3-wal':0,'native-parents.sqlite3-shm':128*1024}
    with ZipFile(BytesIO(z)) as f:
        names=f.namelist()
        if len(names)!=len(set(names)) or not set(required)<=set(names) or set(names)-set(required)-set(optional):
            raise ValueError('Unexpected frozen members')
        if any(f.getinfo(n).file_size>(required|optional)[n] for n in names):raise ValueError('Oversized or uncheckpointed archive')
        path.write_bytes(f.read('native-parents.sqlite3'))
        return json.loads(f.read('summary.json'))

def main():
    root=Path('native15-miss-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as d:
        frozen=Path(d)/'source.sqlite3';parent=Path(d)/'parent.sqlite3'
        markets,source=restore_input(repo,frozen);prior=restore_parent(repo,parent)
        if prior['markets']!=markets or prior['input']!=source:raise ValueError('Source mismatch')
        report={}
        with closing(read_only(frozen)) as db,closing(read_only(parent)) as pd:
            if any(x.execute('PRAGMA quick_check').fetchone()!=('ok',) for x in (db,pd)):raise ValueError('Invalid database')
            archive=Archive(db);pa=Archive(pd)
            for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
                totals={k:Counter() for k in STRATEGIES};per_market={}
                for m in markets:
                    raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
                    parents=covered(pa.bars(m,'m15',a,b),pa.ranges(m,'m15'),PARENT)
                    labels,_,_=verified(archive,m,a,b);trace={k:{} for k in STRATEGIES}
                    _,_,events=evaluate_market(raw,parents,labels,a,b,trace)
                    out=attribute(labels,range(a+24*STEP,b-HORIZON-DELAY+1,STEP),trace)
                    for k in STRATEGIES:
                        if (sum(out[k].values())!=events['known_events'] or
                            out[k].get('early_captured',0)!=events['strategies'][k]['early_captured_events']):
                            raise ValueError('Attribution parity failure')
                        totals[k].update(out[k])
                    per_market[m]=out
                old=prior['splits'][name]['event_comparison']
                for k in STRATEGIES:
                    if sum(totals[k].values())!=old['known_events'] or totals[k]['early_captured']!=old['strategies'][k]['early_captured_events']:
                        raise ValueError('Frozen event baseline mismatch')
                report[name]={'known_events':old['known_events'],'reasons':{k:{r:totals[k][r] for r in REASONS} for k in STRATEGIES},
                              'markets':per_market,'baseline_parity':True}
                print('NATIVE15_MISS '+json.dumps({'split':name,**{k:v for k,v in report[name].items() if k!='markets'}},allow_nan=False),flush=True)
        (root/'summary.json').write_text(json.dumps({'mode':'observed_event_miss_audit_only','splits':report,
            'parent_artifact':ARTIFACT,'parent_sha256':DIGEST,'input':source,'promotion_allowed':False,
            'limitations':['One exclusive reason per event/model using priority captured, cooldown, condition rejected, unready, no early positive on grid.',
                           'Reasons are descriptive, not causal proof or counterfactual performance.',
                           'Only fully observed positive windows, previously reviewed dates; unknown events excluded.',
                           'No threshold fitting, no new exchange requests, no production changes.']},allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
