import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from surge.event_dataset import build, cluster
from surge.market import Candle, Store, iso

T = 1700000000 // 3600 * 3600
END = T + 30 * 3600
M = 'KRW-TEST'


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / 'history.sqlite3'
        self.dest = self.root / 'dataset.sqlite3'
        self.store = Store(self.source)

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def publish(self, t, source='git_push', market=M, delay=60, available=None):
        row = {'market':market, 'available_at_utc':iso(t+30 if available is None else available),
               'score':35, 'components':{'volume':.5}, 'signal_eligible':False}
        self.store.record_publication(t,[row],iso(t+delay),source,'confirmed-ref')

    def candles(self, market=M, spike=True, missing=None, mismatch=False, coverage=True):
        children = [Candle(t,100,110 if spike and t==T+3600 else 100,99,100,1,100)
                    for t in range(T,END,900) if t!=missing]
        parents = []
        for t in range(T,END,3600):
            rows = [b for b in children if t<=b.t<t+3600]
            parents.append(Candle(t,100,max(b.high for b in rows),99,100,
                                  len(rows)+(1 if mismatch and t==T else 0),
                                  100*len(rows)))
        self.store.save_page(market,'m15',children,(T,END) if coverage else None)
        self.store.save_page(market,'h1',parents,(T,END) if coverage else None)

    def query(self, sql, params=()):
        with closing(sqlite3.connect(self.dest)) as db:
            return db.execute(sql,params).fetchall()

    def test_positive_negative_pending_and_feature_separation(self):
        self.publish(T)
        self.publish(T+3600*29)
        self.candles()
        summary=build(self.source,self.dest,T,END)
        self.assertEqual(summary['observations'],2)
        self.assertEqual(self.query("SELECT status FROM labels WHERE as_of=? AND target='4h_5pct'",(T,)),[('positive',)])
        self.assertEqual(self.query("SELECT status FROM labels WHERE as_of=? AND target='24h_50pct'",(T,)),[('negative',)])
        self.assertEqual(self.query("SELECT status FROM labels WHERE as_of=? AND target='4h_5pct'",(T+29*3600,)),[('pending',)])
        data=json.loads(self.query('SELECT features FROM observations WHERE as_of=?',(T,))[0][0])
        self.assertEqual(data['score'],35)
        self.assertFalse(data['signal_eligible'])
        self.assertNotIn('net_return',data)
        self.assertEqual(self.query("SELECT entry FROM labels WHERE as_of=? AND target='4h_5pct'",(T,)),[(T+900,)])

    def test_unknown_missing_candle_not_negative(self):
        self.publish(T)
        self.candles(spike=False,missing=T+900)
        build(self.source,self.dest,T,END)
        self.assertEqual(self.query("SELECT status FROM labels WHERE target='4h_5pct'"),[('unknown',)])

    def test_unknown_aggregate_mismatch(self):
        self.publish(T)
        self.candles(mismatch=True)
        build(self.source,self.dest,T,END)
        self.assertEqual(self.query("SELECT status FROM labels WHERE target='4h_5pct'"),[('unknown',)])

    def test_unknown_without_proven_coverage(self):
        self.publish(T)
        self.candles(coverage=False)
        build(self.source,self.dest,T,END)
        self.assertEqual(self.query("SELECT status FROM labels WHERE target='4h_5pct'"),[('unknown',)])

    def test_only_confirmed_production_and_before_cutoff(self):
        self.publish(T,source='artifact')
        self.publish(T+3600,market='KRW-EUL')
        self.publish(END-3600,delay=3601)
        self.store.save_scores(T+7200,[{'market':M,'available_at_utc':iso(T+7230)}])
        summary=build(self.source,self.dest,T,END)
        self.assertEqual(summary['observations'],1)
        self.assertEqual(self.query('SELECT market FROM observations'),[('KRW-EUL',)])

    def test_future_availability_rejected(self):
        self.publish(T,available=T+120)
        with self.assertRaises(ValueError):
            build(self.source,self.dest,T,END)
        self.assertFalse(self.dest.exists())

    def test_empty_and_input_preserved(self):
        before=self.store.db.execute('SELECT count(*) FROM scores').fetchone()
        self.assertEqual(build(self.source,self.dest,T,END)['status'],'insufficient_data')
        self.assertEqual(self.store.db.execute('SELECT count(*) FROM scores').fetchone(),before)
        with self.assertRaises(ValueError):
            build(self.source,self.source,T,END)

    def test_compact_feature_snapshot_and_unverified_trade(self):
        row = {'market':M,'available_at_utc':iso(T+30),
               'timeframes':{'h1':{'rsi':42,'rvol20':1.5}},
               'data_quality':{'h1':{'contiguous':50}},
               'trade_flow':{'status':'missing','reason':'truncated','cvd_krw':123}}
        self.store.record_publication(T,[row],iso(T+60),'git_push','ref')
        build(self.source,self.dest,T,END)
        f=json.loads(self.query('SELECT features FROM observations')[0][0])['research_features']
        self.assertEqual(f['frames']['h1']['rsi'],42)
        self.assertIsNone(f['frames']['m15']['rsi'])
        self.assertEqual(f['quality']['h1']['contiguous'],50)
        self.assertNotIn('cvd_krw',f['trade_flow'])

    def test_cluster_overlapping_windows(self):
        self.assertEqual(cluster([(0,900),(300,1800),(1800,2700)]),
                         [(0,900,1800,2),(1800,2700,2700,1)])

    def test_lead_uses_publication_not_candle_time(self):
        # Earlier observation misses the minimum one-hour lead by 60 seconds.
        self.publish(T-3600)
        self.publish(T)
        self.candles()
        build(self.source,self.dest,T-3600,END)
        # First target hit occurs in the candle starting T+3600; the T
        # observation was published T+60 and cannot be used at cutoff T.
        self.assertEqual(self.query("SELECT observation_as_of FROM event_leads WHERE target='4h_5pct' AND lead_hours=1"),[(T-3600,)])
        self.assertEqual(self.query("SELECT actual_lead_seconds FROM event_leads WHERE target='4h_5pct' AND lead_hours=1"),[(7140.0,)])


if __name__ == '__main__':
    unittest.main()
