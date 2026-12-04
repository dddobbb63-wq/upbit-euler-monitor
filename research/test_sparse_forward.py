import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from research.sparse_forward import pool,predict,validate,grade,Client,MODE,MAX_AGE
from research.test_sparse_event_replay import fixture,T
from surge.cross_venue import iso

def listing(m):
    return {'market':m,'market_event':{'warning':False,'caution':{}}}
def encode(b,m):
    return {'market':m,'candle_date_time_utc':iso(b.t),'opening_price':b.open,
            'high_price':b.high,'low_price':b.low,'trade_price':b.close,
            'candle_acc_trade_volume':b.volume,'candle_acc_trade_price':b.value}
def snapshot():
    m='KRW-TEST';raw,p,_=fixture((4,8,13,18,21))
    return {'mode':MODE,'cutoff':T,'listing_received_at':T+60,'listing':{m:listing(m)},
            'rows':{m:{'status':'received','received_at':T+90,
                       'm5':[encode(b,m) for b in raw.values()],'h1':[encode(b,m) for b in p.values()]}},
            'requests':3,'halted':None}
class ForwardTests(unittest.TestCase):
    def test_fixed_pool(self):
        a={f'KRW-X{i}':listing(f'KRW-X{i}') for i in range(50)}
        self.assertEqual(pool(a),pool(dict(reversed(list(a.items())))))
        self.assertEqual(len(pool(a)),32)
    def test_reproduce_and_reject_tamper(self):
        s=snapshot();p=predict(s,T+100)
        self.assertEqual(p['states'],{'KRW-TEST':'sparse_ready'})
        self.assertEqual(p['rankings']['original'],['KRW-TEST'])
        self.assertEqual(p['rankings']['persistence'],['KRW-TEST'])
        self.assertEqual(validate(s,p,T+120,T+130),T+120)
        with self.assertRaises(ValueError):validate(s,p,T+MAX_AGE+1,T+MAX_AGE+2)
        p['rankings']['original']=[]
        with self.assertRaises(ValueError):validate(s,p,T+120,T+130)
    def test_partial_never_valid(self):
        s=snapshot();s['rows']['KRW-TEST']={'status':'deadline'}
        p=predict(s,T+100)
        self.assertEqual(p['status'],'partial')
        with self.assertRaises(ValueError):validate(s,p,T+120,T+130)
    def test_maturity(self):
        p=predict(snapshot(),T+100)
        with self.assertRaises(ValueError):grade(p,T+120,T+14400,Client())
    def test_restricted_halt(self):
        calls=[]
        def fetch(*a,**k):
            calls.append(a);raise HTTPError('https://example.com',429,'limit',{},None)
        c=Client(fetch)
        with patch('research.sparse_forward.time.sleep'):
            with self.assertRaises(HTTPError):c.request('/market/all')
            with self.assertRaises(OSError):c.request('/market/all')
        self.assertEqual(len(calls),1)
if __name__=='__main__':unittest.main()
