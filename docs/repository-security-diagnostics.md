# Repository history diagnostics

Baseline: `5da16a64e7ae9621338d64ee8e665073dac52039` (main observed 2026-12-12). Store this SHA and a known-good Git bundle outside GitHub after independent review. The baseline is an observed checkpoint, not a forensic trust attestation.

The read-only audit checks first-parent continuity and flags automated publication commits that use unexpected subjects, paths, deletions, merges or identity strings. Ordinary human-authored commits are not authenticated by this check. Allowed output files may still be manipulated. An attacker controlling the repository could change or disable this detector; monitor externally as well. Preserve suspicious evidence before any rollback.

The workflow runs tests on relevant pull requests; after merge it checks main every six hours or via manual dispatch, emits a retained JSON artifact, and fails on findings or incomplete evidence. It does not modify the collector, rankings, account access, or repository permissions. GitHub schedule delivery and artifact retention are not independent backups.

Owner controls remain mandatory: verify account sessions, apps, deploy keys and collaborators; revoke unauthorized access; protect main against deletion and force pushes while retaining normal report writes; test independent backup and restore. Migrate publication before requiring PR-only writes. No such controls are enabled by this PR.
