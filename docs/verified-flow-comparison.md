# Prospective verified-buy-flow comparison

V10.7.1 already captures a frozen price/volume shortlist and recalculates signed
trade flow after reconciling it with the same closed five-minute candles.
The evaluation workflow now labels every candidate in that verified-flow pool,
including unpicked candidates. It compares the price-only top pick with the
buy-flow reranked top pick from the **same** pool and publication time. Missing
trade evidence is excluded from both arms, never treated as bearish. At least
two verified candidates are required; identical picks do not demonstrate lift.
All signals stay research-only.

After the four-hour outcome window closes, use the matched microstructure
workflow with the original completed capture run ID to obtain an outcome JSON.
Combine one file per unique cutoff/receipt:

```sh
python -m surge.flow_comparison outcomes-*.json
```

The workflow authenticates the original capture before labeling; the offline
combiner assumes its input files came from that workflow and rejects duplicate
cohorts or inconsistent outcome coverage. Review coverage, changed rankings,
precision, missed verified-pool hits, and modeled net return together.
Day-block intervals require at least 10 observed days, 30 changed selections,
complete paired comparison, and adequate label coverage. These floors do not
prove significance or profitability. Simulated entry is the first 5-minute
open strictly after publication, with 0.05% fee and 0.10% slippage per side.
Verified-pool recall is not market-wide recall, and candle costs are not fills.
No alerts, orders, threshold fitting, scheduled triggers or production changes.
