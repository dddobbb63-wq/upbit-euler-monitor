# Compact research feature storage

Research snapshots are encoded as UTF-8 JSON compressed with zlib and stored in base64 with a versioned codec marker when smaller than the original. The rest of the score payload remains unchanged. Readers accept the previous plain-JSON format and absent features. Unknown codecs, corrupt payloads, trailing compressed data and oversized decoded payloads are rejected. No historical migration or lossy numeric rounding is performed.

```sh
python -m surge.storage_benchmark --report output/surge_all_scores.json --hours 24
```

CI measures exact round-trip recovery and compares plain and packed score JSON, isolated SQLite file sizes, gzip sizes and local build time on the committed report repeated across 24 synthetic hours. Repetition does not represent actual market evolution; the test excludes candles, WAL and actual GitHub upload/cache latency. Long-term retention still requires measured total archive growth and a storage plan beyond the existing 90-day artifacts.

The PR restore test downloads the precise newly uploaded backup by its returned artifact ID, with four bounded attempts, ZIP integrity checks, and extraction of the two expected files only. The existing restore operation subsequently verifies SHA-256, archive scope and SQLite content. No changes to previous-backup selection or production scoring.

This stacked change must pass tests and actual restore validation before deployment. Do not merge the earlier uncompressed implementation independently if storage is not approved.
