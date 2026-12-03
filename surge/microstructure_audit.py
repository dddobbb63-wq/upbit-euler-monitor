"""Reproduce actual microstructure metrics and compare fixed signed-flow gates.
One-off authenticated observation; not a prospective performance claim.
"""
from hashlib import sha256
from pathlib import Path
from math import isfinite
import json
import os
from surge.shadow_auto_eval import api,download,members
from surge.integrated_shadow import timestamp
from surge.cross_venue import normalize,STEP
from surge.microstructure_research import (MARKETS,normalize_ticks,reconcile,trade_metrics,book,book_change)
from surge.research_audit import compare

RUN=47054570777
ARTIFACT=15694512585
HEAD='7e3fe4430d6ff05ec9446fc7a44358671e4fecef'
DIGEST='0c3799436c00d7427955dfbd0c7042fc9ae1b81e7776d4ae35d7a8c330195666'
MIN_PRIOR_BUY=1e6
MIN_RECENT_TURNOVER=3e6
MIN_TRADES=10

def flow_gate(m):
    """Fixed illustrative thresholds, selected after viewing the sample."""
    r=m['recent'];p=m['prior']
    if (p['buy_krw']<MIN_PRIOR_BUY or p['count']<MIN_TRADES or
        r['count']<MIN_TRADES or r['turnover_krw']<MIN_RECENT_TURNOVER or
        m['buy_acceleration'] is None or r['buy_share'] is None):
        return 'insufficient_support'
    return 'positive_confirmation' if (r['buy_share']>=.6 and r['cvd_krw']>0 and m['buy_acceleration']>=2) else 'not_confirmed'

def replay(source,published):
    if source['mode']!='microstructure_diagnostic_research_only' or set(source['rows'])!=set(MARKETS):
        raise ValueError('Unexpected source')
    t=timestamp(source['cutoff_utc'])
    if t%STEP or t>published:raise ValueError('Invalid cutoff')
    t=int(t);rows={};matched=0
    for m,r in source['rows'].items():
        trade=r['trades'];b=r['book'];out={'trade_status':trade['status'],'book_status':b['status'],
                                          'flow_gate':None,'book_change':None}
        if trade['status']=='verified':
            received=timestamp(trade['received_at_utc'])
            if not t<=received<=published or timestamp(trade['cutoff_utc'])!=t:
                raise ValueError('Invalid trade chronology')
            bars=normalize('upbit',trade['candles'],t-600,t,m)
            ticks,covered=normalize_ticks(trade['pages'],m,t-600,t,received)
            if not covered or not reconcile(ticks,bars,t-600,t):raise ValueError('Trade reconciliation failed')
            metrics=trade_metrics(ticks,t)
            compare(trade['metrics'],metrics);compare(trade['observed_trades'],len(ticks))
            out['flow_gate']={n:flow_gate(v) for n,v in metrics.items()}
            out['metrics']=metrics;out['trade_received_at']=received;matched+=1
        if b['status'] in ('observed','insufficient_distinct_snapshots'):
            raw=b['raw_samples']
            if any(not t<=x['received_at']<=published for x in raw):raise ValueError('Invalid book chronology')
            if any(x['received_at']>=y['received_at'] for x,y in zip(raw,raw[1:])):raise ValueError('Receipt order')
            samples=[book(x['raw'],m,x['received_at']) for x in raw]
            change=book_change(samples)
            compare(b['samples'],samples);compare(b['change'],change)
            if b['status']!=('observed' if change is not None else 'insufficient_distinct_snapshots'):
                raise ValueError('Book state mismatch')
            out['book_change']=change;out['book_received_at']=raw[-1]['received_at'];matched+=1
        # The two evidence windows differ in time. Do not add them as
        # independent votes or represent depth change as executed volume.
        rows[m]=out
    return {'mode':'microstructure_frozen_reproduction_research_only','matched_components':matched,
            'cutoff':t,'publication':published,'rows':rows,'promotion_allowed':False,
            'limitations':['Single previously viewed snapshot, diagnostic thresholds chosen after observation.',
                           'Relative buy acceleration requires minimum prior buy value, trade counts and current turnover.',
                           'No prospective labels, no candidate ranking, no assertion of predictive benefit.',
                           'Book snapshots are later than the closed trade window; no simultaneous or causal inference.',
                           'No market API requests or live changes.']}

def main():
    repo=os.environ['GITHUB_REPOSITORY'];rid=api(f'repos/{repo}')['id']
    run=api(f'repos/{repo}/actions/runs/{RUN}')
    if (run['id']!=RUN or run['event']!='pull_request' or run['conclusion']!='success'
        or run['head_sha']!=HEAD or run['head_branch']!='research/v10-7-microstructure'
        or run['repository']['id']!=rid or run['head_repository']['id']!=rid
        or run['path'].split('@')[0]!='.github/workflows/microstructure-research.yml'):
        raise ValueError('Unexpected source run')
    a,z=download(repo,{'id':ARTIFACT,'name':'microstructure-research'},run,rid,16*1024*1024)
    if sha256(z).hexdigest()!=DIGEST:raise ValueError('Frozen digest mismatch')
    source=json.loads(members(z,{'snapshot.json':16*1024*1024})['snapshot.json'])
    report=replay(source,timestamp(a['created_at'])+1)
    report.update(source_artifact=ARTIFACT,source_sha256=DIGEST)
    root=Path('microstructure-audit-output');root.mkdir(exist_ok=False)
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('MICROSTRUCTURE_AUDIT '+json.dumps({'matched_components':report['matched_components'],
           'gates':{m:r['flow_gate'] for m,r in report['rows'].items()}},allow_nan=False),flush=True)
if __name__=='__main__':main()
