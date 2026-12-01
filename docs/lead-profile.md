# V5.3 event lead profiles

Run against a research dataset built from a verified production archive:
```sh
python -m surge.event_dataset --source /path/to/history.sqlite3 --destination research/event_dataset.sqlite3 --days 90
python -m surge.lead_profile --dataset research/event_dataset.sqlite3 --output research/lead_profile.json
```

Each target-hit episode uses the last confirmed publication within the one-hour window preceding the requested 1, 3, 6, 12 or 24 hour lead cutoff. The anchor is the opening of the first target-hit candle, not the actual start of a surge. Missing observations are not reconstructed.

For each eligible case, compare its 59 feature values against other eligible KRW markets in the exact same publication (timestamp and reference), excluding the case itself and EUL. The percentile gives ties half credit. At least five other valid peer values are required. Report matched counts, distinct UTC event days and eligible-case coverage. Suppress percentile summaries unless at least 100 events, 30 days and 70% eligible-case coverage are available. Aggregate daily medians equally across days.

The peers are not necessarily non-surging markets; these profiles are descriptive, not causal or predictive. Event clusters and targets are dependent. Percentiles are not forecast probabilities. No live ranking, thresholds, alert logic or model parameters are changed. The CLI reads the research dataset without modifying it and writes a separate report.
