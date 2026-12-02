"""Bounded cross-venue bonus research on identical domestic candidate sets.

The two overseas exchanges are one evidence family, not independent votes.
This is ranking research only, not a probability or live eligibility rule.
"""
from collections import Counter,defaultdict
from statistics import mean
from surge.cross_venue import STEP
from surge.prebreakout import features,flags
from surge.venue_volume import anomaly,domestic_bars,outcome,LOOKBACK
from surge.second_leg_replay import HORIZON,DELAY,TARGET,stats

BONUS_CAP=10.
TOP_K=1
OVERSEAS=('binance','coinbase')

def clamp(x):return max(0.,min(1.,x))

def domestic_score(f):
    # Fixed heuristic, not trained or calibrated on this sample.
    return (35*clamp(1-f['base_range']/.045)
            +25*clamp((f['relative_turnover']-1)/3)
            +20*clamp(f['close_location'])
            +20*clamp(1-abs(f['close_vs_base_high'])/.025))

def overseas_bonus(observations):
    # Missing is not negative. Require common support for both ranking arms.
    if any(observations.get(v) is None for v in OVERSEAS):return None
    strengths=[]
    for v in OVERSEAS:
        x=observations[v]
        if not x['positive_confirmation']:
            strengths.append(0.)
        else:
            strengths.append(.5+.5*clamp((x['relative_base_volume']-2)/3))
    return BONUS_CAP*mean(strengths)

def pick(rows,key):
    return sorted(rows,key=lambda r:(-r[key],r['asset']))[:TOP_K]

def rank_intents(groups):
    domestic=[];fusion=[];all_domestic=[];counts=Counter();pairs=[]
    for t,rows in sorted(groups.items()):
        counts['decision_groups']+=1
        counts['candidates']+=len(rows)
        all_domestic.extend(pick(rows,'domestic'))
        common=[r for r in rows if r['bonus'] is not None]
        counts['common_candidates']+=len(common)
        counts['missing_external_candidates']+=len(rows)-len(common)
        if not common:continue
        counts['common_groups']+=1
        if len(common)>1:counts['competitive_groups']+=1
        a=pick(common,'domestic')[0];b=pick(common,'fusion')[0]
        domestic.append(a);fusion.append(b)
        if a['asset']!=b['asset']:
            counts['changed_groups']+=1
            pairs.append((a,b))
    return {'all_domestic':all_domestic,'common_domestic':domestic,'common_fusion':fusion,
            'swaps':pairs,'counts':dict(counts)}

def report_ranks(ranks,label_key):
    out={k:stats([r[label_key] for r in ranks[k]])
         for k in ('all_domestic','common_domestic','common_fusion')}
    known=[(a[label_key],b[label_key]) for a,b in ranks['swaps']
           if a[label_key] is not None and b[label_key] is not None]
    delta=sum(int(b['positive'])-int(a['positive']) for a,b in known)
    unknown=len(ranks['swaps'])-len(known)
    out['swap_comparison']={'changed_groups':len(ranks['swaps']),'known_pairs':len(known),
        'unknown_pairs':unknown,'net_hit_delta_known':delta,'net_hit_delta_bounds':[delta-unknown,delta+unknown],
        'mean_paired_net_return_delta':mean(b['net_return']-a['net_return'] for a,b in known) if known else None}
    return out

def evaluate(data,start,end):
    splits={}
    for name,a,b in [('first_five_days',start,start+5*86400),('last_two_days',start+5*86400,end)]:
        groups=defaultdict(list)
        for asset,venues in data.items():
            bars=domestic_bars(venues.get('upbit',{}));next_allowed=a
            for t in range(a+LOOKBACK*STEP,b-HORIZON-DELAY+1,STEP):
                seq=[bars.get(k) for k in range(t-LOOKBACK*STEP,t,STEP)]
                f=features(seq,t) if all(x is not None for x in seq) else None
                if not flags(f)['compression'] or t<next_allowed:continue
                next_allowed=t+DELAY+HORIZON
                score=domestic_score(f)
                bonus=overseas_bonus({v:anomaly(venues.get(v,{}),t) for v in OVERSEAS})
                groups[t].append({'asset':asset,'domestic':score,'bonus':bonus,
                    'fusion':score+bonus if bonus is not None else None,'t':t})
        # Fix selections before outcome access. Only compare simultaneous intents;
        # no choosing a candidate based on later arrivals within a time bucket.
        ranks=rank_intents(groups)
        cache={asset:domestic_bars(v.get('upbit',{})) for asset,v in data.items()}
        for rows in groups.values():
            for r in rows:
                bars=cache[r['asset']]
                r['primary']=outcome(bars,r['t'],HORIZON,TARGET)
                r['secondary']=outcome(bars,r['t'],3600,.01)
        splits[name]={'ranking_counts':ranks['counts'],
                      'primary_4h_5pct':report_ranks(ranks,'primary'),
                      'diagnostic_1h_1pct':report_ranks(ranks,'secondary')}
    return {'mode':'cross_venue_fusion_ranking_research_only','splits':splits,
            'bonus_cap':BONUS_CAP,'top_k':TOP_K,'promotion_allowed':False,
            'limitations':['Fixed domestic compression intents, per-market cooldown and exact decision grid.',
                           'Binance and Coinbase share one capped evidence family; no independence assumed.',
                           'Common support requires both feeds; missing candidates separately reported.',
                           'No calibrated probability, fitted weights, causal lead, portfolio execution or live scoring.',
                           'Previously reviewed seven-day liquid-asset sample; primary target had no confirmed hits.',
                           'Historical raw observed candles are not independently reconciled or original receipt evidence.']}
