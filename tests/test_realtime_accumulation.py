import unittest
from surge.realtime_accumulation import accumulation_windows,MINUTE

class AccumulationTests(unittest.TestCase):
    def fixture(self):
        # 45 complete elapsed minutes, including a covered inactive minute.
        states={i*MINUTE:'aggregate_match' for i in range(45)}
        usable={i*MINUTE:(100000,50000,2,1,10) for i in range(45)}
        for i in range(30,45):
            usable[i*MINUTE]=(400000,300000,3,2,10)
        states[31*MINUTE]='rest_no_trade';del usable[31*MINUTE]
        return states,usable,45*MINUTE
    def test_15m_positive_and_real_empty(self):
        s,u,t=self.fixture()
        a=accumulation_windows(s,u,t)['15']
        self.assertEqual(a['recent']['no_trade_minutes'],1)
        self.assertEqual(a['recent']['turnover_krw'],5600000)
        self.assertEqual(a['recent']['cvd_krw'],2800000)
        self.assertTrue(a['research_flag'])
    def test_unknown_not_zero(self):
        s,u,t=self.fixture();s[31*MINUTE]='missing_ws_trades'
        a=accumulation_windows(s,u,t)['15']
        self.assertEqual(a['status'],'unknown_window')
        self.assertFalse(a['research_flag'])
    def test_future_and_late_not_included(self):
        s,u,t=self.fixture();s[t]='aggregate_match';u[t]=(100000000,100000000,100,100,0)
        a=accumulation_windows(s,u,t)['15']
        self.assertEqual(a['recent']['turnover_krw'],5600000)
        s[44*MINUTE]='delayed_ws_trade'
        self.assertEqual(accumulation_windows(s,u,t)['15']['status'],'unknown_window')
    def test_zero_baseline_no_signal(self):
        s,u,t=self.fixture()
        for i in range(15,30):
            s[i*MINUTE]='rest_no_trade';del u[i*MINUTE]
        a=accumulation_windows(s,u,t)['15']
        self.assertIsNone(a['turnover_ratio'])
        self.assertFalse(a['research_flag'])
    def test_bad_matched_values(self):
        s,u,t=self.fixture();u[44*MINUTE]=(100,200,2,1,0)
        with self.assertRaises(ValueError):accumulation_windows(s,u,t)
    def test_widths(self):
        s,u,t=self.fixture()
        self.assertEqual(set(accumulation_windows(s,u,t)),{'1','3','5','15'})
if __name__=='__main__':unittest.main()
