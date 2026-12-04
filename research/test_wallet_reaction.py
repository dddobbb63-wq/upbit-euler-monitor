import unittest
from unittest.mock import patch
from research.wallet_reaction import event_summary,reactions,summarize,grade,validate,CONTRACTS,THRESHOLDS,HORIZONS,STEP
from surge.cross_venue import Bar
from research.wallet_coverage import expanded_registry
from surge.onchain_erc20 import ZERO

T=36000
def bars():
    return {t:Bar(t,100.,106.,98.,102.,1.,100.) for t in range(T,T+max(HORIZONS),STEP)}
def event(a,b,tx,q=None):
    return {"contract":CONTRACTS["LINK"],"sender":a,"receiver":b,"tx_hash":tx,
        "amount_raw":str(THRESHOLDS["LINK"]*10**18 if q is None else q)}

class WalletReaction(unittest.TestCase):
    def test_large_transactions_deduplicated_and_internal_excluded(self):
        reg=expanded_registry()
        u=[a for a,r in reg.items() if r["exchange"]=="upbit"]
        x="0x"+"1"*40;y="0x"+"2"*40
        es=[event(x,u[0],"a"),event(x,u[0],"a"),event(u[0],u[1],"b"),
            event(ZERO,x,"c"),event(x,y,"d"),event(x,y,"e",1)]
        r=event_summary(es,"LINK",reg)
        self.assertEqual(r["large_transactions"],2)
        self.assertEqual(r["groups"]["domestic_in"],1)
        self.assertEqual(r["groups"]["unattributed"],1)
    def test_observed_zero_not_missing(self):
        r=event_summary([],"LINK",expanded_registry())
        self.assertFalse(r["large_activity"])
        self.assertEqual(r["large_transactions"],0)
    def test_price_paths(self):
        r=reactions(bars(),T)
        for h in HORIZONS:
            self.assertTrue(r[str(h)]["hit_5pct"])
            self.assertAlmostEqual(r[str(h)]["close_return"],.02)
            self.assertAlmostEqual(r[str(h)]["max_downside"],-.02)
    def test_late_missing_does_not_erase_shorter_horizon(self):
        b=bars();del b[T+3600]
        r=reactions(b,T)
        self.assertEqual(r["900"]["status"],"observed")
        self.assertEqual(r["3600"]["status"],"observed")
        self.assertEqual(r["14400"]["status"],"unknown")
    def test_pending_no_calls(self):
        with self.assertRaises(ValueError):grade({"rows":{}},T-1,T+14400,fetch=lambda *a:self.fail("premature"))
    def test_controls_and_unknowns(self):
        ev={"large_activity":True,"groups":{"domestic_in":1}}
        p={"rows":{"LINK":{"eligible":True,"event":ev},"AAVE":{"eligible":True,"event":{"large_activity":False,"groups":{}}},"COMP":{"eligible":False,"event":None}}}
        with patch("research.wallet_reaction.time.sleep"):
            r=grade(p,T-1,T+14460,fetch=lambda v,m,start,end:bars() if m=="KRW-LINK" else {})
        self.assertEqual(r["groups"]["all"]["horizons"]["900"]["hit_rate_bounds"],[.5,1.])
        self.assertEqual(r["groups"]["no_large_activity"]["horizons"]["900"]["unknown"],1)
        self.assertEqual(r["groups"]["domestic_in"]["assets"],["LINK"])
        self.assertEqual(set(r["raw_outcome_bars"]),{"LINK","AAVE"})
    def test_receipt_timing_and_reproduction(self):
        p={"status":"ready","cutoff":T,"generated_at":T+10}
        with patch("research.wallet_reaction.predict",return_value=p):
            validate({},p,T+20,T+21)
            with self.assertRaises(ValueError):validate({},p,T+9,T+21)
            with self.assertRaises(ValueError):validate({},p,T+601,T+602)
        with patch("research.wallet_reaction.predict",return_value={}):
            with self.assertRaises(ValueError):validate({},p,T+20,T+21)

if __name__=="__main__":unittest.main()
