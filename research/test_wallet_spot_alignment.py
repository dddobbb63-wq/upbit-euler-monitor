import unittest
from datetime import datetime,timezone
from unittest.mock import patch
from research.wallet_spot_alignment import validate_chain,wallet_metrics,assemble,BLOCKS,TOKENS,ASSETS
from surge.wallet_boundary import registry
from surge.onchain_erc20 import ZERO

T=36000
def h(n):return "0x"+format(n,"064x")
def iso(t):return datetime.fromtimestamp(t,timezone.utc).isoformat()
def source():
    headers=[{"number":n,"hash":h(n),"parent":h(n-1),"timestamp":T-900-(BLOCKS-n)*12} for n in range(1,BLOCKS+1)]
    return {"mode":"finalized_erc20_research_only","chain_id":1,"start_block":1,"end_block":BLOCKS,
            "headers":headers,"start_utc":iso(headers[0]["timestamp"]),"end_utc":iso(headers[-1]["timestamp"]),
            "received_at_utc":iso(T-60),"rpc_calls":130,"events":[]}
def event(sender,receiver,q,idx=0,tx=1):
    return {"contract":TOKENS["LINK"],"sender":sender,"receiver":receiver,"amount_raw":str(q),
            "tx_hash":h(tx),"block":BLOCKS,"block_hash":h(BLOCKS),"timestamp":T-900,"log_index":idx}
class WalletSpot(unittest.TestCase):
    def test_aligned_and_future(self):
        s=source()
        self.assertEqual(validate_chain(s,T,T+60),"aligned")
        self.assertEqual(validate_chain(s,T-1000,T+60),"chain_window_after_spot_cutoff")
    def test_stale_chain(self):
        self.assertEqual(validate_chain(source(),T+3600,T+3660),"stale_chain")
    def test_bad_header_continuity(self):
        s=source();s["headers"][2]["parent"]=h(999)
        with self.assertRaises(ValueError):validate_chain(s,T,T+60)
    def test_future_receipt(self):
        s=source();s["received_at_utc"]=iso(T+100)
        with self.assertRaises(ValueError):validate_chain(s,T,T+60)
    def test_duplicate_or_wrong_event(self):
        s=source();e=event(ZERO,"0x"+"1"*40,100)
        s["events"]=[e,e]
        with self.assertRaises(ValueError):validate_chain(s,T,T+60)
        s["events"]=[dict(e,block_hash=h(999))]
        with self.assertRaises(ValueError):validate_chain(s,T,T+60)
    def test_separate_known_exchange_and_tx_concentration(self):
        labels=registry()
        u=next(a for a,v in labels.items() if v["exchange"]=="upbit")
        b=next(a for a,v in labels.items() if v["exchange"]=="binance")
        x="0x"+"1"*40
        s=source();s["events"]=[event(x,u,40,0,1),event(x,u,60,1,1),
            event(x,u,100,2,2),event(u,x,20,3,3),event(b,u,900,4,4),event(ZERO,u,900,5,5)]
        r=wallet_metrics(s,"LINK")["upbit"]
        self.assertEqual(r["unknown_counterparty_in_raw"],"200")
        self.assertEqual(r["unknown_counterparty_net_raw"],"180")
        self.assertEqual(r["unique_boundary_transactions"],3)
        self.assertEqual(r["largest_inbound_tx_share"],.5)
    def test_unavailable_chain_never_scores(self):
        p={"cutoff":T,"status":"ready","rows":{a:{"states":{"upbit":"ready"}} for a in ASSETS}}
        with patch("research.wallet_spot_alignment.predict",return_value=p):
            r=assemble(None,{},T+60,"OSError")
        self.assertEqual(r["chain_status"],"unavailable")
        self.assertTrue(all(x["directional_score"] is None for x in r["rows"].values()))
        self.assertFalse(r["promotion_allowed"])

if __name__=="__main__":unittest.main()
