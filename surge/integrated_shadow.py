"""V10 research-only integration with explicit per-source availability times.

No production eligibility, execution, probability, or directional chain bonus.
"""
from datetime import datetime,timezone
from hashlib import sha256
from math import isfinite
from collections import Counter
import json
from surge.cross_venue import ASSETS,BASE,Bar,STEP
from surge.onchain_erc20 import TOKENS
from surge.prebreakout import features,flags,LOOKBACK
from surge.venue_volume import anomaly,domestic_bars
from surge.venue_fusion import domestic_score,overseas_bonus,OVERSEAS

MAX_MARKET_AGE=600
MAX_CHAIN_AGE=2700
MAX_CHAIN_RECEIPT_AGE=900

def timestamp(value):
    d=datetime.fromisoformat(value.replace('Z','+00:00'))
    if d.tzinfo is None:raise ValueError('Naive timestamp')
    return d.timestamp()

def digest(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def market_observation(record,cutoff,now):
    if record is None:return 'unavailable',{}
    if record.get('status')!='ready':return record.get('status','unavailable'),{}
    try:
        receipt=timestamp(record['received_at_utc'])
        if not cutoff<=receipt<=now:return 'invalid_chronology',{}
        if now-cutoff>MAX_MARKET_AGE or now-receipt>MAX_MARKET_AGE:return 'stale',{}
        bars={}
        for row in record['bars']:
            b=Bar(**row)
            if (type(b.t) is not int or b.t%STEP or not cutoff-48*STEP<=b.t<cutoff or b.t in bars
                or not all(isfinite(x) and x>0 for x in (b.o,b.h,b.l,b.c,b.v))
                or b.l>min(b.o,b.c) or b.h<max(b.o,b.c)
                or b.q is not None and (not isfinite(b.q) or b.q<0)):
                return 'invalid_bar',{}
            bars[b.t]=b
        if len(bars)!=record['observed_bars']:return 'invalid_coverage',{}
        if any(t not in bars for t in range(cutoff-LOOKBACK*STEP,cutoff,STEP)):
            return 'insufficient',{}
        return 'ready',bars
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError):
        return 'invalid_observation',{}

def chain_observation(report,asset,now):
    if asset not in TOKENS:return {'status':'unmapped','activity_anomaly':None}
    if report is None:return {'status':'unavailable','activity_anomaly':None}
    try:
        if report['mode']!='finalized_onchain_activity_research_only':raise ValueError('Wrong mode')
        end=timestamp(report['windows'][-1]['end_utc'])
        receipt=timestamp(report['received_at_utc'])
        if not end<=receipt<=now:return {'status':'invalid_chronology','activity_anomaly':None}
        if now-end>MAX_CHAIN_AGE or now-receipt>MAX_CHAIN_RECEIPT_AGE:
            return {'status':'stale','activity_anomaly':None}
        row=report['tokens'][asset];flag=row['activity_anomaly']
        if row['activity_status']!='observed' or type(flag) is not bool:
            return {'status':'insufficient_baseline','activity_anomaly':None}
        return {'status':'observed','activity_anomaly':flag,
                'window_end_utc':report['windows'][-1]['end_utc'],
                'received_at_utc':report['received_at_utc'],
                'contract':TOKENS[asset],'direction':'unknown'}
    except (ValueError,KeyError,IndexError,TypeError,AttributeError,OverflowError):
        return {'status':'invalid_observation','activity_anomaly':None}

def assemble(market,chain,now):
    if market['mode']!='cross_venue_snapshot_research_only':raise ValueError('Unexpected market mode')
    cutoff=timestamp(market['cutoff_utc'])
    if cutoff%STEP or cutoff>now:raise ValueError('Invalid market cutoff')
    cutoff=int(cutoff)  # Timestamp parsing returns float; range() requires integer slots.
    if set(market['rows'])!=set(ASSETS):raise ValueError('Unexpected market universe')
    rows=[];counts=Counter()
    for asset in ASSETS:
        data=market['rows'][asset]
        states={};observed={}
        for venue in BASE:
            states[venue],observed[venue]=market_observation(data.get(venue),cutoff,now)
        domestic=None;candidate=None;score=None
        if states['upbit']=='ready':
            bars=domestic_bars(observed['upbit'])
            seq=[bars.get(t) for t in range(int(cutoff)-LOOKBACK*STEP,int(cutoff),STEP)]
            domestic=features(seq,int(cutoff)) if all(x is not None for x in seq) else None
            if domestic is not None:
                candidate=flags(domestic)['compression']
                score=domestic_score(domestic) if candidate else None
        external={v:anomaly(observed[v],int(cutoff)) if states[v]=='ready' else None for v in OVERSEAS}
        bonus=overseas_bonus(external)
        onchain=chain_observation(chain,asset,now)
        counts['domestic_ready']+=int(domestic is not None)
        counts['domestic_candidates']+=int(candidate is True)
        counts['overseas_ready']+=int(bonus is not None)
        counts['chain_observed']+=int(onchain['status']=='observed')
        counts['all_families_ready']+=int(domestic is not None and bonus is not None and onchain['status']=='observed')
        rows.append({'asset':asset,'market':'KRW-'+asset,'venue_status':states,
                     'domestic_compression':candidate,'domestic_features':domestic,'domestic_score':score,
                     'overseas_observations':external,'overseas_bonus_research':bonus,
                     'counterfactual_market_score':score+bonus if score is not None and bonus is not None else None,
                     'onchain':onchain,'onchain_score':None,'production_signal':None})
    eligible=[r for r in rows if r['domestic_compression'] is True]
    common=[r for r in eligible if r['counterfactual_market_score'] is not None]
    def order(xs,key):return [r['market'] for r in sorted(xs,key=lambda r:(-r[key],r['market']))]
    return {'mode':'v10_integrated_shadow_research_only',
            'assembled_at_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
            'market_cutoff_utc':market['cutoff_utc'],
            'sources':{'market_sha256':digest(market),'chain_sha256':digest(chain) if chain is not None else None},
            'coverage':dict(counts),'rows':rows,
            'domestic_rank':order(eligible,'domestic_score'),
            'common_domestic_rank':order(common,'domestic_score'),
            'counterfactual_market_rank':order(common,'counterfactual_market_score'),
            'chain_only_assets':sorted(set(TOKENS)-set(ASSETS)),
            'promotion_allowed':False,'production_score_changed':False,
            'limitations':['Eight mapped market assets; only LINK overlaps the three-token chain sample.',
                           'Research compression is not the production eligibility or score.',
                           'Overseas bonus is a counterfactual, not a calibrated or validated score.',
                           'Chain activity is unsigned and receives no directional score.',
                           'Receipts must precede assembly; market and chain windows differ and have explicit age caps.',
                           'Missing or stale signals remain unknown. No historical fill, probability or actual trade claim.']}
