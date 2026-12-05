"""Public trade research capture. No orders, production scores, or verified gap claims."""
import argparse
import asyncio
import json
import math
import sqlite3
import time
import uuid
from pathlib import Path
from statistics import median

from surge.market import Upbit

WS_URL = 'wss://api.upbit.com/websocket/v1'
MINUTE = 60000
MAX_LAG = 5000
MAX_FUTURE = 1000


def subscription(markets):
    codes = sorted(set(markets))
    if not codes or any(not m.startswith('KRW-') for m in codes):
        raise ValueError('KRW universe required')
    return [{'ticket': str(uuid.uuid4())},
            {'type': 'trade', 'codes': codes, 'is_only_realtime': True},
            {'format': 'DEFAULT'}]


def parse_trade(message, markets, received):
    if not isinstance(message, dict) or message.get('type') != 'trade':
        raise ValueError('Unexpected websocket message')
    m = message.get('code')
    sid = message.get('sequential_id')
    ts = message.get('trade_timestamp')
    p = message.get('trade_price')
    v = message.get('trade_volume')
    side = message.get('ask_bid')
    if (m not in markets or message.get('stream_type') != 'REALTIME'
            or type(sid) is not int or sid < 0 or type(ts) is not int or ts <= 0
            or side not in ('BID', 'ASK') or type(received) is not int
            or not all(type(x) in (int, float) and math.isfinite(x) and x > 0 for x in (p, v))
            or not math.isfinite(p*v) or ts > received + MAX_FUTURE):
        raise ValueError('Invalid trade payload')
    return m, sid, ts, received, p, v, side


class Tape:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS trades (
                market TEXT, sid INTEGER, ts INTEGER, received INTEGER,
                price REAL, volume REAL, side TEXT, session TEXT,
                PRIMARY KEY(market,sid));
            CREATE INDEX IF NOT EXISTS tape_session_time ON trades(session,ts);
        """)

    def add(self, trade, session):
        old = self.db.execute(
            'SELECT ts,price,volume,side FROM trades WHERE market=? AND sid=?',
            trade[:2]).fetchone()
        if old is not None:
            if old != (trade[2], trade[4], trade[5], trade[6]):
                raise ValueError('Conflicting duplicate trade')
            return False
        self.db.execute('INSERT INTO trades VALUES (?,?,?,?,?,?,?,?)', (*trade,session))
        return True

    def close(self):
        self.db.commit()
        self.db.close()

    def minute_rows(self, session, start, end, decision):
        # Never include events received after the recorded decision, or stale arrivals.
        sql = """SELECT market,ts/60000*60000,SUM(price*volume),
                 SUM(CASE WHEN side='BID' THEN price*volume ELSE 0 END),
                 COUNT(*),SUM(CASE WHEN side='BID' THEN 1 ELSE 0 END),
                 MAX(received-ts)
                 FROM trades WHERE session=? AND ts>=? AND ts<?
                 AND received<=? GROUP BY market,ts/60000"""
        rows = self.db.execute(sql, (session,start,end,decision)).fetchall()
        return rows


def metrics(minutes, end, width, min_value=1000000):
    """Non-overlapping windows, no fabricated zero-volume bars.
    Missing buckets remain unknown until independent REST reconciliation.
    """
    step = width * MINUTE
    def block(n):
        keys = range(end-(n+1)*step,end-n*step,MINUTE)
        rows = [minutes.get(t) for t in keys]
        if any(r is None or r[4] > MAX_LAG for r in rows):
            return None
        return tuple(sum(r[i] for r in rows) for i in range(4))
    a,b,c = (block(n) for n in range(3))
    if a is None or b is None or c is None:
        return {'status':'insufficient_observed_windows'}
    value,buy,count,buy_count = a
    history = [block(n) for n in range(1,21)]
    baseline = median([r[0] for r in history]) if all(r is not None for r in history) else None
    growth = value/b[0]-1 if b[0]>0 else None
    prior_growth = b[0]/c[0]-1 if c[0]>0 else None
    return {'status':'observed_unreconciled', 'value_krw':value,
            'buy_value_share':buy/value if value else None,
            'cvd_krw':2*buy-value, 'trade_count':count,'buy_count':buy_count,
            'value_growth':growth,'growth_acceleration':growth-prior_growth
                if growth is not None and prior_growth is not None else None,
            'rvol20':value/baseline if baseline else None,
            'meets_research_value_floor':value>=min_value,
            'previous_value_krw':b[0],'previous2_value_krw':c[0]}


def sparse_screen(minutes,end,width):
    # Observed-only lower bounds for prioritizing REST requests, never a flow flag.
    recent=[minutes[t] for t in range(end-width*MINUTE,end,MINUTE) if t in minutes and minutes[t][4]<=MAX_LAG]
    value=sum(r[0] for r in recent);buy=sum(r[1] for r in recent);count=sum(r[2] for r in recent)
    return {'observed_minutes':len(recent),'turnover_krw':value,'buy_share':buy/value if value else None,
            'cvd_krw':2*buy-value,'trade_count':count,'complete':len(recent)==width}


def report(tape, markets, session, first, last, decision, *, widths=(1,3,5)):
    if not widths or len(set(widths))!=len(widths) or any(w not in (1,3,5,15) for w in widths):
        raise ValueError('Invalid window widths')
    # Use only fully elapsed minutes within the last uninterrupted observed session.
    end = min(last, decision-MAX_LAG)//MINUTE*MINUTE
    start = max((first+MINUTE-1)//MINUTE*MINUTE, end-105*MINUTE)
    buckets = {m:{} for m in markets}
    if start < end:
        for m,t,value,buy,count,buy_count,lag in tape.minute_rows(session,start,end,decision):
            buckets[m][t] = (value,buy,count,buy_count,lag)
    rows = [{'market':m,'windows':{str(w):metrics(buckets[m],end,w) for w in widths},
             'sparse_screen':{str(w):sparse_screen(buckets[m],end,w) for w in (1,3)}}
            for m in sorted(markets)]
    return {'mode':'research_only', 'status':'observed_unreconciled',
            'decision_at_ms':decision,'closed_end_ms':end,
            'session':session,'first_received_ms':first,'last_received_ms':last,
            'market_count':len(markets),'rows':rows,
            'limitations':['Socket connectivity does not prove complete trades.',
                           'Missing minutes are unknown; no forward fill.',
                           'No probability, trading eligibility or live promotion.']}


async def capture(tape, markets, seconds):
    from websockets.asyncio.client import connect
    deadline = time.monotonic()+seconds
    attempts = 0
    last_report = None
    while time.monotonic() < deadline and attempts < 5:
        attempts += 1
        session = str(uuid.uuid4())
        first = last = None
        try:
            async with connect(WS_URL, ping_interval=20, ping_timeout=15,
                               open_timeout=10, close_timeout=3, max_queue=256) as ws:
                await ws.send(json.dumps(subscription(markets)))
                while time.monotonic() < deadline:
                    remaining = deadline-time.monotonic()
                    if remaining <= 0:
                        break
                    raw = await asyncio.wait_for(ws.recv(), timeout=min(remaining,45))
                    received = time.time_ns()//1000000
                    trade = parse_trade(json.loads(raw),markets,received)
                    if tape.add(trade,session):
                        if first is None:
                            first = received
                        last = received
                    if time.monotonic() >= deadline:
                        break
        except (TimeoutError, OSError) as exc:
            print('Transport ended:', type(exc).__name__, flush=True)
        except Exception as exc:
            from websockets.exceptions import ConnectionClosed
            if not isinstance(exc, ConnectionClosed):
                raise
            print('Connection ended:', type(exc).__name__, flush=True)
        finally:
            tape.db.commit()
        if first is not None:
            last_report = report(tape,markets,session,first,last,time.time_ns()//1000000)
        if time.monotonic() < deadline and attempts < 5:
            await asyncio.sleep(min(2**attempts,max(0,deadline-time.monotonic())))
    if last_report is None:
        raise RuntimeError('No valid trades observed')
    last_report['connection_attempts'] = attempts
    # If disconnected/retried without another valid session, do not present old windows as fresh.
    last_report['capture_finished_ms'] = time.time_ns()//1000000
    last_report['age_since_last_received_ms'] = last_report['capture_finished_ms']-last_report['last_received_ms']
    return last_report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seconds',type=int,default=120)
    parser.add_argument('--db',type=Path,default=Path('realtime-output/tape.sqlite3'))
    parser.add_argument('--output',type=Path,default=Path('realtime-output/report.json'))
    args = parser.parse_args()
    if not 30<=args.seconds<=7200:
        parser.error('seconds must be 30..7200')
    markets = set(Upbit().markets())
    if 'KRW-BTC' not in markets:
        raise RuntimeError('KRW universe unavailable')
    args.db.parent.mkdir(parents=True,exist_ok=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tape = Tape(args.db)
    try:
        result = asyncio.run(capture(tape,markets,args.seconds))
        temp = args.output.with_suffix('.tmp')
        temp.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
        temp.replace(args.output)
    finally:
        tape.close()


if __name__ == '__main__':
    main()
