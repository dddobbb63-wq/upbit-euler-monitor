# Upbit paper execution screen

Replay a freshly generated Surge candidate report without credentials or orders:

```sh
python -m surge.execution_screen --report output/surge_latest.json > paper-intent.json
python -m surge.execution_screen --markets KRW-BTC KRW-ETH
```

The first command retains the frozen 4h model shortlist and generates a second
list that passed the same-timestamp public order-book screen. The second is
diagnostics only and does not produce candidates. Snapshots have a 5-second
maximum age; reports, 15 minutes from generation and at most 75 minutes from
candle cutoff. Missing/stale prices or book data stay unknown. The screen
checks the spread, whether both sides can cover the fixed notional, modeled
immediate round-trip cost, and the price move from the recorded reference.
Defaults are pre-test research parameters, not position-size recommendations.
Immediate liquidation under the same quote is a cost stress check, not a
realized return or an exit forecast.

**Next test:** retain each immutable intent before observing outcomes. Compare
the frozen baseline against the execution-screened subset at the same decision
times; do not refill skipped slots. Count unknowns and abstentions separately.
Measure 4h/+5% precision, unique surge-event recall, alert rate, and net return
with pre-specified entry latency and an executable exit estimate. Compare on
untouched out-of-time days, not by tuning cutoffs on the same results. Require
positive net return and an improvement whose uncertainty interval excludes
zero before considering real alerts. This module does not establish that
improvement, and does not change the collector, candidate scoring, dispatch
settings, or any actual trade.
