import unittest
from surge.onchain_preflight import check, abi_symbol, DECIMALS, SYMBOL
from surge.onchain_flow import ZERO

A='0x'+'1'*40
HASH='0x'+'a'*64
def word(x): return x.to_bytes(32,'big')
def symbol(s):
    raw=s.encode()
    return '0x'+(word(32)+word(len(raw))+raw+b'\x00'*((-len(raw))%32)).hex()

class Fake:
    def __init__(self,chain='0x1',head=100,h=HASH,decimals=18,code='0x6000'):
        self.chain=chain;self.head=head;self.h=h;self.decimals=decimals;self.code=code
    def call(self,m,p):
        if m=='eth_chainId': return self.chain
        if m=='eth_getBlockByNumber':
            n=self.head if p[0]=='finalized' else int(p[0],16)
            return {'number':hex(n),'hash':self.h,'timestamp':hex(1700000000+n)}
        if m=='eth_getCode': return self.code
        if m=='eth_call':
            if p[0]['data']==DECIMALS: return '0x'+word(self.decimals).hex()
            if p[0]['data']==SYMBOL: return symbol('LINK')
        raise AssertionError(m)

def config():
    return {'schema_version':1,'chain_id':1,'tokens':[{'address':A,'symbol':'LINK','decimals':18,'review_status':'pending'}]}

class PreflightTests(unittest.TestCase):
    def test_matching_metadata_does_not_approve(self):
        data=config()
        r=check([Fake(),Fake(head=101)],data)
        self.assertEqual(r['tokens'][A]['status'],'metadata_matches')
        self.assertEqual(r['block'],100)
        self.assertEqual(r['wallet_ownership'],'not_verified')
        self.assertEqual(data['tokens'][0]['review_status'],'pending')

    def test_metadata_and_code_disagreement(self):
        for b in (Fake(decimals=6),Fake(code='0x6001')):
            self.assertEqual(check([Fake(),b],config())['tokens'][A]['status'],'metadata_disagreement')

    def test_wrong_chain_and_block_hash(self):
        for b in (Fake(chain='0x2'),Fake(h='0x'+'b'*64),Fake(head=300)):
            with self.assertRaises(ValueError): check([Fake(),b],config())

    def test_empty_code(self):
        self.assertEqual(check([Fake(),Fake(code='0x')],config())['tokens'][A]['status'],'unavailable')

    def test_symbol_decoding(self):
        self.assertEqual(abi_symbol(symbol('LINK')),'LINK')
        self.assertEqual(abi_symbol('0x'+(b'LINK'+b'\x00'*28).hex()),'LINK')
        for v in ('0x','0x'+(word(0)+word(3)+b'ABC'+b'\x00'*29).hex(),
                  '0x'+(word(32)+word(65)).hex()):
            with self.assertRaises(ValueError): abi_symbol(v)

    def test_duplicate_candidate(self):
        d=config();d['tokens']*=2
        with self.assertRaises(ValueError):check([Fake(),Fake()],d)

if __name__=='__main__':
    unittest.main()
