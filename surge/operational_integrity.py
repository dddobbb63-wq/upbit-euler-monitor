"""Read-only integrity and performance diagnostics; never change trading eligibility."""
from math import isfinite
from surge.shadow_quality import coverage
from surge.market import utc

MIN_DAYS=10
MIN_KNOWN=30
MIN_COVERAGE=.95

def publication_integrity(report,rows,now):
    findings=[]
    if not isinstance(rows,list) or not rows or any(not isinstance(r,dict) for r in rows):
        return {'status':'invalid','findings':['invalid_score_rows']}
    names=[r.get('market') for r in rows]
    if any(not isinstance(m,str) or not m.startswith('KRW-') for m in names) or len(set(names))!=len(names):
        findings.append('invalid_or_duplicate_market')
    try:
        if any((r['as_of_utc'],r['available_at_utc'])!=(report['as_of_utc'],report['available_at_utc']) for r in rows):
            findings.append('mixed_publication_timestamps')
        if not utc(report['as_of_utc']).timestamp()<=utc(report['market_observed_utc']).timestamp()<=utc(report['available_at_utc']).timestamp()<=now:
            findings.append('invalid_market_observation_chronology')
        q=coverage(rows)
        eligible=[r for r in rows if r.get('signal_eligible') is True]
        signals=[r for r in eligible if r.get('signal') is True]
        verified=sum((r.get('trade_flow') or {}).get('status')=='verified' for r in rows)
        counts={'market_count':len(rows),'fresh_h1_count':q['fresh_h1_count'],
                'eligible_count':len(eligible),'signal_count':len(signals),'verified_trade_count':verified}
        for k,v in counts.items():
            if type(report.get(k)) is not int or report[k]!=v:findings.append('count_mismatch:'+k)
        published=report['signals']
        if published!=signals:findings.append('signal_rows_mismatch')
        if report['top_eligible']!=eligible[:15]:findings.append('eligible_rows_mismatch')
        # Schema 2.1 promises reproducible forecast rankings from the full score ledger.
        # Older diagnostic fixtures without forecast data retain their original contract.
        if report.get('schema_version')=='2.1' or 'forecast_watch' in report:
            from surge.forecast import watch_lists, FORECAST_VERSION
            from surge.backtest import K
            forecast=report['forecast_watch']
            if forecast.get('version')!=FORECAST_VERSION or forecast.get('rankings')!=watch_lists(rows,K):
                findings.append('forecast_rankings_mismatch')
        if any(r.get('signal') is True and r.get('signal_eligible') is not True for r in rows):
            findings.append('ineligible_signal')
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
        findings.append('invalid_report_schema')
        counts={}
    if report.get('ticker_error'):findings.append('ticker_collection_error')
    return {'status':'degraded' if findings else 'consistent','findings':findings,'recomputed_counts':counts,
            'limitations':['Same-commit JSON consistency only; not independent proof of market prices.',
                           'No correction, dispatch or publication change.']}

def performance(summary):
    """Compare current shadow models with baseline using conservative bounds.
    Alert only if known sample and mature-day gates pass; not a drift significance test.
    """
    days=summary['mature_days']
    if type(days) is not int or days<0:raise ValueError('Invalid mature day count')
    models={}
    for name,row in summary['models'].items():
        c=row['counts']
        if set(c)-{'positive','negative','unknown'}:raise ValueError('Unexpected outcome state')
        p,n,u=(c.get(k,0) for k in ('positive','negative','unknown'))
        if any(type(v) is not int or v<0 for v in (p,n,u)):raise ValueError('Invalid outcome count')
        total=p+n+u;known=p+n
        if row['selected']!=total:raise ValueError('Outcome count mismatch')
        cov=known/total if total else None
        bounds=[p/total,(p+u)/total] if total else None
        ready=days>=MIN_DAYS and known>=MIN_KNOWN and cov is not None and cov>=MIN_COVERAGE
        models[name]={'selected':total,'known':known,'unknown':u,'coverage':cov,'precision_bounds':bounds,
                      'status':'evaluable' if ready else 'insufficient_evidence'}
    base=models.get('baseline')
    if base is None:raise ValueError('Missing baseline')
    for name,r in models.items():
        r['relative_status']='insufficient_evidence'
        if r['status']!='evaluable' or base['status']!='evaluable':continue
        if name=='baseline':r['relative_status']='reference'
        elif r['precision_bounds'][1]<base['precision_bounds'][0]:
            r['relative_status']='below_baseline_bounds'
        elif r['precision_bounds'][0]>base['precision_bounds'][1]:
            r['relative_status']='above_baseline_bounds'
        else:r['relative_status']='overlapping_bounds'
    return {'mode':'shadow_performance_diagnostic_only','mature_days':days,'models':models,
            'thresholds':{'min_mature_days':MIN_DAYS,'min_known':MIN_KNOWN,'min_coverage':MIN_COVERAGE},
            'promotion_allowed':False,
            'limitations':['Bounds reflect unknown outcomes, not statistical confidence intervals.',
                           'Comparison against contemporaneous baseline, not temporal drift detection.',
                           'Overlapping cohorts are dependent; no automatic threshold changes or retraining.']}
