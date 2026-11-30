import unittest
from surge.cross_backtest import STEP,LAG,COST,feat,outcome,outcome_partial,evaluate,parse,history
from surge.cross_market import benchmark_rankings,lead_scores,features
T=1800000000//3600*3600
def bars(ret=0,volume=10):
    return {t:(100,101,100,10) for t in range(T-97*STEP,T+110*STEP,STEP)}
class CrossBacktestTests(unittest.TestCase):
    def test_features_strict_cutoff(self):
        b=bars();b[T-STEP]=(100,102,102,100)
        b[T]=(100,1000,1000,1000)
        r,v=feat(b,T)
        self.assertAlmostEqual(r,.02)
        self.assertAlmostEqual(v,3.25)
        del b[T-STEP]
        self.assertIsNone(feat(b,T))
    def test_historical_volume_minimum(self):
        b=bars()
        b={k:v for k,v in b.items() if k>=T-17*STEP}
        self.assertIsNone(feat(b,T)[1])
    def test_lag_and_cost(self):
        b=bars()
        b[T]=(100,200,100,10)
        self.assertEqual(outcome(b,T,4,.03),0)
        b[T+LAG]=(100,103,100,10)
        self.assertEqual(outcome(b,T,4,.03),0)
        b[T+LAG]=(100,104,100,10)
        self.assertEqual(outcome(b,T,4,.03),1)
        del b[T+LAG+STEP]
        self.assertIsNone(outcome(b,T,4,.03))
    def test_matched_comparison(self):
        data={a:{'upbit':bars(),'binance':bars()} for a in ('BTC','ETH','SOL','XRP','ADA')}
        data['ETH']['binance'][T-STEP]=(100,104,104,10)
        data['ETH']['upbit'][T+LAG]=(100,110,100,10)
        m=evaluate(data,T,T+5*STEP)['1h_3pct']
        self.assertEqual(m['hours'],1)
        self.assertEqual(m['selected'],3)
        self.assertEqual(m['hits'],1)
        self.assertAlmostEqual(m['random_expected_precision_at_3'],.25)
        del data['ADA']['upbit'][T+LAG]
        self.assertEqual(evaluate(data,T,T+5*STEP)['1h_3pct']['selected'],0)
    def test_partial_known_hit(self):
        b=bars()
        b[T+LAG]=(100,104,100,10)
        del b[T+LAG+STEP]
        self.assertEqual(outcome_partial(b,T,4,.03),1)
        b[T+LAG]=(100,101,100,10)
        self.assertIsNone(outcome_partial(b,T,4,.03))
        del b[T+LAG]
        self.assertIsNone(outcome_partial(b,T,4,.03))
    def test_missing_outcome_bounds_no_rerank(self):
        data={a:{'upbit':bars(),'binance':bars()} for a in ('BTC','ETH','SOL','XRP','ADA')}
        data['ETH']['binance'][T-STEP]=(100,104,104,10)
        data['ETH']['upbit'][T+LAG]=(100,110,100,10)
        del data['ETH']['upbit'][T+LAG+STEP]
        del data['ADA']['upbit'][T+LAG]
        m=evaluate(data,T,T+5*STEP)['1h_3pct']
        self.assertEqual(m['selected'],0)
        self.assertEqual(m['all_selected'],3)
        self.assertEqual(m['all_hits'],1)
        self.assertEqual(m['all_unknown'],1)
        self.assertEqual(m['all_precision_bounds'],[1/3,2/3])
        self.assertEqual(m['all_random_precision_bounds'],[.25,.5])
    def test_live_replay_same_rule(self):
        local=bars();foreign=bars()
        foreign[T-STEP]=(100,104,104,100)
        def live(b):
            return features([[k,v[2],1,v[3]] for k,v in b.items() if k<T],T)
        def row(l,f): return {'upbit':{'features':live(l)},'binance':{'features':live(f)}}
        result=benchmark_rankings({'BTC':row(local,local),'ETH':row(local,foreign)})
        l=feat(local,T);f=feat(foreign,T)
        expected=lead_scores(l[0],l[1],f[0],f[1],l[0],l[0])
        self.assertEqual(result['foreign'][0]['foreign_score'],expected[0])
        self.assertEqual(result['domestic'][0]['domestic_score'],expected[1])
        del foreign[T-10*STEP]
        self.assertIsNone(feat(foreign,T))
        self.assertEqual(benchmark_rankings({'BTC':row(local,local),'ETH':row(local,foreign)})['eligible_count'],0)
    def test_parse_identity(self):
        r={'market':'KRW-ETH','candle_date_time_utc':'2026-01-01T00:00:00','opening_price':100,
           'high_price':101,'trade_price':100,'candle_acc_trade_price':10}
        with self.assertRaises(ValueError): parse('upbit',[r],'KRW-BTC')
    def test_no_future_pagination(self):
        class Fake:
            def get(self,path_venue,path,params):
                return [[T*1000,'100','101','99','100','1',(T+STEP)*1000-1,'10']]
        with self.assertRaises(ValueError):history(Fake(),'binance','BTC',T-STEP,T)
if __name__=='__main__': unittest.main()
