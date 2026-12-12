# Independent KRW price handoff (P0–P4)

This is a public market-data path, not a new production signal. It never writes
main, changes model thresholds, or submits orders.

- P0: market/all inventory plus bounded batch ticker calls for all current KRW
  markets; external Linux host can run a single instance every 60 seconds:
  `python -m research.live_price --samples 0 --output /var/lib/upbit-price/latest.json`.
  Deploy on an authorized host with API access; no host is provisioned by this PR.
- P1: observed 1/5-minute price changes from consecutive local samples; no
  fabricated candles or forecasts. Existing domestic-fast 5m research remains
  unchanged. GitHub manual two-sample mode supports one-minute comparison;
  scheduled runs are separate processes and do not share history.
- P2: dedicated latest.json and PRICE/PRICE_META logs, independent of the hourly
  Surge/Euler reports; artifact retention two days, no repository data commits.
- P3: workflow_dispatch with optional exact KRW symbol. A reader with authorized
  Actions access should find the newest trusted default-branch first-attempt
  scheduled/manual workflow, inspect its artifact or job logs, and check the
  timestamps at consumption. The GPT connector currently has read tools but
  no workflow-dispatch action. User can run it in Actions. Cron is best effort
  (minimum 5 minutes), not a 1-minute SLA. Continuous host is the 1-minute path.
- P4: reject invalid market identities, duplicates, nonpositive/nonfinite
  prices, future trades, and stale prices. Same-venue trades/ticks fallback only
  for a single explicit market, never after restriction errors. No alternate
  host or region to evade limits. No Bithumb conversion as Upbit price.

Read without network: `python -m research.live_price --read latest.json --market KRW-MPLX`.
A current price requires receipt age <=90s and trade age <=120s at consumption.
A stale row carries last observed price separately; missing is not zero.
On a restricted response the continuous process exits; investigate before restart.
Partial coverage is explicit. A scheduled Actions run can arrive after freshness
expiry; then HOLD rather than claim current price. Check repo/workflow/ref/run
provenance before trusting artifacts. No live venue execution is proven by unit
tests. Before production adoption run the workflow on main after CI/review and
check freshness, coverage, limits, and compare against direct Upbit UI.

Premerge live probe: same-repository PR branch only, no credentials, bounded full inventory and one explicit MPLX capture. Coverage and freshness are measured separately. Require BTC and MPLX fresh, monotonic trade timestamp, same-trade price agreement if comparable, and no restriction errors before merge. A price can be validly stale in a thin market; stale rows are counted separately. A restricted partial capture cannot supply a current quote.

Transport success and per-symbol quote readiness are separate: a complete all-KRW capture with at least one fresh quote exits successfully even if some markets have older last trades. The snapshot remains `partial` and stale rows are withheld. Missing rows, restrictions, API errors, and all-stale captures fail the job. Selected-market captures still require fresh quotes.
