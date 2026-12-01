"""Validated portable backups for OKX OI history, isolated by workflow scope."""
import argparse,json,math,shutil,sqlite3
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from surge.archive import digest,read_only

DB='oi.sqlite3'
MANIFEST='manifest.json'
VERSION=1
def inspect(path):
    if not path.is_file():raise ValueError('OI database missing')
    with closing(read_only(path)) as db:
        if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:
            raise ValueError('OI database integrity check failed')
        schema=db.execute('PRAGMA table_info(oi)').fetchall()
        if [(r[1],r[2],r[5]) for r in schema]!=[('symbol','TEXT',1),('ts','INTEGER',2),('available','INTEGER',0),('base','REAL',0)]:
            raise ValueError('unexpected OI schema')
        for s,t,a,b in db.execute('SELECT symbol,ts,available,base FROM oi'):
            if not isinstance(s,str) or not s.endswith('-USDT-SWAP') or type(t) is not int or type(a) is not int or not 0<t<=a or not isinstance(b,(int,float)) or not math.isfinite(b) or b<=0:
                raise ValueError('invalid OI observation')
        n,first,last=db.execute('SELECT count(*),min(ts),max(ts) FROM oi').fetchone()
        if not n:raise ValueError('empty OI history')
        return {'rows':n,'first_ts':first,'last_ts':last}

def backup(source,bundle,scope):
    inspect(source)
    bundle.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=bundle) as d:
        db=Path(d)/DB
        with closing(read_only(source)) as original,closing(sqlite3.connect(db)) as copy:
            original.backup(copy)
            copy.execute('PRAGMA journal_mode=DELETE')
        manifest={'version':VERSION,'scope':scope,'created_at_utc':datetime.now(timezone.utc).isoformat(),
                  'sha256':digest(db),'size_bytes':db.stat().st_size,**inspect(db)}
        p=Path(d)/MANIFEST;p.write_text(json.dumps(manifest,indent=2)+'\n')
        db.replace(bundle/DB);p.replace(bundle/MANIFEST)
    return manifest

def restore(bundle,destination,scope,replace=False):
    m=json.loads((bundle/MANIFEST).read_text())
    if m.get('version')!=VERSION or m.get('scope')!=scope:
        raise ValueError('OI backup scope or version mismatch')
    if destination.exists() and not replace:raise FileExistsError(str(destination))
    if any(Path(str(destination)+suffix).exists() for suffix in ('-wal','-shm','-journal')):
        raise ValueError('close database and preserve sidecars before recovery')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as d:
        p=Path(d)/DB;shutil.copyfile(bundle/DB,p)
        if p.stat().st_size!=m['size_bytes'] or digest(p)!=m['sha256'] or any(m.get(k)!=v for k,v in inspect(p).items()):
            raise ValueError('OI backup checksum or content mismatch')
        p.replace(destination)
    return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,default=Path('.cross-state/oi.sqlite3'))
    sub=p.add_subparsers(dest='command',required=True);sub.add_parser('check')
    for name in ('backup','restore'):
        a=sub.add_parser(name);a.add_argument('--bundle',required=True,type=Path);a.add_argument('--scope',required=True)
        if name=='restore':a.add_argument('--replace',action='store_true')
    a=p.parse_args()
    if a.command=='check':r=inspect(a.db)
    elif a.command=='backup':r=backup(a.db,a.bundle,a.scope)
    else:r=restore(a.bundle,a.db,a.scope,a.replace)
    print(json.dumps(r))
if __name__=='__main__':main()
