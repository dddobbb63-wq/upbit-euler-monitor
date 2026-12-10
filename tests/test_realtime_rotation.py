import unittest
from surge.realtime_rotation import plan,predict,metrics,MODE

class RotationTests(unittest.TestCase):
    def test_all_shards_and_repeat(self):
        u=['KRW-X'+str(i) for i in range(304)]
        p=plan(u,0);seen=[]
        for i in range(p['shard_count']):seen+=plan(u,i)['selected']
        self.assertEqual(sorted(seen),sorted(u))
        self.assertEqual(len(seen),len(set(seen)))
        self.assertEqual(plan(u,p['shard_count'])['selected'],p['selected'])
    def test_inventory_rejects_duplicates(self):
        with self.assertRaises(ValueError):plan(['KRW-X','KRW-X'],0)
    def fixture(self):
        p=plan(['KRW-X'+str(i) for i in range(13)],0)
        j={'mode':'aligned_accumulation_book_research_v1','closed_end_ms':600000,'available_at_ms':610000,
           'rows':[{'market':m,'status':'joint_research_watch','baseline_flow_watch':True,'wall_flag':True,'joint_research_watch':True} for m in p['selected']]}
        e={'cutoff':600,'calls':0,'rows':{m:{v:{'status':'unmapped'} for v in ('bithumb','binance','coinbase')} for m in p['selected']}}
        return {'plan':p,'joint':j,'external':e}
    def test_unknown_unsampled_and_unmapped(self):
        s=self.fixture();p=predict(s,620)
        self.assertEqual(p['mode'],MODE)
        self.assertEqual(sum(r['joint'] is True for r in p['rows'].values()),12)
        self.assertEqual(sum(r['status']=='not_sampled' for r in p['rows'].values()),1)
        self.assertTrue(all(r['combined'] is None for r in p['rows'].values()))
    def test_stale_no_selection(self):
        p=predict(self.fixture(),781)
        self.assertEqual(p['status'],'stale')
        self.assertTrue(all(r['flow'] is None for r in p['rows'].values()))
    def test_misses_and_bounds(self):
        p=predict(self.fixture(),620);u={m:{'status':'unknown'} for m in p['rows']}
        m=next(m for m,r in p['rows'].items() if r['joint'] is True);u[m]={'status':'positive','exit':1000}
        n=next(m for m,r in p['rows'].items() if r['status']=='not_sampled');u[n]={'status':'positive','exit':1000}
        r=metrics(p,u,650)
        self.assertEqual(r['groups']['joint']['known_missed'],1)
        self.assertEqual(r['miss_attribution'][n],'not_sampled')
        self.assertEqual(r['groups']['joint']['hit_latency_seconds'],[350])
        self.assertFalse(r['promotion_allowed'])
    def test_wrong_shard(self):
        s=self.fixture();s['joint']['rows'].pop()
        with self.assertRaises(ValueError):predict(s,620)
if __name__=='__main__':unittest.main()
