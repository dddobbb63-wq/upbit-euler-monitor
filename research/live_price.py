"""Independent public Upbit ticker capture, not a trading signal."""
import argparse
import json
import math
import os
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://api.upbit.com/v1"
RESTRICTED = {401, 403, 418, 429, 451}
MAX_RECEIPT_AGE = 90
MAX_TRADE_AGE = 120
MAX_BODY = 4 * 1024 * 1024
BATCH = 80
MAX_MARKETS = 1000
MAX_CALLS = 16
MODE = "upbit_independent_price_v1"

def market_ok(m):
    return isinstance(m, str) and re.fullmatch(r"KRW-[A-Z0-9]{1,24}", m) is not None

def positive(v):
    return type(v) in (int, float) and math.isfinite(v) and v > 0

def request(path, **params):
    if path not in ("/market/all", "/ticker", "/trades/ticks"):
        raise ValueError("unsupported endpoint")
    req = Request(BASE + path + "?" + urlencode(params),
                  headers={"Accept": "application/json", "User-Agent": "UpbitPriceMonitor/1.0"})
    with urlopen(req, timeout=6) as response:
        raw = response.read(MAX_BODY + 1)
    if len(raw) > MAX_BODY:
        raise ValueError("response too large")
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("response is not a list")
    return data

def inventory(data):
    if not isinstance(data, list) or not data or any(not isinstance(x, dict) for x in data):
        raise ValueError("invalid inventory")
    rows = [x.get("market") for x in data]
    if any(not isinstance(m, str) for m in rows):
        raise ValueError("invalid market")
    markets = [m for m in rows if m.startswith("KRW-")]
    if not markets or len(markets) > MAX_MARKETS or len(set(markets)) != len(markets) or not all(map(market_ok, markets)):
        raise ValueError("invalid KRW inventory")
    return sorted(markets)

def record(raw, expected, received, endpoint):
    if not isinstance(raw, dict) or raw.get("market") != expected or not market_ok(expected):
        raise ValueError("market mismatch")
    p = raw.get("trade_price")
    ts = raw.get("trade_timestamp") if endpoint == "ticker" else raw.get("timestamp")
    if not positive(p) or type(ts) is not int or ts <= 0 or ts / 1000 > received:
        raise ValueError("invalid price or trade timestamp")
    return {"market": expected, "price": p, "trade_at": ts / 1000,
            "received_at": received, "source": "upbit_" + endpoint}

def fresh(row, now):
    if not isinstance(row, dict):
        return False
    try:
        return (market_ok(row["market"]) and row["source"] in ("upbit_ticker", "upbit_trades")
                and positive(row["price"]) and positive(row["received_at"]) and positive(row["trade_at"])
                and 0 <= now - row["received_at"] <= MAX_RECEIPT_AGE
                and 0 <= now - row["trade_at"] <= MAX_TRADE_AGE
                and row["trade_at"] <= row["received_at"])
    except (KeyError, TypeError):
        return False

def collect(markets=None, get=request, clock=time.time, sleep=time.sleep):
    started = clock()
    errors = []
    halted = None
    rows = {}
    universe = None
    calls = 0
    scope = "selected" if markets else "all_krw"
    def call(path, **params):
        nonlocal calls, halted
        if halted is not None:
            return None
        if calls >= MAX_CALLS:
            errors.append({"endpoint": path, "error": "call_budget"})
            return None
        if calls:
            sleep(.2)
        calls += 1
        try:
            return get(path, **params)
        except HTTPError as e:
            if e.code in RESTRICTED:
                halted = e.code
            errors.append({"endpoint": path, "http_status": e.code})
        except (OSError, ValueError, TypeError) as e:
            errors.append({"endpoint": path, "error": type(e).__name__})
        return None
    if markets:
        universe = sorted(set(markets))
        if len(universe) > MAX_MARKETS or not all(map(market_ok, universe)):
            raise ValueError("invalid selected market")
    else:
        raw = call("/market/all", is_details="true")
        if raw is not None:
            try:
                universe = inventory(raw)
            except ValueError:
                errors.append({"endpoint": "/market/all", "error": "invalid_inventory"})
    if universe:
        for i in range(0, len(universe), BATCH):
            group = universe[i:i+BATCH]
            raw = call("/ticker", markets=",".join(group))
            received = clock()
            if raw is None:
                continue
            if not isinstance(raw, list) or any(not isinstance(x, dict) for x in raw):
                errors.append({"endpoint": "/ticker", "error": "invalid_batch"})
                continue
            names = [x.get("market") for x in raw]
            if any(not isinstance(m, str) or m not in group for m in names) or len(set(names)) != len(names):
                errors.append({"endpoint": "/ticker", "error": "unexpected_or_duplicate_market"})
                continue
            for x in raw:
                m = x["market"]
                try:
                    rows[m] = record(x, m, received, "ticker")
                except ValueError:
                    errors.append({"market": m, "error": "invalid_ticker"})
        # Only a single explicitly requested market may use a same-venue fallback.
        # Never bypass restriction responses or silently replace KRW with another venue.
        if scope == "selected" and len(universe) == 1 and halted is None:
            m = universe[0]
            if not fresh(rows.get(m), clock()):
                raw = call("/trades/ticks", market=m, count=1)
                received = clock()
                if isinstance(raw, list) and len(raw) == 1:
                    try:
                        row = record(raw[0], m, received, "trades")
                        if fresh(row, received):
                            rows[m] = row
                    except ValueError:
                        errors.append({"market": m, "error": "invalid_trade_fallback"})
    now = clock()
    count = sum(fresh(row, now) for row in rows.values())
    complete = bool(universe and len(rows) == len(universe) and not errors and halted is None)
    status = "ready" if complete and count == len(universe) else "partial" if count else "hold"
    return {"mode": MODE, "scope": scope, "started_at": started, "captured_at": now,
            "status": status, "coverage_status": "complete" if complete else "incomplete",
            "market_count": len(universe) if universe else None,
            "fresh_count": count, "observed_count": len(rows),
            "stale_markets": sorted(m for m, row in rows.items() if not fresh(row, now)),
            "missing_markets": sorted(set(universe or []) - set(rows)),
            "calls": calls, "halted": halted, "errors": errors, "rows": rows,
            "production_signal": None, "promotion_allowed": False}

def quote(snapshot, market, now):
    """Recheck age at consumption, including when reading an old artifact."""
    if snapshot.get("mode") != MODE or not market_ok(market):
        raise ValueError("invalid snapshot or market")
    rows = snapshot.get("rows", {})
    if not isinstance(rows, dict):
        raise ValueError("invalid rows")
    row = rows.get(market)
    if not isinstance(row, dict) or row.get("market") != market:
        return {"market": market, "status": "missing", "current_price": None}
    captured = snapshot.get("captured_at")
    ok = (positive(captured) and 0 <= now - captured <= MAX_RECEIPT_AGE
          and fresh(row, now) and row["received_at"] <= captured
          and snapshot.get("halted") is None)
    return {"market": market, "status": "fresh" if ok else "stale", 
            "current_price": row["price"] if ok else None,
            "last_observed_price": row.get("price"), "trade_at": row.get("trade_at"),
            "received_at": row.get("received_at"), "source": row.get("source")}

def movements(current, history, now):
    """Observed 1/5-minute price moves only, not surge predictions."""
    result = {}
    for horizon, low, high in ((60, 45, 90), (300, 270, 330)):
        choices = [s for s in history if s.get("mode") == MODE and
                   low <= current["captured_at"] - s["captured_at"] <= high]
        if not choices:
            result[str(horizon)] = {"status": "insufficient_history", "rows": []}
            continue
        old = min(choices, key=lambda s: abs(current["captured_at"] - s["captured_at"] - horizon))
        ranked = []
        comparable = 0
        for m, row in current["rows"].items():
            prior = old["rows"].get(m)
            if quote(current, m, now)["status"] != "fresh" or quote(old, m, old["captured_at"])["status"] != "fresh":
                continue
            if row["trade_at"] <= prior["trade_at"] or not low <= row["received_at"] - prior["received_at"] <= high:
                continue
            comparable += 1
            move = row["price"] / prior["price"] - 1
            if move > 0:
                ranked.append({"market": m, "return": move, "price": row["price"]})
        ranked.sort(key=lambda r: (-r["return"], r["market"]))
        result[str(horizon)] = {"status": "observed_only" if comparable else "insufficient_coverage",
                                "compared_markets": comparable, "rows": ranked[:15]}
    return result

def write(path, snapshot):
    path.parent.mkdir(parents=True, exist_ok=True)
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            json.dump(snapshot, stream, allow_nan=False, separators=(",", ":"))
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

def capture_exit_code(snapshot):
    """Distinguish transport/coverage success from per-market trade freshness."""
    if snapshot.get("halted") is not None or snapshot.get("coverage_status") != "complete":
        return 2
    if snapshot.get("scope") == "all_krw":
        return 0 if snapshot.get("fresh_count", 0) > 0 else 2
    return 0 if snapshot.get("status") == "ready" else 2

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--market", action="append")
    p.add_argument("--output", type=Path, default=Path("live-price-output/latest.json"))
    p.add_argument("--read", type=Path)
    p.add_argument("--samples", type=int, default=1, help="0: continuous external host mode")
    a = p.parse_args()
    if a.read:
        if not a.market or len(a.market) != 1:
            p.error("--read requires one --market")
        q = quote(json.loads(a.read.read_text()), a.market[0], time.time())
        print(json.dumps(q, allow_nan=False))
        return 0 if q["status"] == "fresh" else 2
    if a.samples < 0:
        p.error("samples must be nonnegative")
    history = []
    i = 0
    while not a.samples or i < a.samples:
        started = time.monotonic()
        s = collect(a.market)
        s["price_moves"] = movements(s, history, time.time())
        write(a.output, s)
        print("PRICE_META " + json.dumps({k:v for k,v in s.items() if k != "rows"}, allow_nan=False), flush=True)
        for m in sorted(s["rows"]):
            print("PRICE " + json.dumps(quote(s, m, time.time()), allow_nan=False), flush=True)
        history = [x for x in history if s["captured_at"] - x["captured_at"] <= 360] + [s]
        i += 1
        if s["halted"] is not None:
            return 2
        if not a.samples or i < a.samples:
            time.sleep(max(0, 60 - (time.monotonic() - started)))
    return capture_exit_code(s)

if __name__ == "__main__":
    raise SystemExit(main())
