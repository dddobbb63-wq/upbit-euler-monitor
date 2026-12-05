import unittest
from urllib.error import HTTPError
from research.full_universe_monitor import (Lane,collection_order,collect,derive,plan,chain_status,VENUES,MAX_PER_VENUE,MAX_LAG)
from research.test_universe_discovery import snapshot,T,domestic
from research.identity_spot import CURRENCY,mapping
from surge.cross_venue import iso,STEP
from research.expanded_chain import CONTRACTS

def bars(asset):
    return [{"market":"KRW-"+asset,"candle_date_time_utc":iso(t),
             "opening_price":100,"high_price":101,"low_price":99,"trade_price":100,
             "candle_acc_trade_volume":10,"candle_acc_trade_price":1000}
            for t in range(T-48*STEP,T,STEP)]
def fixture(s=None):
    s=s or snapshot()
    def request(v,p,args):
        if (v,p,args)==CURRENCY:return [{"id":"LINK","name":"Chainlink","supported_networks":[{"id":"ethereum","contract_address":CONTRACTS["LINK"]}]},
            {"id":"NEW","name":"New Project","supported_networks":[{"id":"solana","contract_address":"mint"}]}]
        if v=="upbit":return bars(args["market"][4:])
        if v=="okx":return {"code":"0","data":[[str(T*1000),"1","2","3"]]}
        return []
    def lane(v,t,halted=None):return Lane(v,t,request,lambda:T+20,lambda x:None,halted)
    return collect(lambda:s,lane,lambda:T+20)

class FullUniverse(unittest.TestCase):
    def test_all_markets_including_caution_and_stable(self):
        r=derive(fixture(),T+30)
        self.assertEqual(set(r["rows"]),{"LINK","NEW","UNI","USDT"})
        self.assertEqual(r["states"]["upbit"],{"ready":4})
        self.assertEqual(r["eligible"]["upbit"],4)
        self.assertEqual(r["rows"]["UNI"]["domestic_status"],"caution")
        self.assertEqual(r["rows"]["USDT"]["domestic_status"],"excluded_reference_or_peg")
        self.assertFalse(r["promotion_allowed"])
    def test_new_listing_automatically_included(self):
        s=snapshot();s["requests"]["upbit"]["raw"].append(domestic("FRESH","Fresh Token"))
        r=derive(fixture(s),T+30)
        self.assertEqual(r["markets"],5)
        self.assertEqual(r["rows"]["FRESH"]["venues"]["upbit"]["status"],"ready")
        self.assertEqual(r["rows"]["FRESH"]["chain"]["status"],"chain_identity_unresolved")
    def test_no_fifty_asset_limit(self):
        s=snapshot();s["requests"]["upbit"]["raw"] += [domestic("X"+str(i),"X"+str(i)) for i in range(60)]
        r=derive(fixture(s),T+30)
        self.assertEqual(r["eligible"]["upbit"],64)
        self.assertEqual(r["states"]["upbit"]["ready"],64)
    def test_all_candidates_independent_no_identity_promotion(self):
        r=derive(fixture(),T+30)
        self.assertEqual(r["eligible"],{"upbit":4,"bithumb":1,"coinbase":2,"binance":2,"okx":2})
        self.assertEqual(r["rows"]["NEW"]["venues"]["bithumb"]["identity_status"],"name_unconfirmed")
        self.assertEqual(r["rows"]["NEW"]["venues"]["binance"]["identity_status"],"ticker_pair_candidate")
        self.assertFalse(r["rows"]["NEW"]["cross_venue_identity_verified"])
    def test_chain_ledger_not_wallet_observation(self):
        r=derive(fixture(),T+30)
        self.assertEqual(r["rows"]["LINK"]["chain"]["status"],"reviewed_registry_candidate")
        self.assertEqual(r["rows"]["NEW"]["chain"]["status"],"network_address_review_required")
        self.assertIsNone(r["rows"]["NEW"]["chain"]["exchange_netflow"])
        self.assertEqual(r["rows"]["NEW"]["chain"]["wallet_observation"],"not_collected_in_this_scan")
    def test_missing_venue_and_missing_candle_not_zero(self):
        s=snapshot();s["requests"]["binance"]["status"]="http_error"
        f=fixture(s);f["venues"]["upbit"]["NEW"]["raw"]=[]
        r=derive(f,T+30)
        self.assertEqual(r["rows"]["NEW"]["venues"]["binance"]["identity_status"],"unavailable")
        self.assertEqual(r["rows"]["NEW"]["venues"]["upbit"]["status"],"insufficient")
        self.assertIsNone(r["rows"]["NEW"]["venues"]["upbit"]["features"])
    def test_incomplete_ledger_rejected(self):
        f=fixture();del f["venues"]["upbit"]["NEW"]
        with self.assertRaises(ValueError):derive(f,T+30)
    def test_rate_limit_halts_only_lane(self):
        def req(*args):raise HTTPError("https://example.com",429,"limited",{},None)
        c=Lane("upbit",T,req,lambda:T+20,lambda x:None)
        self.assertEqual(c.get("upbit","/x",{})["status"],"http_error")
        self.assertEqual(c.get("upbit","/x",{})["status"],"venue_halted")
        self.assertEqual(c.calls,1)
    def test_budget_and_deadline(self):
        c=Lane("upbit",T,lambda *x:[],lambda:T+20,lambda x:None)
        c.calls=MAX_PER_VENUE
        self.assertEqual(c.get("upbit","/x",{})["status"],"budget_exhausted")
        c.calls=0;c.clock=lambda:T+MAX_LAG
        self.assertEqual(c.get("upbit","/x",{})["status"],"deadline")
    def test_rotation_never_drops_assets(self):
        pool=[str(i) for i in range(304)]
        for t in (T,T+1800,T+3600):
            self.assertEqual(set(collection_order(pool,t)),set(pool))
            self.assertEqual(len(collection_order(pool,t)),304)
    def test_late_receipt_and_wrong_identity(self):
        f=fixture();f["venues"]["upbit"]["LINK"]["received_at"]=T+MAX_LAG+1
        f["venues"]["upbit"]["NEW"]["raw"]=bars("OTHER")
        r=derive(f,T+MAX_LAG+2)
        self.assertEqual(r["status"],"stale")
        self.assertEqual(r["rows"]["LINK"]["venues"]["upbit"]["status"],"late_receipt")
        self.assertEqual(r["rows"]["NEW"]["venues"]["upbit"]["status"],"invalid_observation")
    def test_chain_conflict(self):
        r=chain_status("LINK",{"name":"Chainlink"},{"status":"name_match_candidate","networks":[{"id":"ethereum","contract_address":"0x"+"1"*40}]})
        self.assertEqual(r["status"],"registry_conflict")

    def test_sparse_separate_from_strict(self):
        f=fixture()
        # Remove a recent middle bucket and several baseline buckets, not endpoints.
        raw=f["venues"]["upbit"]["LINK"]["raw"]
        f["venues"]["upbit"]["LINK"]["raw"]=[b for i,b in enumerate(raw) if i not in (26,28,30,46)]
        r=derive(f,T+30)
        row=r["rows"]["LINK"]["venues"]["upbit"]
        self.assertEqual(row["status"],"insufficient")
        self.assertIsNone(row["features"])
        self.assertEqual(row["sparse_features"]["recent_observed"],2)
        self.assertEqual(row["sparse_features"]["relative_observed_volume"],1)
        self.assertEqual(r["sparse_ready"]["upbit"],4)
    def test_inventory_failure_diagnostic(self):
        s=snapshot();s["requests"]["binance"]["status"]="unavailable"
        r=derive(fixture(s),T+30)
        self.assertEqual(r["inventory_errors"]["binance"],"unavailable")
        self.assertEqual(r["identity_states"]["binance"]["unavailable"],4)
    def test_shared_inventory_size_cap_and_passthrough(self):
        from unittest.mock import patch
        from research.full_universe_monitor import inventory_request
        with patch("research.full_universe_monitor.request",return_value=["ok"]) as req:
            self.assertEqual(inventory_request("upbit","/market/all",{}),["ok"])
            req.assert_called_once_with("upbit","/market/all",{})
        with patch("research.full_universe_monitor.urlopen") as url:
            response=url.return_value.__enter__.return_value
            response.read.return_value=b'{"symbols":[]}'
            self.assertEqual(inventory_request("binance","/exchangeInfo",{}),{"symbols":[]})
            response.read.assert_called_once_with(24*1024*1024+1)
            response.read.return_value=b"x"*(24*1024*1024+1)
            with self.assertRaises(ValueError):inventory_request("binance","/exchangeInfo",{})

if __name__=="__main__":unittest.main()
