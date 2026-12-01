# Compact research feature storage

Canonical research snapshots use a versioned positional-column representation that removes repeated field names without numeric rounding. Noncanonical feature schemas fall back to the previous lossless zlib/base64 codec when smaller than plain JSON. All prior formats remain readable. The rest of the score payload remains unchanged. Readers accept the previous plain-JSON format and absent features. Unknown codecs, corrupt payloads, trailing compressed data and oversized decoded payloads are rejected. No historical migration or lossy numeric rounding is performed.

```sh
python -m surge.storage_benchmark --report output/surge_all_scores.json --hours 24
```

CI measures exact round-trip recovery and compares plain and packed score JSON, isolated SQLite file sizes, gzip sizes and local build time on the committed report repeated across 24 synthetic hours. Repetition does not represent actual market evolution; the test excludes candles, WAL and actual GitHub upload/cache latency. Long-term retention still requires measured total archive growth and a storage plan beyond the existing 90-day artifacts.

The PR restore test downloads the precise newly uploaded backup by its returned artifact ID, with four bounded attempts, ZIP integrity checks, and extraction of the two expected files only. The existing restore operation subsequently verifies SHA-256, archive scope and SQLite content. No changes to previous-backup selection or production scoring.

This stacked change must pass tests and actual restore validation before deployment. Do not merge the earlier uncompressed implementation independently if storage is not approved.

## Second benchmark decision (2026-12-01)
The 301-market repeated-report benchmark found that per-row zlib on 4 KiB WITHOUT ROWID did not reduce SQLite size and increased gzip size. The smallest isolated database was packed ROWID with 16 KiB pages (12,206,080 bytes vs 33,742,848 baseline), but changing database page size affects all tables. Keep the production physical schema unchanged while measuring fixed-column encoding. This is a research storage change, not a predictive performance change.
