"""Measure compact feature storage using real report rows in disposable databases."""
import argparse
from contextlib import closing
import gzip
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from time import perf_counter

from surge.market import Store
from surge.research_codec import decode


def serialize(row):
    return json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def benchmark(rows, hours=24):
    if not isinstance(rows,list) or not rows or not 1 <= hours <= 168:
        raise ValueError('Nonempty report rows and 1..168 repeated hours required')
    if len({r['market'] for r in rows}) != len(rows):
        raise ValueError('Report contains duplicate markets')
    records=Store.score_records(0,rows)
    plain=[]
    for _,market,payload in records:
        row=json.loads(payload)
        if 'research_features' in row:
            row['research_features']=decode(row['research_features'])
        plain.append((market,serialize(row)))
    compact=[(market,payload) for _,market,payload in records]
    if not any('research_features' in json.loads(p) for _,p in plain):
        raise ValueError('No observed research features in report')
    for (m,a),(n,b) in zip(plain,compact):
        decoded=json.loads(b)
        if 'research_features' in decoded:
            decoded['research_features']=decode(decoded['research_features'])
        if m!=n or json.loads(a)!=decoded:
            raise ValueError('Round-trip mismatch')
    def measure(data, path, *, rowid=False, page_size=4096):
        start=perf_counter()
        with closing(sqlite3.connect(path)) as db:
            db.execute(f'PRAGMA page_size={page_size}')
            suffix = '' if rowid else ' WITHOUT ROWID'
            db.execute('CREATE TABLE scores (as_of INTEGER, market TEXT, payload TEXT, PRIMARY KEY(as_of,market))'+suffix)
            with db:
                db.executemany('INSERT INTO scores VALUES (?,?,?)',
                               ((h*3600,m,p) for h in range(hours) for m,p in data))
            if db.execute('PRAGMA integrity_check').fetchone()!=('ok',):
                raise ValueError('Benchmark DB integrity failed')
        elapsed=perf_counter()-start
        raw=path.read_bytes()
        return {'score_json_bytes_per_hour':sum(len(p.encode('utf-8')) for _,p in data),
                'sqlite_bytes':len(raw),'gzip_bytes':len(gzip.compress(raw,compresslevel=6,mtime=0)),
                'sqlite_build_seconds':round(elapsed,4)}
    with TemporaryDirectory() as directory:
        a=measure(plain,Path(directory)/'plain.sqlite3')
        b=measure(compact,Path(directory)/'compact.sqlite3')
        alternatives={}
        for size in (4096,8192,16384):
            for rowid in (False,True):
                for encoding,data in (('plain',plain),('packed',compact)):
                    key=f'{encoding}_{"rowid" if rowid else "without_rowid"}_{size}'
                    alternatives[key]=measure(data,Path(directory)/(key+'.sqlite3'),rowid=rowid,page_size=size)
    return {'markets':len(rows),'repeated_hours':hours,'roundtrip_exact':True,'plain':a,'compact':b,
            'sqlite_reduction_pct':round(100*(1-b['sqlite_bytes']/a['sqlite_bytes']),2),
            'json_reduction_pct':round(100*(1-b['score_json_bytes_per_hour']/a['score_json_bytes_per_hour']),2),
            'alternatives':alternatives,
            'limitations':'Repeated single report in isolated scores-only DB; excludes candles, WAL, actual cache and upload duration; gzip is not GitHub artifact compression.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',type=Path,default=Path('output/surge_all_scores.json'))
    p.add_argument('--hours',type=int,default=24)
    args=p.parse_args()
    print(json.dumps(benchmark(json.loads(args.report.read_text(encoding='utf-8')),args.hours),indent=2))


if __name__=='__main__':
    main()
