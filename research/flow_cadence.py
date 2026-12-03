"""Paired timing replay of identical rules on frozen upbit candidate pools."""
from collections import Counter
from statistics import median

from surge.cross_venue import STEP
from surge.evaluation_core import next_open

HOUR=3600
WINDOW=4*HOUR
DELAY=60
LOOKBACK=12*STEP
ARMS=(5,15,60)
PRICE_MOVE=.0075
VOLUME_RATIO=1.5
SURGE=.05


def triggered(bars, boundary):
    # Current three completed bars vs the preceding nine. No future bars.
    seq=[bars.get(t) for t in range(boundary-LOOKBACK,boundary,STEP)]
    if any(b is None or b.q is None or b.q <= 0 for b in seq):
        return None
    prior=median(b.q for b in seq[:9])
    mean_recent=sum(b.q for b in seq[9:])/3
    return seq[-1].c / seq[-3].o - 1 >= PRICE_MOVE and mean_recent/prior >= VOLUME_RATIO


def event(bars,pub):
    start=next_open(pub,STEP)
    end=int((pub+WINDOW)//STEP)*STEP
    seq=[bars.get(t) for t in range(start,end,STEP)]
    if not seq or any(b is None for b in seq):
        return 'unknown',None
    limit=seq[0].o*(1+SURGE)
    hit=next((b.t for b in seq if b.h>=limit),None)
    return ('hit',hit) if hit is not None else ('no_hit',None)


def select(bars,pub,minutes):
    step=minutes*60
    boundary=next_open(pub-DELAY,step)
    while boundary+DELAY<=pub+HOUR:
        flag=triggered(bars,boundary)
        if flag is None:
            return None,False  # Cannot establish the earliest signal
        if flag:
            return boundary+DELAY,True
        boundary+=step
    return None,True


def compare_timing(bars,pub):
    truth,hit=event(bars,pub)
    arms={}
    for span in ARMS:
        when,known=select(bars,pub,span)
        lead=None
        if not known or truth=='unknown':
            status='unknown'
        elif when is None:
            status='missed_event' if truth=='hit' else 'no_alert'
        elif truth=='no_hit':
            status='false_alert'
        elif when<hit:
            status='early'
            lead=[(hit-when)/60,(hit+STEP-when)/60]
        elif when>=hit+STEP:
            status='late'
        else:
            status='ambiguous_within_hit_bar'
        arms[str(span)]={'status':status,'alert_at':when,'lead_minutes_range':lead}
    return {'event':truth,'hit_bar_start':hit,'arms':arms}


def summarize(rows):
    counts={str(k):Counter() for k in ARMS}
    matched={str(k):{'incremental_early':0,'additional_false_alerts':0,
                     'fewer_false_alerts':0,'shared_early_minutes_gained':[]}
             for k in ARMS if k!=60}
    shared=0
    for row in rows:
        arms=row['arms']
        for k,d in arms.items():
            counts[k][d['status']]+=1
        if any(v['status']=='unknown' for v in arms.values()):
            continue
        shared+=1
        base=arms['60']
        for k,m in matched.items():
            fast=arms[k]
            m['incremental_early']+=fast['status']=='early' and base['status']!='early'
            m['additional_false_alerts']+=fast['status']=='false_alert' and base['status']!='false_alert'
            m['fewer_false_alerts']+=fast['status']!='false_alert' and base['status']=='false_alert'
            if fast['status']==base['status']=='early':
                m['shared_early_minutes_gained'].append((base['alert_at']-fast['alert_at'])/60)
    for m in matched.values():
        leads=m.pop('shared_early_minutes_gained')
        m['shared_early_count']=len(leads)
        m['median_minutes_gained_for_shared_early_hits']=median(leads) if leads else None
    return {'mode':'frozen_candidate_replay_v1','candidate_opportunities':len(rows),
            'common_known_opportunities':shared,'status_counts':counts,
            'paired_vs_60m':matched,'promotion_allowed':False,
            'limitations':['Same trigger sampled at three cadences, not a replay of the live hourly scoring model.',
                            'Each arm includes an assumed 60-second processing delay, not measured delivery latency.',
                            'No precise timing inside a 5-minute event bar. Missing price paths are unknown.',
                            'This daily replay does not create intraday monitoring, alerts, or orders.']}
