"""Audit selected and unselected markets in the frozen five-minute research universe."""
import argparse
from collections import Counter
import json
from math import isfinite
from pathlib import Path
import re
import time
from urllib.error import HTTPError

from flow_book import RESTRICTED
from flow_cadence import WINDOW, SURGE
from flow_ledger import digest
from flow_paper_pilot import CUTS, MAX_PUBLISH_LAG, WATCH_COUNT, save
from surge.cross_venue import STEP, fetch_pair
from surge.evaluation_core import next_open

SETTLE_SECONDS = 60
PREDICTION_STATES = {'candidate','trigger_not_met','low_turnover','missing_completed_bars'}


def load_cohorts(root):
    paths = sorted(root.iterdir())
    if not 1 <= len(paths) <= CUTS:
        raise ValueError('Unexpected pilot session size')
    entries = []
    for path in paths:
        if not path.is_dir() or not re.fullmatch(r'[1-9][0-9]{9}',path.name):
            raise ValueError('Unexpected evidence path')
        read=lambda name:json.loads((path/name).read_bytes())
        intent, receipt = read('decision.json'), read('receipt.json')
        cutoff, pub = int(path.name), receipt['published_at']
        if (intent.get('mode')!='five_minute_paper_pilot_v1' or cutoff!=intent['cutoff'] or cutoff%STEP
                or intent.get('status') not in {'recorded','too_late'}
                or receipt.get('source')!='local_pre_outcome_fsync' or type(pub) not in (int,float)
                or not isfinite(pub) or not cutoff<=intent['generated_at']<=pub<=cutoff+STEP
                or digest(intent)!=receipt['sha256'] or digest(read('candles.json'))!=intent['candles_sha256']):
            raise ValueError('Untrusted frozen observation')
        watch = [x['market'] for x in intent['watch']]
        rows = {x['market']:x['status'] for x in intent['rows']}
        picks = intent['selected']
        if (not 1<=len(watch)<=WATCH_COUNT or len(watch)!=len(set(watch))
                or any(not re.fullmatch(r'KRW-[A-Z0-9]+',m) for m in watch)
                or set(watch)!=set(rows) or len(rows)!=len(intent['rows'])
                or not set(rows.values())<=PREDICTION_STATES or len(picks)>1
                or any(rows.get(m)!='candidate' for m in picks)):
            raise ValueError('Invalid universe or selection')
        if entries and cutoff!=entries[-1]['cutoff']+STEP:
            raise ValueError('Nonconsecutive frozen cutoffs')
        entries.append({'cutoff':cutoff,'pub':pub,'rows':rows,'watch':watch,
                        'selected':picks,'sha256':receipt['sha256'],
                        'decision_available':intent['status']=='recorded' and pub<=cutoff+MAX_PUBLISH_LAG})
    if any(e['watch']!=entries[0]['watch'] for e in entries):
        raise ValueError('Watch list changed during session')
    return entries


def window(pub):
    return next_open(pub,STEP), int((pub+WINDOW)//STEP)*STEP


def classify(bars, pub):
    start, end = window(pub)
    seq = [bars.get(t) for t in range(start,end,STEP)]
    missing = sum(b is None for b in seq)
    if not seq or missing:
        return {'event':'unknown','reason':'incomplete_outcome_candles','missing_bars':missing,
                'expected_bars':len(seq)}
    origin=seq[0].o
    hit=next((b.t for b in seq if b.h>=origin*(1+SURGE)),None)
    return {'event':'hit' if hit is not None else 'no_hit','first_hit_bar_utc':hit,
            'peak_return':max(b.h for b in seq)/origin-1,'expected_bars':len(seq),'missing_bars':0}


def grade(cohorts, now, fetch=fetch_pair):
    if now < max(x['pub'] for x in cohorts)+WINDOW+SETTLE_SECONDS:
        raise ValueError('Observation window has not matured')
    span = [window(x['pub']) for x in cohorts]
    start, end = min(s for s,_ in span), max(e for _,e in span)
    hist, errors, calls, halted = {}, {}, 0, None
    for m in cohorts[0]['watch']:
        if halted is not None:
            errors[m]='venue_halted'
            continue
        try:
            calls+=1
            hist[m]=fetch('upbit',m,start,end)
        except HTTPError as e:
            errors[m]=f'http_{e.code}'
            if e.code in RESTRICTED:
                halted=e.code
        except (OSError,ValueError,KeyError,TypeError):
            errors[m]='outcome_feed_unusable'
    counts, misses, result = Counter(), Counter(), []
    known_assets = set()
    for c in cohorts:
        rows=[]
        for m in c['watch']:
            status=c['rows'][m]
            selected=m in c['selected']
            y=classify(hist[m],c['pub']) if m in hist else {'event':'unknown','reason':errors[m]}
            known=y['event']!='unknown'
            assessable=c['decision_available'] and status!='missing_completed_bars'
            if not known:
                category='unknown_outcome'
            elif not assessable:
                category='known_hit_unscorable' if y['event']=='hit' else 'known_no_hit_unscorable'
            elif y['event']=='hit':
                category='selected_hit' if selected else 'missed_hit'
                if not selected:
                    misses['ranked_out' if status=='candidate' else status]+=1
            else:
                category='selected_false_alarm' if selected else 'unselected_no_hit'
            counts[category]+=1
            if y['event']=='hit':
                known_assets.add(m)
            rows.append(dict(market=m,decision_status=status,decision_available=assessable,selected=selected,
                             category=category,**y))
        result.append({'cutoff':c['cutoff'],'published_at':c['pub'],'decision_sha256':c['sha256'],'rows':rows})
    def ratio(num,den):return num/den if den else None
    hits, missed, false = counts['selected_hit'],counts['missed_hit'],counts['selected_false_alarm']
    return {'mode':'five_minute_pilot_recall_audit_v1','cohorts':len(cohorts),
            'market_cutoff_observations':sum(counts.values()),'counts':dict(sorted(counts.items())),
            'selected_alerts_as_recorded':sum(len(c['selected']) for c in cohorts),
            'miss_reasons':dict(sorted(misses.items())), 'distinct_markets_with_known_hit':len(known_assets),
            'scorable_watchlist_recall':ratio(hits,hits+missed),
            'scorable_watchlist_precision':ratio(hits,hits+false),
            'candle_requests':calls,'venue_halted':halted,'rows':result,
            'marketwide_recall':None,'promotion_allowed':False,
            'limitations':['Eight liquid markets, not market-wide.', 'Repeated and overlapping cutoffs are not independent.',
                           'The +5% label is a completed candle high after the first full post-publication bar opens, not an executable exit.',
                           'Missing input is unscorable; missing output is unknown; neither is counted as a model miss.']}


def smoke():
    now=time.time()
    pub=int((now-WINDOW-2*STEP)//STEP)*STEP+4
    s,e=window(pub)
    controls={m:classify(fetch_pair('upbit',m,s,e),pub) for m in ('KRW-BTC','KRW-ETH')}
    if any(x['event']=='unknown' for x in controls.values()):
        raise RuntimeError('Historical public candle control unresolved')
    print('FLOW_PILOT_RECALL_SMOKE '+json.dumps({'control_only':True,'completed_markets':len(controls)}),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path)
    p.add_argument('--output',type=Path)
    p.add_argument('--smoke',action='store_true')
    p.add_argument('--wait-for-maturity',action='store_true')
    a=p.parse_args()
    if a.smoke:
        smoke()
        return
    if a.evidence is None or a.output is None:
        p.error('--evidence and --output are required')
    cohorts=load_cohorts(a.evidence)
    latest_maturity=max(x['pub'] for x in cohorts)+WINDOW+SETTLE_SECONDS
    delay=latest_maturity-time.time()
    if delay>0 and a.wait_for_maturity:
        if delay>WINDOW+SETTLE_SECONDS:
            raise ValueError('Unexpected future record')
        time.sleep(delay+.25)
    result=grade(cohorts,time.time())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    save(a.output,result)
    print('FLOW_PILOT_RECALL '+json.dumps({k:v for k,v in result.items() if k not in ('rows','limitations')},allow_nan=False),
          flush=True)


if __name__=='__main__':
    main()
