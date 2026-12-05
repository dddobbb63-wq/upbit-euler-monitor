"""Whole-universe sparse observations and frozen prospective research rules."""
import json
import time
from collections import Counter
from statistics import median
from pathlib import Path
from math import isfinite
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
from research.full_universe_monitor import collect,derive,plan,VENUES,ERRORS,sparse,inventory_request
from research.universe_discovery import capture as inventory_capture,request
from research.aligned_okx_history import Client as InventoryClient,data
from research.identity_spot import mapping
from research.universe_chain import registry,collect_eth,collect_samples,collect_extra
from research.universe_catalog import collect_catalog
from research.wallet_reaction import reactions,HORIZONS
from surge.cross_venue import STEP,normalize,fetch_pair
from surge.integrated_shadow import digest
from surge.evaluation_core import next_open

MODE="full_universe_research_v4"
MAX_GRADE=500
def observation(a,v,s,t,now,req):
    try:
        r=s["venues"][v][a]
        raw=data(r,*req,t,now)
        if raw is None or r["received_at"]>t+900:return None
        m="KRW-"+a if v in ("upbit","bithumb") else a+"USDT" if v=="binance" else a+"-USD"
        return sparse(normalize(v,raw,t-48*STEP,t,m),t)
    except ERRORS:return None

def positive(f):
    if f is None or f["return_15m"] is None or f["relative_observed_volume"] is None:return None
    return f["return_15m"]>=.005 and f["relative_observed_volume"]>=2

def predict(s,chain,now):
    r=derive(s,now);t=r["cutoff"];inv,ids,_=mapping(s["inventory"],s["currency"],now)
    ledger=registry(r["rows"],chain.get("catalog_candidates"));rows={}
    for a,x in r["rows"].items():
        p=plan(a,t,inv,ids[a]);f={v:observation(a,v,s,t,now,req) for v,req in p.items() if v!="okx"}
        domestic=positive(f.get("upbit"))
        # Only name-matched spot candidates enter research comparison; Binance ticker-only separate.
        ext={v:positive(f.get(v)) for v in ("bithumb","coinbase")}
        oi=(x["venues"]["okx"].get("oi") or {}).get("changes",{}).get("4")
        signals={"bithumb":ext["bithumb"],"coinbase":ext["coinbase"],
                 "okx":None if oi is None else oi>=.05,"wallet":None}
        w=chain["rows"].get(a)
        if w and w["status"]=="observed_provisional" and (w.get("window") or [t+1,t+1])[1]<=t:
            matches=[z for z in ledger[a]["candidates"] if z["network"]=="ethereum" and z["address"]==w["contract"] and z["source"]=="reviewed_registry" and z["status"]=="candidate"]
            if matches:
                flows=w["tagged_flows"]["flows"]
                # Tagged boundary activity, not direction or verified exchange-wide netflow.
                signals["wallet"]=any(int(flows[v].get(k,"0"))>0 for v in ("upbit","bithumb") for k in ("unknown_in","unknown_out","inter_in","inter_out"))
        eligible=domestic is not None and x["domestic_status"]=="inventory_ready"
        # Frozen illustrative rule; no fitted weights. Missing families are never treated as negative.
        confirmed=sum(z is True for z in signals.values())
        observed=sum(z is not None for z in signals.values())
        rows[a]={"eligible":eligible,"domestic":domestic,"features":f,"signals":signals,
                 "observed_families":observed,"confirmed_families":confirmed,
                 "research_alert":bool(eligible and domestic and confirmed>=1),
                 "identity":ledger[a],"chain_observation":w,
                 "promotion_allowed":False}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"status":r["status"],
            "source_sha256":digest(s),"chain_sha256":digest(chain),"markets":len(rows),
            "coverage":r["states"],"chain_candidates":dict(Counter(c["network"] for x in ledger.values() for c in x["candidates"])),
            "chain_observed":sum(w["status"]=="observed_provisional" for w in chain["rows"].values()),
            "sampled_networks":{n:{"status":z["status"],"assets":len(z["assets"]),"calls":z["calls"]} for n,z in chain.get("sampled_networks",{}).items()},
            "catalog_status":chain.get("catalog_summary",{}).get("status","not_collected"),
            "catalog_states":chain.get("catalog_summary",{}).get("states",{}),
            "extra_evm":{n:{"status":z["status"],"observed":sum(w["status"]=="observed_provisional" for w in z["rows"].values()),"calls":z["calls"],"selected":len(z["rows"]),"halted":z.get("halted"),"rpc_error":z.get("rpc_error")} for n,z in chain.get("extra_evm",{}).items()},
            "eligible":sum(x["eligible"] for x in rows.values()),"alerts":sum(x["research_alert"] for x in rows.values()),
            "rows":rows,"promotion_allowed":False}

def metrics(p,outcomes):
    if set(outcomes)!=set(p["rows"]):raise ValueError("Outcome universe mismatch")
    eligible=sorted(a for a in outcomes if p["rows"][a]["eligible"])
    groups={"all":eligible,"whole_universe":sorted(outcomes),"excluded_or_unscored":sorted(set(outcomes)-set(eligible)),"domestic_signal":[a for a in eligible if p["rows"][a]["domestic"]],
            "combined_alert":[a for a in eligible if p["rows"][a]["research_alert"]]}
    for f in ("bithumb","coinbase","okx","wallet"):
        groups[f+"_support"]=[a for a in eligible if p["rows"][a]["signals"][f] is not None]
        groups[f+"_present"]=[a for a in eligible if p["rows"][a]["signals"][f] is True]
        groups[f+"_absent"]=[a for a in eligible if p["rows"][a]["signals"][f] is False]
        groups[f+"_missing"]=[a for a in eligible if p["rows"][a]["signals"][f] is None]
    result={}
    for h in map(str,HORIZONS):
        def counts(assets):
            obs=[outcomes[a][h] for a in assets if outcomes[a][h]["status"]=="observed"]
            n=len(assets);hits=sum(x["hit_5pct"] for x in obs);u=n-len(obs)
            return {"n":n,"hits":hits,"unknown":u,"hit_rate_bounds":[hits/n,(hits+u)/n] if n else None}
        result[h]={k:counts(v) for k,v in groups.items()}
        alerts=set(groups["combined_alert"]);missed=[a for a in outcomes if a not in alerts]
        result[h]["missed_or_unknown"]=counts(missed)
        total_hits=result[h]["whole_universe"]["hits"];alert_hits=result[h]["combined_alert"]["hits"]
        result[h]["observed_recall"]=alert_hits/total_hits if total_hits else None
        result[h]["known_missed_hits"]=total_hits-alert_hits
        alert_unknown=result[h]["combined_alert"]["unknown"]
        other_unknown=result[h]["missed_or_unknown"]["unknown"]
        result[h]["recall_bounds"]=[alert_hits/(total_hits+other_unknown) if total_hits+other_unknown else None,
            (alert_hits+alert_unknown)/(total_hits+alert_unknown) if total_hits+alert_unknown else None]
        result[h]["false_positive_known"]=result[h]["combined_alert"]["n"]-result[h]["combined_alert"]["unknown"]-result[h]["combined_alert"]["hits"]
    return result

def grade(p,pub,now,fetch=fetch_pair,sleep=time.sleep,max_calls=MAX_GRADE):
    if type(max_calls) is not int or not 0<=max_calls<=MAX_GRADE:raise ValueError("Invalid grade budget")
    entry=next_open(pub,STEP);end=entry+max(HORIZONS)
    if now<end+60:raise ValueError("Outcome pending")
    outcomes={};calls=0;halt=None
    for a,r in sorted(p["rows"].items()):
        b={}
        if halt is None and calls<max_calls:
            try:calls+=1;b=fetch("upbit","KRW-"+a,entry,end)
            except HTTPError as e:
                if e.code in (403,418,429,451):halt=e.code
            except (OSError,)+ERRORS:pass
            finally:sleep(.25)
        outcomes[a]=reactions(b,entry)
    return {"publication":pub,"entry":entry,"calls":calls,"halted":halt,
            "metrics":metrics(p,outcomes),"outcomes":outcomes,"promotion_allowed":False}

def main():
    root=Path("universe-research-output");root.mkdir(exist_ok=False)
    s=collect()
    r=derive(s,time.time());catalog,catalog_summary=collect_catalog(r["rows"]);ledger=registry(r["rows"],catalog)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=3) as pool:
        e=pool.submit(collect_eth,ledger,r["cutoff"]);x=pool.submit(collect_extra,ledger,r["cutoff"]);m=pool.submit(collect_samples,ledger)
        raw,chain=e.result();extra_raw,extra=x.result();sample_raw,samples=m.result()
    chain["catalog_candidates"]=catalog;chain["catalog_summary"]=catalog_summary
    raw["extra_evm"]=extra_raw;chain["extra_evm"]=extra
    raw["sampled_networks"]=sample_raw;chain["sampled_networks"]=samples
    p=predict(s,chain,time.time())
    for n,x in (("snapshot",s),("chain_raw",raw),("chain_summary",chain),("prediction",p)):
        (root/(n+".json")).write_text(json.dumps(x,allow_nan=False),encoding="utf-8")
    print("UNIVERSE_RESEARCH "+json.dumps({k:v for k,v in p.items() if k!="rows"},allow_nan=False),flush=True)
    print("CHAIN_RESEARCH "+json.dumps({"status":chain["status"],"calls":chain["calls"],"states":dict(Counter(x["status"] for x in chain["rows"].values()))},allow_nan=False),flush=True)
if __name__=="__main__":main()
