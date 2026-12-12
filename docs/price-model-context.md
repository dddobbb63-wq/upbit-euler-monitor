# Price handoff and availability audit

P0: inspect up to 12 recent default-branch scheduled/manual runs, separate
queue delay, creation gap, success among completed runs and verified artifact
publication delay. No exact cron slot denominator is inferred.
P1: use `python -m research.price_model_context --output /tmp/context.json --market KRW-MPLX`
with authorized gh authentication and GITHUB_REPOSITORY. Optional --direct
uses public Upbit API; default is read-only GitHub receipts. Restriction
errors stop direct access and suppress alternate quote selection.
P2: preserve original published ranks and distinguish model freshness from quote
freshness. Price drift is a context feature, not a new forecast or signal.
A stale report remains historical, even with a fresh quote. Recheck quote
timestamps at the final consumer; no use after receipt 90s or trade 120s.
P3: audit availability and drift only; true surge miss rate stays null until
an independent, complete opportunity/outcome ledger and paired baseline exist.
No model retraining or threshold change.
P4: `deploy/upbit-price.service` is a Linux systemd template. An authorized
operator must provision the unprivileged upbit-price user/group and read-only
reviewed checkout at /opt/upbit-euler-monitor, install Python 3 and flock,
install the service and verify logs and latest.json. No credentials needed
for public Upbit API. Restart=no intentionally stops on restriction; inspect
before manual restart. State is private, do not expose publicly. This PR
does not provision a host or make its local file accessible to GPT.
GitHub schedules are best effort; neither 5m nor 1m availability is proven by
this audit. PR unit tests do not call authenticated API. Operational run
must be verified after merge. Artifacts only from approved default branch
first-attempt scheduled/manual runs, exact source match, digest and timestamps.
