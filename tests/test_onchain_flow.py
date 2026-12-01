import unittest
from copy import deepcopy
from surge.onchain_flow import collect, registry, summarize, topic, TRANSFER, ZERO, iso

TOKEN='0x'+'1'*40
A='0x'+'2'*40
B='0x'+'3'*40
C='0x'+'4'*40
U='0x'+'5'*40
T=1700000000
HASH='0x'+'a'*64

def reviewed(a,**kw):
    return dict(address=a,review_status='approved',source='https://example.org/test-fixture',
                reviewer='fixture',verified_at_utc=iso(T-1),**kw)

def config():
    return {'schema_version':1,'chain_id':1,
        'tokens':[reviewed(TOKEN,symbol='TEST',decimals=18)],
        'wallets':[reviewed(A,kind='exchange',entity='A'),reviewed(B,kind='exchange',entity='A'),
                   reviewed(C,kind='exchange',entity='C')]}

def log(i,s,r,value):
    return {'address':TOKEN,'removed':False,'topics':[TRANSFER,topic(s),topic(r)],
        'blockNumber':'0xa','blockHash':HASH,'transactionHash':'0x'+format(i,'064x'),
        'logIndex':'0x0','data':'0x'+format(value,'064x')}

class Fake:
    def __init__(self,rows=(),chain='0x1',head=20):
        self.rows=list(rows);self.chain=chain;self.head=head
    def call(self,m,p):
        if m=='eth_chainId': return self.chain
        if m=='eth_getBlockByNumber':
            n=self.head if p[0]=='finalized' else int(p[0],16)
            return {'number':hex(n),'hash':HASH,'timestamp':hex(T+n-10)}
        if m=='eth_getLogs':
            filters=p[0]['topics']
            return [r for r in self.rows if all(f is None or (r['topics'][i] in f if isinstance(f,list) else r['topics'][i]==f) for i,f in enumerate(filters))]
        raise AssertionError(m)

class OnchainTests(unittest.TestCase):
    def test_dedup_and_exact_integer_flows(self):
        n=10**25+1
        rows=[log(1,U,A,n),log(2,A,B,2),log(3,B,C,3),log(4,C,U,1),log(5,ZERO,A,7),log(6,A,ZERO,4)]
        result=collect(Fake(rows),config(),10,10)
        token=result['tokens'][TOKEN]
        self.assertEqual(token['event_count'],6)
        a,c=token['flows_raw']
        self.assertEqual(a['in_from_unlabeled'],str(n))
        self.assertEqual(a['internal'],'2')
        self.assertEqual(a['net_external_raw'],str(n-3))
        self.assertEqual(a['mint_to_labeled'],'7')
        self.assertEqual(a['burn_from_labeled'],'4')
        self.assertEqual(c['in_from_other_labeled'],'3')
        self.assertEqual(c['net_external_raw'],'2')

    def test_wrong_chain_and_unfinalized(self):
        for fake in (Fake(chain='0x2'),Fake(head=9)):
            with self.assertRaises(ValueError): collect(fake,config(),10,10)

    def test_missing_registry_no_false_zero(self):
        cfg=config();cfg['wallets']=[]
        result=collect(Fake(),cfg,10,10)
        self.assertEqual(result['status'],'insufficient_registry')
        self.assertEqual(result['tokens'],{})

    def test_review_time_and_expiry(self):
        cfg=config()
        cfg['wallets'][0]['verified_at_utc']=iso(T+1)
        cfg['wallets'][1]['valid_until_utc']=iso(T+1)
        result=collect(Fake(),cfg,10,11)
        self.assertEqual(result['labeled_address_count'],1)

    def test_approval_source_required(self):
        cfg=config();cfg['wallets'][0]['source']=''
        with self.assertRaises(ValueError): registry(cfg,T)

    def test_removed_or_conflicting_log(self):
        bad=log(1,U,A,4);bad['removed']=True
        with self.assertRaises(ValueError): collect(Fake([bad]),config(),10,10)
        with self.assertRaises(ValueError): collect(Fake([log(1,U,A,4),log(1,U,A,5)]),config(),10,10)

    def test_bounded_window_and_results(self):
        with self.assertRaises(ValueError): collect(Fake(),config(),0,400)
        with self.assertRaises(ValueError): collect(Fake([log(1,U,A,4)]*5000),config(),10,10)

    def test_unapproved_labels_excluded(self):
        cfg=config();cfg['wallets'][0]['review_status']='pending'
        self.assertNotIn(A,registry(cfg,T)[1])

if __name__=='__main__':
    unittest.main()
