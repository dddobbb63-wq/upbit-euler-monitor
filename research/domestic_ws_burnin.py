"""Local fixed-slot stream/REST burn-in evidence; not uptime attestation."""
import json
import os
from pathlib import Path
from dataclasses import asdict
from surge.cross_venue import STEP, normalize
from surge.integrated_shadow import digest
from research.domestic_ws_reconcile import parse_stream,equal,LOOKBACK,strict_window
from research.domestic_fast import MAX_LAG

SLOT=1800
WINDOWS=(24,72)
MAX_DETAILS=100

def evidence(p,stream,rest,now):
    t=p["cutoff"]
    counts={k:p.get(k) for k in ("markets","common_bars","matched_bars","mismatch_bars",
           "comparable_markets","full_window_matched_markets","eligible")}
    reasons=[]
    if p.get("status")!="compared" or p.get("rest_status")!="ready" or p.get("rest_halted") is not None:
        reasons.append("rest_or_comparison_unverified")
    if not p.get("full_stream_window"):reasons.append("stream_warmup_incomplete")
    if p.get("inventory_added") or p.get("inventory_removed") or p.get("inventory_metadata_changed"):
        reasons.append("inventory_changed")
    if not stream.get("connected") or stream.get("invalid") or stream.get("gaps"):
        reasons.append("stream_quality_unverified")
    if not t<=stream["frozen_at"]<=now<=t+MAX_LAG:reasons.append("late_evidence")
    rows=p.get("rows",{})
    if not rows or len(rows)!=p.get("markets") or any(r["rest_only_bars"] is None for r in rows.values()):
        reasons.append("unverified_market")
    if not counts["common_bars"]:reasons.append("no_overlap")
    if any(r["mismatch_bars"] or r["rest_only_bars"] or r["ws_only_bars"] for r in rows.values()):
        reasons.append("bar_discrepancy")
    if not reasons and not strict_window(p,stream):reasons.append("strict_window_unverified")
    details=[]
    for a,r in sorted(rows.items()):
        if not r["mismatch_bars"]:continue
        m=r["market"]
        ws=parse_stream(stream["bars"].get(m,[]),t,stream["frozen_at"])
        rb=normalize("upbit",rest["records"][a]["raw"],t-LOOKBACK,t,m)
        for k in sorted(set(ws)&set(rb)):
            if not equal(ws[k],rb[k]) and len(details)<MAX_DETAILS:
                details.append({"market":m,"bucket":k,"stream":asdict(ws[k]),"rest":asdict(rb[k])})
    body={"mode":"local_ws_burnin_v1","cutoff":t,"observed_at":now,"counts":counts,
          "stream_epoch":stream["epoch"],"strict_window_pass":not reasons and strict_window(p,stream),
          "status":"pass" if not reasons else "degraded",
          "reasons":reasons,"discrepancies":details,"details_truncated":(counts["mismatch_bars"] or 0)>len(details),
          "stream_sha256":digest(stream),"rest_sha256":digest(rest),"promotion_allowed":False}
    return dict(body,sha256=digest(body))

def record(root,row):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    t=row["cutoff"]
    if type(t) is not int or t%SLOT:raise ValueError("Not a fixed burn-in slot")
    path=root/(str(t)+".json")
    tmp=root/(str(t)+".tmp-"+str(os.getpid()))
    try:
        with tmp.open("x",encoding="utf-8") as f:
            json.dump(row,f,allow_nan=False);f.flush();os.fsync(f.fileno())
        os.link(tmp,path)
    finally:
        if tmp.exists():tmp.unlink()

def pass_evidence(row,t):
    """Require explicit strict window proof and coherent counts, not a status label alone."""
    counts=row.get("counts") or {}
    keys=("markets","common_bars","matched_bars","mismatch_bars","comparable_markets",
          "full_window_matched_markets","eligible")
    if any(type(counts.get(k)) is not int or counts[k]<0 for k in keys):return False
    epoch=row.get("stream_epoch")
    return (row.get("strict_window_pass") is True and type(epoch) in (int,float)
            and epoch<=t-LOOKBACK and counts["markets"]>0 and counts["common_bars"]>0
            and counts["matched_bars"]==counts["common_bars"] and counts["mismatch_bars"]==0
            and 0<counts["comparable_markets"]<=counts["markets"]
            and counts["eligible"]<=counts["full_window_matched_markets"]<=counts["comparable_markets"]
            and all(isinstance(row.get(k),str) and len(row[k])==64
                    and all(ch in "0123456789abcdef" for ch in row[k])
                    for k in ("stream_sha256","rest_sha256")))

def summarize(root,now):
    root=Path(root)
    # Only fully elapsed reconciliation deadlines are required.
    last=int((now-MAX_LAG)//SLOT)*SLOT
    results={}
    for hours in WINDOWS:
        n=hours*3600//SLOT
        good=bad=missing=0
        for t in range(last-(n-1)*SLOT,last+1,SLOT):
            try:
                r=json.loads((root/(str(t)+".json")).read_text())
                body={k:v for k,v in r.items() if k!="sha256"}
                valid=(r["sha256"]==digest(body) and r["mode"]=="local_ws_burnin_v1"
                       and r["cutoff"]==t and t<=r["observed_at"]<=t+MAX_LAG
                       and r["promotion_allowed"] is False)
                if valid and r["status"]=="pass" and not r["reasons"] and pass_evidence(r,t):good+=1
                else:bad+=1
            except FileNotFoundError:missing+=1
            except (OSError,ValueError,KeyError,TypeError):bad+=1
        results[str(hours)]={"expected_slots":n,"passed":good,"degraded":bad,"missing":missing,
                             "status":"sampled_slots_pass" if good==n else "unverified"}
    return {"mode":"local_sampled_burnin_only","generated_at":now,"last_mature_cutoff":last,
            "windows":results,"promotion_allowed":False,
            "limitation":"Half-hour sampled comparisons do not prove continuous uptime; local evidence is not independently attested."}
