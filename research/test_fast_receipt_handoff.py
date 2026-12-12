import copy
import unittest
from research.fast_receipt_handoff import validate,coverage_diagnostics
from research.domestic_fast import predict,MAX_LAG
from research.test_domestic_fast import fixture,T

class FastReceiptHandoff(unittest.TestCase):
    def test_fresh_replayed_alert(self):
        s=fixture();p=predict(s,T+50)
        rows=validate(s,p,T+55,T+60)
        self.assertEqual([r['market'] for r in rows],['KRW-NEW'])
        self.assertFalse(rows[0]['promotion_allowed'])
    def test_stale_and_future(self):
        s=fixture();p=predict(s,T+50)
        for pub,now in ((T+55,T+MAX_LAG+1),(T+70,T+60),(T+40,T+60)):
            with self.assertRaises(ValueError):validate(s,p,pub,now)
    def test_mutated_prediction(self):
        s=fixture();p=predict(s,T+50)
        p=copy.deepcopy(p);p['rows']['NEW']['features']['return_15m']=1
        with self.assertRaises(ValueError):validate(s,p,T+55,T+60)
    def test_partial_capture(self):
        s=fixture();s['records']['NEW']={'market':'KRW-NEW','status':'deadline'}
        s['calls']-=1
        p=predict(s,T+50)
        with self.assertRaises(ValueError):validate(s,p,T+55,T+60)
    def test_zero_alerts_not_missing(self):
        s=fixture()
        for row in s['records']['NEW']['raw']:
            row.update(opening_price=100,trade_price=100,high_price=102,low_price=99,
                       candle_acc_trade_volume=10,candle_acc_trade_price=1000)
        p=predict(s,T+50)
        self.assertEqual(validate(s,p,T+55,T+60),[])

    def test_coverage_distinguishes_response_and_readiness(self):
        p={'markets':306,'received_markets':306,'eligible':92,
           'data_states':{'ready':110,'insufficient':196}}
        c=coverage_diagnostics(p)
        self.assertEqual(c['response_fraction'],1)
        self.assertEqual(c['feature_ready_fraction'],110/306)
        self.assertEqual(c['eligible_fraction'],92/306)

    def test_coverage_rejects_impossible_counts(self):
        p={'markets':3,'received_markets':3,'eligible':2,
           'data_states':{'ready':1,'insufficient':2}}
        with self.assertRaises(ValueError):coverage_diagnostics(p)
