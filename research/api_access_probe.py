"""Bounded public Upbit endpoint diagnostics; never produces trading signals."""
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import math
import socket
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://api.upbit.com/v1/"
MAX_BODY = 4 * 1024 * 1024
STOP = {401, 403, 418, 451}
MAX_AGE = 120

def retry_delay(headers, now):
    raw = headers.get("Retry-After", "2")
    try:
        delay = float(raw)
    except (TypeError, ValueError):
        try:
            delay = parsedate_to_datetime(raw).timestamp() - now
        except (TypeError, ValueError, OverflowError):
            return None
    return max(2, delay) if math.isfinite(delay) and delay <= 30 else None

def transport_kind(exc):
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, socket.gaierror):
        return "dns"
    if isinstance(cause, TimeoutError):
        return "timeout"
    if isinstance(cause, OSError):
        return "transport"
    return "unknown_transport"

class Probe:
    def __init__(self, opener=urlopen, sleep=time.sleep, clock=time.time, monotonic=time.monotonic):
        self.opener, self.sleep, self.clock, self.monotonic = opener, sleep, clock, monotonic
        self.events = []
        self.halted = False
        self.calls = 0
        self.next_call = 0

    def request(self, label, path, **params):
        if self.halted:
            return None
        req = Request(BASE + path + "?" + urlencode(params),
                      headers={"Accept": "application/json", "User-Agent": "SurgeMonitor-Diagnostic/1.0"})
        for attempt in range(2):
            self.sleep(max(0, self.next_call - self.monotonic()))
            started = self.monotonic()
            self.calls += 1
            event = {"endpoint": label, "attempt": attempt+1, "started_at": self.clock(),
                     "http_status": None, "remaining_req": None, "retry_after": None,
                     "result": None}
            delay = 0.25
            payload = None
            retry = False
            try:
                with self.opener(req, timeout=8) as response:
                    event["http_status"] = response.status
                    event["remaining_req"] = response.headers.get("Remaining-Req")
                    event["retry_after"] = response.headers.get("Retry-After")
                    raw = response.read(MAX_BODY+1)
                    event["body_bytes"] = len(raw)
                    if len(raw)>MAX_BODY:
                        raise ValueError("body_limit")
                    payload = json.loads(raw)
                    if not isinstance(payload, list) or not payload or not all(isinstance(r,dict) for r in payload):
                        raise ValueError("invalid_array")
                    event["result"] = "ok"
                    event["rows"] = len(payload)
            except HTTPError as exc:
                code = exc.code
                event.update(http_status=code, remaining_req=exc.headers.get("Remaining-Req"),
                             retry_after=exc.headers.get("Retry-After"), result="http_error")
                if code in STOP:
                    self.halted = True
                elif code == 429:
                    pause = retry_delay(exc.headers, self.clock())
                    if pause is None or attempt == 1:
                        self.halted = True
                    else:
                        retry, delay = True, pause
                elif 500 <= code < 600:
                    retry, delay = True, 2
                exc.close()
            except (OSError, URLError) as exc:
                event["result"] = transport_kind(exc)
                # One bounded retry only; DNS configuration errors are not retried.
                retry = event["result"] in ("timeout", "transport")
                delay = 2
            except (ValueError, UnicodeError):
                event["result"] = "invalid_response"
            finally:
                event["elapsed_ms"] = round((self.monotonic()-started)*1000)
                self.events.append(event)
                if any(p.strip() == "sec=0" for p in (event["remaining_req"] or "").split(";")):
                    delay = max(delay, 1.0)
                self.next_call = self.monotonic()+delay
            if event["result"] == "ok":
                return payload
            if self.halted or not retry or attempt == 1:
                return None

def market_set(rows, krw_only=False):
    if not rows:
        return None
    names = [r.get("market") for r in rows]
    if not all(isinstance(n, str) and n for n in names) or len(names)!=len(set(names)):
        return None
    return {n for n in names if not krw_only or n.startswith("KRW-")}

def summarize(inventory, tickers, now):
    expected = market_set(inventory, True)
    actual = market_set(tickers)
    reasons = []
    if not expected or actual is None:
        reasons.append("inventory_or_ticker_unverified")
    if expected and actual is not None and expected != actual:
        reasons.append("market_set_mismatch")
    valid = 0
    stale, invalid, future = [], [], []
    quotes = []
    quote_rows = []
    for row in tickers or []:
        p, stamp = row.get("trade_price"), row.get("timestamp")
        name = row.get("market")
        if not isinstance(name,str): name = None
        stamp_ok = type(stamp) is int and 0<stamp<10**15
        price_ok = type(p) in (int,float) and 0<p<10**30
        if not (price_ok and stamp_ok and name):
            state = "invalid"
            invalid.append(name)
        elif stamp/1000>now:
            state = "future"
            future.append(name)
        elif now-stamp/1000>MAX_AGE:
            state = "stale"
            stale.append(name)
        else:
            state = "fresh"
            valid += 1
        quote_rows.append({"market":name,"price":p if state!="invalid" else None,
                           "exchange_update_ms":stamp if stamp_ok else None,
                           "trade_timestamp_ms":row.get("trade_timestamp") if type(row.get("trade_timestamp")) is int else None,
                           "age_seconds":round(now-stamp/1000,3) if stamp_ok else None,
                           "freshness":state})
        if row.get("market")=="KRW-BTC":
            quotes.append({"market":name,"trade_price":p if price_ok else None,"timestamp":stamp if stamp_ok else None,
                           "trade_timestamp":quote_rows[-1]["trade_timestamp_ms"]})
    if not tickers or invalid or future:
        reasons.append("invalid_or_future_ticker_rows")
    if stale:
        reasons.append("ticker_updates_older_than_120s")
    return {"inventory_count":len(expected) if expected else None,
            "ticker_count":len(actual) if actual is not None else None,
            "fresh_ticker_rows":valid,
            "stale_ticker_markets":stale, "invalid_ticker_markets":invalid,
            "future_ticker_markets":future, "ticker_freshness_limit_seconds":MAX_AGE,
            "missing_markets":sorted(expected-actual) if expected and actual is not None else None,
            "unexpected_markets":sorted(actual-expected) if expected and actual is not None else None,
            "sample_quotes":quotes, "quote_rows":quote_rows, "quality_reasons":reasons,
            "status":"verified_endpoint_snapshot" if not reasons else "degraded"}

def run(probe):
    plain = probe.request("market_plain","market/all")
    detail = probe.request("market_details","market/all",is_details="true")
    single = probe.request("ticker_single","ticker",markets="KRW-BTC")
    all_rows = probe.request("ticker_all_krw","ticker/all",quote_currencies="KRW")
    # Small comparison request only, never an alternate route after a restriction.
    pair = probe.request("ticker_pair","ticker",markets="KRW-BTC,KRW-ETH")
    report = summarize(detail, all_rows, probe.clock())
    if market_set(plain, True)!=market_set(detail, True):
        report["quality_reasons"].append("inventory_variant_mismatch")
    if market_set(single)!={"KRW-BTC"} or market_set(pair)!={"KRW-BTC","KRW-ETH"}:
        report["quality_reasons"].append("sample_endpoint_unverified")
    if probe.halted:
        report["quality_reasons"].append("restriction_or_retry_budget")
    if report["quality_reasons"]:
        report["status"]="degraded"
    return dict(report, mode="public_endpoint_diagnostic_only", generated_at_utc=datetime.fromtimestamp(
        probe.clock(), timezone.utc).isoformat(), events=probe.events, calls=probe.calls,
        halted=probe.halted, promotion_allowed=False,
        all_endpoint_requests_succeeded=all(any(e["endpoint"]==label and e["result"]=="ok" for e in probe.events)
            for label in ("market_plain","market_details","ticker_single","ticker_all_krw","ticker_pair")),
        limitation="Sequential quotes are not simultaneous. Older exchange update timestamps may reflect inactive markets, not transport failure. No REST/WebSocket parity or prediction implied.")

def transport_pass(report):
    """Stale exchange updates alone are not an HTTP/response integrity failure."""
    return (report["all_endpoint_requests_succeeded"] and not report["halted"]
            and not (set(report["quality_reasons"])-{"ticker_updates_older_than_120s"}))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path("api-access-output/report.json"))
    p.add_argument("--transport-only",action="store_true",help="Validate endpoint access; retain separate freshness verdict")
    args=p.parse_args()
    report=run(Probe())
    report["transport_verdict"]="pass" if transport_pass(report) else "fail"
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.output.with_suffix(".tmp")
    tmp.write_text(json.dumps(report,allow_nan=False),encoding="utf-8")
    tmp.replace(args.output)
    print("UPBIT_API_ACCESS "+json.dumps({k:v for k,v in report.items() if k!="quote_rows"},allow_nan=False),flush=True)
    for row in report["quote_rows"]:
        print("UPBIT_QUOTE_ROW "+json.dumps(row,allow_nan=False),flush=True)
    if not (transport_pass(report) if args.transport_only else report["status"]=="verified_endpoint_snapshot"):
        raise SystemExit(1)

if __name__=="__main__":
    main()
