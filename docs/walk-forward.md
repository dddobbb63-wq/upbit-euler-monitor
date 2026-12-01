# V5.7 regime-aware walk-forward research

Run against a verified point-in-time event dataset:
```sh
python -m surge.walk_forward --dataset research/event_dataset.sqlite3 --target 4h_5pct
```
Use only confirmed production publication cohorts. BTC four-hour return and the fraction of observed non-BTC/non-EUL markets with positive one-hour returns define the regime. At least 30 valid altcoin observations and 70% observed universe coverage are required. Risk-on: BTC >=1% and breadth >=60%; risk-off: BTC <=-1% and breadth <=40%; quiet: abs(BTC)<0.5% and breadth 40–60%; otherwise mixed. Missing regime falls back to baseline. These fixed thresholds are research assumptions, not established market laws.

Compare the recorded baseline score with four predeclared component weight variants, subtracting the same recorded risk penalty. Only candidates with valid recorded score and components are compared, and the same top-three budget and eligible subset are used for baseline, adaptive and random expectation. Training uses a rolling 30-day interval with a 24-hour embargo before each disjoint 7-day test. A variant is chosen per regime only with at least 100 training cohorts, 10 days, 20 hits in each compared strategy, and a lower precision bound exceeding baseline's upper bound by more than 0.2 percentage points. Unknown/pending outcomes remain in the denominator. Bounds are missing-label bounds, not statistical confidence intervals. Final partial weeks are omitted.

Output is descriptive research only. No automatic score changes, no model probability, no execution or portfolio simulation, no claim of statistically significant improvement. A future untouched holdout, event-level dependence checks, cost/risk analysis and source coverage review are required before promotion. Richer archived features are only available from V5 deployment onward, so regime coverage may initially be inadequate.
