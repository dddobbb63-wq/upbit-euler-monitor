import tempfile,unittest,json,sqlite3
from pathlib import Path
from surge.oi_history import History
from surge.oi_archive import inspect,backup,restore,DB,MANIFEST
class OIArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.source=self.root/'source.sqlite3';self.bundle=self.root/'bundle';self.dest=self.root/'dest.sqlite3'
        h=History(self.source)
        with h.db:h.put('BTC-USDT-SWAP',1800000000,1800000010,100)
        h.close()
    def tearDown(self):self.tmp.cleanup()
    def test_round_trip(self):
        m=backup(self.source,self.bundle,'branch-main')
        self.assertEqual(m['rows'],1)
        restore(self.bundle,self.dest,'branch-main')
        self.assertEqual(inspect(self.source),inspect(self.dest))
    def test_corruption(self):
        backup(self.source,self.bundle,'branch-main')
        (self.bundle/DB).write_bytes(b'corrupt')
        with self.assertRaises(ValueError):restore(self.bundle,self.dest,'branch-main')
        self.assertFalse(self.dest.exists())
    def test_scope(self):
        backup(self.source,self.bundle,'pr-4')
        with self.assertRaises(ValueError):restore(self.bundle,self.dest,'branch-main')
    def test_overwrite_guard(self):
        backup(self.source,self.bundle,'branch-main')
        self.dest.write_bytes(b'old')
        with self.assertRaises(FileExistsError):restore(self.bundle,self.dest,'branch-main')
        restore(self.bundle,self.dest,'branch-main',True)
        self.assertEqual(inspect(self.dest)['rows'],1)
    def test_sidecar(self):
        backup(self.source,self.bundle,'branch-main')
        Path(str(self.dest)+'-wal').touch()
        with self.assertRaises(ValueError):restore(self.bundle,self.dest,'branch-main',True)
    def test_invalid_value(self):
        with sqlite3.connect(self.source) as db:db.execute('UPDATE oi SET base=-1')
        with self.assertRaises(ValueError):inspect(self.source)
    def test_empty(self):
        h=History(self.dest);h.close()
        with self.assertRaises(ValueError):inspect(self.dest)
    def test_tampered_manifest(self):
        backup(self.source,self.bundle,'branch-main')
        p=self.bundle/MANIFEST;m=json.loads(p.read_text());m['rows']=2;p.write_text(json.dumps(m))
        with self.assertRaises(ValueError):restore(self.bundle,self.dest,'branch-main')
if __name__=='__main__':unittest.main()
