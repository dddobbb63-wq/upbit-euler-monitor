# V6.2 fixed logistic research baseline

Run after preparing the V6.1 point-in-time dataset.

```sh
python -m surge.ml_logistic train --dataset research/ml_dataset.sqlite3 --output research/logistic_frozen.json
```

This fits a fixed, deterministic regularized logistic model with a seeded uniform reservoir of at most 100,000 known-outcome training observations, eight shuffled epochs and the frozen training-only transform. It does not use holdout rows or summary counts to fit or tune. It requires the training support gate to pass after sampling. No class balancing or calibration is applied. Raw output is a ranking score, not an established probability.

The validation report compares the model against the recorded Surge Score and uniform random expectation on identical eligible cohorts and top-three budgets. Unknown outcomes stay in the denominator. Average precision and Brier are known-label-only diagnostics. Mean target net return is not portfolio P&L, and no maximum drawdown is reported without a portfolio simulation.

Only after freezing all choices and retaining the candidate file/hash, explicitly run:
```sh
python -m surge.ml_logistic holdout --dataset research/ml_dataset.sqlite3 --model research/logistic_frozen.json --output research/logistic_holdout.json
```
The command checks the source file fingerprint and frozen transform; it cannot prevent repeated human inspection, edited model files or choices based on prior holdout results. Preserve an untouched future evaluation period. This is research code, no production alerts or automatic promotion. External features, uncertainty intervals, prospective evaluation, calibration and execution-aware simulation remain follow-up work.
