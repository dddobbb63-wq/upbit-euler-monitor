import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.aligned_okx_history import oi_history,perp_bars,returns,Client,data,STEP
T=36000
def oi(t,v):return [str(t*1000),'100',str(v),'10000']
def candle(t,confirm='1'):
    return [str(t*1000),'100','102','99','101','10','10','1000',confirm]
class AlignedOI(unittest.TestCase):
    def test_exact_base_changes_and_no_future(self):
        r=oi_history([oi(T+STEP,900),oi(T,120),oi(T-3600,100),oi(T-14400,80)],T)
        self.assertAlmostEqual(r['changes']['1'],.2)
        self.assertAlmostEqual(r['changes']['4'],.5)
        self.assertEqual(r['later_rows_excluded'],1)
    def test_missing_endpoint_no_interpolation(self):
        self.assertIsNone(oi_history([oi(T-STEP,100),oi(T-3600,80)],T)['changes']['1'])
        self.assertIsNone(oi_history([oi(T,100),oi(T-3600-STEP,80)],T)['changes']['1'])
    def test_bad_values_and_duplicate(self):
        for rows in ([oi(T,0)],[oi(T,'nan')],[oi(T,100),oi(T,100)]):
            with self.assertRaises(ValueError):oi_history(rows,T)
    def test_closed_contiguous_bars(self):
        bars=perp_bars([candle(t) for t in range(T-14400,T,STEP)]+[candle(T)],T)
        self.assertEqual(len(bars),48)
        self.assertAlmostEqual(returns(bars,T)['4'],.01)
        del bars[T-STEP]
        self.assertIsNone(returns(bars,T)['1'])
        self.assertEqual(perp_bars([candle(T-STEP,'0')],T),{})
    def test_request_identity_and_chronology(self):
        r={'venue':'okx','path':'/test','params':{},'status':'received','received_at':T+1,'raw':{'code':'0','data':[]}}
        self.assertEqual(data(r,'okx','/test',{},T,T+2),[])
        with self.assertRaises(ValueError):data(r,'okx','/wrong',{},T,T+2)
        with self.assertRaises(ValueError):data(r,'okx','/test',{},T,T)
    def test_restriction_halts_venue_only(self):
        def request(v,p,args):
            if v=='okx':raise HTTPError('https://example.com',429,'limit',{},None)
            return []
        c=Client(request,lambda:T+1)
        with patch('research.aligned_okx_history.time.sleep'):
            self.assertEqual(c.get('okx','/test',{},T)['status'],'http_error')
            self.assertEqual(c.get('okx','/test',{},T)['status'],'venue_halted')
            self.assertEqual(c.get('upbit','/test',{},T)['status'],'received')
        self.assertEqual(c.calls,2)
if __name__=='__main__':unittest.main()
