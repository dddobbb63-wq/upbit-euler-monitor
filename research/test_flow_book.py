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
        calls,out=self.fixture(lambda t:[{'market':MARKET,'timestamp':t if t<BASE*1000+60000 else (BASE*1000+60000)-1}])
        self.assertEqual(out['slots']['1']['rows'][0]['reasons'],['quote_before_target'])

    def test_retries_after_old_snapshot_at_publication_and_three_minutes(self):
        start=BASE*1000
        publication=start+1000
        third=start+180000
        def effect(t):
            return [{'market':MARKET,'timestamp':t-3000 if t in (publication,third) else t}]
        calls,out=self.fixture(effect)
        self.assertEqual(calls,[publication,publication+2000,start+60000,third,third+2000,start+300000])
        self.assertEqual(out['reference']['usable_observed_ms_by_market'][MARKET],publication+2000)
        self.assertEqual(out['slots']['3']['counts'],{'paper_pass':1})
        self.assertEqual(len(out['slots']['3']['attempts']),2)

    def test_retries_are_bounded_and_missing_reference_does_not_get_backfilled(self):
        start=BASE*1000
        calls,out=self.fixture(lambda t:[{'market':MARKET,'timestamp':start-1 if t<start+60000 else t}])
        self.assertEqual(len(calls),7)
        self.assertEqual(out['reference']['mid_price_by_market'],{})
        self.assertEqual(out['slots']['1']['rows'][0]['reasons'],['missing_publication_reference'])

    def test_future_quote_is_never_accepted(self):
        calls,out=self.fixture(lambda t:[{'market':MARKET,'timestamp':t+1}])
        self.assertEqual(len(calls),16)
        self.assertEqual(out['reference']['mid_price_by_market'],{})
        self.assertEqual(out['slots']['1']['rows'][0]['reasons'],['quote_after_observation'])

    def test_only_unresolved_markets_are_retried(self):
        from unittest.mock import Mock
        start=BASE*1000
        t=[start]
        def sleep(sec):
            t[0]+=round(sec*1000)
        def fetch(*a,markets,**k):
            return [{'market':m,'timestamp':t[0]-(1 if m==MARKET and t[0]==start else 0)}
                    for m in markets.split(',')]
        k='KRW-B'
        screen=SimpleNamespace(levels=lambda *a: ([(101,100)],[(99,100)]),
            screen=lambda *a: {'market':a[0],'status':'paper_pass','reasons':[]})
        getter=Mock(side_effect=fetch)
        m=dict(M,rankings=dict(M['rankings'],domestic_all=[k]))
        out=collect_book(m,RECEIPT,screen,clock=lambda:t[0],sleep=sleep,getter=getter)
        self.assertEqual(getter.call_args_list[1].kwargs['markets'],MARKET)
        self.assertEqual(out['reference']['usable_observed_ms_by_market'],{k:start,MARKET:start+2000})

    def test_response_completed_outside_slot_is_not_a_usable_book(self):
        start=BASE*1000
        now=[start]
        def sleep(sec):
            now[0]+=round(sec*1000)
        def fetch(*a,**k):
            if now[0]==start+60000:
                now[0]+=10001
            return [{'market':MARKET,'timestamp':now[0]}]
        screen=SimpleNamespace(levels=lambda *a: ([(101,100)],[(99,100)]),
            screen=lambda *a: {'market':a[0],'status':'paper_pass','reasons':[]})
        out=collect_book(M,RECEIPT,screen,clock=lambda:now[0],sleep=sleep,getter=fetch)
        self.assertEqual(out['slots']['1']['rows'][0]['reasons'],['missed_capture_window'])
        self.assertEqual(out['slots']['1']['raw_books'],{})
        self.assertEqual(out['slots']['3']['counts'],{'paper_pass':1})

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
