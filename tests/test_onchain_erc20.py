import unittest
from surge.onchain_erc20 import (parse_log,quantity,address_topic,TOPIC,TOKENS,ZERO,
    collect,BLOCKS,CHUNK)

def hash32(n):return '0x'+format(n,'064x')
def addr(n):return '0x'+format(n,'040x')
def topic(a):return '0x'+'0'*24+a[2:]
def row(n=100,amount=10**18,sender=addr(1),receiver=addr(2)):
    return {'removed':False,'address':TOKENS['LINK'],'blockNumber':hex(n),
            'blockHash':hash32(n),'topics':[TOPIC,topic(sender),topic(receiver)],
            'data':hash32(amount),'transactionHash':hash32(999),'logIndex':'0x0'}

class FakeClient:
    def __init__(self):self.calls=0
    def call(self,method,params):
        self.calls+=1
        if method=='eth_chainId':return '0x1'
        if method=='eth_getBlockByNumber':
            n=500 if params[0]=='finalized' else int(params[0],16)
            return {'number':hex(n),'hash':hash32(n),'parentHash':hash32(n-1),'timestamp':hex(n*12)}
        if method=='eth_call':return hash32(18)
        if method=='eth_getLogs':return []
        raise AssertionError(method)

class TransferTests(unittest.TestCase):
    def setUp(self):self.headers={100:{'hash':hash32(100),'timestamp':1200}}
    def test_exact_amount_and_unattributed(self):
        e=parse_log(row(amount=2**255),100,100,self.headers)
        self.assertEqual(e['amount_raw'],str(2**255))
        self.assertEqual(e['kind'],'unattributed_transfer')
    def test_types(self):
        for r,k in [(row(sender=ZERO),'mint'),(row(receiver=ZERO),'burn'),
                    (row(sender=addr(2)),'self'),(row(amount=0),'zero_value')]:
            self.assertEqual(parse_log(r,100,100,self.headers)['kind'],k)
    def test_invalid_log(self):
        for key,value in [('removed',True),('blockHash',hash32(99)),('address',addr(55)),
                          ('data','0x1'),('blockNumber','0x65')]:
            r=row();r[key]=value
            with self.assertRaises(ValueError):parse_log(r,100,100,self.headers)
    def test_canonical_range_and_empty(self):
        r=collect(FakeClient())
        self.assertEqual(len(r['headers']),BLOCKS)
        self.assertEqual(r['end_block']-r['start_block']+1,BLOCKS)
        self.assertEqual(r['events'],[])
        self.assertIsNone(r['summary']['LINK']['exchange_netflow'])
    def test_selected_contract_scope(self):
        scope={'LINK':TOKENS['LINK']}
        r=collect(FakeClient(),block_count=3,contracts=scope)
        self.assertEqual(set(r['summary']),{'LINK'})
        self.assertEqual(len(r['headers']),3)
        with self.assertRaises(ValueError):collect(FakeClient(),contracts={})
    def test_quantity_and_padding(self):
        for v in ('0x01','0x','1'):
            with self.assertRaises(ValueError):quantity(v)
        with self.assertRaises(ValueError):address_topic(hash32(2**200))
if __name__=='__main__':unittest.main()
