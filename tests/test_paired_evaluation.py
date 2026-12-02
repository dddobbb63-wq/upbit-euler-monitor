import unittest
from surge.paired_evaluation import compare,NAMES

def fixture():
    ranks={n:['A','B','C'] for n in NAMES}
    ranks['ensemble']=['A','D','E']
    selected={'A':'unknown','B':'positive','C':'negative','D':'positive','E':'unknown'}
    result={'artifact_id':1,'as_of':3600,'published_at':3700,'rankings':ranks,
            'outcomes':{m:{'status':s} for m,s in selected.items()}}
    audit={'artifact_id':1,'as_of':3600,'published_at':3700,
           'selected_outcomes':selected,'counts':{'positive':3,'negative':5,'unknown':4}}
    return {'mode':'authenticated_shadow_evaluation_research_only','results':[result],
            'miss_audit':{'cohorts':[audit],'mature_total':1}}

class PairedTests(unittest.TestCase):
    def test_bounds_and_shared_unknown_cancel(self):
        r=compare(fixture());m=r['models']['ensemble']
        self.assertEqual(m['precision_bounds'],[1/3,1])
        self.assertEqual(m['recall_bounds'],[1/5,3/5])
        self.assertEqual(m['paired_precision_delta_bounds'],[0,1/3])
        self.assertEqual(r['models']['baseline']['paired_precision_delta_bounds'],[0,0])
        self.assertEqual(m['known_missed_hits'],2)
        self.assertEqual(m['sample_gate'],'insufficient')
        self.assertFalse(m['promotion_allowed'])

    def test_label_disagreement_excluded(self):
        f=fixture();f['miss_audit']['cohorts'][0]['selected_outcomes']['D']='negative'
        r=compare(f)
        self.assertEqual(r['cohorts'],0)
        self.assertEqual(r['excluded'],{'audit_label_mismatch':1})

    def test_duplicate_and_provenance(self):
        f=fixture();f['results']*=2
        with self.assertRaises(ValueError):compare(f)
        f=fixture();f['miss_audit']['cohorts'][0]['published_at']+=1
        with self.assertRaises(ValueError):compare(f)

    def test_empty_not_zero_performance(self):
        f=fixture();f['results']=[];f['miss_audit']['cohorts']=[]
        self.assertEqual(compare(f)['models']['baseline']['precision_bounds'],[None,None])

if __name__=='__main__':unittest.main()
