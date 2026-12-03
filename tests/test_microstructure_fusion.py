import unittest
from unittest.mock import patch
from surge.microstructure_fusion import strength,pool,assemble,validate,verify_trades
from surge.microstructure_research import trade_metrics
from surge.cross_venue import iso,Bar
from dataclasses import asdict

def metrics(accel=2.,prior_buy=2e6,share=.7,count=8):
    return {'3':{'recent':{'count':count,'buy_share':share},'prior':{'count':8,'buy_krw':prior_buy},
                 'buy_acceleration':accel},
            '5':{'recent':{'buy_share':.6,'cvd_krw':2e6}}}

def pred():
    return {'status':'ready','cutoff':18000,'generated_at':18030,
            'rows':[{'asset':'KRW-A','score':62.,'accepted':{'close_040':True}},
                    {'asset':'KRW-B','score':60.,'accepted':{'close_040':True}},
                    {'asset':'KRW-C','score':50.,'accepted':{'close_040':True}}]}

def tick(seq,t,p,v,side):
    return {'market':'KRW-A','sequential_id':seq,'timestamp':t*1000,
            'trade_price':p,'trade_volume':v,'ask_bid':side}

def candle(b):
    return {'market':'KRW-A','candle_date_time_utc':iso(b.t),'opening_price':b.o,
            'high_price':b.h,'low_price':b.l,'trade_price':b.c,
            'candle_acc_trade_volume':b.v,'candle_acc_trade_price':b.q}

class FusionTests(unittest.TestCase):
    def test_flow_strength_bounded_and_unknown(self):
        self.assertEqual(strength(metrics(100)),10.)
        self.assertEqual(strength(metrics(1.)),0.)
        self.assertIsNone(strength(metrics(prior_buy=1)))
        self.assertIsNone(strength(metrics(count=1)))
        self.assertEqual(strength(metrics(share=.4)),0.)
    def test_reproduce_raw_trades_and_reject_changed_parent(self):
        b1=Bar(17400,100,100,100,100,2,200)
        b2=Bar(17700,100,100,100,100,2,200)
        pages=[[tick(4,17990,100,1,'BID'),tick(3,17710,100,1,'ASK'),
                tick(2,17690,100,1,'BID'),tick(1,17410,100,1,'ASK')]]
        from surge.microstructure_research import normalize_ticks
        rows,_=normalize_ticks(pages,'KRW-A',17400,18000,18010)
        r={'status':'verified','cutoff_utc':iso(18000),'received_at_utc':iso(18010),
           'candles':[candle(b2),candle(b1)],'pages':pages,'observed_trades':4,
           'metrics':trade_metrics(rows,18000)}
        source={'bars':[asdict(b1),asdict(b2)]}
        self.assertEqual(verify_trades(r,'KRW-A',18000,18020,source),('insufficient_flow_baseline',None))
        source['bars'][0]['q']=999
        with self.assertRaises(ValueError):verify_trades(r,'KRW-A',18000,18020,source)
        source['bars'][0]['q']=200
        r['metrics']['3']['recent']['count']=999
        with self.assertRaises(ValueError):verify_trades(r,'KRW-A',18000,18020,source)
    def test_same_support_and_receipt(self):
        p=pred()
        source={'rows':{a:{} for a in pool(p)}}
        s={'market':source,'domestic_prediction':p,
           'micro':{a:{'trades':{},'book':{}} for a in pool(p)}}
        def flow(r,m,*a):return {'KRW-A':('observed',0.),'KRW-B':('observed',10.),
                                'KRW-C':('insufficient',None)}[m]
        with patch('surge.microstructure_fusion.market_prediction',return_value=p),patch('surge.microstructure_fusion.verify_trades',side_effect=flow):
            r=assemble(s,18060)
            self.assertEqual(r['rankings'],{'domestic_all':['KRW-A'],'domestic_common':['KRW-A'],'flow_common':['KRW-B']})
            self.assertTrue(r['competitive'])
            self.assertTrue(r['rank_changed'])
            self.assertEqual(validate(s,r,{'published_at':18080},18100),18080)
            with self.assertRaises(ValueError):validate(s,r,{'published_at':18601},18700)
            r['rankings']['flow_common']=['KRW-C']
            with self.assertRaises(ValueError):validate(s,r,{'published_at':18080},18100)
    def test_partial_source_never_selects(self):
        p=pred();p['status']='partial'
        self.assertEqual(pool(p),[])
if __name__=='__main__':unittest.main()
