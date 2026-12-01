# V5.5 hourly fusion automation

The cross-market research workflow runs the fusion job after its four collection jobs. It downloads the exact artifact IDs emitted by those jobs and checks the repository run ID, name including run attempt, expiry and ZIP integrity. Only known flat JSON filenames are accepted. Optional missing source artifacts remain missing; invalid or inaccessible declared artifacts fail the fusion job. A partial rerun mixing attempts is intentionally not accepted; rerun all jobs if necessary.

The resulting spot_futures.json includes source artifact IDs and SHA-256 hashes, run ID, attempt, scope and event. A separate fusion_receipt.json is generated after successful artifact upload and records acknowledged publication time and report hash. These are research artifacts with 90-day retention, not indefinite storage. Missing or stale sources may produce an insufficient_data report, which is retained for diagnosis rather than treated as a prediction. No orders, production rankings or alert changes. Future evaluation must use the acknowledged publication timestamp, not the local generation timestamp.

See docs/spot-futures.md for freshness and data interpretation. The automation does not establish that a feature predicts future gains. For permanent retention, export verified artifacts to a separately configured durable store; this change does not configure one.
