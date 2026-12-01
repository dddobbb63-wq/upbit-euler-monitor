# Surge V5.1 research dataset

Run on a consistent verified production backup (not a PR cache):
```sh
python -m surge.event_dataset --source /path/to/history.sqlite3 --destination research/event_dataset.sqlite3 --days 90
```

The command reads the archive with SQLite read-only mode. It creates a separate SQLite file, never writes a report or changes ranking, and prints a summary. If the destination exists it is atomically replaced; preserve earlier research outputs separately. The source must include confirmed git_push publication receipts. Only features stored at publication are used; richer compact technical/flow fields are optional and absent for earlier records.

Tables:
- observations: market, candle cutoff, confirmed publication timestamp, generation timestamp, reference, features JSON. All archived markets including ineligible ones and EUL.
- labels: one row per observation and target. Positive/negative only after horizon maturity; pending means horizon not finished, unknown means price path or cross-frame coverage cannot support a label. Entry is the first 15m open strictly after publication. Target highs are raw moves; net returns use existing fee/slippage assumptions.
- events: per-market per-target conservative clusters of overlapping positive entry-to-hit windows. This is not identification of true surge onset, and separate targets can overlap.
- event_leads: latest publication in the hour ending 1, 3, 6, 12 or 24 hours before the opening of the first hit candle. Missing snapshots are null; retrospective anchors are never live prediction inputs.
- metadata: counts and limitations.

No retrospective reconstruction of missing features, cross-market or wallet joins, probability calibration, or model training yet. Before training, split chronologically with at least 24h embargo and group overlapping events; never use event IDs or realized labels as input features. The dataset is not a representative historical universe before archived production reports exist. Raw feature capture will increase SQLite backup/cache size; measure before production rollout.
