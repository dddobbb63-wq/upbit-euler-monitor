"""Authenticated read-only continuity replay and separate priority spot refresh."""
import json
import os
import time
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from research.candidate_continuity import TTL,MAX_FRESH_AGE,replay,select,precision_plan,plan_audit
from research.full_universe_monitor import VENUES,Lane,full_inventory,plan,sparse
from research.identity_spot import CURRENCY,mapping
from research.aligned_okx_history import data,oi_history
from surge.cross_venue import normalize,STEP,features
from surge.integrated_shadow import digest
from surge.shadow_auto_eval import api,runs,artifacts,download,members
from surge.market import utc

WORKFLOW="full-universe-monitor.yml"
MAX_RUNS=48
MAX_ZIP=8*1024*1024
TOTAL_ZIP=128*1024*1024
ERRORS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,OSError,RuntimeError,subprocess.SubprocessError)

def load(repo,now):
    meta=api(f"repos/{repo}");rid=meta["id"];branch=meta["default_branch"]
    rr=runs(repo,WORKFLOW,branch,rid,".github/workflows/"+WORKFLOW,MAX_RUNS)
    frames=[];excluded=[];used=0
    for r in rr:
        try:
            if r["run_attempt"]!=1 or utc(r["run_started_at"]).timestamp()<now-TTL-900:continue
            aa=artifacts(repo,r,f"full-universe-{r['id']}-1",MAX_ZIP)
            if len(aa)!=1:raise ValueError("Missing or ambiguous source")
            if used+aa[0]["size_in_bytes"]>TOTAL_ZIP:raise ValueError("Total archive cap")
            used+=aa[0]["size_in_bytes"]
            a,z=download(repo,aa[0],r,rid,MAX_ZIP)
            raw=members(z,{"snapshot.json":64*1024*1024,"summary.json":8*1024*1024})
            s,j=map(json.loads,(raw["snapshot.json"],raw["summary.json"]))
            pub=utc(a["created_at"]).timestamp()+1;t=j["cutoff"]
            if (j["mode"]!="full_krw_universe_monitor_v2" or j["status"]!="ready"
                or digest(s)!=j["source_sha256"] or not t<=j["generated_at"]<=pub<=now
                or pub<utc(r["run_started_at"]).timestamp() or t<now-TTL):
                raise ValueError("Invalid source or chronology")
            bars={}
            for asset,row in s["venues"]["upbit"].items():
                if row["status"]!="received":continue
                try:
                    b=normalize("upbit",row["raw"],t-48*STEP,t,"KRW-"+asset)
                    bars[asset]={k:(v.o,v.h) for k,v in b.items()}
                except ERRORS:continue
            frames.append({"summary":j,"publication":pub,"bars":bars,
                           "run_id":r["id"],"artifact_id":a["id"],"sha256":a["digest"]})
        except ERRORS as e:excluded.append({"run_id":r["id"],"reason":str(e)[:160]})
    return frames,excluded,used

def refresh(priority,ledger,clock=time.time):
    # Separate research cohort; do not alter the frozen fifty-asset pilot or production scoring.
    s=full_inventory();t=s["cutoff"]
    lanes={v:Lane(v,t,halted=s["halted"].get(v)) for v in VENUES}
    meta=lanes["coinbase"].get(*CURRENCY)
    inv,ids,_=mapping(s,meta,clock())
    eligible=[a for a,r in inv["rows"].items() if r.get("domestic_status")=="inventory_ready"]
    selected=precision_plan(eligible,priority,t)
    plans={a:plan(a,t,inv,ids[a]) for a in selected}
    def work(v):
        return {a:lanes[v].get(*plans[a][v]) for a in selected if v in plans[a]}
    with ThreadPoolExecutor(max_workers=len(VENUES)) as p:
        raw=dict(zip(VENUES,p.map(work,VENUES)))
    now=clock();rows={}
    for a in selected:
        rows[a]={}
        for v,req in plans[a].items():
            receipt=raw[v][a]
            try:
                payload=data(receipt,*req,t,now)
                if payload is None:rows[a][v]={"status":receipt["status"]};continue
                if v=="okx":rows[a][v]={"status":"observed","oi":oi_history(payload,t)};continue
                market="KRW-"+a if v in ("upbit","bithumb") else a+"USDT" if v=="binance" else a+"-USD"
                b=normalize(v,payload,t-48*STEP,t,market)
                rows[a][v]={"status":"observed","features":features(b,t),"sparse_features":sparse(b,t)}
            except ERRORS:rows[a][v]={"status":"invalid_observation"}
    usable=sum(bool(r.get("upbit",{}).get("sparse_features",{}).get("return_15m") is not None) for r in rows.values())
    return {"cutoff":t,"generated_at":now,"status":"stale" if now-t>900 else "ready" if usable else "insufficient",
        "selected":selected,"audit":plan_audit(ledger,selected,eligible),"rows":rows,
        "calls":{v:lanes[v].calls for v in VENUES},"halted":{v:lanes[v].halted for v in VENUES},
        "inventory":s,"currency":meta,"raw":raw,"promotion_allowed":False}

def main():
    now=time.time();root=Path("candidate-continuity-output");root.mkdir(exist_ok=False)
    frames,excluded,used=load(os.environ["GITHUB_REPOSITORY"],now)
    report=replay(frames,now)
    report["sources"]=[{"run_id":f["run_id"],"artifact_id":f["artifact_id"],"sha256":f["sha256"],
                         "cutoff":f["summary"]["cutoff"],"publication":f["publication"]} for f in frames]
    report.update(excluded_sources=excluded,archive_bytes=used,asof=now,
                  history_span_seconds=max((f["summary"]["cutoff"] for f in frames),default=0)-
                  min((f["summary"]["cutoff"] for f in frames),default=0))
    latest=max((d["cutoff"] for d in report["decisions"]),default=0)
    priority=select(report["ledger"])
    report["priority"]=priority
    report["status"]="ready" if latest and time.time()-latest<=MAX_FRESH_AGE else "stale_or_missing_source"
    if report["status"]=="ready":
        try:
            fresh=refresh(priority,report["ledger"])
            (root/"refresh.json").write_text(json.dumps(fresh,allow_nan=False))
            report["refresh"]={k:fresh[k] for k in ("cutoff","generated_at","status","selected","audit","calls","halted")}
        except ERRORS as e:report["refresh"]={"status":"failed","reason":str(e)[:160]}
    else:report["refresh"]={"status":"not_started"}
    (root/"report.json").write_text(json.dumps(report,allow_nan=False))
    print("CONTINUITY "+json.dumps({k:report[k] for k in ("status","history_span_seconds","priority","comparison","refresh")},allow_nan=False),flush=True)
if __name__=="__main__":main()
