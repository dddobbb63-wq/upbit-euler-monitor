# Domestic WebSocket research service (V10.21)

Uses the official public Upbit candle.5m stream, no private account access.
REST V10.20 is unchanged and remains the verified independent source.
Documentation: https://docs.upbit.com/kr/reference/websocket-candle

## Run on an owner-provisioned host
Python 3.11 and one process per output path:
```sh
python -m pip install websockets==15.0.1
python -m research.domestic_ws --seconds 45
python -m research.domestic_ws --seconds 0 --output /var/lib/surge/ws-summary.json
```
The second command is continuous and must be run on a separately provisioned always-on host.
It is not started by GitHub Actions. Use a supervisor that does not automatically restart on rate limits or authorization errors; review failed connections and respect the provider's published limits.

## Safety and gaps
One subscription includes the current KRW listing inventory. The service keeps a bounded four-hour rolling buffer and overwrites cumulative candle updates instead of adding them. Only closed buckets are used for provisional features. A connection failure invalidates warmup. No synthetic zero candles, no trade execution, no production alert promotion. A successful short smoke test does not establish all-market stream completeness. No automatic listing refresh yet; restart after listing changes using operator policy.

## Remaining deployment gates
- Acquire an always-on host and verify host health/clock synchronization.
- Run a multi-hour burn-in with coverage and resource usage telemetry.
- Independently reconcile streaming closed candles against REST, including gaps and revisions.
- Freeze versioned prospective prediction receipts and compare actual outcomes.
- Only after these checks consider replacing the polling engine.
