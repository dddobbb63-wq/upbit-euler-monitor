from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.error import HTTPError

from flow_ledger import digest
from flow_paper_pilot import save
from flow_pilot_recall import classify, grade, load_cohorts, window
from surge.cross_venue import Bar

NOW=1800000000
M='KRW-A'
B='KRW-B'
C='KRW-C'
D='KRW-D'
E='KRW-E'
F='KRW-F'


def path(start,end,hit=False,gap=False):
    return {t:Bar(t,100,106 if hit and t==start+300 else 103,99,100,1,100)
            for t in range(start,end,300) if not (gap and t==start+600)}


def cohort(cut=NOW, selected=(M,), available=True):
    rows={M:'candidate',B:'trigger_not_met',C:'missing_completed_bars',
          D:'candidate',E:'low_turnover',F:'candidate'}
    return {'cutoff':cut,'pub':cut+4,'rows':rows,'watch':list(rows),'selected':list(selected),
            'decision_available':available,'sha256':'local-fixture'}


class RecallTest(unittest.TestCase):
    def test_report_distinguishes_selected_missed_unscorable_and_unknown(self):
        a=cohort()
        def fetch(venue,m,start,end):
            return path(start,end,hit=m in {M,B,C,D},gap=m==E)
        r=grade([a],NOW+15000,fetch)
        self.assertEqual(r['counts'],{'known_hit_unscorable':1,'missed_hit':2,'selected_hit':1,
                                      'unknown_outcome':1,'unselected_no_hit':1})
        self.assertEqual(r['miss_reasons'],{'ranked_out':1,'trigger_not_met':1})
        self.assertAlmostEqual(r['scorable_watchlist_recall'],1/3)
        self.assertEqual(r['scorable_watchlist_precision'],1)
        self.assertIsNone(r['marketwide_recall'])
        self.assertFalse(r['promotion_allowed'])

    def test_no_alert_still_measures_missed_opportunity(self):
        a=cohort(selected=())
        r=grade([a],NOW+15000,lambda venue,m,s,e:path(s,e,hit=m==B))
        self.assertEqual(r['counts']['missed_hit'],1)
        self.assertEqual(r['scorable_watchlist_recall'],0)
        self.assertIsNone(r['scorable_watchlist_precision'])

    def test_absent_opportunity_is_not_perfect_recall(self):
        a=cohort(selected=())
        self.assertIsNone(grade([a],NOW+15000,lambda *args:path(*args[2:]))['scorable_watchlist_recall'])

    def test_no_partial_or_pre_publication_prices(self):
        s,e=window(NOW+4)
        d=path(s,e)
        for t in (NOW,e):
            d[t]=Bar(t,100,900,99,100,1,100)
        self.assertEqual(classify(d,NOW+4)['event'],'no_hit')
        del d[s]
        self.assertEqual(classify(d,NOW+4)['event'],'unknown')

    def test_window_and_rate_budget(self):
        calls=[]
        a,b=cohort(),cohort(NOW+300)
        def get(v,m,s,e):
            calls.append((m,s,e))
            raise HTTPError('',429,'limit',None,None)
        with self.assertRaisesRegex(ValueError,'not matured'):
            grade([a,b],NOW+14000,get)
        self.assertEqual(calls,[])
        r=grade([a,b],NOW+15000,get)
        self.assertEqual(len(calls),1)
        self.assertEqual(r['venue_halted'],429)
        self.assertEqual(r['counts'],{'unknown_outcome':12})

    def test_aggregates_duplicate_asset_fetches(self):
        seen=[]
        def get(v,m,s,e):
            seen.append(m)
            return path(s,e,True)
        r=grade([cohort(),cohort(NOW+300)],NOW+15000,get)
        self.assertEqual(len(seen),6)
        self.assertEqual(r['market_cutoff_observations'],12)
        self.assertEqual(r['distinct_markets_with_known_hit'],6)

    def test_late_record_is_not_a_miss(self):
        a=cohort(selected=(),available=False)
        r=grade([a],NOW+15000,lambda v,m,s,e:path(s,e,hit=True))
        self.assertEqual(r['counts'],{'known_hit_unscorable':6})
        self.assertIsNone(r['scorable_watchlist_recall'])

    def test_load_verified_frozen_and_reject_tamper(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/str(NOW)
            folder.mkdir()
            candles={M:[]}
            intent={'mode':'five_minute_paper_pilot_v1','cutoff':NOW,'generated_at':NOW+3,
                    'status':'recorded','selected':[],
                    'watch':[{'market':M}],'rows':[{'market':M,'status':'trigger_not_met'}],
                    'candles_sha256':digest(candles)}
            save(folder/'decision.json',intent)
            save(folder/'candles.json',candles)
            save(folder/'receipt.json',{'source':'local_pre_outcome_fsync','published_at':NOW+4,'sha256':digest(intent)})
            self.assertEqual(load_cohorts(root)[0]['watch'],[M])
            (folder/'candles.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'Untrusted'):
                load_cohorts(root)
