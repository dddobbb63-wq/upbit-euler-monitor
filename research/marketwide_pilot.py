"""Frozen fifty-asset research cohort, with matched outcome comparisons."""
import json
import time
from pathlib import Path
from urllib.error import HTTPError
from dataclasses import asdict
from research.marketwide_spot import capture as spot_capture,derive as spot_derive
from research.expanded_chain import collect as chain_capture,derive as chain_derive,CONTRACTS,ChainCollectionError
from research.identity_spot import plan as spot_plan
from research.aligned_okx_history import data
from surge.cross_venue import normalize,STEP,fetch_pair
from surge.venue_volume import anomaly
from surge.integrated_shadow import digest,MAX_MARKET_AGE
from surge.evaluation_core import next_open
from research.wallet_reaction import reactions,HORIZONS
from surge.altcoin_coverage import PROJECTS,RESTRICTED

FAMILIES=("coinbase","okx","wallet")
MODE="marketwide_pilot_v1"
MAX_GRADE_CALLS=50
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError)

def capture():
    chain=None;error=None
    try:chain=chain_capture()
    except ChainCollectionError as e:error=e.details
    except (OSError,RuntimeError)+ERRORS as e:error={"error":type(e).__name__,"stage":"validation"}
    return {"chain":chain,"chain_error":error,"spot":spot_capture()}

def predict(s,now):
    r=spot_derive(s["spot"],now);t=r["cutoff"]
    chain=chain_derive(s["chain"],t,now)
    rows={}
    for a,spot in r["rows"].items():
        src=s["spot"]["rows"][a];signals=dict.fromkeys(FAMILIES)
        if a in r["strict_matched"]:
            req=spot_plan(a,t)["coinbase"]
            raw=data(src["coinbase"],*req,t,now)
            b=normalize("coinbase",raw,t-48*STEP,t,a+"-USD")
            f=anomaly(b,t)
            signals["coinbase"]=None if f is None else f["positive_confirmation"]
        w=spot["windows"]
        change=(spot["oi"] or {}).get("changes",{}).get("4")
        if w is not None and w["1"]["strict_returns"] is not None and change is not None:
            ret=w["1"]["strict_returns"]["upbit"]
            signals["okx"]=bool(-.01<=ret<=.02 and change>=.05)
        # Only independently reviewed project aliases may link an Ethereum observation.
        # Even then identity is provisional, not exchange contract equivalence.
        name=next((x["english_name"] for x in s["spot"]["inventory"]["requests"]["upbit"]["raw"] if x["market"]=="KRW-"+a),None)
        reviewed=isinstance(name,str) and name.strip().casefold() in PROJECTS.get(a,())
        if reviewed and a in chain["rows"]:
            signals["wallet"]=chain["rows"][a]["boundary_observed"]
        rows[a]={"eligible":spot["states"]["upbit"]=="ready","signals":signals,
                 "states":spot["states"],"chain_candidate":reviewed and a in CONTRACTS}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"source_sha256":digest(s),
            "status":r["status"],"rows":rows,"chain_status":chain["status"],
            "spot_counts":{"pool":r["name_match_pool"],"selected":len(r["selected"]),
                "strict_matched":len(r["strict_matched"]),"oi_ready":len(r["oi_ready"]),
                "strict_plus_oi":len(r["strict_plus_oi"]),"requests":r["requests"]},
            "chain_counts":{"contracts":len(CONTRACTS),"observed":len(chain["rows"]),
                "events":chain.get("events"),"calls":chain.get("calls"),"error":s["chain_error"]},
            "promotion_allowed":False,
            "limitations":["Fifty rotating name-matched candidates, not the full market at once.",
                "Baseline is observed Upbit data; neither missing overseas nor missing chain counts as absent.",
                "Wallet boundary presence and OI unsigned; no causal or trading inference.",
                "Fixed thresholds, provisional identity, no calibrated weights."]}

def validate(s,p,pub,now):
    if p!=predict(s,p["generated_at"]):raise ValueError("Prediction mismatch")
    if p["status"]!="ready" or not p["cutoff"]<=p["generated_at"]<=pub<=now or pub-p["cutoff"]>MAX_MARKET_AGE:
        raise ValueError("Invalid publication chronology")

def comparison(p,outcomes):
    eligible=sorted(a for a,r in p["rows"].items() if r["eligible"])
    if set(outcomes)!=set(eligible):raise ValueError("Outcome universe mismatch")
    common=[a for a in eligible if all(p["rows"][a]["signals"][f] is not None for f in FAMILIES)]
    def metrics(assets):
        results={}
        for h in HORIZONS:
            known=[outcomes[a][str(h)] for a in assets if outcomes[a][str(h)]["status"]=="observed"]
            n=len(assets);hits=sum(r["hit_5pct"] for r in known);u=n-len(known)
            results[str(h)]={"n":n,"hits":hits,"unknown":u,
                "hit_rate_bounds":[hits/n,(hits+u)/n] if n else None,
                "mean_net_close_return":sum(r["modeled_net_close_return"] for r in known)/len(known) if known else None}
        return results
    out={}
    for f in FAMILIES:
        observed=[a for a in eligible if p["rows"][a]["signals"][f] is not None]
        out[f]={"matched_baseline":metrics(observed),
                "present":metrics([a for a in observed if p["rows"][a]["signals"][f] is True]),
                "absent":metrics([a for a in observed if p["rows"][a]["signals"][f] is False]),
                "missing":metrics([a for a in eligible if a not in observed])}
    # Fixed joint rule: all three observed, all present, vs identical support.
    return {"baseline":metrics(eligible),"all_family_support":metrics(common),
            "all_present":metrics([a for a in common if all(p["rows"][a]["signals"][f] for f in FAMILIES)]),
            "families":out}

def grade(p,pub,now,fetch=fetch_pair):
    entry=next_open(pub,STEP);end=entry+max(HORIZONS)
    if now<end+60:raise ValueError("Outcome pending")
    if len(p["rows"])>MAX_GRADE_CALLS:raise ValueError("Unexpected cohort size")
    outcomes={};raw={};calls=0;halt=None
    for a,r in sorted(p["rows"].items()):
        if not r["eligible"]:continue
        b={};reason=None
        if halt is None:
            try:
                calls+=1;b=fetch("upbit","KRW-"+a,entry,end)
            except HTTPError as e:
                reason="HTTP "+str(e.code)
                if e.code in RESTRICTED:halt=e.code
            except (OSError,)+ERRORS:reason="collection_error"
            time.sleep(.25)
        else:reason="venue_halted"
        outcomes[a]=reactions(b,entry)
        raw[a]={"reason":reason,"bars":[asdict(b[t]) for t in sorted(b)]}
    return {"mode":"marketwide_pilot_grade_v1","publication":pub,"entry":entry,
            "calls":calls,"halted":halt,"outcomes":outcomes,"raw":raw,
            "comparison":comparison(p,outcomes),"promotion_allowed":False,
            "limitations":["Observed complete 5m outcome path after strict next open.",
                "Costs modeled, no actual fills, no parent reconciliation or causal inference."]}

def main():
    root=Path("marketwide-pilot-output");root.mkdir(exist_ok=False)
    s=capture()
    (root/"snapshot.json").write_text(json.dumps(s,allow_nan=False),encoding="utf-8")
    p=predict(s,time.time())
    (root/"prediction.json").write_text(json.dumps(p,allow_nan=False),encoding="utf-8")
    print("MARKETWIDE_PILOT "+json.dumps({k:v for k,v in p.items() if k!="rows"},allow_nan=False),flush=True)
    print("MARKETWIDE_SUPPORT "+json.dumps({"eligible":sum(r["eligible"] for r in p["rows"].values()),
          "family_observed":{f:sum(r["eligible"] and r["signals"][f] is not None for r in p["rows"].values()) for f in FAMILIES},
          "common":sum(r["eligible"] and all(x is not None for x in r["signals"].values()) for r in p["rows"].values())}),flush=True)
if __name__=="__main__":main()
