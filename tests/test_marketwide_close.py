import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from surge.marketwide_close import eligibility,collect,predict,validate,SOURCE
from surge.cross_venue import iso
T=18000

def listing(m,warning=False):
    return {'market':m,'market_event':{'warning':warning,'caution':{}}}

def fixture():
    bars=[]
    for i in range(24):
        o=100 if i<21 else 100+(i-21)*.3
        c=o if i<21 else o+.3
        bars.append({'t':T-(24-i)*300,'o':o,'h':max(o,c)+.05,'l':min(o,c)-.05,
                     'c':c,'v':1 if i<21 else 3,'q':1e6 if i<21 else 3e6})
    return {'mode':SOURCE,'cutoff':T,'listing_received_at':T+10,
            'listing':{'KRW-TEST':listing('KRW-TEST'),'KRW-BTC':listing('KRW-BTC')},
            'rows':{'KRW-TEST':{'status':'ready','received_at_utc':iso(T+30),
                                 'observed_bars':24,'bars':bars}}}

class MarketwideTests(unittest.TestCase):
    def test_eligibility(self):
        self.assertEqual(eligibility(listing('KRW-TEST')),'eligible')
        self.assertEqual(eligibility(listing('KRW-TEST',True)),'market_caution')
        self.assertEqual(eligibility(listing('KRW-USDT')),'excluded_reference')
        self.assertEqual(eligibility({'market':'KRW-TEST'}),'metadata_unknown')
    def test_receipt_and_universe(self):
        s=fixture();p=predict(s,T+60)
        self.assertEqual(p['ready_count'],1)
        self.assertEqual(p['rankings'],{'baseline':['KRW-TEST'],'close_040':['KRW-TEST']})
        self.assertEqual(validate(s,p,{'published_at':T+80},T+100),T+80)
        with self.assertRaises(ValueError):validate(s,p,{'published_at':T+601},T+700)
        p['rankings']['baseline']=[]
        with self.assertRaises(ValueError):validate(s,p,{'published_at':T+80},T+100)
        del s['rows']['KRW-TEST']
        with self.assertRaises(ValueError):predict(s,T+60)
    def test_partial_ineligible(self):
        s=fixture()
        s['listing']['KRW-OTHER']=listing('KRW-OTHER')
        s['rows']['KRW-OTHER']={'status':'deadline_not_collected'}
        p=predict(s,T+60)
        self.assertEqual(p['status'],'partial')
        with self.assertRaises(ValueError):validate(s,p,{'published_at':T+80},T+100)
    def test_halt_no_further_requests(self):
        with patch('surge.marketwide_close.time.time',return_value=T+90),patch('surge.marketwide_close.time.sleep'),patch('surge.marketwide_close.get',side_effect=[[listing('KRW-A'),listing('KRW-B')],HTTPError('https://example.com',429,'limit',{},None)]) as g:
            s=collect()
            self.assertEqual(g.call_count,2)
            self.assertEqual(s['halted'],429)
            self.assertEqual(s['rows']['KRW-B']['status'],'venue_halted')
if __name__=='__main__':unittest.main()
