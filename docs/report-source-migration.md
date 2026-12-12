# Report source migration stage 2 (read side)

This stage consolidates immutable report references for operational health and recovery, preserving the existing default-branch source and recovery dispatch checks. The new read-only remote GPT handoff validates report/score consistency before passing the report to the unchanged freshness/ranking gate. No existing workflow switches to a different data branch.

Example from a trusted checkout with authenticated gh CLI: python -m surge.report_source --repo OWNER/REPO --output handoff.json handoff

For future parallel verification: python -m surge.report_source --repo OWNER/REPO --output parity.json parity --source-ref FULL_MAIN_SHA --candidate-ref FULL_DATA_SHA

Parity compares seven raw payloads by SHA-256, never falls back or authorizes cutover; it does not prove timing, price accuracy or authenticated publication. Select matched publication receipts, not two moving branch heads. Failure to fetch must be treated as unverified. The candidate branch is not yet provisioned. Other research readers, external context, archive provenance, scoped write identity and real paired cycles still require migration/testing. Recovery remains on main until atomic cutover is validated.
