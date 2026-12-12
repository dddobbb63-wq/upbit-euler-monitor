# Owner security controls and rollout boundary (2026-12-12)

Observed: main protected=false, rulesets empty; the connector has no branch-protection/ruleset mutation endpoint. This change cannot apply account or repository settings. A public repository is not evidence of unauthorized writes. Do not claim absence of compromise.

Immediate compatible owner controls: create a branch ruleset for main with deletion and non-fast-forward update restrictions, enforcement active, no broad bypass. Do not yet require all main updates through PRs because the existing hourly collector publishes directly to main. Verify successful ordinary report publication after applying the ruleset. Protect any future report data branch before using it. Review account sessions, 2FA/passkeys, installed Apps, collaborators, deploy keys, and personal access tokens; revoke unknown or unneeded entries. Never paste tokens into chat. Review security logs and preserve evidence if unexpected access is found.

Collector permission stage 1: split PR and non-default manual validation into scan-validation with contents:read and no publication steps; only default-branch schedule/manual scan requests contents:write. Retain production scan job name, guards and publication/archival semantics. Production scan still holds write permission during collection, not only publication. A further separate read-only collection and narrowly scoped write job with authenticated handoff is required before claiming full least privilege. Review all remaining mutable action tags. Do not introduce pull_request_target execution of untrusted code.

Independent backup: run the verified Git bundle tool on a trusted external host with encrypted versioned storage, retain SQLite backup separately, and test restoration there. CI rehearsal is temporary and shares GitHub's failure domain. Do not upload private keys, tokens, or unnecessary sensitive data to a public artifact.

After paired real scheduled/recovery publication and reader cutover, enable reviewed PR-only main writes with required checks; restrict writer identity for data publication and verify rollback. No owner controls are applied by this commit.
