"""Bounded diagnostic and operator-hosted WebSocket reconciliation service."""
import asyncio
import json
import time
from pathlib import Path
from urllib.error import HTTPError
from research.domestic_ws import State,subscription,atomic_json,URL,MAX_BYTES
from research.domestic_fast import inventory,request_upbit,collect,MAX_LAG,RESTRICTED
from research.domestic_ws_reconcile import freeze,reconcile,receipt,GRACE,LOOKBACK
from surge.cross_venue import STEP
from research.domestic_ws_burnin import evidence,record,summarize

RECONCILE_INTERVAL=1800
RECEIPT_INTERVAL=21600
REFRESH_INTERVAL=300
RETRY_DELAYS=(30,60,120)

def next_smoke_cutoff(now):
    t=(int(now)//STEP+1)*STEP
    return t+STEP if t-now<25 else t

def strict_smoke_cutoff(epoch):
    # The entire two-hour closed history must be inside the subscribed epoch.
    return (int(epoch+LOOKBACK)//STEP+1)*STEP

def recovery_delay(attempt,transient):
    return RETRY_DELAYS[attempt] if transient and 0<=attempt<len(RETRY_DELAYS) else None

def is_transient(e):
    from websockets.exceptions import ConnectionClosed
    if isinstance(e,HTTPError):return False
    if isinstance(e,ConnectionClosed):
        # Missing close frame is a transport loss. Explicit policy/rate-limit
        # and try-again-later close codes are never retried automatically.
        return e.rcvd is None or e.rcvd.code in (1001,1011,1012)
    return isinstance(e,(OSError,asyncio.TimeoutError))

async def get_inventory():
    return inventory(await asyncio.to_thread(request_upbit,"upbit","/market/all",is_details="true"))

async def capture_pair(frozen):
    t=frozen["cutoff"]
    rest=await asyncio.to_thread(collect)
    if rest["halted"] in RESTRICTED:
        raise RuntimeError("REST restriction; operator intervention required")
    if rest.get("capture_status")!="collected" or rest["cutoff"]!=t:
        return {"status":"rest_unavailable_or_cutoff_mismatch","cutoff":t,"promotion_allowed":False},frozen,rest
    p=reconcile(frozen,rest,time.time())
    return {**p,"status":"compared" if p["common_bars"] else "no_overlap"},frozen,rest

async def connected_loop(state,root,smoke=False,strict_smoke=False):
    import websockets
    target=None
    async with websockets.connect(URL,open_timeout=12,close_timeout=5,ping_interval=20,ping_timeout=15,
                                  max_size=MAX_BYTES,max_queue=64) as ws:
        await ws.send(json.dumps(subscription(state.bars)))
        state.begin(time.time())
        if smoke:target=strict_smoke_cutoff(state.epoch) if strict_smoke else next_smoke_cutoff(state.epoch)
        atomic_json(root/"health.json",{"status":"connected","generated_at":time.time(),"promotion_allowed":False})
        last_save=0;last_refresh=time.monotonic();last_cutoff=None;pending=None
        try:
            while True:
                try:
                    msg=await asyncio.wait_for(ws.recv(),timeout=1)
                    raw=json.loads(msg)
                    if isinstance(raw,dict) and "error" in raw:raise RuntimeError("Subscription rejected")
                    state.ingest(raw,time.time())
                except asyncio.TimeoutError:pass
                now=time.time();t=int(now-GRACE)//STEP*STEP
                if now-last_save>=10:
                    atomic_json(root/"summary.json",state.snapshot(now));last_save=now
                due=t==target if smoke else t%RECONCILE_INTERVAL==0
                if due and t!=last_cutoff and pending is None and now-t<=60:
                    last_cutoff=t
                    pending=asyncio.create_task(capture_pair(freeze(state,t,now)))
                if pending is not None and pending.done():
                    p,frozen,rest=pending.result();pending=None
                    atomic_json(root/"reconcile.json",p)
                    audit=evidence(p,frozen,rest,time.time())
                    atomic_json(root/"reconcile-audit.json",audit)
                    print("WS_RECONCILE_AUDIT "+json.dumps(audit,allow_nan=False),flush=True)
                    if not smoke:
                        record(root/"burnin",audit)
                        atomic_json(root/"burnin-summary.json",summarize(root/"burnin",time.time()))
                    if smoke:
                        if frozen is not None:atomic_json(root/"stream-freeze.json",frozen)
                        if rest is not None:atomic_json(root/"rest-snapshot.json",rest)
                        print("WS_RECONCILE "+json.dumps({k:v for k,v in p.items() if k!="rows"},allow_nan=False),flush=True)
                        if p["status"]!="compared" or p["rest_status"]!="ready" or not p["matched_bars"]:
                            raise RuntimeError("No successful common closed candle comparison")
                        if strict_smoke and audit["status"]!="pass":
                            raise RuntimeError("Strict two-hour reconciliation did not pass")
                        return None
                    if audit["status"]=="pass" and p["status"]=="compared" and p["cutoff"]%RECEIPT_INTERVAL==0 and p["eligible"] and p["rest_status"]=="ready" and not p["inventory_added"] and not p["inventory_removed"]:
                        receipt(root/"receipts"/(str(p["cutoff"])+".json"),frozen,rest,time.time())
                    if p.get("inventory_added") or p.get("inventory_removed"):
                        return await get_inventory()
                if smoke and now>target+MAX_LAG:raise RuntimeError("Smoke deadline")
                if not smoke and pending is None and time.monotonic()-last_refresh>=REFRESH_INTERVAL:
                    rows=await get_inventory();last_refresh=time.monotonic()
                    if set(rows)!=set(state.rows) or any(rows[a]["name"]!=state.rows[a]["name"] for a in rows):return rows
                    # A warning flag can change without a listing change. Keep the
                    # socket but apply new risk metadata; reconciliation checks both.
                    state.rows=rows
        finally:
            # REST thread may still be finishing its bounded scan; do not open
            # another connection until that request lane has stopped.
            try:
                if pending is not None:
                    try:await pending
                    except RuntimeError:raise
                    except Exception:pass
            finally:
                state.disconnect()
                atomic_json(root/"summary.json",state.snapshot(time.time()))
                atomic_json(root/"health.json",{"status":"disconnected","generated_at":time.time(),"promotion_allowed":False})

async def run(root,smoke=False,strict_smoke=False):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    rows=await get_inventory();state=State(rows,time.time());attempt=0
    while True:
        try:
            replacement=await connected_loop(state,root,smoke,strict_smoke)
            if smoke:return
            if replacement is None:raise RuntimeError("Unexpected session end")
            # One controlled subscription refresh, no overlapping sockets.
            state=State(replacement,time.time());await asyncio.sleep(2)
        except Exception as e:
            delay=recovery_delay(attempt,is_transient(e)) if not smoke else None
            atomic_json(root/"health.json",{"status":"recovering" if delay else "operator_required",
                "error":type(e).__name__,"attempt":attempt,"retry_delay_seconds":delay,
                "generated_at":time.time(),"promotion_allowed":False})
            if delay is None:raise
            attempt+=1;await asyncio.sleep(delay)
            rows=await get_inventory();state=State(rows,time.time())

def main():
    import argparse
    p=argparse.ArgumentParser()
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--smoke",action="store_true")
    modes.add_argument("--strict-smoke",action="store_true")
    p.add_argument("--output",default="ws-service-output")
    a=p.parse_args()
    asyncio.run(run(a.output,a.smoke or a.strict_smoke,a.strict_smoke))
if __name__=="__main__":main()
