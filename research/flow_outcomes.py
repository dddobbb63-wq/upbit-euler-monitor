"""Grade only matured, authenticated buy-flow decision artifacts; no alerts."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

from flow_ledger import earliest_cohorts, verified_remote_entries
from flow_validation import validate_model
from flow_cadence import compare_timing, summarize as summarize_cadence, LOOKBACK
from flow_delay import minute_opens, replay_delay, summarize as summarize_delay, MAX_MINUTE_CALLS
from surge.altcoin_prospective import assess
from surge.cross_venue import fetch_pair, STEP
from surge.flow_comparison import compare, MODE
from surge.second_leg_replay import HORIZON

DAYS = 14
MAX_CANDLE_CALLS = 240
RESTRICTED = {403, 418, 429, 451}
KST = ZoneInfo('Asia/Seoul')


class CandleBudget:
    def __init__(self, fetch=fetch_pair, maximum=MAX_CANDLE_CALLS):
        self.fetch = fetch
        self.maximum = maximum
        self.calls = 0
        self.halted = None

    def __call__(self,*args):
        if self.halted is not None or self.calls >= self.maximum:
            raise OSError('Candle budget or venue halt')
        self.calls += 1
        try:
            return self.fetch(*args)
        except HTTPError as exc:
            if exc.code in RESTRICTED:
                self.halted = exc.code
            raise


def grade(entries, now, evaluator=assess, fetch=fetch_pair, fetch_minute=minute_opens):
    selected, duplicates = earliest_cohorts(entries)
    budget = CandleBudget(fetch)
    minute_budget = CandleBudget(fetch_minute,MAX_MINUTE_CALLS)
    rows, matched, timing, delays = [], [], [], []
    daily = defaultdict(Counter)
    for entry in selected:
        m, r = entry['decision'], entry['receipt']
        pub = r['published_at']
        day = datetime.fromtimestamp(pub,KST).date().isoformat()
        state = m['status']
        record = dict(cutoff=m['cutoff'],receipt=r,publication=pub,comparison_status=state)
        counts = daily[day]
        counts['receipts'] += 1
        if now < pub:
            raise ValueError('Future receipt')
        if now < pub + HORIZON + 60:
            record['grade_status'] = 'pending'
            counts['pending'] += 1
        elif state == 'not_ready':
            record['grade_status'] = 'unusable_snapshot'
            counts['unusable'] += 1
        else:
            observed = [x['market'] for x in m['rows']]
            verified = [x['market'] for x in m['rows']
                        if x['reason'] != 'not_comparable_data_not_verified']
            ranks = {k:m['rankings'][k] for k in ('domestic_common','flow_common')}
            intent = {'rankings':{'frozen_candidates':observed}}
            histories={}
            def history_fetch(venue,market,start,end):
                bars=budget(venue,market,start-LOOKBACK-2*STEP,end)
                histories[market]=bars
                return bars
            results = evaluator(intent,pub,now,fetch=history_fetch,market_for=lambda x:x)['outcomes'] if observed else {}
            timing_rows={market:compare_timing(histories.get(market,{}),pub) for market in observed}
            timing.extend(timing_rows.values())
            record['cadence_replay']=timing_rows
            delay_rows={}
            for market in sorted({m for picks in ranks.values() for m in picks}):
                bars=histories.get(market,{})
                opens={}
                if bars and budget.halted is None:
                    try:
                        opens=minute_budget('upbit',market,pub)
                    except (OSError,ValueError,KeyError,TypeError):
                        if minute_budget.halted is not None:
                            budget.halted=minute_budget.halted
                delay_rows[market]=replay_delay(opens,bars,pub)
            delays.extend(delay_rows.values())
            record['entry_delay_replay']=delay_rows
            if set(results) != set(observed):
                raise ValueError('Candidate label set mismatch')
            record.update(grade_status='mature',outcomes=results)
            counts['mature'] += 1
            counts['different_picks'] += state=='different_picks'
            counts['same_pick'] += state=='same_pick'
            counts['not_comparable'] += state=='no_comparable_pool'
            labels = {'positive':'hit','negative':'miss','unknown':'unknown'}
            for result in results.values():
                counts[labels[result['status']]] += 1
            matched.append(dict(record,mode=MODE,source_sha256=m['source_sha256'],
                                candidate_pool_size=len(observed),verified_pool=verified,rankings=ranks,
                                outcomes={x:results[x] for x in verified}))
        rows.append(record)
    paired=compare(matched)
    return {'mode':'flow_outcomes_research_only','evaluated_at_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
            'days_kst':dict(sorted(daily.items())), 'rows':rows, 'duplicate_receipts_ignored':duplicates,
            'comparison':paired,'model_validation':validate_model(matched,paired),
            'cadence_replay':summarize_cadence(timing),'entry_delay_replay':summarize_delay(delays),
            'minute_candle_requests':minute_budget.calls,'candle_requests':budget.calls,'venue_halted':budget.halted,
            'promotion_allowed':False}


def smoke():
    now = time.time()
    pub = int(now)-5*3600
    # Historical, explicit control to exercise the live public API and scorer;
    # never an authenticated prediction or a performance sample.
    r = assess({'rankings':{'control':['KRW-BTC']}},pub,now,market_for=lambda m:m)
    o = r['outcomes']['KRW-BTC']
    if o['status'] not in ('positive','negative'):
        raise RuntimeError('Historical API control unresolved: '+str(o))
    from surge.evaluation_core import next_open
    bars=fetch_pair('upbit','KRW-BTC',next_open(pub,STEP)-LOOKBACK-2*STEP,
                    int((pub+HORIZON)//STEP)*STEP)
    study=compare_timing(bars,pub)
    if study['event']=='unknown' or any(a['status']=='unknown' for a in study['arms'].values()):
        raise RuntimeError('Public cadence control is incomplete')
    replay=replay_delay(minute_opens('upbit','KRW-BTC',pub),bars,pub)
    if any(a['status']=='unknown' for a in replay.values()):
        raise RuntimeError('Public 1m delay control is incomplete')
    print('FLOW_OUTCOME_SMOKE '+json.dumps({'resolved':True,'cadences_resolved':3,
          'minute_delays_resolved':3,'control_only':True}),flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--smoke', action='store_true')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    if a.smoke:
        smoke()
        return
    if a.output is None:
        p.error('--output is required')
    now = time.time()
    entries,excluded=verified_remote_entries(os.environ['GITHUB_REPOSITORY'],3,now-DAYS*86400)
    result=grade(entries,now)
    result.update(window_days=DAYS,excluded_receipts=excluded)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    print('FLOW_OUTCOME_SUMMARY '+json.dumps({k:v for k,v in result.items() if k!='rows'},allow_nan=False),flush=True)


if __name__=='__main__':
    main()
