"""Fresh subset snapshot plus bounded live capture; no production publication."""
import asyncio
from collections import Counter
import json
import time
from pathlib import Path

from surge.market import Upbit,Store,FRAMES,iso
from surge.ingest import BASE_FRAMES,collect_frames,check_subframes
from surge.scoring import evaluate
from surge.realtime_trades import Tape,capture as capture_trades
from surge.orderbook_research import capture as capture_books
from surge.realtime_reconcile import reconcile
from surge.reversal_fusion import run

CAPTURE_SECONDS=1080
BOOK_SECONDS=120
COHORT={'KRW-BTC','KRW-UP2','KRW-POD','KRW-BLEND'}


def fresh_snapshot(client,store):
    meta=client.markets()
    markets=sorted(COHORT&meta.keys())
    if 'KRW-BTC' not in markets or len(markets)<2:
        raise RuntimeError('Required test universe unavailable')
    asof=int(time.time())//3600*3600
    errors=collect_frames(client,store,asof,[(m,f) for m in markets for f in BASE_FRAMES])
    views={};issues={}
    from surge.market import utc
    for m in markets:
        issues[m]=check_subframes(store,m,asof)
        views[m]={f:store.window(m,f,asof,{
            int(utc(t).timestamp()) for issue in issues[m] if issue['child']==f
            for t in issue['unverified_child_slots']}) for f in BASE_FRAMES}
    # Metadata and ticker observed before publication, never backdated.
    tickers=client.tickers()
    rows=[evaluate(m,views[m],views['KRW-BTC'],asof,meta[m],tickers.get(m),
                   errors.get(m),issues[m]) for m in markets]
    now=time.time()
    for r in rows:r.update(as_of_utc=iso(asof),available_at_utc=iso(now))
    return rows,asof


def plan_capture(asof,now,seconds=CAPTURE_SECONDS):
    # Do not start an 18-minute trial that is guaranteed to expire the
    # existing 75-minute snapshot freshness budget.
    if not 0<=now-asof<=75*60-seconds-60:
        raise RuntimeError('Insufficient freshness budget; rerun with current-hour snapshot')
    return seconds


async def both(tape,markets,root,seconds):
    async def books():
        await asyncio.sleep(seconds-BOOK_SECONDS)
        with (root/'book-events.jsonl').open('x',encoding='utf-8') as raw:
            return await capture_books(markets,BOOK_SECONDS,raw)
    return await asyncio.gather(capture_trades(tape,markets,seconds),books())


def write(root,name,value):
    p=root/(name+'.json')
    p.write_text(json.dumps(value,allow_nan=False),encoding='utf-8')


def main():
    root=Path('aligned-output');root.mkdir(exist_ok=False)
    client=Upbit();history=Store(root/'history.sqlite3');tape=Tape(root/'tape.sqlite3')
    try:
        rows,asof=fresh_snapshot(client,history)
        write(root,'snapshot',rows)
        seconds=plan_capture(asof,time.time())
        markets={r['market'] for r in rows}
        trades,book=asyncio.run(both(tape,markets,root,seconds))
        write(root,'trades',trades);write(root,'book',book)
        # Compute decision-time diagnostics before the later REST comparison.
        fusion=run(rows,history.db,tape.db,trades,book)
        write(root,'fusion',fusion)
        checked=reconcile(client,tape.db,trades,len(markets))
        write(root,'reconciled',checked)
        counts=Counter()
        for r in checked['rows']:counts.update(r.get('counts',{}))
        pressure=Counter((width,window.get('status','unknown'))
             for r in checked['rows'] for width,window in r.get('windows',{}).items())
        statuses={w:{s:n for (k,s),n in pressure.items() if k==w} for w in ('1','3','5')}
        reasons=Counter(reason for r in fusion['rows'] for reason in r.get('reasons',[]))
        result={'mode':'aligned_subset_trial_only','markets':sorted(markets),
                'snapshot_age_at_decision_seconds':trades['decision_at_ms']/1000-asof,
                'capture_seconds_requested':seconds,
                'fusion_counts':fusion['counts'],'fusion_reasons':dict(reasons),
                'rest_minute_states':dict(counts),'window_statuses':statuses,
                'book_samples':sum(r['samples'] for r in book['rows']),
                'limitations':['Four selected markets, not the full universe.',
                               '18 minutes permits three 5-minute windows but not a full 20-window baseline.',
                               'REST reconciliation occurs after decision; no prospective receipt or accuracy claim.',
                               'No schedule, orders or production writes.']}
        write(root,'summary',result);print('ALIGNED_TRIAL '+json.dumps(result),flush=True)
        if not counts['aggregate_match'] or not result['book_samples']:
            raise RuntimeError('No aggregate match or valid book sample')
    finally:
        tape.close();history.close()


if __name__=='__main__':main()
