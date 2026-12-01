import unittest
from types import SimpleNamespace
from surge.replay_quality import reasons,REQUIRED

class QualityTests(unittest.TestCase):
    def test_separates_quality_and_liquidity(self):
        views={f:SimpleNamespace(bars=[None]*41,quality={'unverified_intervals':0}) for f in REQUIRED}
        btc={f:SimpleNamespace(bars=[None]*41,quality={'unverified_intervals':0}) for f in REQUIRED}
        views['m15'].bars=[]
        btc['h1'].quality['unverified_intervals']=1
        r=reasons({'filters':{'liquidity':'low','chase':'pass','reliability':'insufficient'}},views,btc,[],[],False)
        self.assertEqual(r,['asset_short_contiguous_m15','btc_unverified_h1','liquidity_low','reliability_insufficient'])
    def test_primary_order_and_no_data(self):
        v={f:SimpleNamespace(bars=[],quality={'unverified_intervals':2}) for f in REQUIRED}
        r=reasons({'filters':{'liquidity':'insufficient','chase':'insufficient','reliability':'insufficient'}},v,v,[1],[2],True)
        self.assertEqual(r[:3],['no_required_candle_history','asset_aggregate_mismatch','btc_aggregate_mismatch'])
