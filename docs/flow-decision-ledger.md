# Research-only buy-flow decision ledger

A diagnostic run pins the exact PR #93 model commit and uses only the public
Upbit feed. The regular production pipeline and existing model version are
unchanged. Each successful original attempt saves the input snapshot and the
two decisions, rejected or missing evidence, comparison status, and hashes.
Publish before outcomes; for a re-run there is no replacement artifact.
Once deployed, GitHub Actions samples four times per day. No trade or alert
capability is enabled. Retained artifacts last 90 days.

For an authenticated count of retained default-branch receipts:
```sh
GITHUB_REPOSITORY=dddobbb63-wq/upbit-euler-monitor PYTHONPATH=/path/to/pinned-model     python research/flow_ledger.py github-index
```

Use a GitHub CLI session with repository Actions read access. This command
verifies archive digests and reproduces the decisions from the raw snapshot.
It selects the earliest authenticated publication per cutoff, using artifact
ID as a deterministic tie break. Later outcomes never decide inclusion.
Run history is bounded to 400 entries. Missing, stale and non-production
artifacts are excluded. Identical picks and non-comparable captures remain
visible but do not count toward evidence of model improvement. Check matured
outcomes separately using the paired model evaluation; this ledger itself
reports no prediction lift.

## Automatic 4-hour grades

The daily outcome job independently authenticates the preceding 14 days of
captures. It waits 4 hours plus a 60-second data-settlement margin from the
publication receipt and uses real completed Upbit five-minute candles. Entry
is the first five-minute open strictly after publication. A +5% touch is a
price-path objective, not a confirmed fill; net returns assume 0.05% fee and
0.10% slippage per side. Missing data is unknown; low flow coverage is not
a miss. The Korea-date table shows snapshot status and candidate outcomes,
while the paired section compares only common verified candidates on the same
receipt. Repeated daily reports overlap and must not be added together.
The job uses an overall candle request cap and stops polling Upbit on venue
restriction. Only research reports are published; no trade alerts.
