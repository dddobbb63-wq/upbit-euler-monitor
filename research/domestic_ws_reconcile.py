"""Independent WebSocket/REST reconciliation and local prospective receipt format.
No trade execution, no production promotion, no backfilled stream evidence.
"""
import json
import time
import os
from pathlib import Path
from dataclasses import asdict
from math import isclose
from collections import Counter
from surge.cross_venue import Bar,STEP,normalize
from surge.integrated_shadow import digest
from research.domestic_fast import inventory,features,rules,predict,collect,MAX_LAG
from research.domestic_fast_grade import grade

MODE="ws_rest_reconcile_v2"
LOOKBACK=24*STEP
GRACE=15

def freeze(state,t,now):
    if type(t) is not int or t%STEP or not t<=now<=t+MAX_LAG:raise ValueError("Invalid freeze time")
    return {"cutoff":t,"frozen_at":now,"epoch":state.epoch,"connected":state.connected,
            "inventory":state.rows,"gaps":state.gaps,"invalid":state.invalid,
            "bars":{m:[{"exchange_timestamp_ms":ts,"local_received_at":state.received_at[m].get(k),**asdict(b)} for k,(ts,b) in sorted(v.items())
                       if t-LOOKBACK<=k<t] for m,v in state.bars.items()}}

def parse_stream(raw,t,frozen_at):
    bars={}
    for x in raw:
        k=x["t"];ts=x["exchange_timestamp_ms"];received=x["local_received_at"]
        if type(k) is not int or k%STEP or not t-LOOKBACK<=k<t or k in bars:
            raise ValueError("Invalid stream bar")
        if (type(ts) is not int or type(received) not in (int,float) or not k<=received<=frozen_at
                or not k<=ts/1000<=received+5):raise ValueError("Invalid stream timestamp")
        b=Bar(**{f:x[f] for f in ("t","o","h","l","c","v","q")})
        # Apply the same validator used for REST rather than trusting serialized bars.
        from surge.cross_venue import iso
        row={"market":"KRW-X","candle_date_time_utc":iso(k),"opening_price":b.o,
             "high_price":b.h,"low_price":b.l,"trade_price":b.c,
             "candle_acc_trade_volume":b.v,"candle_acc_trade_price":b.q}
        bars[k]=normalize("upbit",[row],k,k+STEP,"KRW-X")[k]
    return bars

def equal(a,b):
    # Prices must match; floating-point amount tolerance is explicitly bounded.
    return (a.o,a.h,a.l,a.c)==(b.o,b.h,b.l,b.c) and all(
        x is not None and y is not None and isclose(x,y,rel_tol=1e-9,abs_tol=1e-8)
        for x,y in ((a.v,b.v),(a.q,b.q)))

def reconcile(stream,rest,now):
    t=stream["cutoff"];frozen=stream["frozen_at"]
    if type(t) is not int or t%STEP or not t+GRACE<=frozen<=now<=t+MAX_LAG or rest["cutoff"]!=t:
        raise ValueError("Cutoff or chronology mismatch")
    p=predict(rest,now)
    inv=inventory(rest["inventory"])
    old=stream["inventory"]
    if set(stream["bars"])!={r["market"] for r in old.values()} or any(r["market"]!="KRW-"+a for a,r in old.items()):
        raise ValueError("Stream inventory ledger mismatch")
    added=sorted(set(inv)-set(old));removed=sorted(set(old)-set(inv))
    changed=sorted(a for a in set(inv)&set(old) if inv[a]!=old[a])
    full=stream["connected"] and stream["epoch"]<=t-LOOKBACK
    rows={}
    for a,x in inv.items():
        m=x["market"];r=rest["records"][a];ws=parse_stream(stream["bars"].get(m,[]),t,frozen);rb={}
        identity_stable=a in old and old[a]==x
        valid=r["status"]=="received" and t<=r["received_at"]<=now and r["received_at"]>=frozen
        if valid:
            try:rb=normalize("upbit",r["raw"],t-LOOKBACK,t,m)
            except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError):valid=False
        # Compare overlapping observations even during startup; never infer absent buckets.
        common=set(ws)&set(rb) if valid else set()
        matched=[k for k in common if equal(ws[k],rb[k])]
        mismatch=len(common)-len(matched)
        rest_only=len(set(rb)-set(ws)) if valid else None
        ws_only=len(set(ws)-set(rb)) if valid else None
        covered=full and valid and identity_stable and bool(common) and not mismatch and not rest_only and not ws_only
        f=features(ws,t) if covered else None;sig=rules(f)
        eligible=covered and p["rows"][a]["eligible"] and f is not None and f["return_15m"] is not None
        rows[a]={**x,"eligible":eligible,"signals":sig,"alerts":{k:eligible and v is True for k,v in sig.items()},
                 "common_bars":len(common),"matched_bars":len(matched),"mismatch_bars":mismatch,
                 "rest_only_bars":rest_only,"ws_only_bars":ws_only,"full_window_matched":covered,
                 "inventory_stable":identity_stable,
                 "features":f,"promotion_allowed":False}
    return {"mode":MODE,"cutoff":t,"generated_at":now,"stream_sha256":digest(stream),"rest_sha256":digest(rest),
            "markets":len(rows),"rest_status":p["status"],"full_stream_window":full,
            "inventory_added":added,"inventory_removed":removed,"inventory_metadata_changed":changed,
            "rest_halted":rest["halted"],
            "common_bars":sum(x["common_bars"] for x in rows.values()),
            "matched_bars":sum(x["matched_bars"] for x in rows.values()),
            "mismatch_bars":sum(x["mismatch_bars"] for x in rows.values()),
            "comparable_markets":sum(x["common_bars"]>0 for x in rows.values()),
            "full_window_matched_markets":sum(x["full_window_matched"] for x in rows.values()),
            "eligible":sum(x["eligible"] for x in rows.values()),"rows":rows,"promotion_allowed":False}

def strict_window(p,stream):
    rows=p.get("rows") or {}
    return (p.get("rest_status")=="ready" and p.get("rest_halted") is None
            and p.get("full_stream_window") is True and stream.get("connected") is True
            and stream.get("invalid")==0 and stream.get("gaps")==0
            and not any(p.get(k) for k in ("inventory_added","inventory_removed","inventory_metadata_changed"))
            and bool(rows) and len(rows)==p.get("markets") and p.get("common_bars",0)>0
            and all(r.get("inventory_stable") is True and r.get("mismatch_bars")==0
                    and r.get("rest_only_bars")==0 and r.get("ws_only_bars")==0
                    for r in rows.values()))

def receipt(path,stream,rest,now):
    p=reconcile(stream,rest,now)
    if not p["eligible"] or not strict_window(p,stream):
        raise ValueError("No complete independent REST receipt with reconciled eligible signals")
    # The timestamp is a local clock claim, not independently attested publication.
    body={"mode":"local_ws_receipt_v1","published_at":now,"stream":stream,"rest":rest,"prediction":p,
          "external_attestation":False}
    obj={**body,"sha256":digest(body)}
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+".tmp-"+str(os.getpid()))
    try:
        with tmp.open("x",encoding="utf-8") as f:
            json.dump(obj,f,allow_nan=False);f.flush();os.fsync(f.fileno())
        os.link(tmp,path) # exclusive publication; never overwrite a cutoff
    finally:
        if tmp.exists():tmp.unlink()
    return obj

def grade_receipt(obj,now,**kwargs):
    body={k:v for k,v in obj.items() if k!="sha256"}
    if obj["sha256"]!=digest(body) or body["mode"]!="local_ws_receipt_v1":raise ValueError("Receipt digest")
    p=body["prediction"];pub=body["published_at"]
    if not p["cutoff"]<=p["generated_at"]<=pub<=now or pub-p["cutoff"]>MAX_LAG or p!=reconcile(body["stream"],body["rest"],p["generated_at"]):
        raise ValueError("Receipt verification")
    if not p["eligible"] or not strict_window(p,body["stream"]):
        raise ValueError("No complete independent REST receipt with reconciled eligible signals")
    g=grade(p,pub,now,**kwargs)
    return {"mode":"local_unattested_ws_grade_v1","source_sha256":obj["sha256"],"external_attestation":False,
            "grade":g,"promotion_allowed":False}

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("receipt");p.add_argument("--output",default="ws-grade.json")
    a=p.parse_args()
    from research.domestic_ws import atomic_json
    out=grade_receipt(json.loads(Path(a.receipt).read_text()),time.time())
    atomic_json(a.output,out)
    print("WS_LOCAL_GRADE "+json.dumps({k:v for k,v in out["grade"].items() if k!="outcomes"},allow_nan=False),flush=True)
if __name__=="__main__":main()
