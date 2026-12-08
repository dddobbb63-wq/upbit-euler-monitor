# V10.22 WebSocket research service

The independent V10.20 REST monitor remains unchanged. The streaming service
uses one public Upbit candle subscription for the current KRW inventory, refreshes
the inventory every five minutes, and performs a same-cutoff REST reconciliation
every 30 minutes. A changed listing or disconnected session resets the two-hour
warmup. Only transient transport failures may retry (30, 60, 120 seconds, at most
three per process); authentication, subscription, quota and explicit policy errors
require operator review. No alternate endpoints or request-limit bypass.

## Verification
```sh
python -m pip install websockets==15.0.1
python -m unittest research.test_domestic_ws_reconcile research.test_domestic_ws research.test_domestic_fast -v
python -m research.domestic_ws_service --smoke --output ws-service-output
```
The smoke checks a common closed cutoff; reports matches, mismatches, and bars
missing on either side. It does not wait for a two-hour warmup and does not
establish complete streaming history.

## Owner-hosted Linux deployment
After provisioning a host with synchronized time, create a dedicated unprivileged
`surge` account, check out the reviewed commit under /opt/upbit-euler-monitor,
create its .venv, install the pinned dependency, and review
deploy/surge-ws-research.service. Install the reviewed unit in systemd and enable
it only after the operator approves host costs and configuration. No secrets
or account trading permission are needed. Monitor journal, health.json and
summary.json; a stopped process or stale timestamp is not a live feed. The unit
does not auto-restart on failure. Keep adequate disk space and archive receipts;
local receipt files are never overwritten. No server has been provisioned here.

## Research receipts and grading
A prospective local receipt is written only at a fixed six-hour cutoff after a
full streaming warmup and successful per-market same-cutoff REST reconciliation.
Missing or mismatched observations are not promoted. Receipt SHA-256 detects
accidental mutation; local clock and file history are not independent publication
attestation. Review the source commit and store the receipt digest in an independent
timestamped append-only store before using it as prospective evidence. Grade only
mature receipts:
```sh
python -m research.domestic_ws_reconcile /var/lib/surge/ws/receipts/CUTOFF.json --output ws-grade.json
```
Do not run concurrent REST graders or other collectors from the same IP without
a shared rate limit. Grading is research-only; no order execution or production
score changes. A host burn-in, independent attestation and mature prediction
outcomes remain required for any accuracy or operating reliability claims.

## 2026-12-09 evidence hardening
Exchange message timestamp and local receipt time are recorded separately. Legacy freezes without local receipt time cannot be graded as strict evidence. Receipts require whole-universe discrepancy-free coverage, not merely one eligible market. The 24/72-hour ledger requires 48/144 elapsed half-hour slots with coherent strict-window evidence; prior status-only records cannot qualify. These are local, sampled comparisons, not externally attested continuous uptime. CI now uses the PR merge ref to test compatibility with current main. No host is provisioned by this change.

## Optional bounded two-hour live diagnostic
Run `python -m research.domestic_ws_service --strict-smoke` or select `strict_two_hour` on the merged workflow's manual dispatch. One uninterrupted subscription is warmed for the entire two-hour window, then exactly one independent REST scan is compared. Any strict audit failure exits nonzero; restriction handling remains fail-closed. No periodic schedule or deployment is enabled. The short smoke remains a diagnostic, not a parity pass. A two-hour pass cannot substitute for the 24/72-hour sampled burn-in or continuous uptime evidence.
