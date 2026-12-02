import unittest
from surge.onchain_anomaly import describe,metrics,evaluate,WINDOWS,BASELINE_WINDOWS
from surge.onchain_erc20 import TOKENS,ZERO,BLOCKS,Client,collect
from surge.wallet_boundary import registry

def addr(i):return '0x'+format(i,'040x')
def hash32(i):return '0x'+format(i,'064x')
def event(i,n,tx,amount,sender=addr(1),receiver=addr(2)):
    return {'chain_id':1,'contract':TOKENS['LINK'],'block':n,'block_hash':hash32(n),
            'timestamp':n*12,'log_index':i,'tx_hash':hash32(tx),'amount_raw':str(amount),
            'sender':sender,'receiver':receiver}
def source(events):
    headers=[{'number':n,'hash':hash32(n),'parent':hash32(n-1),'timestamp':n*12}
             for n in range(1,WINDOWS*BLOCKS+1)]
    return {'chain_id':1,'mode':'finalized_erc20_research_only','start_block':1,
            'end_block':WINDOWS*BLOCKS,'headers':headers,'events':events,
            'summary':{s:{'contract':a,'decimals':18} for s,a in TOKENS.items()},
            'rpc_calls':1,'received_at_utc':'test'}

class AnomalyTests(unittest.TestCase):
    def test_ratio_and_sparse(self):
        self.assertTrue(describe([10]*8,30)['elevated'])
        self.assertFalse(describe([10]*8,29)['elevated'])
        self.assertIsNone(describe([0]*8,1000)['elevated'])
        self.assertIsNone(describe([0]*5+[1]*3,100)['ratio'])
    def test_unique_tx_and_gross(self):
        rows=[event(0,1,1,100),event(1,1,1,100),event(2,1,1,200),event(3,1,2,100),
              event(4,1,3,500,sender=ZERO)]
        m=metrics(rows,TOKENS['LINK'],100,{})
        self.assertEqual(m['gross_transfer_raw'],500)
        self.assertEqual(m['sum_max_log_per_tx_raw'],300)
        self.assertEqual(m['unique_transactions'],2)
        self.assertEqual(m['large_transactions'],2)
    def test_known_internal_excluded(self):
        labels={a:x['exchange'] for a,x in registry().items()}
        a,b=[a for a,v in labels.items() if v=='binance']
        m=metrics([event(0,1,1,100,a,b),event(1,1,2,10,addr(1),a)],TOKENS['LINK'],100,labels)
        self.assertEqual(m['binance_inbound_raw'],10)
        self.assertEqual(m['binance_outbound_raw'],0)
        self.assertEqual(m['binance_boundary_transactions'],1)
    def test_baseline_excludes_current_and_breadth(self):
        rows=[event(0,1+i*BLOCKS,i+1,100) for i in range(BASELINE_WINDOWS)]
        last=1+BASELINE_WINDOWS*BLOCKS
        s=source(rows+[event(i,last,100,1000) for i in range(5)])
        r=evaluate(s)['tokens']['LINK']
        self.assertFalse(r['activity_anomaly'])
        self.assertEqual(r['metrics']['sum_max_log_per_tx_raw']['median_exact'],'100')
        s=source(rows+[event(i,last,100+i,1000) for i in range(3)])
        self.assertTrue(evaluate(s)['tokens']['LINK']['activity_anomaly'])
        self.assertIsNone(evaluate(s)['tokens']['UNI']['activity_anomaly'])
    def test_invalid_coverage(self):
        s=source([]);s['headers'].pop()
        with self.assertRaises(ValueError):evaluate(s)
        e=event(0,1,1,100)
        with self.assertRaises(ValueError):evaluate(source([e,e]))
    def test_collection_bounds(self):
        with self.assertRaises(ValueError):Client(max_calls=1201)
        with self.assertRaises(ValueError):collect(None,1081)
if __name__=='__main__':unittest.main()
