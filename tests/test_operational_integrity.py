import unittest
from surge.operational_integrity import publication_integrity,performance
from surge.market import utc

T='2026-12-02T08:00:00+00:00'
A='2026-12-02T08:20:00+00:00'
NOW=utc(A).timestamp()+10

def fixture():
    rows=[{'market':'KRW-A','as_of_utc':T,'available_at_utc':A,
           'data_quality':{'h1':{'contiguous':3,'api_error':None}},
           'trade_flow':{'status':'verified'},'signal_eligible':True,'signal':True},
          {'market':'KRW-B','as_of_utc':T,'available_at_utc':A,
           'data_quality':{'h1':{'contiguous':0,'api_error':'error'}},
           'signal_eligible':False,'signal':False}]
    report={'as_of_utc':T,'available_at_utc':A,'market_observed_utc':A,
            'market_count':2,'fresh_h1_count':1,'eligible_count':1,'signal_count':1,
            'verified_trade_count':1,'signals':[dict(rows[0])],'top_eligible':[dict(rows[0])]}
    return report,rows

def model(p,n,u):
    return {'counts':{'positive':p,'negative':n,'unknown':u},'selected':p+n+u}
class IntegrityTests(unittest.TestCase):
    def test_consistency(self):
        r,rows=fixture()
        self.assertEqual(publication_integrity(r,rows,NOW)['status'],'consistent')
    def test_duplicate_and_mixed(self):
        r,rows=fixture();rows[1]['market']='KRW-A';rows[1]['available_at_utc']=T
        f=publication_integrity(r,rows,NOW)['findings']
        self.assertIn('invalid_or_duplicate_market',f)
        self.assertIn('mixed_publication_timestamps',f)
    def test_count_and_signal_mismatch(self):
        r,rows=fixture();r['signal_count']=0;r['signals']=[]
        f=publication_integrity(r,rows,NOW)['findings']
        self.assertIn('count_mismatch:signal_count',f)
        self.assertIn('signal_rows_mismatch',f)
    def test_ticker_error_and_future(self):
        r,rows=fixture();r['ticker_error']='failed'
        f=publication_integrity(r,rows,NOW-20)['findings']
        self.assertIn('ticker_collection_error',f)
        self.assertIn('invalid_market_observation_chronology',f)
    def test_insufficient_not_underperforming(self):
        s={'mature_days':2,'models':{'baseline':model(30,0,0),'candidate':model(0,30,0)}}
        self.assertEqual(performance(s)['models']['candidate']['relative_status'],'insufficient_evidence')
        s['mature_days']=10;s['models']['candidate']=model(0,30,30)
        self.assertEqual(performance(s)['models']['candidate']['relative_status'],'insufficient_evidence')
    def test_bounds_and_unknown(self):
        s={'mature_days':10,'models':{'baseline':model(30,70,0),'candidate':model(10,85,5),'tie':model(29,66,5)}}
        r=performance(s)
        self.assertEqual(r['models']['candidate']['relative_status'],'below_baseline_bounds')
        self.assertEqual(r['models']['tie']['relative_status'],'overlapping_bounds')
        self.assertFalse(r['promotion_allowed'])
    def test_forecast_rankings_recomputed(self):
        from surge.forecast import watch_lists, FORECAST_VERSION
        from surge.backtest import K
        r,rows=fixture()
        for i,row in enumerate(rows):
            row.update(score=50-i,price=100+i,forecast={'surge_4h':60-i})
        r['signals']=[dict(rows[0])]
        r['top_eligible']=[dict(rows[0])]
        r['schema_version']='2.1'
        r['forecast_watch']={'version':FORECAST_VERSION,'rankings':watch_lists(rows,K)}
        self.assertEqual(publication_integrity(r,rows,NOW)['status'],'consistent')
        r['forecast_watch']['rankings']['surge_4h'][0]['score']+=1
        self.assertIn('forecast_rankings_mismatch',publication_integrity(r,rows,NOW)['findings'])
        del r['forecast_watch']
        self.assertIn('invalid_report_schema',publication_integrity(r,rows,NOW)['findings'])

    def test_invalid_counts(self):
        with self.assertRaises(ValueError):performance({'mature_days':10,'models':{'baseline':model(-1,30,0)}})
if __name__=='__main__':unittest.main()
