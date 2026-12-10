import unittest
from surge.realtime_universe_joint import event_budget,verification_plan
from surge.realtime_universe_intent import predict
from surge.realtime_joint import combine
from surge.realtime_rotation import VENUES

M='KRW-A';N='KRW-B'
def fixture():
    t={'mode':'research_only','closed_end_ms':600000,'decision_at_ms':610000,
       'rows':[{'market':m,'windows':{}} for m in (M,N)]}
    c={'mode':'post_capture_research_only','source_decision_at_ms':610000,'reconciled_at_ms':611000,
       'closed_end_ms':600000,'unchecked_markets':[N],
       'rows':[{'market':M,'status':'checked','accumulation_research':{k:{'status':'aggregate_checked_research','research_flag':True} for k in ('1','3')}}]}
    b={'mode':'orderbook_research_only','termination':'duration_limit','decision_at_ms':610000,
       'rows':[{'market':m,'status':'unknown_or_stale'} for m in (M,N)]}
    j=combine(t,c,b,612000);obs={m:{'trade_events':0} for m in (M,N)}
    v=verification_plan(t,b,obs,1,0)
    r={'mode':'whole_universe_joint_research_v1','status':'diagnostic','trade':t,'checked':c,'book':b,'joint':j,
       'rows':j['rows'],'coverage':{'rows':obs},'verification_plan':v}
    return {'report':r,'external':{'cutoff':600,'rows':{M:{v:{'status':'unmapped'} for v in VENUES}}}}

class IntentTests(unittest.TestCase):
    def test_long_budget(self):
        self.assertEqual(event_budget(3000),1800000)
        self.assertEqual(event_budget(120),600000)
        with self.assertRaises(ValueError):event_budget(3001)
    def test_ready_unknown_and_stale(self):
        p=predict(fixture(),613)
        self.assertEqual(p['status'],'ready')
        self.assertTrue(p['rows'][M]['flow'])
        self.assertIsNone(p['rows'][N]['flow'])
        self.assertIsNone(p['rows'][M]['combined'])
        self.assertFalse(p['promotion_allowed'])
        self.assertEqual(predict(fixture(),781)['status'],'insufficient_or_stale')
    def test_tampering(self):
        s=fixture();s['report']['joint']['rows'][0]['baseline_flow_watch']=False
        with self.assertRaises(ValueError):predict(s,613)
    def test_wrong_external(self):
        s=fixture();s['external']['rows'][N]={}
        with self.assertRaises(ValueError):predict(s,613)
    def test_no_known_flow(self):
        s=fixture();r=s['report'];r['checked']['rows'][0]['accumulation_research']={}
        r['joint']=combine(r['trade'],r['checked'],r['book'],612000);r['rows']=r['joint']['rows']
        self.assertEqual(predict(s,613)['status'],'insufficient_or_stale')
if __name__=='__main__':unittest.main()
