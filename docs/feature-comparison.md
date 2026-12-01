# V5.2 descriptive feature comparison

This research stage depends on V5.1. Do not use its outputs to adjust live scoring automatically.

```sh
python -m surge.event_dataset --source /path/to/verified/history.sqlite3 --destination research/event_dataset.sqlite3 --days 90
python -m surge.feature_comparison --dataset research/event_dataset.sqlite3 --output research/feature_comparison.json
```

For each target, compare positive and negative outcomes among eligible KRW markets from the same confirmed publication cohort. EUL, ineligible markets, pending outcomes and unknown outcomes are excluded from metrics. Features with absent/unreliable values are excluded per feature, with class-specific coverage reported. ATR and MACD are divided by price and VWAP gap is expressed as a ratio; verified CVD has no comparable turnover denominator yet and is not analyzed.

The matched AUC is the probability of a randomly chosen *observed positive value* exceeding a randomly chosen *observed negative value* in the same cohort (ties count half). It is not a forecast probability. Cohort AUC and median differences are averaged within UTC candle-cutoff days, then equally across days. Minimum 30 matched days, 100 mixed cohorts, 100 matched observations per class and 70% coverage in each class are descriptive reporting guards only, not evidence of significance or independence. Event lead coverage is separately reported; actual event-lead feature comparisons and walk-forward validation are future work.

## Initial storage review (2026-12-01)
A sample of 15 eligible rows from output/surge_latest.json (301 total markets) had approximately 1,855 extra JSON characters per market/hour for the proposed compact feature record. Assuming ASCII and similar size across all markets, that implies about 12.8 MiB/day or 1.12 GiB/90 days of extra uncompressed feature JSON, excluding SQLite page/index overhead, candles and existing scores. Not an actual SQLite or compressed cache measurement; selected eligible rows are not representative of all markets. Before merging V5.1, test actual DB size and cache/backup duration, then consider more compact versioned numeric encoding or a separate archive. No destructive pruning or automatic deployment is included.
