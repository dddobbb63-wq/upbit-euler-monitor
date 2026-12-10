"""Public Upbit data, exchange calendar, and gap-aware candle storage."""

import json
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import math
from pathlib import Path
import re
import sqlite3
import socket
import errno
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UTC = timezone.utc
LOG = logging.getLogger(__name__)


def api_error_kind(error):
    if isinstance(error, HTTPError):
        return f'http_{error.code}'
    reason = error.reason if isinstance(error, URLError) else error
    if isinstance(reason, socket.gaierror):
        return 'dns_temporary' if reason.errno == socket.EAI_AGAIN else 'dns_failure'
    if isinstance(reason, TimeoutError):
        return 'timeout'
    if isinstance(reason, ValueError):
        return 'invalid_payload'
    return 'transport_error'


def utc(value):
    result = datetime.fromisoformat(value)
    return result.replace(tzinfo=UTC) if result.tzinfo is None else result.astimezone(UTC)


def iso(timestamp):
    return datetime.fromtimestamp(timestamp, UTC).isoformat()


@dataclass(frozen=True)
class Frame:
    path: str
    count: int
    seconds: int | None = None

    def floor(self, time_s):
        if self.seconds:
            return time_s // self.seconds * self.seconds
        date = datetime.fromtimestamp(time_s, UTC)
        anchor = date.replace(hour=0, minute=0, second=0, microsecond=0)
        if self.path.endswith('/months'):
            anchor = anchor.replace(day=1)
        else:
            anchor -= timedelta(days=anchor.weekday())
        return int(anchor.timestamp())

    def shift(self, time_s, slots):
        if self.seconds:
            return time_s + self.seconds * slots
        date = datetime.fromtimestamp(time_s, UTC)
        if self.path.endswith('/weeks'):
            return int((date + timedelta(weeks=slots)).timestamp())
        year, month = divmod(date.year * 12 + date.month - 1 + slots, 12)
        return int(date.replace(year=year, month=month + 1).timestamp())


FRAMES = {
    'month': Frame('candles/months', 36),
    'week': Frame('candles/weeks', 104),
    'day': Frame('candles/days', 200, 86400),
    'h4': Frame('candles/minutes/240', 200, 14400),
    'h1': Frame('candles/minutes/60', 200, 3600),
    'm15': Frame('candles/minutes/15', 200, 900),
    'm5': Frame('candles/minutes/5', 200, 300),
}


class Blocked(RuntimeError):
    """Stop after the API explicitly blocks the client."""


class TransientFetch(RuntimeError):
    """Retry budget exhausted for a temporary transport or server failure only."""


def retryable_transport(error):
    if isinstance(error, HTTPError):
        return 500 <= error.code < 600
    if isinstance(error, URLError):
        error = error.reason
    return (isinstance(error, (TimeoutError, ConnectionError))
            or isinstance(error, socket.gaierror) and error.errno == socket.EAI_AGAIN
            or isinstance(error, OSError) and error.errno in
            (errno.ECONNRESET, errno.ECONNREFUSED, errno.ETIMEDOUT, errno.EHOSTUNREACH, errno.ENETUNREACH))


class Upbit:
    def __init__(self, spacing=0.17):
        self.spacing = spacing
        self.lock = threading.Lock()
        self.next_request = 0.0
        self.halted = False
        self.halt_reason = 'Upbit request halted'

    def defer(self, seconds):
        with self.lock:
            self.next_request = max(self.next_request, time.monotonic() + seconds)

    def acquire(self):
        while True:
            with self.lock:
                if self.halted:
                    raise Blocked(self.halt_reason)
                wait = self.next_request - time.monotonic()
                if wait <= 0:
                    self.next_request = time.monotonic() + self.spacing
                    return
            time.sleep(wait)

    def get(self, path, **params):
        url = 'https://api.upbit.com/v1/' + path + '?' + urlencode(params)
        request = Request(url, headers={'Accept': 'application/json', 'User-Agent': 'SurgeMonitor/2.0'})
        for attempt in range(4):
            self.acquire()
            started = time.monotonic()
            try:
                with urlopen(request, timeout=12) as response:
                    remaining = response.headers.get('Remaining-Req', '')
                    if re.search(r'\bsec\s*=\s*0\b', remaining):
                        self.defer(1)
                    result = json.load(response)
                    if not isinstance(result, list):
                        raise ValueError('Expected an array from Upbit')
                    return result
            except HTTPError as error:
                LOG.warning('upbit_request_failed endpoint=%s kind=%s attempt=%d elapsed_ms=%.0f remaining=%s',
                            path, api_error_kind(error), attempt + 1,
                            (time.monotonic() - started) * 1000, (error.headers or {}).get('Remaining-Req', 'unknown'))
                if error.code in (403, 418, 451):
                    with self.lock:
                        self.halted = True
                        self.halt_reason = f'Upbit HTTP {error.code}; run halted'
                    raise Blocked(self.halt_reason) from error
                if error.code == 429:
                    retry = (error.headers or {}).get('Retry-After', '2')
                    try:
                        delay = float(retry)
                    except ValueError:
                        try:
                            delay = parsedate_to_datetime(retry).timestamp() - time.time()
                        except (ValueError, TypeError):
                            delay = 2
                    if not math.isfinite(delay) or delay > 30:
                        with self.lock:
                            self.halted = True
                            self.halt_reason = 'Upbit Retry-After exceeds bounded run budget'
                        raise Blocked(self.halt_reason) from error
                    self.defer(max(2, delay))
                    if attempt == 3:
                        with self.lock:
                            self.halted = True
                            self.halt_reason = 'Upbit HTTP 429 retry budget exhausted; run halted'
                        raise Blocked(self.halt_reason) from error
                elif error.code < 500:
                    raise
                last = error
            except (OSError, ValueError) as error:
                kind = api_error_kind(error)
                LOG.warning('upbit_request_failed endpoint=%s kind=%s attempt=%d elapsed_ms=%.0f',
                            path, kind, attempt + 1, (time.monotonic() - started) * 1000)
                if kind == 'dns_failure':
                    with self.lock:
                        self.halted = True
                        self.halt_reason = f'Upbit {kind}; run halted'
                    raise Blocked(self.halt_reason) from error
                last = error
            if attempt < 3:
                time.sleep(2 ** attempt)
        failure = TransientFetch if retryable_transport(last) else RuntimeError
        raise failure(f'{path} retries exhausted ({api_error_kind(last)}): {last}') from last

    def markets(self):
        return {
            row['market']: row for row in self.get('market/all', is_details='true')
            if row['market'].startswith('KRW-')
        }

    def tickers(self):
        return {row['market']: row for row in self.get('ticker/all', quote_currencies='KRW')}


@dataclass(frozen=True, slots=True)
class Candle:
    t: int
    open: float
    high: float
    low: float
    close: float
    volume: float
    value: float

    @classmethod
    def read(cls, row, frame, market):
        t = int(utc(row['candle_date_time_utc']).timestamp())
        values = tuple(float(row[key]) for key in (
            'opening_price', 'high_price', 'low_price', 'trade_price',
            'candle_acc_trade_volume', 'candle_acc_trade_price',
        ))
        o, h, lo, c, v, q = values
        # Tiny fills may report positive base volume and zero rounded KRW value.
        if (row.get('market') != market or frame.floor(t) != t
                or not all(math.isfinite(x) and x > 0 for x in (o, h, lo, c, v))
                or not math.isfinite(q) or q < 0
                or lo > min(o, c) or h < max(o, c)):
            raise ValueError(f'Invalid {market} candle at {iso(t)}')
        return cls(t, o, h, lo, c, v, q)


@dataclass
class Window:
    bars: list
    quality: dict


class Store:
    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=30)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS candles (
                market TEXT, frame TEXT, t INTEGER, o REAL, h REAL, l REAL, c REAL, v REAL, q REAL,
                PRIMARY KEY (market, frame, t)) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS coverage (
                market TEXT, frame TEXT, start INTEGER, end INTEGER,
                PRIMARY KEY (market, frame, start)) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS scores (
                as_of INTEGER, market TEXT, payload TEXT,
                PRIMARY KEY (as_of, market)) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS universes (
                as_of INTEGER PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS publications (
                as_of INTEGER PRIMARY KEY, published_at TEXT NOT NULL,
                source TEXT NOT NULL, reference TEXT NOT NULL);
        """)

    def close(self):
        self.db.close()

    def ranges(self, market, name):
        return self.db.execute(
            'SELECT start, end FROM coverage WHERE market=? AND frame=? ORDER BY start',
            (market, name),
        ).fetchall()

    def save_page(self, market, name, bars, coverage=None):
        with self.db:
            self.db.executemany(
                'INSERT OR REPLACE INTO candles VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                ((market, name, c.t, c.open, c.high, c.low, c.close, c.volume, c.value) for c in bars),
            )
            if coverage:
                start, end = coverage
                matching = [(a, b) for a, b in self.ranges(market, name) if a <= end and b >= start]
                self.db.executemany(
                    'DELETE FROM coverage WHERE market=? AND frame=? AND start=?',
                    ((market, name, a) for a, _ in matching),
                )
                self.db.execute('INSERT INTO coverage VALUES (?, ?, ?, ?)', (
                    market, name, min([start] + [a for a, _ in matching]),
                    max([end] + [b for _, b in matching]),
                ))

    def bars(self, market, name, start, end):
        return [Candle(*row) for row in self.db.execute(
            'SELECT t, o, h, l, c, v, q FROM candles '
            'WHERE market=? AND frame=? AND t>=? AND t<? ORDER BY t',
            (market, name, start, end),
        )]

    def window(self, market, name, as_of, suspect=()):
        frame = FRAMES[name]
        end = frame.floor(as_of)
        start = frame.shift(end, -frame.count)
        return window(frame, as_of, self.bars(market, name, start, end), self.ranges(market, name), suspect)

    def save_universe(self, as_of, markets):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO universes VALUES (?, ?)', (as_of, json.dumps(markets)))

    @staticmethod
    def score_records(as_of, rows):
        keys = ('market', 'score', 'components', 'signal_eligible', 'signal', 'filters',
                'last_closed_price', 'available_at_utc', 'forecast', 'reversal', 'risk_score', 'risk_penalty',
                'trade_warning', 'market_alerts')
        # Capture only compact, contemporaneous inputs; old archives lack this
        # optional field. Do not reconstruct missing features from later data.
        feature_keys = ('return_1','rvol20','rsi','macd_hist','atr','vwap20','close',
                        'bb_prior_width_percentile','cmf','obv_trend20',
                        'btc_relative_strength','breakout20','bb_squeeze_release')
        def snapshot(row):
            payload = {key: row[key] for key in keys if key in row}
            if isinstance(row.get('timeframes'), dict):
                frames = row['timeframes']
                flow = row.get('trade_flow') or {}
                quality = row.get('data_quality') or {}
                from surge.research_codec import encode
                payload['research_features'] = encode({
                    'version': 1,
                    'frames': {name: {key: (frames.get(name) or {}).get(key) for key in feature_keys}
                               for name in ('m15','h1','h4','day')},
                    'quality': {name: {key: (quality.get(name) or {}).get(key)
                                       for key in ('contiguous','api_error')}
                                for name in ('m15','h1','h4','day')},
                    'trade_flow': {key: flow.get(key) for key in
                                   ('status','reason','cvd_krw','buy_value_share')
                                   if key in ('status','reason') or flow.get('status') == 'verified'},
                    'last_24h_closed_return': row.get('last_24h_closed_return'),
                })
            return payload
        return [(as_of, row['market'], json.dumps(
            snapshot(row), ensure_ascii=False, allow_nan=False, separators=(',', ':')
        )) for row in rows]

    def save_scores(self, as_of, rows):
        with self.db:
            self.db.executemany(
                'INSERT OR IGNORE INTO scores SELECT ?, ?, ? '
                'WHERE NOT EXISTS (SELECT 1 FROM publications WHERE as_of = ?)',
                (record + (as_of,) for record in self.score_records(as_of, rows)),
            )

    def record_publication(self, as_of, rows, published_at, source, reference):
        records = self.score_records(as_of, rows)
        if not records or len({record[1] for record in records}) != len(records):
            raise ValueError('Report must contain unique market rows')
        with self.db:
            event = self.db.execute('INSERT OR IGNORE INTO publications VALUES (?, ?, ?, ?)',
                                    (as_of, published_at, source, reference))
            if not event.rowcount:
                return False
            self.db.execute('DELETE FROM scores WHERE as_of=?', (as_of,))
            self.db.executemany('INSERT INTO scores VALUES (?, ?, ?)', records)
        return True


def window(frame, as_of, bars, ranges, suspect=()):
    end = frame.floor(as_of)
    start = frame.shift(end, -frame.count)
    by_time = {bar.t: bar for bar in bars if start <= bar.t < end}
    recent = []
    gaps = {'no_trade': [], 'unverified': []}
    for i in range(frame.count):
        t = frame.shift(start, i)
        if t in by_time:
            recent.append(by_time[t])
        else:
            recent.clear()
            kind = 'no_trade' if t not in suspect and any(a <= t < b for a, b in ranges) else 'unverified'
            gaps[kind].append(t)
    return Window(recent, {
        'expected': frame.count, 'observed': len(by_time), 'contiguous': len(recent),
        'last_closed_utc': iso(max(by_time)) if by_time else None,
        'no_trade_intervals': len(gaps['no_trade']),
        'unverified_intervals': len(gaps['unverified']),
        'recent_no_trade_utc': [iso(t) for t in gaps['no_trade'][-3:]],
        'recent_unverified_utc': [iso(t) for t in gaps['unverified'][-3:]],
    })


def fetch_frame(client, market, name, end, start, cached, max_pages=220):
    """Return pages with bounded coverage, preserving completed pages after a failure."""
    frame = FRAMES[name]
    cursor = end
    for _ in range(max_pages):
        if cursor <= start:
            return
        connected = next(((a, b) for a, b in cached if a < cursor <= b), None)
        if connected:
            cursor = connected[0]
            continue
        lower = max([start] + [b for _, b in cached if start < b < cursor])
        count = 1
        while count < 200 and frame.shift(cursor, -count) > lower:
            count += 1
        # Include an anchor when a hole surrounds the previous coverage boundary.
        count = min(200, count + (lower > start))
        rows = client.get(frame.path, market=market, to=iso(cursor), count=count)
        bars = [Candle.read(row, frame, market) for row in rows]
        if not bars:
            # An empty response cannot establish when this market first traded.
            return
        starts = [bar.t for bar in bars]
        if starts != sorted(set(starts), reverse=True) or any(frame.shift(t, 1) > cursor for t in starts):
            raise ValueError(f'Invalid candle pagination for {market}/{name}')
        oldest = starts[-1]
        yield bars, (oldest, cursor)
        cursor = oldest
        if len(bars) < count:
            return
    raise RuntimeError(f'Candle page limit exceeded for {market}/{name}')
