import unittest
from surge.venue_fusion import overseas_bonus,rank_intents,report_ranks,BONUS_CAP
def obs(rvol=5,yes=True):
    return {'positive_confirmation':yes,'relative_base_volume':rvol}
def row(asset,score,bonus,hit):
    return {'asset':asset,'domestic':score,'bonus':bonus,'fusion':score+bonus if bonus is not None else None,
            'label':None if hit is None else {'positive':hit,'net_return':.04 if hit else -.01,'adverse_excursion':-.02}}
class FusionTests(unittest.TestCase):
    def test_cap_and_missing(self):
        self.assertEqual(overseas_bonus({'binance':obs(100),'coinbase':obs(100)}),BONUS_CAP)
        self.assertEqual(overseas_bonus({'binance':obs(100),'coinbase':obs(100,False)}),BONUS_CAP/2)
        self.assertIsNone(overseas_bonus({'binance':obs()}))
    def test_common_support(self):
        groups={0:[row('A',99,None,True),row('B',80,0,False),row('C',75,10,True)]}
        r=rank_intents(groups)
        self.assertEqual(r['all_domestic'][0]['asset'],'A')
        self.assertEqual(r['common_domestic'][0]['asset'],'B')
        self.assertEqual(r['common_fusion'][0]['asset'],'C')
        self.assertEqual(r['counts']['missing_external_candidates'],1)
        self.assertEqual(report_ranks(r,'label')['swap_comparison']['net_hit_delta_known'],1)
    def test_unknown_swap_bounds(self):
        r=rank_intents({0:[row('A',80,0,None),row('B',75,10,True)]})
        self.assertEqual(report_ranks(r,'label')['swap_comparison']['net_hit_delta_bounds'],[-1,1])
    def test_no_competition_no_improvement_claim(self):
        r=rank_intents({0:[row('A',80,10,True)],300:[row('B',70,0,False)]})
        self.assertEqual(len(r['swaps']),0)
        self.assertIsNone(report_ranks(r,'label')['swap_comparison']['mean_paired_net_return_delta'])
if __name__=='__main__':unittest.main()
