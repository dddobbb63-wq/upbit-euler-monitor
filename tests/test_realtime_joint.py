import unittest
from surge.realtime_joint import combine

M='KRW-A';N='KRW-B';END=600000;DEC=END+10000;READY=DEC+3000;NOW=READY+1000
def fixture():
    tape={'mode':'research_only','closed_end_ms':END,'decision_at_ms':DEC,'rows':[{'market':M},{'market':N}]}
    checked={'mode':'post_capture_research_only','closed_end_ms':END,'source_decision_at_ms':DEC,
             'reconciled_at_ms':READY,'unchecked_markets':[N],
             'rows':[{'market':M,'status':'checked','accumulation_research':{
                  k:{'status':'aggregate_checked_research','research_flag':True} for k in ('1','3')}}]}
    book={'mode':'orderbook_research_only','termination':'duration_limit','decision_at_ms':DEC-1000,
          'rows':[{'market':M,'status':'observed_unreconciled','book_event_at_ms':DEC-2000,
                   'book_received_at_ms':DEC-1900,'wall_research':{
                   'status':'coincident_buy_supported','persistent_research_flag':True}}]}
    return tape,checked,book
class JointTests(unittest.TestCase):
    def test_joint_and_unchecked(self):
        r=combine(*fixture(),NOW)
        self.assertEqual(r['counts'],{'joint_research_watch':1,'flow_unknown':1})
        self.assertEqual(r['available_at_ms'],NOW)
        self.assertFalse(r['promotion_allowed'])
        self.assertIsNone(r['rows'][0]['flow_flags']['15'])
    def test_no_wall_not_joint(self):
        t,c,b=fixture();b['rows'][0]['wall_research']['persistent_research_flag']=False
        self.assertEqual(combine(t,c,b,NOW)['rows'][0]['status'],'flow_only_book_not_confirmed')
    def test_future_book_never_used(self):
        t,c,b=fixture();b['decision_at_ms']=DEC+1000;b['rows'][0]['book_received_at_ms']=DEC+500
        self.assertEqual(combine(t,c,b,NOW)['rows'][0]['status'],'flow_only_book_unknown')
    def test_missing_flow_is_unknown(self):
        t,c,b=fixture();del c['rows'][0]['accumulation_research']['3']
        self.assertEqual(combine(t,c,b,NOW)['rows'][0]['status'],'flow_unknown')
    def test_stale_and_disconnected(self):
        t,c,b=fixture();b['termination']='transport_ended'
        self.assertEqual(combine(t,c,b,NOW)['rows'][0]['status'],'flow_only_book_unknown')
        self.assertEqual(combine(t,c,b,NOW+120001)['rows'][0]['status'],'stale_source')
    def test_mismatched_receipt_and_duplicate(self):
        t,c,b=fixture();c['source_decision_at_ms']+=1
        with self.assertRaises(ValueError):combine(t,c,b,NOW)
        t,c,b=fixture();t['rows'].append(t['rows'][0])
        with self.assertRaises(ValueError):combine(t,c,b,NOW)
    def test_no_backdating(self):
        with self.assertRaises(ValueError):combine(*fixture(),READY-1)
    def test_flow_negative(self):
        t,c,b=fixture();c['rows'][0]['accumulation_research']['1']['research_flag']=False
        self.assertEqual(combine(t,c,b,NOW)['rows'][0]['status'],'flow_not_confirmed')
if __name__=='__main__':unittest.main()
