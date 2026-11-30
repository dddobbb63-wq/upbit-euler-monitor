"""Bounded public OKX liquidation stream observation (not market-wide totals)."""
import argparse,json,time,math
from pathlib import Path
from surge.futures import iso
from surge.cross_market import ASSETS

URL='wss://ws.okx.com/ws/v5/public'
SUB={'channel':'liquidation-orders','instType':'SWAP'}

def parse_message(msg,received):
    if msg.get('arg',{}).get('channel')!='liquidation-orders': return []
    result=[]
    for row in msg.get('data',[]):
        symbol=row.get('instId','')
        if symbol not in {a+'-USDT-SWAP' for a in ASSETS}: continue
        for d in row.get('details',[]):
            try:
                t=int(d['ts']); size=float(d['sz']); price=float(d['bkPx'])
                side=d['side']; position=d.get('posSide')
                if not (0<t<=received and math.isfinite(size) and size>0 and math.isfinite(price) and price>0): continue
                if side not in ('buy','sell'): continue
                if position not in ('long','short'): position=None
                result.append({'symbol':symbol,'event_utc':iso(t),'received_utc':iso(received),
                               'order_side':side,'reported_position_side':position,
                               'contracts':size,'bankruptcy_price':price})
            except (KeyError,ValueError,TypeError,OverflowError): continue
    return result

def sample(seconds=60):
    import websocket
    start=int(time.time()*1000); events=[]; acknowledged=False; error=None
    sock=None
    try:
        sock=websocket.create_connection(URL,timeout=10)
        sock.send(json.dumps({'op':'subscribe','args':[SUB]}))
        deadline=time.monotonic()+seconds
        last_ping=time.monotonic()
        while time.monotonic()<deadline:
            sock.settimeout(min(5,max(.1,deadline-time.monotonic())))
            try: raw=sock.recv()
            except websocket.WebSocketTimeoutException:
                if time.monotonic()-last_ping>=15:
                    sock.send('ping');last_ping=time.monotonic()
                continue
            if raw=='pong':continue
            if not raw: raise RuntimeError('connection closed')
            msg=json.loads(raw)
            if msg.get('event')=='error':raise RuntimeError('subscription error '+str(msg.get('code')))
            if msg.get('event')=='subscribe' and msg.get('arg',{}).get('channel')==SUB['channel']:
                acknowledged=True
            if acknowledged:
                events.extend(parse_message(msg,int(time.time()*1000)))
    except Exception as e:
        error=str(e)[:200]
    finally:
        if sock is not None:
            try:sock.close()
            except Exception:pass
    end=int(time.time()*1000)
    return {'schema_version':'okx-liquidation-sample-0.1',
            'status':'sampled' if acknowledged and error is None else 'partial_or_unavailable',
            'subscription_acknowledged':acknowledged,'started_utc':iso(start),'ended_utc':iso(end),
            'requested_seconds':seconds,'error':error,'observed_event_count':len(events),'events':events,
            'notes':['Public feed sample only, not a complete liquidation history.',
                     'No events in a sample does not mean zero exchange liquidations.',
                     'Contract sizes are not comparable across instruments; bankruptcy price is not fill price.',
                     'No inferred USD liquidation value or production scoring.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seconds',type=int,choices=range(15,121),default=60)
    p.add_argument('--output',type=Path,default=Path('cross-output'))
    a=p.parse_args();report=sample(a.seconds)
    a.output.mkdir(parents=True,exist_ok=True)
    path=a.output/'okx_liquidation_sample.json';tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');tmp.replace(path)
    print('OKX liquidation sample:',report['status'],'events:',report['observed_event_count'],'error:',report['error'])
    if report['status']!='sampled':raise SystemExit('Liquidation sample not verified')
if __name__=='__main__':main()
