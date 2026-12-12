# Independent host fast research capture
This path runs the existing public Upbit whole-KRW fast collector on a separate Linux machine, without GitHub Actions. It is **research-only**: no production report overwrite, trading credentials, orders, automatic promotion, or GitHub write access. Do not share the production collector's egress IP if concurrent requests would exceed venue limits.

Prerequisites: Linux, Python 3.11+, Git, an authorized clean checkout pinned to a reviewed commit, and writable private storage outside the checkout. No service has been provisioned by this change.

From the checkout:
```sh
python -m unittest research.test_independent_fast_runner -v
python -m research.independent_fast_runner --output-root /var/lib/surge-fast
```

Example crontab (configure on the independent host, after a successful local live smoke test):
```cron
1-56/5 * * * * cd /opt/upbit-euler-monitor && /usr/bin/python3 -m research.independent_fast_runner --output-root /var/lib/surge-fast
```

Each attempt retains an isolated raw snapshot, prediction, log and manifest with source commit, cutoff, status and timestamps; a local lock prevents overlapping invocations and the last attempted cutoff prevents immediate duplicate captures. The underlying collector preserves rate limits, fixed-window rules and late-start rejection. A timeout/failure is not fresh data. Configure disk retention and host clock synchronization before unattended use. The host operator must verify the source commit, hashes, cutoff, coverage and receipt chronology before incorporating these results into research; do not treat them as a production Surge publication. No automatic ingestion or cross-host deduplication is implemented.

## Local evidence integrity
Successful captures require both snapshot and prediction JSON. Manifests record SHA-256 and byte length for each. `verify_capture` detects missing or modified bytes relative to that local manifest. A local manifest can be rewritten by the host operator; it is not a trusted remote timestamp or proof of market accuracy. Untracked checkout files are rejected as well as tracked changes. No host provisioning or automatic promotion is performed.
