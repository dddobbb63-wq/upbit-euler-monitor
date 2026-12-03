import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from flow_outcomes import grade, CandleBudget
from flow_ledger import decision
from test_flow_ledger import T, prediction


def entry(aid,pub,changed=True):
    snapshot={'raw':1}
    with patch('flow_ledger.assemble',return_value=prediction(T+1,changed)):
        m=decision(snapshot,T+1)
    return dict(snapshot=snapshot,decision=m,
                receipt=dict(artifact_id=aid,published_at=pub,sha256='sha256:'+'a'*64))


class GradeTest(unittest.TestCase):
    def test_pending_does_not_call_prices(self):
        v=entry(1,T+2)
        with patch('flow_ledger.assemble',return_value=prediction(T+1)):
            report=grade([v],T+14461,evaluator=lambda *a,**k:self.fail('Called before maturity'))
        self.assertEqual(report['rows'][0]['grade_status'],'pending')
        self.assertEqual(report['comparison']['cohorts'],0)
        self.assertEqual(report['candle_requests'],0)

    def test_earliest_receipt_and_unknown_separate_from_miss(self):
        v,w=entry(1,T+2),entry(2,T+3)
        def evaluator(p,pub,now,**kwargs):
            self.assertEqual(pub,T+2)
            self.assertEqual(set(p['rankings']['frozen_candidates']),{'KRW-A','KRW-B','KRW-C'})
            return {'outcomes':{
                'KRW-A':{'status':'negative','net_return':-.05},
                'KRW-B':{'status':'positive','net_return':.047},
                'KRW-C':{'status':'unknown','reason':'incomplete_path'}}}
        with patch('flow_ledger.assemble',return_value=prediction(T+1)):
            r=grade([w,v],T+15000,evaluator=evaluator)
        self.assertEqual(r['duplicate_receipts_ignored'],1)
        day=next(iter(r['days_kst'].values()))
        self.assertEqual([day[x] for x in ('hit','miss','unknown','different_picks')],[1,1,1,1])
        self.assertAlmostEqual(r['comparison']['net_return_delta_paired'],.097)
        self.assertFalse(r['promotion_allowed'])

    def test_restricted_venue_stops_further_calls(self):
        def fetch(*args):
            raise HTTPError('',429,None,None,None)
        b=CandleBudget(fetch)
        with self.assertRaises(HTTPError):
            b()
        with self.assertRaises(OSError):
            b()
        self.assertEqual(b.calls,1)
