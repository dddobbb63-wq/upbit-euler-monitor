"""Sample displayed Upbit depth at fixed offsets from the frozen research receipt."""
import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError

from flow_ledger import WORKFLOW,ZIP_MAX,validate_local
from surge.cross_venue import get
from surge.market import utc
from surge.shadow_auto_eval import api,download,members

SCREEN_REVISION='5803b8e208a02b62c2a308c02a47c40e5625355f'
DELAYS=(1,3,5)
REFERENCE_DEADLINE=35_000
LATE_TOLERANCE=10_000
RESTRICTED={403,418,429,451}


def load_screen(path):
    spec=importlib.util.spec_from_file_location('pinned_screen',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def candidates(m):
    if m['status']=='not_ready':
        return []
    values={s for picks in m['rankings'].values() for s in picks}
    if len(values)>3 or any(not re.fullmatch('KRW-[A-Z0-9]+',s) for s in values):
        raise ValueError('Invalid frozen book watch')
    return sorted(values)


def collect_book(m,receipt,screen,*,clock=lambda:time.time_ns()//1_000_000,sleep=time.sleep,getter=get):
    base=int(receipt['published_at']*1000)
    markets=candidates(m)
    halted=None
    calls=0

    def sample(target,window):
        nonlocal halted,calls
        start=clock()
        if start<target:
            sleep((target-start)/1000)
        start=clock()
        if halted is not None:
            return {},'venue_halted',start
        if not target<=start<=target+window:
            return {},'missed_capture_window',start
        try:
            calls+=1
            raw=getter('upbit','/orderbook',markets=','.join(markets),level='0',count=30)
        except HTTPError as exc:
            if exc.code in RESTRICTED:
                halted=exc.code
            return {},'http_'+str(exc.code),clock()
        except (OSError,ValueError):
            return {},'quote_fetch_failed',clock()
        received=clock()
        if received>target+window:
            return {},'missed_capture_window',received
        if (not isinstance(raw,list) or any(not isinstance(b,dict) or b.get('market') not in markets for b in raw)
                or len({b['market'] for b in raw})!=len(raw)):
            return {},'unexpected_book_response',received
        return {b['market']:b for b in raw},None,received

    out={'mode':'prospective_displayed_book_only','source_decision_receipt':receipt,
         'decision_sha256':m['prediction_sha256'],'screen_revision':SCREEN_REVISION,
         'cutoff':m['cutoff'],'markets':markets,'slots':{},'live_alert_allowed':False,
         'actual_fill_confirmed':False}
    if not markets:
        return dict(out,status='no_frozen_selection',requests=0)
    raw,error,t=sample(base,REFERENCE_DEADLINE)
    references={}
    for asset,quote in raw.items():
        try:
            a,b=screen.levels(quote,asset,t)
            if quote['timestamp']>=base:
                references[asset]=(a[0][0]+b[0][0])/2
        except ValueError:
            continue
    out['reference']={'target_ms':base,'observed_ms':t,'error':error,
                      'raw_books':raw,'mid_price_by_market':references}
    for d in DELAYS:
        target=base+d*60_000
        books,error,t=sample(target,LATE_TOLERANCE)
        rows=[]
        for market in markets:
            quote=books.get(market)
            reason=error
            if reason is None and quote is None:
                reason='missing_book'
            elif reason is None and (type(quote.get('timestamp')) is not int or quote['timestamp']<target):
                reason='quote_before_target'
            elif reason is None and market not in references:
                reason='missing_publication_reference'
            if reason is not None:
                rows.append({'market':market,'status':'unknown','reasons':[reason]})
            else:
                rows.append(screen.screen(market,quote,t,references[market]))
        out['slots'][str(d)]={'target_ms':target,'observed_ms':t,'raw_books':books,'rows':rows,
                             'counts':dict(Counter(r['status'] for r in rows))}
    return dict(out,status='sampled',requests=calls,venue_halted=halted)


def current_receipt(repo,run_id,artifact_id):
    run=api(f'repos/{repo}/actions/runs/{run_id}')
    meta=api(f'repos/{repo}')
    rid=meta['id']
    if (run['id']!=run_id or run['run_attempt']!=1 or run['event'] not in ('schedule','workflow_dispatch')
            or run['path'].split('@')[0]!=WORKFLOW or run['head_branch']!=meta['default_branch']
            or run['repository']['id']!=rid or run['head_repository']['id']!=rid):
        raise ValueError('Unexpected source run')
    aa=api(f'repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100')['artifacts']
    expected=f'flow-decision-{run_id}-1'
    selected=[a for a in aa if a['name']==expected and not a['expired']]
    if len(selected)!=1 or selected[0]['id']!=artifact_id:
        raise ValueError('Unexpected original decision artifact')
    a,blob=download(repo,selected[0],run,rid,ZIP_MAX)
    raw=members(blob,{'snapshot.json':32*1024*1024,'decision.json':128*1024})
    receipt={'artifact_id':a['id'],'sha256':a['digest'],'published_at':utc(a['created_at']).timestamp()+1}
    if receipt['published_at']<utc(run['run_started_at']).timestamp():
        raise ValueError('Artifact predates run')
    return validate_local({'snapshot':json.loads(raw['snapshot.json']),'decision':json.loads(raw['decision.json']),
                           'receipt':receipt})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--screen-file',type=Path,required=True)
    p.add_argument('--artifact',type=int)
    p.add_argument('--output',type=Path)
    p.add_argument('--smoke',action='store_true')
    a=p.parse_args()
    screen=load_screen(a.screen_file)
    if a.smoke:
        before=time.time_ns()//1_000_000
        result=screen.capture({'KRW-BTC':None,'KRW-ETH':None},require_reference=False)
        if len(result['raw_books'])!=2 or any(r['status']=='unknown' for r in result['rows']):
            raise RuntimeError('Could not decode two live public order books')
        print('FLOW_BOOK_SMOKE '+json.dumps({'live_books':2,'elapsed_ms':time.time_ns()//1_000_000-before,
                                             'control_only':True}),flush=True)
        return
    if a.artifact is None or a.output is None:
        p.error('--artifact and --output required')
    decision,receipt=current_receipt(os.environ['GITHUB_REPOSITORY'],int(os.environ['GITHUB_RUN_ID']),a.artifact)
    result=collect_book(decision,receipt,screen)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    print('FLOW_BOOK_RESULT '+json.dumps({'status':result['status'],'markets':len(result['markets']),
          'requests':result['requests'],'slots':{k:v['counts'] for k,v in result['slots'].items()}}),flush=True)


if __name__=='__main__':
    main()
