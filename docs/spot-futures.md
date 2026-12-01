# V5.5 spot/perpetual research fusion

Copy trusted JSON outputs from the same cross-market workflow run into a separate input directory: cross_latest.json, futures_latest.json, derivatives_venues.json, okx_oi_changes.json, okx_flow.json, okx_liquidation_sample.json. Optional missing inputs stay missing. Use the tool promptly after collection; stale source reports are rejected.

```sh
python -m surge.spot_futures --input-dir cross-output --output cross-output/spot_futures.json
```

The decision time is the local generation timestamp, not a verified publication timestamp. Source freshness is 45 minutes, and spot/derivative observations must be within 30 minutes of the spot candle cutoff. Funding uses the last verified settlement within 24 hours. OKX historical changes require the same instrument, base quantity, observation timestamp and source availability; historical reference must be within five minutes of the requested interval. OI quantity is unsigned; do not sum quantities or infer directional exposure. Only reconciled one-minute OKX perpetual trade flow is used, with normalized signed contract fraction. Liquidations are limited feed observations, not exchange totals; absence remains null.

The illustrative condition flat spot (one-hour return -1% to +2%) and OI growth (four-hour change >=5%) is an unvalidated descriptive flag, not a buy signal or prediction. The tool has no score, probability, or order functionality. Pilot mapping is 29 assets, not every listed asset. Automated same-run artifact collection, confirmed fusion publication receipts, long-term storage and out-of-sample evaluation remain follow-up work.
