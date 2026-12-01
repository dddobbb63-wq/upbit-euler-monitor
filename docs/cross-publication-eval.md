# Prospective cross-market publication evaluation

This research tool complements the existing retrospective Binance candle benchmark. Use trusted GitHub Actions artifacts from the main branch of the cross-market workflow. Download the report and matching publication receipt from the same run and attempt into one directory. The updated receipt includes scope, event, available timestamp and SHA-256. Old receipts without these fields are not accepted; do not backfill them with guessed values. The checksum detects a mismatch, not malicious forgery.

```sh
python -m surge.cross_publication_eval --bundle research/run-1 --bundle research/run-2 \
  --history /path/to/verified/history.sqlite3 --end 2026-12-02T00:00:00+00:00
```

Use a completed evaluation hour and a verified Upbit history archive with reconciled 15-minute and hourly candles. The tool reads input files only and writes a separate JSON report. It retains the earliest confirmed publication per cutoff, recomputes the fixed lead score from aligned archived candles, and compares each Bithumb, Binance and Coinbase candidate set independently against its domestic ranking and uniform random expectation. The universe is the fixed pilot mapping, not the full KRW market or existing live eligibility filters. BTC and EUL are excluded as candidates. Entry is the first 15-minute open strictly after acknowledged publication; outcome rules reuse Surge targets and assumed costs. No future re-ranking. Pending horizons and unknown outcomes are disclosed; precision bounds are missing-label bounds, not confidence intervals.

This is a manual research evaluator, not yet an automated long-term artifact archive or a live trading signal. A trustworthy artifact download and sufficient forward history remain prerequisites. No prediction weights or alert thresholds are changed.
