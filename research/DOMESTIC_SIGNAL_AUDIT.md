# Domestic signal audit (research only)

The original fixed-time paired experiment is unchanged. The separate rolling audit
examines authenticated domestic-fast receipts in the latest 12 hours and publishes
on GitHub Actions every six hours. It grades every verified published flag on the
next full 5-minute candle after artifact publication, after the longest (4h)
horizon has matured. Partial captures grade only their verified flagged rows.
Publication is GitHub artifact creation plus one second, not the candle cutoff.
A failed or late capture is coverage information, not a negative prediction.
The report keeps each rule separate and includes a first-nonoverlapping view
within the rolling window. Reports overlap across runs; don't add their totals.
This signal-only audit does not estimate recall, win rate across markets, or fills.
It publishes its pagination and Upbit request limits and marks ungraded signals
unknown. Version-incompatible captures are disclosed rather than replayed with new
logic.

Run the workflow manually with `stream_parity=true` to compare one full bucket
observed live over the public WebSocket with a same-cutoff independent REST scan.
The diagnostic rejects a cutoff mismatch and distinguishes missing stream, stale
or unverified REST, price/volume mismatch, and no observation. Missing buckets
are not synthesized. A single bucket does not prove continuous coverage or justify
moving monitoring to streaming. A separately provisioned host, a multi-hour
burn-in, and an approved restart policy remain prerequisites to any continuous
streaming deployment. No production score, notification, or order paths change.
