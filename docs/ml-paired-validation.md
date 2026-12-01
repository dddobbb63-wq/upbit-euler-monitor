# V6.3 paired validation gate

After freezing the logistic candidate, run:
```sh
python -m surge.ml_paired_validation --dataset research/ml_dataset.sqlite3 --model research/logistic_frozen.json --output research/paired_validation.json
```
This uses validation rows only, never holdout. The candidate's dataset hash and transform must match. For each publication compare top three picks from the same candidate universe. Shared picks cancel, including unknown outcomes; exclusive unknowns yield conservative lower and upper bounds on the precision difference.

Resample paired consecutive seven-calendar-day blocks 2,000 times with a fixed seed. Intraday dependence and empty calendar days are preserved. Require at least 42 observed UTC days, 80% calendar coverage, 100 cohorts, 20 hits per strategy, and 90% known selections across both strategies. Exclude the 24-hour purge from expected coverage. The point lower bound and the 2.5th percentile of resampled lower bounds must both exceed 0.2 percentage points. The interval combines missing-label bounds with approximate block-bootstrap uncertainty, not guaranteed confidence coverage. Thresholds are research design assumptions; do not tune them on validation results. Multiple model comparisons, market nonstationarity and longer dependence require additional checks.

A passing gate is permission to consider a candidate for a predeclared future holdout, never live promotion. No automatic scoring changes, no evidence yet of improved prediction or executable returns.
