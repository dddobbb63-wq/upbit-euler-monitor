"""Matched-cutoff spot context diagnostics; never an executable model signal."""
from collections import Counter
from surge import cross_venue as cv
from surge.gpt_handoff import number

EXTERNAL=('bithumb','binance','coinbase')
FIELDS=('return_15m','return_1h','relative_base_volume')

def valid_features(f):
    return (isinstance(f,dict) and all(number(f.get(k)) for k in FIELDS)
            and f['return_15m']>-1 and f['return_1h']>-1
            and f['relative_base_volume']>=0
            and (f.get('relative_quote_turnover') is None or
                 (number(f['relative_quote_turnover']) and f['relative_quote_turnover']>=0)))

def diagnose(report, parse_ts, max_age):
    """Use only data present by generation; actual publication needs a later receipt."""
    cutoff=parse_ts(report['cutoff_utc'])
    generated=parse_ts(report['generated_at_utc'])
    model_available=parse_ts(report['model_available_at_utc'])
    model_asof=parse_ts(report['model_as_of_utc'])
    if not model_asof<=model_available<=generated or cutoff>generated:
        raise ValueError('Invalid context chronology')
    counts={v:Counter() for v in ('upbit',*EXTERNAL)}
    out=[]
    seen=set()
    for row in report['rows']:
        market=row['market']
        if market in seen:raise ValueError('Duplicate context market')
        seen.add(market)
        asset=market[4:];venues=row['venues']
        def validated(v):
            x=venues.get(v,{})
            status=x.get('status','missing')
            if status!='ready':return None,status
            expected='KRW-'+asset if v in ('upbit','bithumb') else asset+'USDT' if v=='binance' else asset+'-USD'
            scope='local_listing' if v=='upbit' else 'reviewed_allowlist'
            if (x.get('instrument')!=expected or x.get('quote')!=cv.QUOTE[v]
                or x.get('source')!=cv.BASE[v] or x.get('identity_scope')!=scope
                or (v!='upbit' and asset not in cv.ASSETS)):
                return None,'identity_unverified'
            try:received=parse_ts(x['received_at_utc'])
            except (KeyError,ValueError,TypeError,AttributeError,OverflowError):
                return None,'timestamp_unverified'
            if not cutoff<=received<=generated or generated-cutoff>max_age:
                return None,'timestamp_unverified'
            if not valid_features(x.get('features')):return None,'invalid_features'
            return x['features'],'ready'
        local,status=validated('upbit')
        counts['upbit'][status]+=1
        comparisons={};states={}
        for v in EXTERNAL:
            other,status=validated(v)
            counts[v][status]+=1
            if other is None or local is None:
                states[v]=status if other is None else 'local_reference_unavailable'
                continue
            states[v]='aligned'
            q1,q2=other.get('relative_quote_turnover'),local.get('relative_quote_turnover')
            comparisons[v]={
                'return_15m_difference_pp':round(100*(other['return_15m']-local['return_15m']),6),
                'return_1h_difference_pp':round(100*(other['return_1h']-local['return_1h']),6),
                'relative_base_volume_external':other['relative_base_volume'],
                'relative_base_volume_upbit':local['relative_base_volume'],
                'relative_quote_turnover_external':q1,
                'relative_quote_turnover_upbit':q2,
                'both_positive_15m':other['return_15m']>0 and local['return_15m']>0}
        out.append({'market':market,'source_rank':row['source_rank'],
                    'comparison_states':states,'comparisons':comparisons,
                    'aligned_venue_count':len(comparisons),
                    'chain_status':row.get('chain',{}).get('status','missing'),
                    'chain_directional_feature':None,'eligible_at_original_model_publication':False})
    return {'mode':'aligned_spot_context_diagnostics_v1','selected_count':len(out),
            'markets_with_aligned_spot':sum(x['aligned_venue_count']>0 for x in out),
            'venue_status_counts':{v:dict(c) for v,c in counts.items()},
            'cutoff_utc':report['cutoff_utc'],'generated_at_utc':report['generated_at_utc'],
            'cutoff_after_model_publication':cutoff>model_available,
            'actual_context_publication_verified':False,
            'earliest_possible_research_decision_utc':report['generated_at_utc'],
            'rows':out,'promotion_allowed':False,
            'limitations':['Post-publication collection cannot be inserted into the original prediction.',
                           'A separate authenticated publication receipt is needed before forward outcome evaluation.',
                           'Returns are in local quote currencies; differences are not price premiums or FX-adjusted returns.',
                           'Relative activity is dimensionless; no raw volume cross-currency comparison.',
                           'Missing venue or quote turnover remains missing; unsigned chain activity is not netflow.']}
