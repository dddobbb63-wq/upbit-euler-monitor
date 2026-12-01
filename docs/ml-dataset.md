# V6.1 point-in-time machine learning dataset

Build the event dataset from a verified production archive first. Then supply explicit UTC hour boundaries, e.g. (illustrative dates, not available history):

```sh
python -m surge.ml_dataset --dataset research/event_dataset.sqlite3 \
  --start 2026-08-01T00:00:00+00:00 --validation 2026-10-01T00:00:00+00:00 \
  --holdout 2026-11-01T00:00:00+00:00 --end 2026-12-01T00:00:00+00:00 \
  --target 4h_5pct --output research/ml_dataset.sqlite3
```

Samples and outcomes are separate SQLite tables. The model input allowlist excludes market identity, timestamps, target outcomes, future returns and unverified normalized CVD. Eligible non-BTC/non-EUL candidates with a valid recorded baseline score are retained, even if the outcome is unknown. Only known-outcome training rows fit feature selection (>=70% availability), median and median absolute deviation scaling. Transform includes missingness flags and clips standardized values to +/-20. Validation and holdout never fit the transform. All splits purge the final 24 hours to avoid overlapping horizons. Unknown outcomes remain unknown and cannot become negative training labels.

Minimum training support is 100 positive and 100 negative observations across 30 UTC days; this is a readiness guard, not proof of independent events or sufficient statistical power. Source labels use subsequently reconciled historical candles; their actual historical ingestion availability is not tracked. Do not treat this as a proven live simulation. Rich features are available only since V5. External venue and onchain joins require separate publication-time alignment. No model is fitted and no existing signal weights are changed. Preserve the final holdout until model choices are frozen.
