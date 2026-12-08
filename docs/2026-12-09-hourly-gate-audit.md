# 2026-12-09 hourly gate audit (research only)

## Evidence
Latest main archived evaluation (as of 2026-12-08 21:00 UTC): insufficient_data; 113 observed hours of 4320 scheduled, 95 holdout hours. Holdout 4h/+5%: baseline top3 34/248 known; momentum 49/260; objective 53/265; random 33/256. Threshold alerts 2/8 hits, 2/2077 observed positive market-hours. Objective mean modeled net close return -0.5196%. Different unknown counts; no paired confidence interval, no production lift claim.

Selected historical report snapshots, Git commit time in UTC (not candle close or verified execution time):
| Coin | Commit | Published snapshot price KRW | Observed features | Block |
|---|---|---:|---|---|
| CKB | db92568d84b259a463bebfd0ff40324b250ded7a | 1.38 | h4 RVOL 12.4476; h4 return 6.87%; day median 224553612 | low liquidity, score 19.20 |
| AZTEC | bd48948a615cc6e242074b8bc1ab286a6c8ef02c | 9.96 | h4 RVOL 10.7392; h4 return 4.04%; h1 squeeze release; day median 141280549 | low liquidity, score 28.39 |
| AZTEC later | 1960a07afae9ee6995620c11a750cf2fc296d593 | 15.1 | h4 RVOL 142.2125 | already moved |
| BSB | 1960a07afae9ee6995620c11a750cf2fc296d593 | 73.4 | h1 RVOL 2.1613, squeeze and breakout; day median 193705623 | low liquidity and insufficient reliability |
| BSB later | df4be00a9ec17503bd30e362e38280c23560daba | 96.2 | h1 RVOL 397.3832 | already moved |
| ZETA | b5a9c5f0ce9cfc2b5b8c8e30c50f732819bb9c94 | 74.2 | h4 RVOL 19.1248; h4 return 22.08% | low liquidity, already moved |
| ZETA later | 892aadbd05d1b6d4ca0bbef2fd41351c42f9b29f | 97.3 | h4 RVOL 27.3573 | already moved |

Each commit contains output/surge_all_scores.json. Selected cases are outcome-selected, not a representative cohort. On the CKB snapshot, 169/304 were low liquidity and the exploratory h4 context flags four markets (EUL, CKB, AWE, TIA); on the AZTEC snapshot, 164/304 low liquidity and one flag (AZTEC). These are diagnostic counts, not measured false-positive rates or executable returns. No direct historical API response was available in chat; no independent exchange or on-chain confirmation is claimed.

## Changes and next gates
- Offline per-market blocker accounting, raw-to-adjusted threshold crossings, missing h4 context, low-liquidity and already-moved contexts. Fixed illustrative 5x h4 RVOL and positive h4 return selected after case review; not a validated threshold.
- Run python -m research.hourly_gate_audit output/surge_all_scores.json; no network or orders. Snapshot input must be the archived complete universe; module rejects duplicates but cannot independently attest completeness or publication.
- P0 integrate and independently verify #141/#142/#145, reconcile overlapping grade/test changes, retain strict parity and 24–72h burn-in as prerequisites.
- P1 assess low-liquidity context prospectively with absolute turnover, spread, depth, and execution-cost bounds. P2 evaluate short-history and post-surge reacceleration as independent research cohorts; no bypass of warning, data or chase guards.
- P3 event-deduplicated full-universe evaluation including unknown outcomes, same-support comparisons, publish-to-entry delay, precision/recall, MFE/MAE and net returns. P4 promotion only after frozen out-of-sample evidence; no production changes in this PR.

## P1 isolated liquidity evidence extension
Describe all markets by daily median quote turnover bands (<100m, 100m–<500m, >=500m KRW, unknown) and report low-liquidity 4h expansion separately from unverified history. The 100m split and 21 contiguous bars are exploratory diagnostic choices, not optimized entry thresholds. No orderbook spread, depth, execution cost, or predictive return is established by hourly score rows. Existing production filters and ranking remain unchanged; prospective independent outcomes and execution evidence are required. Can be reviewed while P0 live parity and host burn-in remain outstanding.
