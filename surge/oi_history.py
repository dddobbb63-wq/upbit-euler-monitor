"""OKX OI snapshot history: point-in-time research, no interpolated observations."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3

HOUR=3600
TOLERANCE=300
RETENTION=90*24*HOUR

def stamp(value):
    dt=datetime.fromisoformat(value)
    if dt.tzinfo is None: raise ValueError('timezone required')
    return int(dt.timestamp())

def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()

def quantity(value):
    if isinstance(value,bool): raise ValueError('invalid quantity')
    v=float(value)
    if not math.isfinite(v) or v<=0: raise ValueError('invalid quantity')
    return v

class History:
    def __init__(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS oi (
            symbol TEXT NOT NULL, ts INTEGER NOT NULL, available INTEGER NOT NULL,
            base REAL NOT NULL, PRIMARY KEY(symbol,ts)) WITHOUT ROWID""")
    def close(self): self.db.close()
    def put(self,symbol,t,available,base):
        if t>available or not symbol.endswith('-USDT-SWAP'): raise ValueError('invalid observation')
        base=quantity(base)
        prior=self.db.execute('SELECT base FROM oi WHERE symbol=? AND ts=?',(symbol,t)).fetchone()
        if prior is not None and prior[0]!=base: raise ValueError('conflicting snapshot')
        self.db.execute('INSERT OR IGNORE INTO oi VALUES (?,?,?,?)',(symbol,t,available,base))
    def compare(self,symbol,t,available,base,hours):
        target=t-hours*HOUR
        # Only earlier available observations; do not compare different instruments or units.
        row=self.db.execute("""SELECT ts,base,available FROM oi
            WHERE symbol=? AND ts BETWEEN ? AND ? AND ts<? AND available<=?
            ORDER BY abs(ts-?),ts LIMIT 1""",
            (symbol,target-TOLERANCE,target+TOLERANCE,t,available,target)).fetchone()
        if row is None: return None
        return {'change':base/row[1]-1,'reference_utc':iso(row[0]),
                'reference_available_utc':iso(row[2]),'elapsed_seconds':t-row[0]}
    def process(self,report):
        venue=report['venues']['okx']
        if venue.get('venue')!='okx': raise ValueError('wrong source venue')
        available=stamp(venue['available_at_utc'])
        records={}
        with self.db:
            for asset,r in venue['records'].items():
                oi=r.get('oi',{})
                s=r.get('symbol')
                if oi.get('status')!='ok' or s!=asset+'-USDT-SWAP' or oi.get('open_interest_base') is None:
                    records[asset]={'status':'missing','reason':'no_verified_base_quantity'}
                    continue
                t=stamp(oi['timestamp_utc'])
                if t>available or available-t>900:
                    records[asset]={'status':'missing','reason':'stale_or_future_at_report'}
                    continue
                base=quantity(oi['open_interest_base'])
                self.put(s,t,available,base)
                records[asset]={'status':'ok','symbol':s,'timestamp_utc':iso(t),'open_interest_base':base,
                                'changes':{str(h):self.compare(s,t,available,base,h) for h in (1,4,24)}}
            self.db.execute('DELETE FROM oi WHERE ts<?',(available-RETENTION,))
        coverage={str(h):sum(r.get('changes',{}).get(str(h)) is not None for r in records.values()) for h in (1,4,24)}
        return {'schema_version':'oi-history-0.1','status':'experimental_not_validated',
                'source_available_utc':iso(available),'coverage':coverage,'records':records,
                'history_rows':self.db.execute('SELECT count(*) FROM oi').fetchone()[0],
                'notes':['Same OKX instrument, base currency quantity only.',
                         'Comparison observation must be within +/-300 seconds of the target; elapsed time reported.',
                         'No backfill or interpolation. Cache and finite-retention artifacts are not permanent storage.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=Path('cross-output/derivatives_venues.json'))
    p.add_argument('--db',type=Path,default=Path('.cross-state/oi.sqlite3'))
    p.add_argument('--output',type=Path,default=Path('cross-output/okx_oi_changes.json'))
    a=p.parse_args()
    report=json.loads(a.input.read_text())
    h=History(a.db)
    try: result=h.process(report)
    finally: h.close()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    tmp.replace(a.output)
    print('OKX OI history rows:',result['history_rows'],'change coverage:',result['coverage'])
if __name__=='__main__': main()
