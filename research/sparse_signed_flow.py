"""Sparse sole-up-closes rescue diagnostic on an authenticated frozen snapshot.

Late tape retrieval is retrospective, not an original prospective decision.
"""
from collections import Counter
from pathlib import Path
import json
import os
import time
from urllib.error import HTTPError
from surge.cross_venue import normalize,STEP
from surge.integrated_shadow import timestamp
from surge.microstructure_research import Client,collect_trades,normalize_ticks,reconcile,trade_metrics
from surge.microstructure_audit import flow_gate
from research.sparse_miss_attribution import source,decisions
from research.sparse_receipts import PINS

MAX_POOL=4
MAX_CALLS=36

def pool(rows):
    # One already-selected control, up to three additional rescue candidates.
    # Alphabetical ordering is fixed, not fitted or based on outcomes.
    control=sorted(m for m,r in rows.items() if r['reasons']['original']=='selected')[:1]
    rescue=sorted(m for m,r in rows.items() if r['state']=='sparse_ready'
                  and r['base_failed']==['up_closes'])
    selected=rescue[:MAX_POOL-len(control)]
    return {'control':control,'rescue':selected,'rescue_total':len(rescue)}

def confirmation(metrics):
    three=flow_gate(metrics['3'])
    five=metrics['5']['recent']
    if three=='insufficient_support' or five['buy_share'] is None:
        return 'insufficient_support'
    return 'confirmed' if three=='positive_confirmation' and five['buy_share']>=.55 and five['cvd_krw']>0 else 'not_confirmed'

def verify(record,s,m,t,now):
    st=record.get('status','unavailable')
    if st!='verified':return {'status':st,'confirmation':None}
    received=timestamp(record['received_at_utc'])
    if timestamp(record['cutoff_utc'])!=t or not t<=received<=now:
        raise ValueError('Invalid tape chronology')
    original=normalize('upbit',s['rows'][m]['m5'],t-600,t,m)
    parents=normalize('upbit',record['candles'],t-600,t,m)
    if set(original)!=set(range(t-600,t,STEP)) or original!=parents:
        return {'status':'original_parent_mismatch_or_missing','confirmation':None}
    rows,covered=normalize_ticks(record['pages'],m,t-600,t,received)
    if not covered or not reconcile(rows,parents,t-600,t):raise ValueError('Unverified tape')
    metrics=trade_metrics(rows,t)
    if metrics!=record['metrics'] or len(rows)!=record['observed_trades']:
        raise ValueError('Tape metric mismatch')
    return {'status':'verified','confirmation':confirmation(metrics),'metrics':metrics,
            'received_at':received}

def diagnose(s,p,pub,client,collector=collect_trades,clock=time.time):
    rows=decisions(s,p);selected=pool(rows);t=p['cutoff'];evidence={};result={}
    if clock()<pub:raise ValueError('Original publication is in the future')
    for role in ('control','rescue'):
        for m in selected[role]:
            if client.halted is not None:r={'status':'venue_halted'}
            elif client.calls>=MAX_CALLS-8:r={'status':'budget_not_collected'}
            else:
                try:r=collector(client,m,t)
                except HTTPError as e:r={'status':'http_error','http_status':e.code}
                except (OSError,ValueError,TypeError,KeyError,IndexError):r={'status':'unavailable'}
            evidence[m]=r
            v=verify(r,s,m,t,clock())
            result[m]={'role':role,**v,
                'diagnostic_rescue':role=='rescue' and v['confirmation']=='confirmed'}
    if client.calls>MAX_CALLS:raise ValueError('Logical request budget exceeded')
    return {'mode':'sparse_signed_flow_retrospective_diagnostic','cutoff':t,
            'original_publication':pub,'evaluated_at':clock(),'pool':selected,'rows':result,
            'evidence':evidence,'requests':client.calls,'halted':client.halted,
            'promotion_allowed':False,'limitations':[
                'One previously published 32-market cohort; tape retrieved after publication.',
                'No prospective rescue claim or outcomes evaluated; no original prediction changes.',
                'Only sole up_closes failure is eligible; all other gates unchanged.',
                'At most four markets, selected alphabetically within role; unprobed candidates remain unknown.',
                'Two last observed five-minute parents must match original snapshot and complete tick pagination.',
                'Minimum prior 3m buy 1M KRW, ten trades per 3m window, recent turnover 3M, buy share 60%, acceleration 2x, positive CVD; 5m buy share 55% and positive CVD.',
                'Aggressor side is not wallet ownership. No historical orderbook reconstruction, trade execution or live scoring.']}

def main():
    root=Path('sparse-signed-flow-output');root.mkdir(exist_ok=False)
    now=time.time();record,s=source(os.environ['GITHUB_REPOSITORY'],PINS[0],now)
    r=diagnose(s,record['prediction'],record['receipt']['published_at'],Client())
    r['receipt']=record['receipt']
    (root/'summary.json').write_text(json.dumps(r,allow_nan=False),encoding='utf-8')
    print('SPARSE_SIGNED_FLOW '+json.dumps({k:v for k,v in r.items() if k!='evidence'},allow_nan=False),flush=True)
if __name__=='__main__':main()
