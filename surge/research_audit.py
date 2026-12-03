"""Recompute two authenticated frozen research baselines; never fetch new market/RPC data."""
from contextlib import closing
from hashlib import sha256
from math import isclose,isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from surge.shadow_auto_eval import api,download,members
from surge.archive import read_only
from surge.event_dataset import Archive
from surge.market import utc
from surge import prebreakout_replay as domestic
from surge import venue_fusion_replay as venue
from surge.venue_fusion import evaluate as evaluate_venue

BASELINES={
 'domestic':{'run':46868969924,'artifact':15598370573,'name':'prebreakout-research',
             'head':'07b9f808bfb67406bbe7fdd6d291158126d2e059','branch':'research/v9-7-6-prebreakout',
             'workflow':'.github/workflows/prebreakout-replay.yml',
             'sha256':'166a5c62a27ac47efce27829241449804a1b2c2da33e32b031c53fbd443f3e74'},
 'venue':{'run':46875817400,'artifact':15600925390,'name':'venue-fusion-research',
          'head':'d70504442e9f78e37b50addb7664e2a0e1062173','branch':'research/v9-8-4-venue-fusion',
          'workflow':'.github/workflows/venue-fusion.yml',
          'sha256':'2b52a99a785d2b124bd4e7137db8d2390727e67bb597c01c4f229bb459230388'}}
def baseline(repo,key):
    ref=BASELINES[key]
    rid=api(f'repos/{repo}')['id']
    run=api(f"repos/{repo}/actions/runs/{ref['run']}")
    if (run['id']!=ref['run'] or run['conclusion']!='success' or run['event']!='pull_request'
        or run['head_sha']!=ref['head'] or run['head_branch']!=ref['branch']
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!=ref['workflow']):
        raise ValueError('Unexpected baseline provenance: '+key)
    _,z=download(repo,{'id':ref['artifact'],'name':ref['name']},run,rid,2*1024*1024)
    if sha256(z).hexdigest()!=ref['sha256']:raise ValueError('Baseline digest mismatch')
    report=json.loads(members(z,{'summary.json':2*1024*1024})['summary.json'])
    if report.get('promotion_allowed') is not False:raise ValueError('Unexpected baseline promotion state')
    return report

def compare(expected,actual,path='$'):
    """All keys and scalar types must agree; only floating rounding has tolerance."""
    if type(expected) is not type(actual):raise ValueError(path+': type mismatch')
    if isinstance(expected,dict):
        if set(expected)!=set(actual):raise ValueError(path+': key mismatch')
        return sum(compare(expected[k],actual[k],path+'.'+k) for k in sorted(expected))
    if isinstance(expected,list):
        if len(expected)!=len(actual):raise ValueError(path+': length mismatch')
        return sum(compare(a,b,path+'['+str(i)+']') for i,(a,b) in enumerate(zip(expected,actual)))
    if type(expected) is float:
        if not isfinite(expected) or not isfinite(actual) or not isclose(expected,actual,rel_tol=1e-12,abs_tol=1e-12):
            raise ValueError(path+': numeric mismatch')
    elif expected!=actual:raise ValueError(path+': value mismatch')
    return 1

def main():
    root=Path('research-audit-output');root.mkdir(exist_ok=False)
    repo=os.environ['GITHUB_REPOSITORY']
    results={}
    expected=baseline(repo,'domestic')
    with TemporaryDirectory() as d:
        path=Path(d)/'frozen.sqlite3'
        markets,source=domestic.restore_input(repo,path)
        compare(expected['input'],source)
        compare(expected['markets'],markets)
        with closing(read_only(path)) as db:
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('Invalid frozen database')
            actual=domestic.evaluate(Archive(db),markets,int(utc(domestic.START).timestamp()),int(utc(domestic.END).timestamp()))
    results['domestic']={'compared_scalar_fields':compare(expected['splits'],actual),'matched':True,'splits':list(actual)}
    print('RESEARCH_AUDIT '+json.dumps({'research':'domestic',**results['domestic']}),flush=True)
    expected=baseline(repo,'venue')
    data,start,end=venue.restore(repo)
    compare(expected['source'],{'artifact_id':venue.ARTIFACT_ID,'sha256':venue.DIGEST,'start':start,'end':end})
    actual=evaluate_venue(data,start,end)
    results['venue']={'compared_scalar_fields':compare(expected['splits'],actual['splits']),'matched':True,'splits':list(actual['splits'])}
    print('RESEARCH_AUDIT '+json.dumps({'research':'venue',**results['venue']}),flush=True)
    report={'mode':'frozen_reproducibility_audit_only','results':results,'baselines':BASELINES,
            'promotion_allowed':False,'limitations':['Reproduction of two previously seen research baselines, not independent validation.',
            'No integrated historical onchain receipt series or market-wide live validation.',
            'Retained artifact expiration or provenance mismatch fails closed; no replacement data.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')

if __name__=='__main__':main()
