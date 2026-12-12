# Security hardening and recovery checklist

Observed 2026-12-12: public repository, main protected=false, repository rulesets empty. Recent commit authors matched expected owner and automation, but this is not a forensic audit. Branch protection details returned 403; collaborator inventory, deploy keys and account security logs not verified.

## Owner actions (not applied by this PR)
- Review collaborators, installed GitHub Apps, deploy keys, PATs and account sessions; revoke unknown access. Enable passkey or 2FA and store recovery codes offline.
- Consider private visibility after checking connector and workflow compatibility. Public code can be copied; changing visibility cannot retract existing copies.
- Protect main against force pushes and deletion. Require reviewed PRs and appropriate checks for source changes. Existing collector commits generated output directly to main; first migrate generated reports to a dedicated restricted data branch or authenticated artifacts before enforcing PR-only writes. Do not grant broad bypass merely to make CI green.
- Restrict Actions permissions and fork approvals; never expose secrets to untrusted PR code. Audit all workflows, not only the four pinned here.
- Enable available secret scanning, push protection and dependency alerts. Review history for credentials; rotate exposed credentials rather than only deleting files.
- Keep an independent encrypted backup of source, history, configuration and essential data; test restore. Do not store credentials in the backup unencrypted.
- Investigate suspicious activity using account security log, repository events, workflow logs and known-good commit hashes. Preserve evidence before reverting.

## Changes in this PR
Pin first-party actions in collection, recovery, domestic-fast and operational-health workflows to exact commit IDs resolved from official action repositories. This reduces mutable-tag supply-chain risk, not account takeover risk. Review updates periodically. No visibility, permissions, rulesets, secrets or schedules changed.
