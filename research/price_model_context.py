"""Read-only current quote + published model handoff; no signal promotion."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from datetime import datetime
from zipfile import BadZipFile
from research import live_price as lp
from surge.gpt_handoff import build
from surge.shadow_auto_eval import api, artifacts, download, members

WORKFLOW = ".github/workflows/live-price.yml"
LIMIT = 12
MAX_ZIP = 2 * 1024 * 1024
MAX_GAP = 420
def stamp(s):
    d = datetime.fromisoformat(s.replace("Z","+00:00"))
    if d.tzinfo is None: raise ValueError("missing timezone")
    return d.timestamp()

def trusted(run, rid, branch, owner_id=None):
    event=run.get("event")
    allowed=event in ("schedule","workflow_dispatch","push") or (event=="issues" and owner_id is not None and (run.get("actor") or {}).get("id")==owner_id)
    return (run.get("head_branch")==branch and allowed
            and run.get("run_attempt")==1 and run.get("path","").split("@")[0]==WORKFLOW
            and (run.get("repository") or {}).get("id")==rid
            and (run.get("head_repository") or {}).get("id")==rid
            and re.fullmatch("[a-f0-9]{40}",run.get("head_sha","")) is not None)

def audit(runs, now):
    """Observed schedule creation gaps, not a reconstruction of missing cron slots."""
    scheduled=sorted((r for r in runs if r["event"]=="schedule"),key=lambda r:stamp(r["created_at"]))
    delays=[];gaps=[];last=None
    for r in scheduled:
        t=stamp(r["created_at"])
        if last is not None:gaps.append(t-last)
        last=t
        if r.get("run_started_at"):
            delay=stamp(r["run_started_at"])-t
            if delay>=0:delays.append(delay)
    completed=[r for r in scheduled if r.get("status")=="completed"]
    return {"scheduled_observed":len(scheduled),"completed":len(completed),
            "successful":sum(r.get("conclusion")=="success" for r in completed),
            "success_rate":sum(r.get("conclusion")=="success" for r in completed)/len(completed) if completed else None,
            "max_queue_seconds":max(delays,default=None),"max_creation_gap_seconds":max(gaps,default=None),
            "gaps_over_7min":sum(g>MAX_GAP for g in gaps),
            "seconds_since_last_creation":now-last if last is not None else None,
            "scope":"latest 12 trusted workflow runs; creation gaps are not exact missed slots",
            "surge_miss_rate":None}

def verify_snapshot(s, published, run_started, now):
    if s.get("mode")!=lp.MODE or s.get("production_signal") is not None or s.get("promotion_allowed") is not False:
        raise ValueError("invalid snapshot mode")
    if s.get("halted") is not None or s.get("coverage_status")!="complete" or s.get("errors"):
        raise ValueError("incomplete or restricted capture")
    start,cap=s["started_at"],s["captured_at"]
    if not all(lp.positive(v) for v in (start,cap,published,run_started,now)) or not run_started<=start<=cap<=published<=now:
        raise ValueError("invalid publication chronology")
    rows=s["rows"]
    if not isinstance(rows,dict) or len(rows)!=s["market_count"] or len(rows)!=s["observed_count"] or not 1<=len(rows)<=lp.MAX_MARKETS:
        raise ValueError("coverage mismatch")
    count=0
    for m,v in rows.items():
        if (not lp.market_ok(m) or not isinstance(v,dict) or v.get("market")!=m
            or v.get("source") not in ("upbit_ticker","upbit_trades")
            or not all(lp.positive(v.get(k)) for k in ("price","trade_at","received_at"))
            or not v["trade_at"]<=v["received_at"]<=cap or v["received_at"]<start):
            raise ValueError("invalid quote row")
        count+=lp.fresh(v,cap)
    if count!=s["fresh_count"] or s["missing_markets"] or set(s["stale_markets"])!={m for m,v in rows.items() if not lp.fresh(v,cap)}:
        raise ValueError("freshness ledger mismatch")
    return s

def choose(market, sources, now):
    choices=[]
    for name,s,receipt in sources:
        q=lp.quote(s,market,now)
        if q.get("status")=="fresh":
            choices.append((q["trade_at"],q["received_at"],name,q,receipt))
    if not choices:return {"market":market,"status":"hold","current_price":None,"reason":"no_fresh_verified_quote"}
    # Newest actual trade wins, but conflicting prices at one trade timestamp fail closed.
    best=max(x[0] for x in choices)
    same=[x for x in choices if x[0]==best]
    if len({x[3]["current_price"] for x in same})!=1:
        return {"market":market,"status":"hold","current_price":None,"reason":"same_trade_price_conflict"}
    _,_,name,q,receipt=max(same,key=lambda x:(x[1],x[2]))
    return {**q,"capture_path":name,"receipt":receipt}

def fuse(handoff,sources,now,requested=()):
    groups=handoff.get("watch_rankings",{}) if handoff["status"]=="model_ready" else handoff.get("historical_watch_rankings",{})
    universe=set(requested)
    universe.update(r["market"] for rs in groups.values() for r in rs)
    universe.update(r["market"] for r in handoff.get("signals",[]))
    quotes={m:choose(m,sources,now) for m in sorted(universe)}
    enriched={}
    for target,rs in groups.items():
        enriched[target]=[]
        for r in rs:
            q=quotes[r["market"]];p=r.get("price_at_collection")
            drift=q["current_price"]/p-1 if q["status"]=="fresh" and lp.positive(p) else None
            enriched[target].append({**r,"quote":q,"price_drift_since_model":drift})
    ready=sum(q["status"]=="fresh" for q in quotes.values())
    return {"schema":"price_model_context_v1","checked_at":now,
            "model_status":handoff["status"],"model_hold_reasons":handoff.get("hold_reasons",[]),
            "model_source_ref":handoff.get("source_ref"),"model_as_of":handoff.get("as_of_utc"),
            "status":"context_ready" if handoff["status"]=="model_ready" and ready==len(quotes) and ready else "hold",
            "rankings":enriched,"quotes":quotes,"fresh_quote_count":ready,"requested_count":len(quotes),
            "source_signal_count":handoff.get("source_signal_count"),
            "production_signal":None,"promotion_allowed":False,
            "limitations":["Ranks are unchanged; fresh quotes do not refresh candle features or authorize trades.",
                           "Price drift and quote availability are not measured surge recall."]}

def load(repo, clock=time.time):
    meta=api(f"repos/{repo}");branch=meta["default_branch"];rid=meta["id"]
    data=api(f"repos/{repo}/actions/workflows/live-price.yml/runs?branch={branch}&per_page={LIMIT}")
    rr=[r for r in data["workflow_runs"] if trusted(r,rid,branch,(meta.get("owner") or {}).get("id"))]
    sources=[];rejected=[];receipts=[]
    # Read latest three successful captures only; no use of PR probe artifacts.
    for r in [x for x in rr if x["conclusion"]=="success"][:3]:
        try:
            aa=artifacts(repo,r,f"live-price-{r['id']}-1",MAX_ZIP)
            if len(aa)!=1:raise ValueError("missing or ambiguous artifact")
            pub=stamp(aa[0]["created_at"])+1
            now=clock()
            if not 0<=now-pub<=3600:raise ValueError("outside inspection window")
            # Verify collector and workflow bytes against this reviewed checkout.
            for path in ("research/live_price.py",WORKFLOW):
                raw=api(f"repos/{repo}/contents/{path}?ref={r['head_sha']}",raw=True)
                if raw!=Path(path).read_bytes():raise ValueError("collector source mismatch")
            a,z=download(repo,aa[0],r,rid,MAX_ZIP)
            s=json.loads(members(z,{"latest.json":MAX_ZIP})["latest.json"])
            now=clock()
            verify_snapshot(s,pub,stamp(r["run_started_at"]),now)
            receipt={"run_id":r["id"],"artifact_id":a["id"],"digest":a["digest"],
                     "source_ref":r["head_sha"],"published_at":pub,"capture_at":s["captured_at"],
                     "publication_delay_seconds":pub-s["captured_at"]}
            receipts.append(receipt)
            sources.append(("github_verified_artifact",s,receipt))
        except (KeyError,TypeError,ValueError,OSError,RuntimeError,subprocess.SubprocessError,BadZipFile) as exc:
            rejected.append({"run_id":r["id"],"reason":str(exc)[:180] if isinstance(exc,ValueError) else type(exc).__name__})
    return sources,{**audit(rr,clock()),"verified_receipts":receipts,"rejected":rejected}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--market",action="append",default=[])
    p.add_argument("--direct",action="store_true",help="optional authorized direct public API, no restriction bypass")
    a=p.parse_args()
    if not all(map(lp.market_ok,a.market)):p.error("invalid KRW market")
    repo=os.environ["GITHUB_REPOSITORY"]
    sources,health=load(repo)
    direct=None
    if a.direct:
        direct=lp.collect(a.market or None)
        if direct["halted"] is None and direct["coverage_status"]=="complete":
            sources.append(("direct_upbit",direct,None))
        elif direct["halted"] is not None:
            sources=[] # fail closed on explicit venue restriction
    meta=api(f"repos/{repo}")
    ref=api(f"repos/{repo}/git/ref/heads/{meta['default_branch']}")["object"]["sha"]
    raw=api(f"repos/{repo}/contents/output/surge_latest.json?ref={ref}",raw=True)
    now=time.time()
    model=build(json.loads(raw),now,ref,hashlib.sha256(raw).hexdigest())
    out=fuse(model,sources,now,a.market)
    out["operations"]=health
    out["direct_status"]=None if direct is None else direct["status"]
    lp.write(a.output,out)
    print("PRICE_HANDOFF "+json.dumps(out,allow_nan=False),flush=True)
    return 0 # HOLD is an explicit diagnostic, not a model success signal
if __name__=="__main__":
    raise SystemExit(main())
