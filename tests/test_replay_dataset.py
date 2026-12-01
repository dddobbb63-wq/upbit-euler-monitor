import json
import sqlite3
import unittest
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from pathlib import Path
from surge.market import Store,Candle
from surge.replay_dataset import populate,verified_labels,eligible,feature_row,FEATURES,MODE,EULER_AVAILABLE,HOUR
from surge.ml_dataset import prepare

class ReplayDatasetTests(unittest.TestCase):
    def test_missing_candles_not_negative(self):
        with TemporaryDirectory() as d:
            store=Store(Path(d)/'source.sqlite3')
            dst=sqlite3.connect(':memory:')
            try:
                end=EULER_AVAILABLE
                r=populate(store,dst,['KRW-ETH'],end-2*HOUR,end)
                self.assertEqual(r['mode'],MODE)
                self.assertEqual(r['candle_eligible_rows'],0)
                self.assertEqual(r['samples'],2)
                self.assertEqual(r['eligible_days'],0)
                self.assertEqual(r['positive_episode_counts']['4h_5pct'],0)
                self.assertEqual(r['market_summary']['KRW-ETH']['eligible'],0)
                self.assertEqual(dst.execute("SELECT count(*) FROM replay_outcomes WHERE status='negative'").fetchone()[0],0)
                self.assertEqual(set(json.loads(dst.execute('SELECT features FROM replay_samples').fetchone()[0])),set(FEATURES))
                self.assertNotIn('component.euler',FEATURES)
                self.assertNotIn('buy_value_share',FEATURES)
                self.assertNotIn('score',FEATURES)
                self.assertEqual(store.db.execute('SELECT count(*) FROM publications').fetchone()[0],0)
                with sqlite3.connect(':memory:') as ml:
                    with self.assertRaises(ValueError):prepare(dst,ml,'4h_5pct',end-100*86400,end-60*86400,end-30*86400,end)
            finally:dst.close();store.close()

    def test_labels_require_parent_and_both_ranges(self):
        bar=Candle(0,1,1,1,1,1,1)
        child=Candle(3600,1,1,1,1,1,1)
        h=SimpleNamespace(frames={'h1':([], [bar], [(0,3600)]),'m15':([], [bar,child], [(0,7200)])},
                          labels={0:bar,3600:child})
        self.assertEqual(verified_labels(h),{0:bar})
        h.frames['m15']=([],[bar],[(0,900)])
        self.assertEqual(verified_labels(h),{})

    def test_reference_quality_gates(self):
        names=('m15','h1','h4','day')
        v={n:SimpleNamespace(quality={'unverified_intervals':0}) for n in names}
        b={n:SimpleNamespace(quality={'unverified_intervals':0}) for n in names}
        self.assertTrue(eligible({'replay_eligible_without_warning':True},v,b))
        b['h1'].quality['unverified_intervals']=1
        self.assertFalse(eligible({'replay_eligible_without_warning':True},v,b))

    def test_reject_post_euler_and_bad_universe(self):
        with sqlite3.connect(':memory:') as dst:
            with self.assertRaises(ValueError):populate(None,dst,['KRW-ETH'],EULER_AVAILABLE,EULER_AVAILABLE+HOUR)
            with self.assertRaises(ValueError):populate(None,dst,['KRW-EUL'],EULER_AVAILABLE-HOUR,EULER_AVAILABLE)
            with self.assertRaises(ValueError):populate(None,dst,['KRW-ETH','KRW-ETH'],EULER_AVAILABLE-HOUR,EULER_AVAILABLE)
