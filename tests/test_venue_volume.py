import unittest
from surge.cross_venue import Bar,STEP
from surge.venue_volume import anomaly,filter_states,summarize,evaluate,FILTERS,VENUES
from surge.second_leg_replay import HORIZON

def series():
    return {i*STEP:Bar(i*STEP,100,102,99,101,1 if i<21 else 3,None) for i in range(24)}
def label(hit):
    return {'positive':hit,'net_return':.04 if hit else -.01,'adverse_excursion':-.01}

class VolumeTests(unittest.TestCase):
    def test_causal_anomaly(self):
        bars=series();end=24*STEP
        f=anomaly(bars,end)
        self.assertEqual(f['relative_base_volume'],3)
        self.assertTrue(f['positive_confirmation'])
        bars[end]=Bar(end,100,200,90,150,10000,None)
        self.assertEqual(anomaly(bars,end),f)
        del bars[0]
        self.assertIsNone(anomaly(bars,end))
    def test_downside_volume_is_not_confirmation(self):
        bars=series();bars[23*STEP]=Bar(23*STEP,100,102,98,99,3,None)
        f=anomaly(bars,24*STEP)
        self.assertTrue(f['volume_anomaly'])
        self.assertFalse(f['positive_confirmation'])
    def test_missing_venue(self):
        states=filter_states({'binance':{'positive_confirmation':True},'coinbase':None})
        self.assertIsNone(states['overseas_any'])
        self.assertIsNone(states['overseas_both'])
        self.assertTrue(states['binance'])
    def test_paired_counts_and_missing_labels(self):
        rows=[{'states':dict.fromkeys(FILTERS,s),'label':l} for s,l in
              [(True,label(True)),(True,None),(False,label(False)),(None,label(True))]]
        x=summarize(rows)['filters']['binance']
        self.assertEqual(x['common_support']['opportunities'],3)
        self.assertEqual(x['retained']['unknown'],1)
        self.assertEqual(x['external_unknown']['positive'],1)
        self.assertEqual(x['known_hits_retained_fraction'],1)
        self.assertEqual(x['known_misses_removed_fraction'],1)
        self.assertAlmostEqual(x['precision_delta_known'],.5)
    def test_empty_feeds(self):
        r=evaluate({'BTC':{}},0,7*86400)
        for x in r['splits'].values():
            self.assertEqual(x['primary_4h_5pct']['baseline_all']['opportunities'],0)
            self.assertEqual(x['external_activity']['binance']['unknown'],x['coverage']['decision_slots'])
            self.assertIsNone(x['primary_4h_5pct']['filters']['binance']['precision_delta_known'])
if __name__=='__main__':unittest.main()
