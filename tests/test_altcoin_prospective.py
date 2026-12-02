import unittest
from unittest.mock import patch
from surge.altcoin_prospective import predict,validate,assess,HORIZON
from surge.altcoin_coverage import PROJECTS
from surge.cross_venue import Bar,BASE,STEP,iso

T=18000
def source():
    bars=[]
    for i in range(24):
        o=100 if i<21 else 100+(i-21)*.3
        c=o if i<21 else o+.3
        bars.append({'t':T-(24-i)*STEP,'o':o,'h':max(o,c)+.05,'l':min(o,c)-.05,
                     'c':c,'v':1 if i<21 else 3,'q':1e6 if i<21 else 3e6})
    record={'status':'ready','received_at_utc':iso(T+30),'observed_bars':24,'bars':bars}
    return {'mode':'altcoin_mapping_coverage_research_only','cutoff_utc':iso(T),
            'rows':{a:{v:record for v in BASE} if a=='UNI' else {} for a in PROJECTS}}

class ProspectiveTests(unittest.TestCase):
    def test_frozen_rank_and_receipt(self):
        s=source();p=predict(s,T+60)
        self.assertEqual(p['rankings']['domestic_all'],['UNI'])
        self.assertEqual(p['rankings']['fusion_common'],['UNI'])
        self.assertEqual(validate(s,p,{'published_at':T+80},T+100),T+80)
        with self.assertRaises(ValueError):validate(s,p,{'published_at':T+601},T+700)
        p['rankings']['domestic_all']=[]
        with self.assertRaises(ValueError):validate(s,p,{'published_at':T+80},T+100)
    def test_maturity_and_full_horizon(self):
        s=source();p=predict(s,T+60);pub=T+80
        def fetch(v,m,a,b):
            self.assertEqual(a,T+STEP)
            self.assertEqual(b,T+HORIZON)
            return {t:Bar(t,100,106,99,101,1,1e6) for t in range(a,b,STEP)}
        with patch('surge.altcoin_prospective.time.sleep'):
            with self.assertRaises(ValueError):assess(p,pub,pub+HORIZON-1,fetch)
            r=assess(p,pub,pub+HORIZON+60,fetch)
            self.assertEqual(r['groups']['domestic_all']['positive'],1)
            self.assertEqual(assess(p,pub,pub+HORIZON+60,lambda *a:{})['groups']['domestic_all']['unknown'],1)
    def test_no_candidates_and_missing_external(self):
        s=source();del s['rows']['UNI']['coinbase']
        p=predict(s,T+60)
        self.assertEqual(p['rankings']['domestic_all'],['UNI'])
        self.assertEqual(p['rankings']['fusion_common'],[])
        p=predict(s,T+601)
        self.assertEqual(p['status'],'stale')
        self.assertEqual(p['rankings']['domestic_all'],[])
if __name__=='__main__':unittest.main()
