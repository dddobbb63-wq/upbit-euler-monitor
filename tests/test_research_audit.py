import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from surge.research_audit import compare
from surge.onchain_erc20 import Client,collect

class AuditTests(unittest.TestCase):
    def test_reproduction_comparison(self):
        self.assertEqual(compare({'x':[1,False,None,.1]},{'x':[1,False,None,.10000000000001]}),4)
        for a,b in [({'x':1},{'x':2}),({'x':1},{'y':1}),([True],[1]),([1],[1,2]),(.1,.2)]:
            with self.assertRaises(ValueError):compare(a,b)
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):compare(float('nan'),float('nan'))
    def test_access_restriction_halts(self):
        c=Client()
        with patch('surge.onchain_erc20.urlopen',side_effect=HTTPError('https://example.com',403,'Forbidden',{},None)) as mock:
            with patch('surge.onchain_erc20.time.sleep'):
                with self.assertRaises(HTTPError):c.call('eth_chainId',[])
                self.assertEqual(c.halted_status,403)
                with self.assertRaises(RuntimeError):c.call('eth_chainId',[])
            self.assertEqual(mock.call_count,1)
            self.assertEqual(c.calls,1)
    def test_contract_preflight_before_header_loop(self):
        class Fake:
            def __init__(self):self.methods=[]
            def call(self,m,p):
                self.methods.append(m)
                if m=='eth_chainId':return '0x1'
                if m=='eth_getBlockByNumber':
                    return {'number':'0x1000','hash':'0x'+'1'*64,'parentHash':'0x'+'2'*64,'timestamp':'0x1000'}
                raise HTTPError('https://example.com',403,'Forbidden',{},None)
        c=Fake()
        with self.assertRaises(HTTPError):collect(c,1080)
        self.assertEqual(c.methods,['eth_chainId','eth_getBlockByNumber','eth_call'])

if __name__=='__main__':unittest.main()
