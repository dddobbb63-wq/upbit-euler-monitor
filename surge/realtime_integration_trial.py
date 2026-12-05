"""One-off bounded public API integration smoke; no publication or trading."""
import asyncio
import json
import time
from pathlib import Path

from surge.market import Upbit, Store, Candle, FRAMES, iso, utc
from surge.realtime_trades import Tape, capture as capture_trades
from surge.realtime_reconcile import reconcile
from surge.orderbook_research import capture as capture_books
from surge.reversal_fusion import run, DAY
from surge.realtime_joint import combine


async def both(tape,markets,path):
    async def books():
        await asyncio.sleep(190)
        with (path/'book-events.jsonl').open('x',encoding='utf-8') as raw:
            return await capture_books(markets,45,raw)
    return await asyncio.gather(capture_trades(tape,markets,240),books())


def main():
    root=Path('integration-output')
    root.mkdir(exist_ok=False)
    client=Upbit()
    universe=set(client.markets())
    markets=universe&{'KRW-BTC','KRW-UP2','KRW-POD','KRW-BLEND'}
    if 'KRW-BTC' not in markets:
        raise RuntimeError('BTC market missing')
    # Read actual snapshot as a diagnostic input. Never claim a fresh decision
    # if its original availability and cutoff fail the fusion quality checks.
    source=Path('output/surge_all_scores.json')
    rows=[r for r in json.loads(source.read_text()) if r['market'] in markets] if source.is_file() else []
    tape=Tape(root/'tape.sqlite3')
    history=Store(root/'history.sqlite3')
    try:
        for row in rows:
            end=int(utc(row['as_of_utc']).timestamp())//DAY*DAY
            raw=client.get('candles/days',market=row['market'],to=iso(end),count=31)
            bars=[Candle.read(r,FRAMES['day'],row['market']) for r in raw]
            if any(b.t>=end for b in bars) or len({b.t for b in bars})!=len(bars):
                raise ValueError('Invalid daily candle boundary')
            history.save_page(row['market'],'day',bars)
        trades,book=asyncio.run(both(tape,markets,root))
        for name,doc in [('trades',trades),('book',book)]:
            (root/(name+'.json')).write_text(json.dumps(doc,allow_nan=False))
        checked=reconcile(client,tape.db,trades,limit=len(markets))
        (root/'reconciled.json').write_text(json.dumps(checked,allow_nan=False))
        joint=combine(trades,checked,book,time.time_ns()//1000000)
        (root/'joint-research.json').write_text(json.dumps(joint,allow_nan=False))
        fusion=run(rows,history.db,tape.db,trades,book)
        (root/'fusion.json').write_text(json.dumps(fusion,allow_nan=False))
        matched=sum(r.get('counts',{}).get('aggregate_match',0) for r in checked['rows'])
        book_samples=sum(r['samples'] for r in book['rows'])
        status={'mode':'live_api_smoke_only','markets':sorted(markets),
                'aggregate_matched_minutes':matched,'book_samples':book_samples,
                'snapshot_rows':len(rows),'fusion_counts':fusion['counts'],
                'joint_research_counts':joint['counts'],
                'trades_termination_age_ms':trades['age_since_last_received_ms'],
                'book_termination':book['termination'],
                'limitations':['Four-minute capture cannot establish 3/5-minute baseline readiness.',
                               'Existing snapshot may be stale; blocked status is expected then.',
                               'Connectivity and aggregate matching do not establish predictive accuracy.']}
        (root/'summary.json').write_text(json.dumps(status,allow_nan=False))
        print(json.dumps(status),flush=True)
        if not matched or not book_samples:
            raise RuntimeError('No aggregate match or validated book sample')
    finally:
        tape.close()
        history.close()


if __name__=='__main__':
    main()
