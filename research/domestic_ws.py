"""Upbit public candle WebSocket research service. No execution or private API.
Streaming bars remain provisional until independently reconciled against REST.
"""
import asyncio
import json
import time
import os
import uuid
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
from surge.cross_venue import STEP,normalize
from research.domestic_fast import inventory,request_upbit,features,rules
from surge.integrated_shadow import digest

URL="wss://api.upbit.com/websocket/v1"
KEEP=48*STEP
GRACE=15
MAX_MESSAGES=200000
MAX_BYTES=1024*1024

def subscription(markets):
    return [{"ticket":str(uuid.uuid4())},{"type":"candle.5m","codes":sorted(markets)},
            {"format":"DEFAULT"}]

class State:
    def __init__(self,rows,started):
        self.rows=rows;self.started=started;self.epoch=started
        self.bars={r["market"]:{} for r in rows.values()}
        self.received_at={m:{} for m in self.bars}
        self.connected=False;self.messages=0;self.invalid=0;self.duplicates=0;self.revisions=0
        self.gaps=0;self.last_message=None
    def begin(self,now):
        self.epoch=now;self.connected=True
        self.bars={m:{} for m in self.bars}
        self.received_at={m:{} for m in self.bars}
        self.last_message=None
    def disconnect(self):
        self.connected=False;self.gaps+=1
    def ingest(self,raw,now):
        self.messages+=1
        if not isinstance(raw,dict) or raw.get("type")!="candle.5m" or raw.get("code") not in self.bars:
            self.invalid+=1;return False
        try:
            ts=raw["timestamp"]
            if type(ts) is not int or not 0<ts/1000<=now+5:raise ValueError("Invalid timestamp")
            dt=datetime.fromisoformat(raw["candle_date_time_utc"].replace("Z","+00:00"))
            if dt.tzinfo is None:dt=dt.replace(tzinfo=timezone.utc)
            t=int(dt.timestamp())
            if t%STEP or t>now or ts/1000<t or now-t>KEEP+STEP:raise ValueError("Outside window")
            m=raw["code"]
            row={**raw,"market":m}
            b=normalize("upbit",[row],t,t+STEP,m).get(t)
            if b is None:raise ValueError("Empty bar")
            old=self.bars[m].get(t)
            if old:
                oldts,oldbar=old
                if ts<oldts:return False
                if ts==oldts:
                    if oldbar!=b:raise ValueError("Conflicting equal timestamp")
                    self.duplicates+=1;return True
                if b.v<oldbar.v or b.q<oldbar.q or b.h<oldbar.h or b.l>oldbar.l or b.o!=oldbar.o:
                    raise ValueError("Nonmonotonic candle revision")
                self.revisions+=1
            self.bars[m][t]=(ts,b);self.received_at[m][t]=now;self.last_message=now
            return True
        except (ValueError,KeyError,TypeError,AttributeError,OverflowError):
            self.invalid+=1;return False
    def prune(self,now):
        for market,rows in self.bars.items():
            for t in list(rows):
                if t<now-KEEP-STEP:
                    del rows[t]
                    self.received_at[market].pop(t,None)
    def snapshot(self,now):
        t=int(now-GRACE)//STEP*STEP
        self.prune(now)
        # Never label an uninterrupted connection as complete exchange history.
        warmed=self.connected and self.epoch<=t-24*STEP
        rows={}
        for a,r in self.rows.items():
            b={k:v[1] for k,v in self.bars[r["market"]].items() if t-48*STEP<=k<t}
            f=features(b,t) if warmed else None
            eligible=warmed and f is not None and f["return_15m"] is not None and r["status"]=="inventory_ready"
            signals=rules(f)
            rows[a]={"market":r["market"],"observed_bars":len(b),"features":f,
                     "status":"provisional" if eligible else "warming_or_insufficient",
                     "signals":signals,"research_flags":{k:eligible and v is True for k,v in signals.items()},
                     "promotion_allowed":False}
        return {"mode":"ws_candle_provisional_v1","cutoff":t,"generated_at":now,"connected":self.connected,
                "epoch":self.epoch,"warmed":warmed,"markets":len(rows),"messages":self.messages,
                "invalid":self.invalid,"duplicates":self.duplicates,"revisions":self.revisions,"gaps":self.gaps,
                "observed_markets":sum(bool(b) for b in self.bars.values()),
                "last_message":self.last_message,"rows":rows,"promotion_allowed":False,
                "limitations":["WebSocket updates are not independent proof of completed candle history.",
                               "No absent bucket is imputed; disconnect invalidates prior streaming warmup.",
                               "No trading; REST engine remains independent."]}

def atomic_json(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj,allow_nan=False),encoding="utf-8")
    os.replace(tmp,path)

async def session(state,seconds,output):
    import websockets
    stop=time.monotonic()+seconds if seconds else None
    async with websockets.connect(URL,open_timeout=12,close_timeout=5,ping_interval=20,ping_timeout=15,
                                  max_size=MAX_BYTES,max_queue=64) as ws:
        await ws.send(json.dumps(subscription(state.bars)))
        state.begin(time.time());last_save=0;initial=state.messages
        try:
            while stop is None or time.monotonic()<stop:
                try:
                    msg=await asyncio.wait_for(ws.recv(),timeout=5)
                    raw=json.loads(msg)
                    if isinstance(raw,dict) and "error" in raw:raise RuntimeError("Subscription rejected")
                    state.ingest(raw,time.time())
                except asyncio.TimeoutError:pass
                now=time.time()
                if now-last_save>=10:
                    atomic_json(output,state.snapshot(now));last_save=now
                if seconds and state.messages-initial>=MAX_MESSAGES:break
        finally:
            atomic_json(output,state.snapshot(time.time()))

async def run(seconds,output):
    rows=inventory(await asyncio.to_thread(request_upbit,"upbit","/market/all",is_details="true"))
    state=State(rows,time.time())
    if seconds:
        try:await session(state,seconds,output)
        finally:
            state.disconnect();atomic_json(output,state.snapshot(time.time()))
        if not state.messages or not any(state.bars.values()):raise RuntimeError("No valid WebSocket observations")
        return
    from websockets.exceptions import WebSocketException
    while True:
        try:
            await session(state,0,output)
        except (OSError,RuntimeError,ValueError,asyncio.TimeoutError,WebSocketException) as e:
            state.disconnect();atomic_json(output,state.snapshot(time.time()))
            # Fail closed; owner/service manager decides recovery. No automatic retries on restriction.
            raise RuntimeError("WebSocket session ended; restart requires operator policy") from e

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--seconds",type=int,default=60)
    p.add_argument("--output",default="ws-output/summary.json")
    a=p.parse_args()
    if not 0<=a.seconds<=300:raise ValueError("Smoke duration must be 0..300")
    asyncio.run(run(a.seconds,a.output))
    r=json.loads(Path(a.output).read_text())
    print("WS_RESEARCH "+json.dumps({k:v for k,v in r.items() if k!="rows"},allow_nan=False),flush=True)
if __name__=="__main__":main()
