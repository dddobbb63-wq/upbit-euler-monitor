import unittest
from research.wallet_coverage import classify,expanded_registry,NEW_TAGS,COMP,parse_comp
from surge.wallet_boundary import registry
from surge.onchain_erc20 import TOPIC,ZERO

def event(a,b,q):return {"sender":a,"receiver":b,"amount_raw":str(q)}
def h(n):return "0x"+format(n,"064x")
def topic(a):return "0x"+"0"*24+a[2:]

class WalletCoverage(unittest.TestCase):
    def test_original_preserved_and_all_venues(self):
        old=registry();new=expanded_registry()
        self.assertEqual(len(old),4)
        self.assertEqual(len(new),8)
        self.assertEqual({a:new[a] for a in old},old)
        self.assertEqual(len({v["exchange"] for v in new.values()}),4)
    def test_new_tag_reclassifies_internal_transfer(self):
        old=registry();new=expanded_registry()
        a=next(k for k,v in old.items() if v["exchange"]=="upbit")
        b=next(k for k,v in NEW_TAGS.items() if v[0]=="upbit")
        e=[event(a,b,100)]
        self.assertEqual(classify(e,old)["flows"]["upbit"]["net_raw"],"-100")
        f=classify(e,new)["flows"]["upbit"]
        self.assertEqual(f["net_raw"],"0")
        self.assertEqual(f["internal"],"100")
    def test_coinbase_missing_vs_observed(self):
        old=registry();new=expanded_registry()
        self.assertIsNone(classify([],old)["flows"]["coinbase"]["net_raw"])
        self.assertEqual(classify([],new)["flows"]["coinbase"]["net_raw"],"0")
    def test_interexchange_and_unattributed(self):
        new=expanded_registry()
        a=next(k for k,v in new.items() if v["exchange"]=="upbit")
        b=next(k for k,v in new.items() if v["exchange"]=="coinbase")
        x="0x"+"1"*40;y="0x"+"2"*40
        r=classify([event(a,b,50),event(x,y,20),event(ZERO,a,100),event(a,a,200)],new)
        self.assertEqual(r["event_classes"],{"interexchange":1,"unattributed":1})
        self.assertEqual(r["flows"]["upbit"]["net_raw"],"-50")
        self.assertEqual(r["flows"]["coinbase"]["net_raw"],"50")
    def test_invalid_quantity(self):
        for q in (-1,2**256,"NaN"):
            with self.assertRaises(ValueError):
                classify([event("0x"+"1"*40,"0x"+"2"*40,q)],registry())
    def test_comp_log_identity(self):
        headers={10:{"hash":h(10),"timestamp":100}}
        r={"removed":False,"address":COMP,"blockNumber":"0xa","blockHash":h(10),
           "topics":[TOPIC,topic("0x"+"1"*40),topic("0x"+"2"*40)],
           "transactionHash":h(99),"logIndex":"0x0","data":h(500)}
        x=parse_comp(r,10,10,headers)
        self.assertEqual(x["amount_raw"],"500")
        self.assertEqual(x["timestamp"],100)
        for k,v in (("removed",True),("blockHash",h(9)),("address","0x"+"3"*40)):
            with self.assertRaises(ValueError):parse_comp(dict(r,**{k:v}),10,10,headers)

if __name__=="__main__":unittest.main()
