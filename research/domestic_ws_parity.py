"""Opt-in independent Upbit WebSocket/REST closed-bucket coverage diagnostic."""
import asyncio
import json
import time
from collections import Counter
from dataclasses import asdict
from math import isclose

from research.domestic_fast import ERRORS, MAX_LAG, collect, inventory, request_upbit
from research.domestic_ws import GRACE, MAX_BYTES, State, URL, atomic_json, subscription
from surge.cross_venue import STEP, normalize

AUDIT_DELAY = max(20, GRACE)
OUTPUT = "ws-parity-output/summary.json"


def freeze(state, cutoff, now):
    start = cutoff - STEP
    if not state.connected or state.epoch > start or not cutoff + AUDIT_DELAY <= now < cutoff + STEP:
        raise ValueError("No continuous streaming epoch for selected bucket")
    return {market: rows[start][1] if start in rows else None
            for market, rows in state.bars.items()}


def compare(stream, rest, cutoff, *, frozen_at=None):
    if rest["cutoff"] != cutoff or rest["capture_status"] != "collected":
        raise ValueError("REST did not capture the same closed cutoff")
    start = cutoff - STEP
    by_market = {rec["market"]: rec for rec in rest["records"].values()}
    if len(by_market) != len(rest["records"]):
        raise ValueError("Duplicate REST market")
    rows, discrepancies = {}, {}
    for market in sorted(set(stream) | set(by_market)):
        rec = by_market.get(market) or {}
        live = stream.get(market)
        if market not in stream:
            status = "not_subscribed"
        elif (rec.get("status") != "received"
              or not (cutoff if frozen_at is None else frozen_at) <= rec.get("received_at", -1) <= cutoff + MAX_LAG):
            status = "rest_unverified"
        else:
            try:
                ref = normalize("upbit", rec["raw"], start, cutoff, market).get(start)
                if ref is None:
                    status = "both_no_observation" if live is None else "stream_only"
                elif live is None:
                    status = "missing_stream"
                elif ((live.o, live.h, live.l, live.c) == (ref.o, ref.h, ref.l, ref.c)
                      and isclose(live.v, ref.v, rel_tol=1e-8, abs_tol=1e-8)
                      and isclose(live.q, ref.q, rel_tol=1e-8, abs_tol=.01)):
                    status = "matched"
                else:
                    status = "mismatch"
                    discrepancies[market] = {"stream": asdict(live), "rest": asdict(ref)}
            except ERRORS:
                status = "rest_unverified"
        rows[market] = status
    totals = Counter(rows.values())
    reference = sum(totals[x] for x in ("matched", "mismatch", "missing_stream"))
    strict = (bool(reference) and rest["halted"] is None and
              not any(totals[x] for x in ("mismatch", "missing_stream", "stream_only",
                                          "not_subscribed", "rest_unverified")) and
              set(stream) == set(by_market))
    return {"cutoff": cutoff, "markets": len(rows), "counts": totals,
            "parity_verdict": "pass" if strict else "partial_or_unverified",
            "discrepancies": discrepancies,
            "rest_observed": reference, "matched_fraction_of_rest_observed":
                totals["matched"] / reference if reference else None,
            "rest_halted": rest["halted"], "rest_calls": rest["calls"], "rows": rows,
            "promotion_allowed": False}


async def run():
    import websockets
    all_markets = await asyncio.to_thread(request_upbit, "upbit", "/market/all", is_details="true")
    state = State(inventory(all_markets), time.time())
    async with websockets.connect(URL, open_timeout=12, close_timeout=5, ping_interval=20,
                                  ping_timeout=15, max_size=MAX_BYTES, max_queue=64) as ws:
        await ws.send(json.dumps(subscription(state.bars)))
        state.begin(time.time())
        cutoff = (int(state.epoch) // STEP + 2) * STEP
        while time.time() < cutoff + AUDIT_DELAY:
            try:
                raw = json.loads(await asyncio.wait_for(ws.recv(), timeout=1))
            except asyncio.TimeoutError:
                continue
            if isinstance(raw, dict) and "error" in raw:
                raise RuntimeError("Subscription rejected")
            state.ingest(raw, time.time())
        frozen_at = time.time()
        frozen = freeze(state, cutoff, frozen_at)
        start = cutoff - STEP
        timing = {m: {"exchange_timestamp_ms": rows[start][0],
                      "local_received_at": state.received_at[m].get(start)}
                  for m, rows in state.bars.items() if start in rows}
    rest = await asyncio.to_thread(collect)
    return {**compare(frozen, rest, cutoff, frozen_at=frozen_at), "stream_frozen_at": frozen_at,
            "stream_epoch": state.epoch, "stream_timing": timing,
            "freeze_lag_seconds": frozen_at - cutoff, "stream_messages": state.messages,
            "stream_invalid": state.invalid, "stream_duplicates": state.duplicates,
            "stream_revisions": state.revisions, "session_gaps": state.gaps,
            "scope": "one closed 5m bucket, no trading or continuous service deployment"}


def main():
    try:
        result = {"status": "observed", **asyncio.run(asyncio.wait_for(run(), timeout=840))}
    except Exception as exc:
        atomic_json(OUTPUT, {"status": "unverified", "reason": type(exc).__name__,
                             "promotion_allowed": False})
        raise
    atomic_json(OUTPUT, result)
    print("WS_PARITY " + json.dumps({k: v for k, v in result.items() if k not in ("rows", "stream_timing", "discrepancies")}))


if __name__ == "__main__":
    main()
