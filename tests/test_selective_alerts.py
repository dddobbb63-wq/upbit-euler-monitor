import unittest
from surge.selective_alerts import choose,compare,evaluate,thresholds
from surge.backtest import DAY,HOUR,REPLAY_DELAY,first_open_after

def row(t,m,y,ret):
    pub=t+REPLAY_DELAY
    e=first_open_after(pub)
    return (t,m,pub,50,{},y,e,e+900,ret)

class SelectiveAlertsTests(unittest.TestCase):
    def test_abstention_unknown_and_denominator(self):
        rows=[row(0,'A',1,.05),row(0,'B',None,None),row(0,'C',0,-.02),row(0,'D',1,.05)]
        m=evaluate(rows,[.9,.8,.7,.6],.8)
        self.assertEqual(m['alerts'],2)
        self.assertEqual(m['available_budget'],3)
        self.assertEqual(m['precision_bounds'],[.5,1.])
        self.assertEqual(m['episode_recall'],.5)
        self.assertEqual(evaluate(rows,[.9,.8,.7,.6],1.)['alerts'],0)
    def test_positive_return_gate_and_minimum_support(self):
        rows=[];scores=[]
        for d in range(10):
            for h in range(6):
                t=d*DAY+h*HOUR
                rows.extend([row(t,'A',1,.05),row(t,'B',0,-.08),row(t,'C',0,-.08)])
                scores.extend([.9,.2,.2])
        p=choose(rows,scores)['selected']
        self.assertEqual(p['threshold'],.9)
        self.assertEqual(p['alerts'],60)
        self.assertEqual(p['episode_recall'],1.)
        self.assertIsNone(choose(rows[:3],scores[:3])['selected'])
    def test_validation_does_not_choose_threshold(self):
        rows=[];scores=[]
        for d in range(10):
            for h in range(6):
                t=d*DAY+h*HOUR
                rows.extend([row(t,'A',1,.05),row(t,'B',0,-.08),row(t,'C',0,-.08)])
                scores.extend([.9,.2,.2])
        names=('lightgbm','xgboost','ensemble')
        s=dict.fromkeys(names,scores)
        v=dict.fromkeys(names,[0.]*len(scores))
        result=compare(rows,rows,s,v)
        for p in result['policies'].values():
            self.assertEqual(p['calibration']['selected']['threshold'],.9)
            self.assertEqual(p['validation']['alerts'],0)
    def test_reject_nonfinite_and_unsorted(self):
        with self.assertRaises(ValueError):thresholds([row(0,'A',1,.05)],[float('nan')])
        with self.assertRaises(ValueError):thresholds([row(HOUR,'A',1,.05),row(0,'A',1,.05)],[.1,.2])

if __name__=='__main__':unittest.main()
