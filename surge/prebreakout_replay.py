"""Replay pre-breakout hypotheses against continuation on frozen expanded data."""
from collections import Counter,defaultdict
from contextlib import closing
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.shadow_auto_eval import api,download
from surge.dynamic_replay import START,END,suffix
from surge.dynamic_continuation import dynamic_pattern
from surge.second_leg_replay import verified,label,stats,STEP,HOUR,HORIZON,DELAY
from surge.continuation_events import event_grid,summarize_events
from surge.expanded_replay import select,digest,COUNT,SEED
from surge.market import utc,iso
from surge.prebreakout import features,flags,MODELS

RUN_ID=46839696819
ARTIFACT_ID=15584617179
HEAD='40c607c1d6d1adba0914c44973c684131bb251dd'
DIGEST='d25f514c1b9fd95026c2ff63fad53c94a1a3f2be0b83effe528438aa85ad8a60'
STRATEGIES=('continuation',)+MODELS

def read_frozen_members(z):
    # The source artifact uploaded six files after opening the checkpointed
    # database read-only. Permit only the two specific SQLite sidecars.
    required={'manifest.json':65536,'collection.json':1024*1024,
              'summary.json':2*1024*1024,'research.sqlite3':256*1024*1024}
    optional={'research.sqlite3-wal':0,'research.sqlite3-shm':128*1024}
    with ZipFile(BytesIO(z)) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or not set(required)<=set(names) or set(names)-set(required)-set(optional):
            raise ValueError('Unexpected artifact members: '+repr(names))
        for name in names:
            if archive.getinfo(name).file_size>(required|optional)[name]:
                raise ValueError('Oversized or uncheckpointed artifact member: '+name)
        # A nonempty WAL is rejected; SHM is ephemeral and reconstructed by
        # SQLite. Never extract arbitrary paths or trust sidecars.
        return {name:archive.read(name) for name in required}

def restore_input(repo,destination):
    rid=api(f'repos/{repo}')['id']
    run=api(f'repos/{repo}/actions/runs/{RUN_ID}')
    if (run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v9-7-5-expanded-cohort'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/expanded-replay.yml'):
        raise ValueError('Unexpected expanded replay run')
    _,z=download(repo,{'id':ARTIFACT_ID,'name':'expanded-32-market-research'},run,rid,64*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Frozen digest mismatch')
    raw=read_frozen_members(z)
    m=json.loads(raw['manifest.json'])
    pool,selected=select(m['eligible_pool'])
    if (len(selected)!=COUNT or m['markets']!=selected or m['pool_sha256']!=digest(pool)
        or m['selection_sha256']!=digest(selected) or m['seed']!=SEED
        or m['start_utc']!=START or m['end_utc']!=END):
        raise ValueError('Unexpected frozen selection')
    destination.write_bytes(raw['research.sqlite3'])
    return selected,{'artifact_id':ARTIFACT_ID,'sha256':DIGEST,
                     'database_sha256':sha256(raw['research.sqlite3']).hexdigest()}

def evaluate(archive,markets,start,end):
    bounds=[start,start+(end-start)*3//(5*HOUR)*HOUR,start+(end-start)*4//(5*HOUR)*HOUR,end]
    out={}
    for name,a,b in zip(('development','validation','holdout'),bounds,bounds[1:]):
        results=defaultdict(list);raw=Counter();ready=Counter();events=[];market_counts=defaultdict(Counter)
        for m in markets:
            bars,_,_=verified(archive,m,a,b)
            decisions=range(a+24*STEP,b-HORIZON-DELAY+1,STEP)
            selected={k:[] for k in STRATEGIES};next_allowed={k:a for k in STRATEGIES}
            for t in decisions:
                seq=suffix(bars,t)
                f=features(seq,t)
                ready['grid']+=1
                if f is not None:ready['prebreakout']+=1
                if len(seq)>=12:ready['continuation']+=1
                active=flags(f)
                active['continuation']=len(seq)>=12 and dynamic_pattern(seq,t)['status']=='second_leg_research_watch'
                for k,yes in active.items():
                    if not yes:continue
                    raw[k]+=1
                    if t<next_allowed[k]:continue
                    next_allowed[k]=t+DELAY+HORIZON
                    selected[k].append(t);market_counts[m][k]+=1
                    results[k].append(label(bars,t+DELAY))
            events.append(event_grid(bars,decisions,selected))
        out[name]={'start_utc':iso(a),'end_utc':iso(b),'coverage':dict(ready),
                   'strategies':{k:{'raw_signals':raw[k],**stats(results[k]),
                                   'markets_with_signals':sum(c[k]>0 for c in market_counts.values())}
                                 for k in STRATEGIES},
                   'event_comparison':summarize_events(events,STRATEGIES)}
    return out

def main():
    root=Path('prebreakout-output');root.mkdir(exist_ok=False)
    with TemporaryDirectory() as d:
        path=Path(d)/'frozen.sqlite3'
        markets,provenance=restore_input(os.environ['GITHUB_REPOSITORY'],path)
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid database')
            report={'mode':'retrospective_prebreakout_hypotheses_only','input':provenance,
                    'markets':markets,'splits':evaluate(Archive(db),markets,int(utc(START).timestamp()),int(utc(END).timestamp())),
                    'promotion_allowed':False,
                    'limitations':['Frozen expanded 32-market sample already reviewed; exploratory, not independent validation.',
                                   'Prebreakout requires 24 observed bars, continuation 12; readiness differs.',
                                   'Turnover is unsigned, not verified buy pressure; no trade or orderbook reconstruction.',
                                   'Conditional event recall on fully observed label paths; not all-market recall.',
                                   'Historical reconciliation is retrospective; no actual publication or fills.',
                                   'Fixed thresholds and costs; no fitting, live promotion or orders.']}
        (root/'summary.json').write_text(json.dumps(report,allow_nan=False))
        for name,row in report['splits'].items():
            print('PREBREAKOUT_REPLAY '+json.dumps({'split':name,**row},allow_nan=False),flush=True)

if __name__=='__main__':main()
