import unittest
from surge.dual_return import dual_metrics,choose
from surge.backtest import DAY,HOUR,REPLAY_DELAY,first_open_after

def row(t,m,y,ret):
    pub=t+REPLAY_DELAY
    e=first_open_after(pub)
    return (t,m,pub,50,{},y,e,e+900,ret)

class DualReturnTests(unittest.TestCase):
    def test_no_lower_rank_substitution(self):
        rows=[row(0,m,1,.05) for m in 'ABCD']
        m=dual_metrics(rows,[.9,.8,.7,.6],[-.1,-.1,.02,.05],0.,0.)
        self.assertEqual(m['alerts'],1)
        self.assertEqual(m['hits'],1)
        self.assertEqual(m['available_budget'],3)
        self.assertEqual(m['episode_recall'],.25)
    def test_unknown_remains_in_denominator(self):
        rows=[row(0,'A',1,.05),row(0,'B',None,None),row(0,'C',0,-.02)]
        m=dual_metrics(rows,[.9,.8,.7],[.02,.01,-.1],0.,0.)
        self.assertEqual(m['precision_bounds'],[.5,1.])
        self.assertEqual(m['mean_known_target_net_return'],.05)
    def test_requires_nontrivial_abstention_and_support(self):
        rows=[];scores=[];returns=[]
        for d in range(10):
            for h in range(6):
                t=d*DAY+h*HOUR
                rows.extend([row(t,'A',1,.05),row(t,'B',0,-.08),row(t,'C',0,-.08)])
                scores.extend([.9,.2,.2]);returns.extend([.02,-.01,-.01])
        p=choose(rows,scores,returns)['selected']
        self.assertIsNotNone(p)
        self.assertEqual(p['alerts'],60)
        self.assertEqual(p['episode_recall'],1.)
        self.assertIsNone(choose(rows[:3],scores[:3],returns[:3])['selected'])
    def test_invalid_scores(self):
        rows=[row(0,'A',1,.05)]
        for scores,returns in [([1.1],[.02]),([.5],[float('nan')]),([.5],[])]:
            with self.assertRaises(ValueError):dual_metrics(rows,scores,returns,0.,0.)

if __name__=='__main__':unittest.main()
