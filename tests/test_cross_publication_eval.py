import json
import tempfile
import unittest
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path

from surge.cross_publication_eval import read_bundle,rankings,score_cohort,evaluate,stamp
from surge.cross_market import ASSETS,VENUES,STEP,pair

T=1700006400
def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()

class PublicationTests(unittest.TestCase):
    def bundle(self,path,**overrides):
        report={'schema_version':'cross-market-0.3','as_of_utc':iso(T),
                'available_at_utc':iso(T+30)}
        raw=json.dumps(report).encode()
        receipt={'report_sha256':sha256(raw).hexdigest(),'status':'research_only',
                 'scope':'branch-main','event':'schedule','artifact_id':'123','run_id':'456',
                 'as_of_utc':iso(T),'available_at_utc':iso(T+30),
                 'publication_confirmed_utc':iso(T+60),'cutoff_to_publication_seconds':60}
        receipt.update(overrides)
        (path/'cross_latest.json').write_bytes(raw)
        (path/'publication_receipt.json').write_text(json.dumps(receipt))

    def test_receipt_and_chronology(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)
            self.bundle(p)
            self.assertEqual(read_bundle(p)[:2],(T,T+60))
            for changes in ({'scope':'pr-1'},{'event':'pull_request'},{'scope':None},
                            {'publication_confirmed_utc':iso(T+10)},
                            {'available_at_utc':iso(T+20)},
                            {'report_sha256':'bad'}):
                self.bundle(p,**changes)
                with self.assertRaises(ValueError):
                    read_bundle(p)

    def test_timestamp_timezone_required(self):
        with self.assertRaises(ValueError):
            stamp('2023-01-01T00:00:00')

    def test_matched_unknown_does_not_rerank(self):
        rows=[('KRW-A',5,1),('KRW-B',4,2),('KRW-C',3,3),('KRW-D',2,4)]
        stats=score_cohort(rows,{'KRW-A':None,'KRW-B':1,'KRW-C':0,'KRW-D':1})
        self.assertEqual(stats['cross'],{'hits':1,'unknown':1})
        self.assertEqual(stats['domestic'],{'hits':2,'unknown':0})
        self.assertEqual(stats['random'],{'hits':1.5,'unknown':.75})
        with self.assertRaises(ValueError):
            score_cohort(rows,{'KRW-A':1})

    def test_insufficient_cohort(self):
        self.assertIsNone(score_cohort([('KRW-A',1,1)],{'KRW-A':1}))

    def report(self):
        records={}
        for a in ASSETS:
            records[a]={}
            for v in VENUES:
                bars=[[T-i*STEP,100,1,100] for i in range(97,0,-1)]
                if a=='ETH' and v=='binance':
                    bars[-1][1]=104
                records[a][v]={'pair':pair(v,a),'candles':bars}
        return {'records':records}

    def test_per_venue_rankings_and_exclusions(self):
        report=self.report()
        result=rankings(report,T)
        self.assertEqual(set(result),{'bithumb','binance','coinbase'})
        scores={m:s for m,s,_ in result['binance']}
        self.assertAlmostEqual(scores['KRW-ETH'],.04)
        self.assertNotIn('KRW-EUL',scores)
        self.assertNotIn('KRW-BTC',scores)
        self.assertEqual(dict((m,s) for m,s,_ in result['coinbase'])['KRW-ETH'],0)

    def test_missing_venue_not_imputed(self):
        report=self.report()
        report['records']['BTC']['coinbase']['candles']=[]
        self.assertEqual(rankings(report,T)['coinbase'],[])

    def test_invalid_pair_and_future_candle(self):
        report=self.report()
        report['records']['ETH']['binance']['pair']='WRONG'
        with self.assertRaises(ValueError):
            rankings(report,T)
        report=self.report()
        report['records']['ETH']['binance']['candles'][-1][0]=T
        with self.assertRaises(ValueError):
            rankings(report,T)

    def test_empty_is_explicit(self):
        metrics,n=evaluate([],None,T)
        self.assertEqual(n,0)
        self.assertIsNone(metrics['binance']['4h_5pct']['cross']['precision_bounds'])

if __name__=='__main__':
    unittest.main()
