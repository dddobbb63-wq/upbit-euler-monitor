"""Research-only matched candle coverage; never impute missing trades."""
import json
import time
from pathlib import Path
from math import isfinite
from research.aligned_okx_history import (
    ASSETS, STEP, MAX_CALLS, MAX_AGE, collect, data, plan, perp_bars,
    normalize, listing, mapped, okx_contract, oi_history,
)
ERRORS=(ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError)

def coverage(spot, perp, cutoff, hours):
    if hours not in (1,4) or type(cutoff) is not int or cutoff%STEP:
        raise ValueError("Unaligned window")
    grid=list(range(cutoff-hours*3600,cutoff,STEP))
    first,last=grid[0],grid[-1]
    s=set(grid)&spot.keys()
    p=set(grid)&perp.keys()
    both=s&p
    # Exact boundary prices are needed even for endpoint-only diagnostic.
    def endpoint(bars):
        if first not in bars or last not in bars:
            return None
        o,c=bars[first][0],bars[last][1]
        if not all(isfinite(x) and x>0 for x in (o,c)):
            raise ValueError("Invalid endpoint")
        value=c/o-1
        if not isfinite(value):
            raise ValueError("Invalid return")
        return value
    full=len(both)==len(grid)
    sr,pr=endpoint(spot),endpoint(perp)
    return {"expected":len(grid),"spot_observed":len(s),"perp_observed":len(p),
            "matched_observed":len(both),"spot_missing":sorted(set(grid)-s),
            "perp_missing":sorted(set(grid)-p),
            "status":"complete" if full else "endpoint_only" if sr is not None and pr is not None else "boundary_missing",
            "strict_spot_return":sr if full else None,
            "strict_perp_return":pr if full else None,
            "endpoint_spot_return":sr,"endpoint_perp_return":pr,
            "endpoint_return_gap":pr-sr if sr is not None and pr is not None else None}

def inspect(snapshot,now):
    t=snapshot["cutoff"]
    if type(t) is not int or t%STEP or not t<=now or not 0<=snapshot["calls"]<=MAX_CALLS or set(snapshot["rows"])!=set(ASSETS):
        raise ValueError("Invalid snapshot")
    raw=data(snapshot["listing"],"upbit","/market/all",{"is_details":"true"},t,now)
    entries=listing("upbit",raw) if raw is not None else None
    out={}
    for a in ASSETS:
        row={"mapping":mapped(a,"upbit",entries),"status":"unavailable","windows":None,"oi":None,"errors":{}}
        out[a]=row
        if row["mapping"]!="provisional_mapping":
            row["status"]="mapping_blocked"
            continue
        expected=plan(a,t)
        requests=snapshot["rows"][a]
        if set(requests)!=set(expected):
            row["errors"]["requests"]="request universe mismatch"
            continue
        payload={}
        for k,req in expected.items():
            try:
                payload[k]=data(requests[k],*req,t,now)
            except ERRORS as e:
                row["errors"][k]=type(e).__name__
                payload[k]=None
        try:
            identity=payload["instrument"] is not None and okx_contract(payload["instrument"],a,a+"-USDT-SWAP")
        except ERRORS as e:
            row["errors"]["instrument"]=type(e).__name__
            identity=False
        if not identity:
            row["status"]="contract_unconfirmed"
            continue
        try:
            if payload["oi"] is not None:
                row["oi"]=oi_history(payload["oi"],t)
        except ERRORS as e:
            row["errors"]["oi"]=type(e).__name__
        bars={}
        for k in ("spot","perp"):
            if payload[k] is None:
                continue
            try:
                if k=="spot":
                    b=normalize("upbit",payload[k],t-14400,t,"KRW-"+a)
                    bars[k]={ts:(v.o,v.c) for ts,v in b.items()}
                else:
                    bars[k]=perp_bars(payload[k],t)
            except ERRORS as e:
                row["errors"][k]=type(e).__name__
        if set(bars)=={"spot","perp"}:
            row["windows"]={str(h):coverage(bars["spot"],bars["perp"],t,h) for h in (1,4)}
            row["status"]="coverage_observed"
    return {"mode":"aligned_coverage_diagnostic","cutoff":t,
            "generated_at":now,"status":"stale" if now-t>MAX_AGE else "diagnostic",
            "rows":out,"requests":snapshot["calls"],"promotion_allowed":False,
            "limitations":["Endpoint-only returns do not imply continuous prices or tradeability.",
                           "Exact observed boundaries only; no forward fill or interpolation.",
                           "OI is unsigned; endpoint-only comparisons are excluded from strict returns.",
                           "Fixed controls, no outcome labels, no predictive uplift claim."]}

def main():
    root=Path("aligned-coverage-output")
    root.mkdir(exist_ok=False)
    s=collect()
    (root/"snapshot.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    report=inspect(s,time.time())
    (root/"summary.json").write_text(json.dumps(report,allow_nan=False),encoding="utf-8")
    print("ALIGNED_COVERAGE "+json.dumps(report,allow_nan=False),flush=True)

if __name__=="__main__":
    main()
