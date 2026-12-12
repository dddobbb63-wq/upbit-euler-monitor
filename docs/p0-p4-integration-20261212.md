# P0–P4 integration validation (2026-12-12)

Scope: integrate the reviewed research changes from #166, #165, #167, #168 and #169 on the exact current main snapshot. The original #162 collector/host changes already appear on main at matching blob identities except domestic-fast workflow, which has later main changes and is deliberately preserved. No generated outputs, order interfaces, schedules, or production score weights are changed.

## Verification gates

- Full unit tests, shadow replay, fast receipt handoff, external context and sparse regression on the integrated commit.
- Publication integrity must recompute forecast rankings using the same production watch-list function and top-K constant. A mismatch degrades operational health.
- A successful CI run is not evidence of current production freshness or prediction improvement. Check report timestamps, coverage, source SHA, actual default-branch artifacts and failure findings separately.
- Research outputs must remain promotion_allowed=false. Unknown outcomes are not losses. Paired and day-sensitivity metrics do not establish statistical significance.
- No automatic promotion. Require independently authenticated forward receipts, adequate label coverage, fixed comparison budgets and execution-cost sensitivity before considering a production score change.
- If deployment introduces regressions, stop consuming affected research artifacts and review/revert the integration commit via an ordinary reviewed PR; never force-push or overwrite current market reports.

Outstanding: independent host provisioning, prospective comparison, broader verified derivatives/wallet coverage, market regime and execution-cost sensitivity. Existing unrelated open PRs #149/#158 are not wholesale merged; resolve their outstanding operational scope separately.

## Recovery and forward evidence extension
The integration includes #171's bounded next-hour cooldown waiver and original V3 forward ranking commitments in the existing authenticated shadow artifact. Historical receipts without the V3 field are never counted as forward comparisons. The mature audit replays the frozen pool and compares exact committed ranks before using outcomes. At least three feature-ready candidates are required. Host deployment remains separate.
