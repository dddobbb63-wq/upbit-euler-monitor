# Report-only branch migration (stage 1, not enabled)

Main currently receives two generated report commits from collect.yml. Enforcing PR-only main today would interrupt publication. The proposed reports-data branch must be independently provisioned with only the seven tracked report paths, no source or workflows. Seed from one reviewed main commit and verify all seven blob IDs with verify_seed. This PR does not create the remote data branch or change any workflow.

The candidate publisher accepts a full data-head SHA obtained BEFORE collection, verifies an exact regular-file tree, writes only the selected report group with non-force push, and aborts on head movement. An unchanged publication returns no SHA. A failed acknowledgement needs inspection, never a blind retry. The branch must be protected against deletion/recreation/force pushes before enabling writes; non-force push alone does not protect against branch deletion or a malicious writer. The seed parity check does not authenticate report contents or future prices.

## Required subsequent stages
1. Provision an isolated test branch and verify seed parity and real publication under a narrowly scoped identity; never grant a broad main bypass. The fixed candidate branch must not be used for production until this is verified.
2. Inventory all readers: operational_health, operational_recovery, gpt_handoff, model_external_context, archive publication references, shadow evaluation, research workflows, external GPT/bookmarks. Readers must resolve a single explicit report commit, never silently fall back to stale main. Check timestamps, provenance, counts and payload parity for both groups.
3. Run parallel publication and read-only reconciliation for several successful scheduled and recovery cycles; include failed/partial scans, unchanged report, racing writes, expired artifact and rollback. Separate source commit from data commit in receipts. Existing main publication remains authoritative until sign-off.
4. Cut over all readers and publisher together; verify backup and recovery, then owner configures PR-only main, no force/deletion, and limited data ref write access. Rollback must preserve fresh reports and avoid force pushes. Account permissions and protection are not modified by this PR.

No scores, trading logic, main publication or collection schedules are changed. GitHub branch policies require separate owner action. 
