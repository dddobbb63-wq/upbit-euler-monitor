"""Isolated public-data research scan. No production writes or orders."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from surge.market import FRAMES, Store, Upbit, UTC, iso, utc
from surge.ingest import collect_frames, check_subframes
from surge.sparse_research import sparse_window, research_features, reversal_priority, select_research_watch, research_trade_flow, reversal_diagnostics, sparse_burst

def run(client, store, limit=12):
    markets = client.markets()
    if 'KRW-BTC' not in markets:
        raise RuntimeError('KRW universe unavailable')
    observed = int(datetime.now(UTC).timestamp())
    cutoff = FRAMES['h1'].floor(observed)
    names = ('week','day','h4','h1','m15')
    errors = collect_frames(client,store,cutoff,[(m,f) for m in sorted(markets) for f in names])
    rows, views = [], {}
    for market, meta in sorted(markets.items()):
        issues = check_subframes(store,market,cutoff)
        features, quality = {}, {}
        for name in names:
            frame = FRAMES[name]
            end = frame.floor(cutoff)
            bars = store.bars(market,name,frame.shift(end,-frame.count),end)
            ranges = store.ranges(market,name)
            suspect = {int(utc(t).timestamp()) for issue in issues if issue['child']==name
                       for t in issue['unverified_child_slots']}
            result = research_features(frame,cutoff,bars,ranges,suspect)
            features[name], quality[name] = result['features'],result['quality']
            quality[name]['api_error'] = errors.get(market,{}).get(name)
            if name == 'm15':
                views[market] = sparse_window(frame,cutoff,bars,ranges,suspect)
        event = meta.get('market_event') or {}
        alerts = [k for k,v in (event.get('caution') or {}).items() if v]
        rows.append({'market':market,'market_alerts':alerts,'trade_warning':bool(event.get('warning')),
                     'sparse_reversal':reversal_priority(features,quality) if not issues else None,
                     'reversal_reasons': ['aggregate_mismatch'] if issues else reversal_diagnostics(features,quality),
                     'sparse_burst':sparse_burst(features,quality) if not issues else None,
                     'quality':quality,'aggregate_issues':issues})
    fresh = sum(bool(r['quality']['h1']['normalized_contiguous']) and not r['quality']['h1']['api_error'] for r in rows)
    if fresh < .75 * len(rows):
        raise RuntimeError(f'Insufficient research coverage: {fresh}/{len(rows)}')
    watch = select_research_watch(rows,observed,int(datetime.now(UTC).timestamp()),limit)
    fast_cutoff = FRAMES['m5'].floor(int(datetime.now(UTC).timestamp()))
    deferred = watch[24:]
    watch = watch[:24]
    fast_errors = collect_frames(client,store,fast_cutoff,[(r['market'],f) for r in watch for f in ('m5','m15')])
    by_market = {r['market']:r for r in rows}
    for row in watch:
        m = row['market']
        row['fast_errors'] = fast_errors.get(m,{})
        row['fast_quality'] = {f:store.window(m,f,fast_cutoff).quality for f in ('m5','m15')}
        if by_market[m]['aggregate_issues'] or errors.get(m,{}).get('m15'):
            row['trade_flow'] = {'status':'missing','reason':'candle_quality'}
        else:
            row['trade_flow'] = research_trade_flow(client,m,cutoff,views[m])
    return {'status':'research_only','as_of_utc':iso(cutoff),'market_observed_utc':iso(observed),
            'fast_as_of_utc':iso(fast_cutoff),'available_at_utc':datetime.now(UTC).isoformat(),
            'market_count':len(rows),'fresh_h1_count':fresh,'watch':watch,'deferred_attention':deferred,'rows':rows}

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--db',type=Path,default=Path('.sparse-state/history.sqlite3'))
    p.add_argument('--output',type=Path,default=Path('sparse-output/report.json'))
    args=p.parse_args()
    store=Store(args.db)
    try:
        report=run(Upbit(),store)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False))
    finally:
        store.close()

if __name__=='__main__':
    main()
