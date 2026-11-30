"""Publication acknowledgements and verified, portable SQLite backups."""

import argparse
from contextlib import closing
from datetime import datetime
from hashlib import file_digest
import json
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory

from surge.market import FRAMES, Store, UTC, utc

DB_FILE = 'history.sqlite3'
MANIFEST = 'manifest.json'
SOURCES = ('git_push', 'artifact')


def read_only(path):
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True, timeout=30)


def inspect(path):
    with closing(read_only(path)) as db:
        if db.execute('PRAGMA quick_check').fetchone() != ('ok',):
            raise ValueError('SQLite quick_check failed')
        names = {name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {'candles', 'coverage', 'scores', 'universes'} <= names:
            raise ValueError('SQLite archive tables are missing')
        scores = db.execute('SELECT COUNT(*), MAX(as_of) FROM scores').fetchone()
        last_publication = (db.execute('SELECT MAX(published_at) FROM publications').fetchone()[0]
                            if 'publications' in names else None)
        return {'score_rows': scores[0], 'latest_score_ts': scores[1], 'latest_publication_utc': last_publication}


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def backup(source, bundle, scope):
    if not source.is_file():
        raise ValueError('Source SQLite history is missing')
    bundle.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=bundle) as directory:
        temp = Path(directory)
        db_path = temp / DB_FILE
        with closing(read_only(source)) as original, closing(sqlite3.connect(db_path)) as snapshot:
            original.backup(snapshot)
            snapshot.execute('PRAGMA journal_mode=DELETE')
        stats = inspect(db_path)
        manifest = {
            'version': 1, 'scope': scope, 'created_at_utc': datetime.now(UTC).isoformat(),
            'sha256': digest(db_path), 'size_bytes': db_path.stat().st_size, **stats,
        }
        metadata = temp / MANIFEST
        metadata.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        db_path.replace(bundle / DB_FILE)
        metadata.replace(bundle / MANIFEST)
    return manifest


def restore(bundle, destination, scope, *, replace=False):
    manifest = json.loads((bundle / MANIFEST).read_text(encoding='utf-8'))
    if manifest.get('version') != 1 or manifest.get('scope') != scope:
        raise ValueError('Backup version or scope does not match')
    source = bundle / DB_FILE
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and not replace:
        raise FileExistsError(f'History already exists at {destination}')
    with TemporaryDirectory(dir=destination.parent) as directory:
        candidate = Path(directory) / DB_FILE
        shutil.copyfile(source, candidate)
        if (candidate.stat().st_size != manifest['size_bytes'] or digest(candidate) != manifest['sha256']
                or any(manifest.get(k) != v for k, v in inspect(candidate).items())):
            raise ValueError('Archive checksum or database contents do not match manifest')
        sidecars = [Path(str(destination) + suffix) for suffix in ('-wal', '-shm')]
        if any(path.exists() for path in sidecars):
            raise ValueError('Close the existing SQLite database and move its WAL/SHM with it before restoring')
        candidate.replace(destination)
    return manifest


def acknowledge(db, report, source, reference, at):
    rows = json.loads(report.read_text(encoding='utf-8'))
    if not isinstance(rows, list) or not rows or not reference or source not in SOURCES:
        raise ValueError('A report and publication reference are required')
    cutoffs = {row['as_of_utc'] for row in rows}
    if len(cutoffs) != 1:
        raise ValueError('Report includes multiple candle cutoffs')
    as_of = utc(next(iter(cutoffs)))
    stamp = at or datetime.now(UTC)
    if any(stamp < utc(row['available_at_utc']) for row in rows) or stamp < as_of:
        raise ValueError('Publication acknowledgement predates the rendered report')
    timestamp = int(as_of.timestamp())
    if as_of.microsecond or FRAMES['h1'].floor(timestamp) != timestamp:
        raise ValueError('Candle cutoff is not aligned to the hour')
    if not db.is_file():
        raise ValueError('Connect an existing Surge history before recording a publication')
    store = Store(db)
    try:
        return store.record_publication(timestamp, rows, stamp.isoformat(), source, reference)
    finally:
        store.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path('.surge-state/history.sqlite3'))
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('check')
    for name in ('backup', 'restore'):
        command = commands.add_parser(name)
        command.add_argument('--bundle', type=Path, required=True)
        command.add_argument('--scope', required=True)
        if name == 'restore':
            command.add_argument('--replace', action='store_true')
    record = commands.add_parser('record')
    record.add_argument('--report', type=Path, default=Path('output/surge_all_scores.json'))
    record.add_argument('--source', choices=SOURCES, required=True)
    record.add_argument('--reference', required=True)
    record.add_argument('--at', type=utc, help='Confirmed UTC publication time from the publisher')
    args = parser.parse_args()
    if args.command == 'check':
        result = inspect(args.db)
    elif args.command == 'backup':
        result = backup(args.db, args.bundle, args.scope)
    elif args.command == 'restore':
        result = restore(args.bundle, args.db, args.scope, replace=args.replace)
    else:
        recorded = acknowledge(args.db, args.report, args.source, args.reference, args.at)
        result = {'publication': 'recorded' if recorded else 'first_publication_already_present',
                  'source': args.source, 'reference': args.reference}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
