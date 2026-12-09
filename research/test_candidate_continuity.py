import unittest
from research.candidate_continuity import update,select,precision_plan,plan_audit,replay,TTL,outcome

def obs(ratio,ret=0):
    return {"sparse_features":{"relative_observed_volume":ratio,"return_15m":ret}}
def row(up=.3,bi=4.01,cb=2.10,status="inventory_ready"):
    return {"domestic_status":status,"venues":{"upbit":obs(up),"binance":obs(bi),"coinbase":obs(cb)}}
def snap(t,rows):
    return {"cutoff":t,"status":"ready","rows":rows}
class ContinuityTest(unittest.TestCase):
    def test_pol_foreign_only(self):
        x=update({},snap(300,{"POL":row()}))
        self.assertEqual(x["POL"]["reason"],"foreign_dual_venue")
        self.assertEqual(select(x),["POL"]);self.assertEqual(select(x,True),[])
        self.assertFalse(x["POL"]["promotion_allowed"])
    def test_missing_cooling_expiry(self):
        x=update({},snap(300,{"POL":row()}))
        y=update(x,snap(600,{}))
        self.assertEqual(y["POL"]["state"],"verification_pending")
        z=update(y,snap(900,{"POL":row(.2,1,1)}))
        self.assertEqual(z["POL"]["state"],"cooling")
        self.assertEqual(z["POL"]["last_signal"],300)
        e=update(z,snap(300+TTL,{}))
        self.assertEqual(e["POL"]["state"],"expired");self.assertEqual(select(e),[])
    def test_caution(self):
        x=update({},snap(300,{"POL":row()}))
        y=update(x,snap(600,{"POL":row(status="caution")}))
        self.assertEqual(y["POL"]["reason"],"domestic_listing_not_ready")
        self.assertEqual(select(y),[])
    def test_capacity_and_audit(self):
        pool=["A"+str(i) for i in range(100)]+["POL"]
        p=precision_plan(pool,["POL"]+pool[:60],300)
        self.assertEqual(p[0],"POL");self.assertEqual(len(set(p)),50)
        x=update({},snap(300,{"POL":row()}))
        self.assertEqual(plan_audit(x,[])["POL"],"not_selected_capacity")
        self.assertEqual(plan_audit(x,[],[])["POL"],"not_in_eligible_inventory")
    def test_reserved_foreign_and_carry_under_crowding(self):
        old=update({},snap(300,{"KEEP":row()}))
        rows={"A"+str(i):row(20,1,1) for i in range(65)}
        rows["POL"]=row()
        x=update(old,snap(600,rows));chosen=select(x)
        self.assertIn("POL",chosen);self.assertIn("KEEP",chosen)
        self.assertEqual(len(set(chosen)),40)
        self.assertNotIn("POL",select(x,True))
    def test_no_missing_or_future_imputation(self):
        self.assertIsNone(outcome({600:(100,110)},600,900))
        frames=[{"summary":snap(300,{"POL":row()}),"publication":350,"bars":{}},
                {"summary":snap(1500,{"POL":row(1,1,1)}),"publication":1550,
                 "bars":{"POL":{600:(100,101),900:(101,106),1200:(103,104)}}}]
        x=replay(frames,1600)
        self.assertEqual(x["decisions"][0]["continuity"],["POL"])
        self.assertEqual(x["comparison"]["continuity"]["900"]["hits"],1)
        self.assertEqual(x["comparison"]["baseline"]["900"]["hits"],0)
        self.assertEqual(replay(frames,350)["comparison"]["continuity"]["900"]["pending"],1)
    def test_invalid_or_negative_data(self):
        x=update({},snap(300,{"POL":row(float("nan"),4,.5),"X":row(3,1,1)}))
        self.assertNotIn("POL",x);self.assertEqual(select(x),["X"])
if __name__=="__main__":unittest.main()
