import unittest
from surge.wallet_boundary import summarize,registry,LABELS,LARGE_UNITS
from surge.onchain_erc20 import TOKENS,ZERO

A='0x28c6c06298d514db089934071355e5743bf21d60'
B='0xf977814e90da44bfa03b6295a0616a897441acec'
U='0x0e58e8993100f1cbe45376c410f97f4893d9bfcd'
UNKNOWN='0x'+'1'*40

def event(i,a,b,n):
    return {'chain_id':1,'contract':TOKENS['LINK'],'block_hash':'0x'+'2'*64,
            'log_index':i,'block':1,'tx_hash':'0x'+'3'*64,'sender':a,'receiver':b,
            'amount_raw':str(n)}
def snapshot(events):
    return {'chain_id':1,'mode':'finalized_erc20_research_only',
            'summary':{s:{'contract':a,'decimals':18} for s,a in TOKENS.items()},
            'events':events,'start_block':1,'end_block':1,'start_utc':'x','end_utc':'x',
            'received_at_utc':'x','rpc_calls':1}

class BoundaryTests(unittest.TestCase):
    def test_registry_sources(self):
        for a,x in registry().items():
            self.assertEqual(x['source'],'https://etherscan.io/address/'+a)
            self.assertEqual(x['chain_id'],1)
        self.assertNotIn('coinbase',{v for v,_ in LABELS.values()})
    def test_boundary_and_internal(self):
        rows=[event(0,UNKNOWN,A,100),event(1,A,UNKNOWN,20),event(2,A,B,200),
              event(3,A,U,50),event(4,ZERO,A,1000),event(5,A,ZERO,10),
              event(6,A,A,20),event(7,A,U,0),event(8,UNKNOWN,'0x'+'4'*40,5)]
        r=summarize(snapshot(rows))['tokens']['LINK']
        self.assertEqual(r['flows']['binance']['boundary_net_raw'],'30')
        self.assertEqual(r['flows']['upbit']['boundary_net_raw'],'50')
        self.assertEqual(r['flows']['binance']['same_exchange_internal'],'200')
        self.assertEqual(r['flows']['binance']['mint_to_tagged'],'1000')
        self.assertEqual(r['flows']['binance']['burn_from_tagged'],'10')
        self.assertEqual(sum(r['counts'].values()),9)
        self.assertEqual(r['counts']['unattributed'],1)
        self.assertIsNone(r['flows']['coinbase']['boundary_net_raw'])
    def test_large_exact_and_mint_excluded(self):
        threshold=LARGE_UNITS['LINK']*10**18
        r=summarize(snapshot([event(0,UNKNOWN,A,threshold),
                               event(1,UNKNOWN,A,threshold-1),
                               event(2,ZERO,A,threshold*2)]))['tokens']['LINK']
        self.assertEqual(r['large_count'],1)
        self.assertEqual(r['large_transfer_examples'][0]['amount_raw'],str(threshold))
    def test_duplicates_rejected(self):
        e=event(0,A,U,1)
        with self.assertRaises(ValueError):summarize(snapshot([e,e]))
    def test_bad_amount(self):
        for n in ('-1','1.0',str(2**256)):
            with self.assertRaises(ValueError):summarize(snapshot([event(0,A,U,n)]))
    def test_empty_scope_not_exchange_wide(self):
        r=summarize(snapshot([]))['tokens']['UNI']['flows']
        self.assertEqual(r['binance']['status'],'partial_tagged_scope')
        self.assertEqual(r['binance']['boundary_net_raw'],'0')
        self.assertEqual(r['coinbase']['status'],'no_labels')

if __name__=='__main__':unittest.main()
