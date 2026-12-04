"""Replay fixed sparse filters before per-arm cooldown, not post-selection.
Isolated research, same frozen archive; no production score or schedule changes.
"""
from collections import Counter,defaultdict
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.label_quality import reconcile
from surge.native15_replay import covered
from surge.prebreakout_replay import restore_input,END
from surge.close_location_replay import active
from surge.second_leg_replay import STEP,HOUR,HORIZON,DELAY
from surge.shadow_auto_eval import api,download,members
from surge.research_audit import compare
from surge.market import utc
from research.sparse_event_replay import DAYS,sparse_features
from research.sparse_label_audit import verified_hours,observed_outcome,summarize
from research.sparse_selectivity import describe,screens,ARMS

RUN=47284105755
ARTIFACT=15815834760
HEAD='af79478a43c38090990c9d98947eacc9612efa3f'
DIGEST='bc1e8c2755315840c52bfa9b2c6a7d008fad5664bba6c7008034c3e888c592a1'
MODELS=('original','persistence','joint')

def restore_prior(repo):
    rid=api(f'repos/{repo}')['id'];run=api(f'repos/{repo}/actions/runs/{RUN}')
    if (run['id']!=RUN or run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v10-9-2-sparse-selectivity'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/sparse-selectivity.yml'):
        raise ValueError('Unexpected prior run')
    _,z=download(repo,{'id':ARTIFACT,'name':'sparse-selectivity-research'},run,rid,4*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Prior digest mismatch')
    return json.loads(members(z,{'summary.json':4*1024*1024})['summary.json'])

def select(rows,a):
    """All inputs are fixed gate-passing sparse windows in causal order."""
    selected={k:[] for k in MODELS};allowed=dict.fromkeys(MODELS,a)
    last=None
    for t,flags in rows:
        if type(t) is not int or t%HOUR or t<a or last is not None and t<=last:
            raise ValueError('Invalid chronological grid')
        if set(flags)!=set(ARMS) or flags['original'] is not True or any(type(v) is not bool for v in flags.values()):
            raise ValueError('Invalid screens')
        last=t
        for k in MODELS:
            if flags[k] and t>=allowed[k]:
                selected[k].append(t);allowed[k]=t+DELAY+HORIZON
    return selected

def compare_sets(original,filtered,reselected,outcomes):
    a,b,c=map(set,(original,filtered,reselected))
    if not b<=a:raise ValueError('Postfilter is not subset of baseline')
    def report(keys):return summarize([outcomes[t] for t in sorted(keys)])
    return {'original':report(a),'frozen_postfilter':report(b),'causal_reselection':report(c),
            'shared_with_postfilter':report(b&c),'new_vs_postfilter':report(c-b),
            'displaced_vs_postfilter':report(b-c),'added_vs_original':report(c-a),
            'removed_vs_original':report(a-c)}

def evaluate(archive,markets,start,end,prior):
    out={}
    for name,a,b in [('first_seven_days',start,start+7*86400),('last_seven_days',start+7*86400,end)]:
        counts=Counter();groups={k:defaultdict(list) for k in MODELS[1:]}
        original_rows=[];per_market={}
        for m in markets:
            _,good,_=reconcile(archive,m,'h1','m5',a,b)
            raw=covered(archive.bars(m,'m5',a,b),archive.ranges(m,'m5'),STEP)
            parents=covered(archive.bars(m,'h1',a,b),archive.ranges(m,'h1'),HOUR)
            hours=verified_hours(raw,parents,good);rows=[];fmap={}
            for t in range(a+2*HOUR,b-HORIZON-DELAY+1,HOUR):
                state,f=sparse_features(raw,parents,good,t)
                if state!='sparse_ready' or not active(f)['close_040']:continue
                flags=screens(describe(raw,parents,good,t));rows.append((t,flags));fmap[t]=flags
            selected=select(rows,a)
            counts['raw_sparse_windows']+=len(rows)
            outcomes={t:observed_outcome(raw,hours,t+DELAY) for t in sorted(set().union(*map(set,selected.values())))}
            original=set(selected['original'])
            original_rows.extend((m,t) for t in original)
            per_market[m]={}
            for k in MODELS[1:]:
                post={t for t in original if fmap[t][k]};fresh=set(selected[k])
                sets={'original':original,'frozen_postfilter':post,'causal_reselection':fresh,
                      'shared_with_postfilter':post&fresh,'new_vs_postfilter':fresh-post,
                      'displaced_vs_postfilter':post-fresh,'added_vs_original':fresh-original,
                      'removed_vs_original':original-fresh}
                for g,ts in sets.items():groups[k][g].extend(outcomes[t] for t in sorted(ts))
                per_market[m][k]=compare_sets(original,post,fresh,outcomes)
        prev=prior['splits'][name]
        if set(original_rows)!={(r['market'],r['cutoff']) for r in prev['rows']}:
            raise ValueError('Original exact selection mismatch')
        results={k:{g:summarize(v) for g,v in groups[k].items()} for k in MODELS[1:]}
        for k in MODELS[1:]:
            compare(prev['arms']['original']['retained'],results[k]['original'])
            compare(prev['arms'][k]['retained'],results[k]['frozen_postfilter'])
        row={'coverage':dict(counts),'comparison':results,'exact_baseline_and_postfilter_parity':True}
        print('SPARSE_COOLDOWN '+json.dumps({'split':name,**row},allow_nan=False),flush=True)
        out[name]={**row,'markets':per_market}
    return out

def main():
    root=Path('sparse-cooldown-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY'];end=int(utc(END).timestamp());start=end-DAYS*86400
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/'source.sqlite3';markets,source=restore_input(repo,p);prior=restore_prior(repo)
        if source!=prior['source']:raise ValueError('Source mismatch')
        with closing(read_only(p)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid database')
            splits=evaluate(Archive(db),markets,start,end,prior)
    report={'mode':'sparse_causal_reselection_research_only','source':source,'splits':splits,
            'promotion_allowed':False,'logical_market_requests':0,
            'limitations':['Persistence and joint chosen after observing #105 results; exploratory only, not independent holdout.',
              'Same hourly cadence and per-market cooldown, no global capacity or execution constraint.',
              'Prior exact selected timestamps and retained summaries authenticated and reproduced.',
              'Reconciled observed event labels separate from modeled return; no synthetic prices or actual fills.',
              'No market-wide recall, signed buy-flow inference, score change or promotion.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
