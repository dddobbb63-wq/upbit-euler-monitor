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

### Fixed model comparison interpretation

The graded report now distinguishes insufficient comparison evidence from no
robust observed improvement. Before putting a challenger into a separate paper
holdout, require at least 30 fully labeled decisions on at least 10 UTC days
where the picks differed, no unresolved changed pairs, and at least 95% label
coverage in the verified common candidate pools. Both paired day-block
uncertainty intervals must have positive lower bounds (precision and net
return), average challenger simulated return must be positive, and known missed
surges within verified pools cannot increase. Positive differences cannot hinge
on one day; both deltas must stay positive when each changed day is removed.

Those are research gates, not performance guarantees. Identical selections
remain in the paired estimate as zero incremental effect but cannot satisfy
the changed-sample gates. A rolling report is not an untouched confirmatory
sample; even a favorable report never enables alerts or changes scoring.

### Replay 5-, 15-, and 60-minute checks

Each matured receipt replays a fixed short-horizon trigger on its original
candidate pool. For one hour after release, the identical rule samples
completed 5-minute bars at 5-, 15- or 60-minute boundaries, all with an assumed
60-second processing lag. Neither ranking nor the pool is refit. One common
event is the first +5% price touch within four hours of the original release,
relative to the first subsequent five-minute open. Signals inside the hit bar
are timing-ambiguous because intrabar order is unavailable. Missing histories
are not negatives.

The report shows extra early warnings, extra false warnings and median lead
gain where both cadences warned early, on opportunities with known results
for all arms. The 60-minute arm is a timing control, not a copy of the
production scoring strategy. Each analysis fetch expands the existing
candle range without adding per-asset calls; no intraday jobs or real alerts
are added. Replayed lead times are not guaranteed real alert lead times.

### Entry delay and chase-rejection replay

For each unique top pick from the two matched arms, use the first observed
one-minute open strictly after release plus 1, 3 or 5 minutes. These are
distinct, delayed entry price proxies; they do not use the five-minute entry
rounding. A proxy 2% or more above the first post-release minute open is a
chase skip. A missing minute open or common final five-minute close is unknown,
not zero. Compare net returns at the same final close using the existing
per-side fee/slippage assumptions. The paired policy metric assigns zero only
to a deliberate chase skip, not to unknown execution. The report limits extra
one-minute endpoint calls to 120 per daily run and halts on venue restriction.

Historical minute quotes do not show order-book depth at these future entry
times. This replay cannot assert the trade would have filled; the separate
order-book screen still needs a prospective snapshot at the planned entry.
No alerts or orders are emitted.

### Independent prospective displayed depth

After the original decision artifact is uploaded, the same default-branch
research run authenticates that exact artifact and takes at most four public
order-book snapshots: a publication reference, then +1/+3/+5 minutes. One
batched request covers the frozen picks. Apply the pinned paper screen from
PR #92 to the displayed ask/bid depth, spread, modeled execution cost and
price chase. A late or stale quote cannot replace the intended slot, and a
missing reference remains unknown. A failed optional quote step does not
invalidate the already recorded decision.

The separate `flow-book-<run>-1` artifact includes raw quotes, slot timing,
per-candidate reasons and the original decision artifact ID/digest. The
published paper pass indicates only sufficient **displayed depth at that
observation**, not a filled or fillable future order. This does not affect
model scoring, production alerts or order execution.
