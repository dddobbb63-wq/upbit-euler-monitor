"""Bounded read-only premerge live probe. Never publishes or trades."""
import json
import time
from pathlib import Path
from research import live_price as p

def assess(s, now, selected=None):
    q = {m:p.quote(s,m,now) for m in ("KRW-BTC","KRW-MPLX")}
    # An inactive coin can be a valid observed but stale row, not an API failure.
    structural = (s.get("market_count",0) and s.get("observed_count") == s["market_count"]
                  and not s["missing_markets"] and not s["errors"] and s["halted"] is None
                  and s["calls"] <= p.MAX_CALLS)
    expected = selected or ("KRW-BTC","KRW-MPLX")
    return {"structure_ok":bool(structural),
            "required_quotes_fresh":all(q[m]["status"]=="fresh" for m in expected),
            "quotes":q,"scope":s["scope"],"market_count":s["market_count"],
            "observed_count":s["observed_count"],"fresh_count":s["fresh_count"],
            "calls":s["calls"],"halted":s["halted"],"errors":s["errors"],
            "captured_at":s["captured_at"]}

def main():
    full=p.collect()
    a=assess(full,time.time())
    print("LIVE_FULL "+json.dumps(a,allow_nan=False),flush=True)
    p.write(Path("live-price-probe/full.json"),full)
    # No fallback or new requests following a venue restriction.
    if full["halted"] is not None or not a["structure_ok"]:
        return 2
    time.sleep(1)
    selected=p.collect(["KRW-MPLX"])
    b=assess(selected,time.time(),("KRW-MPLX",))
    p.write(Path("live-price-probe/selected.json"),selected)
    print("LIVE_SELECTED "+json.dumps(b,allow_nan=False),flush=True)
    result={"full":a,"selected":b}
    # If both snapshots describe the same trade, prices must match exactly.
    x=a["quotes"]["KRW-MPLX"];y=b["quotes"]["KRW-MPLX"]
    same=x.get("trade_at") is not None and x.get("trade_at")==y.get("trade_at")
    parity=(not same or x.get("last_observed_price")==y.get("last_observed_price"))
    monotonic=(x.get("trade_at") is not None and y.get("trade_at") is not None
               and y["trade_at"]>=x["trade_at"])
    result.update(same_trade=same,same_trade_price_parity=parity,monotonic_trade=monotonic,
                  passed=bool(a["structure_ok"] and a["required_quotes_fresh"] and b["structure_ok"]
                              and b["required_quotes_fresh"] and parity and monotonic))
    p.write(Path("live-price-probe/summary.json"),result)
    print("LIVE_RESULT "+json.dumps(result,allow_nan=False),flush=True)
    return 0 if result["passed"] else 2

if __name__=="__main__":
    raise SystemExit(main())
