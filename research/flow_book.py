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
POLL_MS=2_000
MAX_SLOT_REQUESTS=4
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
        accepted, observed, reasons, books, attempts = {}, {}, {}, {}, []
        remaining=list(markets)
        for _ in range(MAX_SLOT_REQUESTS):
            if halted is not None:
                reasons.update(dict.fromkeys(remaining,'venue_halted'))
                break
            first=target if not attempts else attempts[-1]['received_ms']+POLL_MS
            end=target+window
            if first>end or clock()>end:
                break
            while clock()<first:
                sleep((first-clock())/1000)
            if not target<=clock()<=end:
                break
            calls+=1
            try:
                raw=getter('upbit','/orderbook',markets=','.join(remaining),level='0',count=30)
            except HTTPError as exc:
                if exc.code in RESTRICTED:
                    halted=exc.code
                reasons.update(dict.fromkeys(remaining,'http_'+str(exc.code)))
                attempts.append({'received_ms':clock(),'error':'http_'+str(exc.code)})
                break
            except (OSError,ValueError):
                reasons.update(dict.fromkeys(remaining,'quote_fetch_failed'))
                attempts.append({'received_ms':clock(),'error':'quote_fetch_failed'})
                break
            received=clock()
            if received>end:
                attempts.append({'received_ms':received,'error':'missed_capture_window'})
                reasons.update(dict.fromkeys(remaining,'missed_capture_window'))
                break
            if (not isinstance(raw,list) or any(not isinstance(b,dict) or b.get('market') not in remaining for b in raw)
                    or len({b['market'] for b in raw})!=len(raw)):
                attempts.append({'received_ms':received,'error':'unexpected_book_response'})
                reasons.update(dict.fromkeys(remaining,'unexpected_book_response'))
                break
            snapshot={b['market']:b for b in raw}
            books.update(snapshot)
            attempts.append({'received_ms':received,'quote_at_ms':{m:q.get('timestamp') for m,q in snapshot.items()}})
            for market in remaining:
                quote=snapshot.get(market)
                if quote is None:
                    reasons[market]='missing_book'
                    continue
                stamp=quote.get('timestamp')
                if type(stamp) is not int or stamp<target:
                    reasons[market]='quote_before_target'
                    continue
                if stamp>received:
                    reasons[market]='quote_after_observation'
                    continue
                try:
                    a,b=screen.levels(quote,market,received)
                except ValueError as exc:
                    reasons[market]=str(exc)
                    continue
                accepted[market]=(a[0][0]+b[0][0])/2
                observed[market]=received
                reasons.pop(market,None)
            remaining=[m for m in remaining if m not in accepted]
            if not remaining:
                break
        for market in remaining:
            reasons.setdefault(market,'missed_capture_window')
        return {'target_ms':target,'observed_ms':attempts[-1]['received_ms'] if attempts else None,
                'raw_books':books,'usable_observed_ms_by_market':observed,'unknown_reasons_by_market':reasons,
                'attempts':attempts},accepted

    out={'mode':'prospective_displayed_book_only','source_decision_receipt':receipt,
         'decision_sha256':m['prediction_sha256'],'screen_revision':SCREEN_REVISION,
         'cutoff':m['cutoff'],'markets':markets,'slots':{},'live_alert_allowed':False,
         'actual_fill_confirmed':False,'sampling_revision':'bounded_post_target_retry_v1'}
    if not markets:
        return dict(out,status='no_frozen_selection',requests=0)
    ref,references=sample(base,REFERENCE_DEADLINE)
    out['reference']=dict(ref,mid_price_by_market=references)
    for d in DELAYS:
        slot,_=sample(base+d*60_000,LATE_TOLERANCE)
        rows=[]
        for market in markets:
            reason=slot['unknown_reasons_by_market'].get(market)
            if reason is None and market not in references:
                reason='missing_publication_reference'
            if reason is not None:
                rows.append({'market':market,'status':'unknown','reasons':[reason]})
            else:
                quote=slot['raw_books'][market]
                observed=slot['usable_observed_ms_by_market'][market]
                rows.append(screen.screen(market,quote,observed,references[market]))
        out['slots'][str(d)]=dict(slot,rows=rows,counts=dict(Counter(r['status'] for r in rows)))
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
          'requests':result['requests'],'reference_valid':len(result.get('reference',{}).get('mid_price_by_market',{})),
          'slots':{k:v['counts'] for k,v in result['slots'].items()}}),flush=True)


if __name__=='__main__':
    main()
