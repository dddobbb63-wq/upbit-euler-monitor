import unittest
from surge.onchain_hourly import collect_hour, first_at_or_after
from surge.onchain_flow import iso, TRANSFER, topic
from surge.onchain_preflight import DECIMALS,SYMBOL

END=1700006400
START=END-3600
TOKEN='0x'+'1'*40
WALLET='0x'+'2'*40
OTHER='0x'+'3'*40
HASH='0x'+'a'*64

def word(n): return n.to_bytes(32,'big')
def cfg():
    common={'review_status':'approved','source':'https://example.org/fixture','reviewer':'fixture','verified_at_utc':iso(START-1)}
    return {'schema_version':1,'chain_id':1,'tokens':[dict(common,address=TOKEN,symbol='TEST',decimals=18)],
            'wallets':[dict(common,address=WALLET,kind='exchange',entity='fixture')]}

class Fake:
    def __init__(self,head=400,amount=7,shift=0):
        self.head=head;self.amount=amount;self.shift=shift
    def call(self,m,p):
        if m=='eth_chainId':return '0x1'
        if m=='eth_getBlockByNumber':
            n=self.head if p[0]=='finalized' else int(p[0],16)
            return {'number':hex(n),'hash':HASH,'timestamp':hex(START-120+n*12+self.shift)}
        if m=='eth_getCode':return '0x6000'
        if m=='eth_call':
            return '0x'+(word(18) if p[0]['data']==DECIMALS else b'TEST'+b'\x00'*28).hex()
        if m=='eth_getLogs':
            if p[0]['topics'][1] is not None:return []
            return [{'address':TOKEN,'removed':False,'topics':[TRANSFER,topic(OTHER),topic(WALLET)],
                    'blockNumber':hex(10),'blockHash':HASH,'transactionHash':'0x'+'b'*64,
                    'logIndex':'0x0','data':'0x'+word(self.amount).hex()}]
        raise AssertionError(m)

class HourlyTests(unittest.TestCase):
    def test_exact_half_open_window(self):
        r=collect_hour([Fake(),Fake()],cfg(),END)
        self.assertEqual((r['start_block'],r['end_block']),(10,309))
        self.assertTrue(r['provider_agreement'])
        self.assertEqual(r['tokens'][TOKEN]['flows_raw'][0]['net_external_raw'],'7')
    def test_mismatching_transfers(self):
        with self.assertRaises(ValueError):collect_hour([Fake(),Fake(amount=8)],cfg(),END)
    def test_mismatching_boundaries(self):
        with self.assertRaises(ValueError):collect_hour([Fake(),Fake(shift=1)],cfg(),END)
    def test_finality_lag(self):
        with self.assertRaises(ValueError):collect_hour([Fake(),Fake(head=309)],cfg(),END)
    def test_pending_and_expiring_registry(self):
        d=cfg();d['wallets'][0]['review_status']='pending'
        self.assertEqual(collect_hour([None,None],d,END)['status'],'insufficient_registry')
        d=cfg();d['wallets'][0]['valid_until_utc']=iso(END-1)
        self.assertEqual(collect_hour([None,None],d,END)['status'],'insufficient_registry')
    def test_non_hour_boundary(self):
        with self.assertRaises(ValueError):collect_hour([Fake(),Fake()],cfg(),END+1)

if __name__=='__main__':unittest.main()
