import unittest
from datetime import datetime,timezone
from copy import deepcopy
from surge.spot_futures import fuse

T=1700006400
def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()

class SpotFuturesTests(unittest.TestCase):
    def inputs(self):
        bars=[[T-i*900,100,1,100] for i in range(97,0,-1)]
        spot={'schema_version':'cross-market-0.3','as_of_utc':iso(T),
              'available_at_utc':iso(T+60),'records':{'ETH':{'upbit':{'pair':'KRW-ETH','candles':bars}}}}
        oi={'status':'ok','timestamp_utc':iso(T),'open_interest_base':100,
            'oi_change_1h':.02,'oi_change_4h':.06,'oi_change_24h':None}
        funding={'status':'ok','settled_at_utc':iso(T-3600),'last_settled_rate':-.001,'last_interval_hours':8}
        binance={'schema_version':'futures-0.1','as_of_utc':iso(T),'available_at_utc':iso(T+90),
                 'records':{'ETH':{'symbol':'ETHUSDT','oi':oi,'funding':funding}}}
        okx={'venue':'okx','as_of_utc':iso(T),'available_at_utc':iso(T+90),
             'records':{'ETH':{'symbol':'ETH-USDT-SWAP','oi':deepcopy(oi),'funding':funding}}}
        history={'schema_version':'oi-history-0.1','source_available_utc':iso(T+90),
                 'records':{'ETH':{'status':'ok','symbol':'ETH-USDT-SWAP','timestamp_utc':iso(T),
                    'open_interest_base':100,'changes':{'4':{'change':.08,'reference_utc':iso(T-14400),
                     'reference_available_utc':iso(T-14300),'elapsed_seconds':14400}}}}}
        flow={'schema_version':'okx-flow-0.1','available_at_utc':iso(T+90),
              'records':{'ETH':{'status':'verified','start_utc':iso(T-60),'end_utc':iso(T),
                 'buy_contracts':7,'sell_contracts':3,'observed_contracts':10,'expected_contracts':10,
                 'cvd_contracts':4,'buy_contract_share':.7}}}
        liq={'schema_version':'okx-liquidation-sample-0.1','status':'sampled','subscription_acknowledged':True,
             'started_utc':iso(T),'ended_utc':iso(T+60),'observed_event_count':1,
             'events':[{'symbol':'ETH-USDT-SWAP','event_utc':iso(T+20),'received_utc':iso(T+21)}]}
        return {'spot':spot,'binance':binance,'alternatives':{'schema_version':'derivatives-0.1','venues':{'okx':okx}},
                'history':history,'flow':flow,'liquidation':liq}

    def test_join_and_units(self):
        result=fuse(self.inputs(),T+120)
        row=result['records']['ETH']
        self.assertEqual(result['status'],'research_only')
        self.assertEqual(row['derivatives']['binance']['oi']['change']['4'],.06)
        self.assertEqual(row['derivatives']['okx']['oi']['change']['4'],.08)
        self.assertTrue(row['flat_spot_and_oi_growth']['binance'])
        self.assertEqual(row['derivatives']['binance']['funding']['rate'],-.001)
        self.assertNotIn('score',row)

    def test_future_and_stale_sources(self):
        inputs=self.inputs()
        inputs['binance']['available_at_utc']=iso(T+121)
        self.assertIsNone(fuse(inputs,T+120)['records']['ETH']['derivatives']['binance'])
        self.assertEqual(fuse(inputs,T+3000)['status'],'insufficient_data')

    def test_future_oi(self):
        inputs=self.inputs()
        inputs['binance']['records']['ETH']['oi']['timestamp_utc']=iso(T+1)
        self.assertIsNone(fuse(inputs,T+120)['records']['ETH']['derivatives']['binance']['oi'])

    def test_history_identity_and_availability(self):
        inputs=self.inputs()
        inputs['history']['records']['ETH']['open_interest_base']=99
        row=fuse(inputs,T+120)['records']['ETH']
        self.assertIsNone(row['derivatives']['okx']['oi']['change']['4'])
        inputs=self.inputs()
        inputs['history']['records']['ETH']['changes']['4']['reference_available_utc']=iso(T+91)
        self.assertIsNone(fuse(inputs,T+120)['records']['ETH']['derivatives']['okx']['oi']['change']['4'])

    def test_flow_reconciliation(self):
        inputs=self.inputs()
        self.assertAlmostEqual(fuse(inputs,T+120)['records']['ETH']['okx_one_minute_flow']['cvd_contract_fraction'],.4)
        inputs['flow']['records']['ETH']['expected_contracts']=11
        self.assertIsNone(fuse(inputs,T+120)['records']['ETH']['okx_one_minute_flow'])

    def test_missing_liquidation_not_zero(self):
        result=fuse(self.inputs(),T+120)
        self.assertEqual(result['records']['ETH']['okx_sample_observed_events'],1)
        self.assertIsNone(result['records']['BTC']['okx_sample_observed_events'])
        self.assertEqual(result['liquidation_sample']['meaning'],'feed_sample_not_total')

    def test_bad_liquidation_count(self):
        inputs=self.inputs()
        inputs['liquidation']['observed_event_count']=2
        with self.assertRaises(ValueError):
            fuse(inputs,T+120)

    def test_missing_and_wrong_schema(self):
        self.assertEqual(fuse({},T+120)['status'],'insufficient_data')
        inputs=self.inputs()
        inputs['flow']['schema_version']='unknown'
        with self.assertRaises(ValueError):
            fuse(inputs,T+120)

if __name__=='__main__':
    unittest.main()
