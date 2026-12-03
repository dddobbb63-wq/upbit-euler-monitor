import unittest
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

from flow_book import collect_book,current_receipt

BASE=1800000000
MARKET='KRW-A'
M={'status':'same_pick','rankings':{'domestic_all':[MARKET],'domestic_common':[MARKET],'flow_common':[MARKET]},
   'prediction_sha256':'p','cutoff':BASE-300}
RECEIPT={'published_at':BASE,'artifact_id':1,'sha256':'sha256:'+'a'*64}

class BookTest(unittest.TestCase):
    def fixture(self, effect=None):
        now=[BASE*1000+1000];calls=[]
        def clock():return now[0]
        def sleep(s): now[0]+=round(s*1000)
        def fetch(*a,**k):
            t=clock();calls.append(t)
            return effect(t) if effect else [{'market':MARKET,'timestamp':t}]
        screen=SimpleNamespace(levels=lambda q,m,t:([(101,100)],[(99,100)]),
          screen=lambda m,q,t,p:{'market':m,'status':'paper_pass','reasons':[]})
        return calls,collect_book(M,RECEIPT,screen,clock=clock,sleep=sleep,getter=fetch)

    def test_distinct_snapshots_timed_from_github_receipt(self):
        calls,out=self.fixture()
        self.assertEqual(calls[1:],[BASE*1000+d*60000 for d in (1,3,5)])
        self.assertEqual(out['requests'],4)
        self.assertEqual(out['slots']['3']['rows'][0]['status'],'paper_pass')
        self.assertFalse(out['actual_fill_confirmed'])
        self.assertFalse(out['live_alert_allowed'])

    def test_earlier_quote_cannot_substitute_for_target(self):
        calls,out=self.fixture(lambda t:[{'market':MARKET,'timestamp':t if t<BASE*1000+60000 else t-1}])
        self.assertEqual(out['slots']['1']['rows'][0]['reasons'],['quote_before_target'])

    def test_max_budget_and_venue_restriction(self):
        def rejected(t):
            raise HTTPError('',429,'rate limit',None,None)
        calls,out=self.fixture(rejected)
        self.assertEqual(len(calls),1)
        self.assertEqual(out['venue_halted'],429)
        self.assertEqual(out['slots']['5']['rows'][0]['reasons'],['venue_halted'])

    def test_source_rejects_pr_or_wrong_first_artifact(self):
        run={'id':7,'run_attempt':1,'event':'pull_request',
             'path':'.github/workflows/flow-decision-ledger.yml','head_branch':'main',
             'repository':{'id':1},'head_repository':{'id':1}}
        repo={'id':1,'default_branch':'main'}
        with patch('flow_book.api',side_effect=[run,repo]):
            with self.assertRaisesRegex(ValueError,'source run'):
                current_receipt('owner/repo',7,9)
        with patch('flow_book.api',side_effect=[dict(run,event='schedule'),repo,
                  {'artifacts':[{'name':'flow-decision-7-1','expired':False,'id':4}]}]):
            with self.assertRaisesRegex(ValueError,'original decision'):
                current_receipt('owner/repo',7,9)
