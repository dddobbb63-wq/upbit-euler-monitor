import unittest
from types import SimpleNamespace
from unittest.mock import patch
from surge.shadow_miss_audit import review
from surge.market import iso
class MissAuditTests(unittest.TestCase):
    def test_missed_and_unknown(self):
        pub=3600+120;entry=4500;end=18000
        report={'as_of':3600,'available_at':3610,'target':'4h_5pct','rankings':{'baseline':['KRW-A']},'predictions':[{'market':'KRW-A'}],'exclusions':{'KRW-B':'not_live_eligible'}}
        rows=[{'market':'KRW-'+m,'as_of_utc':iso(3600),'available_at_utc':iso(3610)} for m in 'ABC']
        class Archive:
            def bars(self,m,f,start,end):return [SimpleNamespace(t=t) for t in range(start,end,3600)]
            def ranges(self,m,f):return [(0,100000)]
        def labels(a,m,left,right):
            if m=='KRW-C':return {}
            return {t:SimpleNamespace(open=100,high=106 if m=='KRW-B' else 101,close=100) for t in range(left,right,900)}
        with patch('surge.shadow_miss_audit.archived_label_bars',side_effect=labels):
            out=review(Archive(),report,{'published_at':pub,'artifact_id':1},rows,21600)
        self.assertEqual(out['missed_by_all'],1)
        self.assertEqual(out['failure_stages']['excluded_before_ranking'],{'positive':1,'unknown':1})
        self.assertEqual(out['failure_stages']['selected_by_any'],{'negative':1})
        self.assertEqual(out['exclusion_outcomes']['not_live_eligible'],{'positive':1})
        self.assertEqual(out['counts']['unknown'],1)
        self.assertEqual(out['actual_hits'][0]['exclusion'],'not_live_eligible')
        self.assertIsNone(review(Archive(),report,{'published_at':pub,'artifact_id':1},rows,7200))
