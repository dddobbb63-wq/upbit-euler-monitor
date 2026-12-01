import json
import sqlite3
import unittest

from surge.walk_forward import (regime,scores,cohort_metrics,choose,evaluate,load,
                                VARIANTS,REGIMES,DAY,HOUR)
from surge.scoring import WEIGHTS

def row(score=50,penalty=0,ret=.02):
    return {'score':score,'risk_penalty':penalty,'signal_eligible':True,
            'components':{k:.5 for k in WEIGHTS},
            'research_features':{'frames':{'h1':{'return_1':ret},'h4':{'return_1':ret}},
                'quality':{'h1':{'contiguous':100},'h4':{'contiguous':100}}}}

def metrics(base=1,alternative=2,unknown=0):
    result={k:(base,unknown,3) for k in VARIANTS}
    result['compression']=(alternative,0,3)
    result['random']=(.5,0,3)
    return result

class WalkForwardTests(unittest.TestCase):
    def test_regimes(self):
        def universe(btc,alts):
            return [('KRW-BTC',row(ret=btc))]+[('KRW-A'+str(i),row(ret=r)) for i,r in enumerate(alts)]
        self.assertEqual(regime(universe(.02,[.01]*30)),'risk_on')
        self.assertEqual(regime(universe(-.02,[-.01]*30)),'risk_off')
        self.assertEqual(regime(universe(0,[.01,-.01]*15)),'quiet')
        self.assertEqual(regime(universe(.02,[-.01]*30)),'mixed')
        self.assertEqual(regime(universe(.02,[.01]*29)),'unknown')
        self.assertEqual(regime(universe(.02,[.01]*30)[1:]),'unknown')

    def test_weights_keep_risk_penalty_and_recorded_baseline(self):
        s=scores(row(score=43,penalty=5))
        self.assertEqual(s['baseline'],43)
        self.assertTrue(all(v==45 for k,v in s.items() if k!='baseline'))
        invalid=row()
        invalid['components']['volume']=None
        self.assertIsNone(scores(invalid))

    def test_unknown_labels_remain_in_denominator(self):
        rows=[('KRW-'+str(i),{k:10-i for k in VARIANTS},status)
              for i,status in enumerate(('unknown','positive','negative','positive'))]
        r=cohort_metrics(rows)
        self.assertEqual(r['baseline'],(1,1,3))
        self.assertEqual(r['random'],(1.5,.75,3))

    def test_selection_gates(self):
        good=[(d*DAY+h*HOUR,'risk_on',metrics()) for d in range(10) for h in range(10)]
        self.assertEqual(choose(good,'risk_on'),'compression')
        self.assertEqual(choose(good[:99],'risk_on'),'baseline')
        self.assertEqual(choose(good,'risk_off'),'baseline')
        unknown=[(t,r,metrics(unknown=1)) for t,r,_ in good]
        self.assertEqual(choose(unknown,'risk_on'),'baseline')

    def test_walk_forward_no_test_or_embargo_selection(self):
        training=[(d*DAY+h*HOUR,'risk_on',metrics()) for d in range(10,20) for h in range(10)]
        embargo=[(30*DAY-HOUR,'risk_on',metrics(3,0))]
        test=[(30*DAY,'risk_on',metrics(3,0))]
        result=evaluate(training+embargo+test,0,38*DAY)
        self.assertEqual(len(result['folds']),1)
        fold=result['folds'][0]
        self.assertEqual(fold['training_cohorts'],100)
        self.assertEqual(fold['policy']['risk_on'],'compression')
        self.assertEqual(fold['test_cohorts'],1)
        self.assertEqual(result['metrics']['adaptive']['hits'],0)
        self.assertEqual(result['metrics']['baseline']['hits'],3)

    def test_full_test_weeks_only(self):
        self.assertFalse(evaluate([],0,37*DAY)['folds'])
        result=evaluate([],0,45*DAY)
        self.assertEqual(len(result['folds']),2)
        self.assertEqual(result['folds'][0]['test_end'],result['folds'][1]['test_start'])
        self.assertIsNone(result['metrics']['baseline']['precision_bounds'])

    def test_load_matched_cohort_and_provenance(self):
        db=sqlite3.connect(':memory:')
        try:
            db.executescript('CREATE TABLE observations(as_of,market,published,available,reference,features); CREATE TABLE labels(market,as_of,target,status);')
            for i in range(4):
                db.execute('INSERT INTO observations VALUES (?,?,?,?,?,?)',(0,'KRW-'+str(i),60,30,'abc',json.dumps(row(60-i))))
            db.execute('INSERT INTO labels VALUES (?,?,?,?)',('KRW-0',0,'4h_5pct','positive'))
            got,excluded=load(db,'4h_5pct')
            self.assertEqual(got[0][1],'unknown')
            self.assertEqual(got[0][2]['baseline'],(1,2,3))
            db.execute("UPDATE observations SET reference='different' WHERE market='KRW-0'")
            with self.assertRaises(ValueError):load(db,'4h_5pct')
        finally:db.close()

if __name__=='__main__':unittest.main()
