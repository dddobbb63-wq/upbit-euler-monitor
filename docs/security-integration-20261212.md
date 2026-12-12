# Security integration and cutover gates (2026-12-12)

Integrates #174, #175, #176 (fixture correction included), #177. Main source blob parity checked for #174 modified files against its base. All four have disjoint change paths. Extends automation report allowlist to existing backtest summary; adds shared immutable raw read in shadow artifact and ledger evaluation, preserving receipt digests. Adds local bare-Git dual publication and reader rollback test. Existing production output untouched.

Superseding integration candidate: do not merge constituent PRs separately without reconciliation. Research PR #170 overlaps operational_recovery and shadow_auto_eval; reconcile latest main and preserve both recovery guards and research behavior.

## Deployment gates
- CI for integrated head, including real PR collector and archive restore.
- Owner creates data-only branch with seven verified source blobs and prevents deletion/force updates. Publisher is not a substitute for branch policy or a scoped credential.
- Exercise scheduled and recovery paired cycles with explicit source/data commits, publication timing, counts, both report families and digest parity. Local tests are synthetic, not market evidence.
- Keep main authoritative until all readers, archive provenance, external context and backup restore are tested. Existing archive git_push reference supports an immutable commit but does not attest branch ownership.
- Rollback selects a current matched receipt, never silently uses stale main or force pushes. Actual production rollback not exercised.
- Owner-only settings: PR-only main after cutover; constrained data write identity; no deletion/force push; review apps, collaborators, keys, sessions and external restore. Independent backup not provisioned.

No production schedule, ranking, model weights, orders or active branch routing changes.
