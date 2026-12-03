"""Authenticated batch audit of fixed marketwide receipts; never label pending outcomes."""
import json
import os
import subprocess
import time
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from surge.marketwide_close import restore,validate,MODELS
from surge.altcoin_prospective import assess
from surge.second_leg_replay import HORIZON

# Explicit pinned research inputs. Add new immutable receipts without selecting
# them based on outcome. A code change requires a separate evaluator revision.
PINS=(
 {'run':47011089162,'artifact':15673979173,'head':'4aca5f10d3fea0ab7c18f003fdfced1df9f85865',
  'digest':'sha256:d870c61daacda8203cbefd4c4837028f9711fe9a130f0fe3665a2155824665de'},
 {'run':47047452157,'artifact':15690712887,'head':'b90ee2f9b687c030b1254dad6e6289ba5dda3d7d',
  'digest':'sha256:ba247b647922959e9ea45bb591c16c4425cddfaf854636b854aeae98fd896817'},
)

def code_parity(head):
    # Check all executable source except this new independent audit module.
    # Git exit 1 means a difference; any error is fatal, not ignored.
    subprocess.run(['git','diff','--exit-code',head,'HEAD','--','surge/',
                    ':(exclude)surge/marketwide_receipt_batch.py'],check=True,capture_output=True)

def load(repo,pin,now):
    code_parity(pin['head'])
    # The original validator checks exact run head; supply only the pinned
    # historical head after verifying code parity, not current checkout SHA.
    with patch.dict(os.environ,{'GITHUB_SHA':pin['head']}):
        s,p,r=restore(repo,pin['run'])
    if r['artifact_id']!=pin['artifact'] or r['sha256']!=pin['digest']:
        raise ValueError('Pinned receipt identity mismatch')
    pub=validate(s,p,r,now)
    return {'run':pin['run'],'receipt':r,'prediction':p,'publication':pub}

def evaluate_one(record,now,evaluator=assess):
    p=record['prediction'];pub=record['publication']
    ranks=p['rankings']
    result={'run':record['run'],'receipt':record['receipt'],'cutoff':p['cutoff'],
            'publication':pub,'ready_count':p['ready_count'],'eligible_count':p['eligible_count'],
            'rankings':ranks,'groups':None,'outcomes':{}}
    if now<pub+HORIZON+60:
        result['status']='pending'
    elif not any(ranks.values()):
        result['status']='mature_no_selection'
        result['groups']={k:{'selected':0,'positive':0,'negative':0,'unknown':0,
                             'precision_bounds':None} for k in MODELS}
    else:
        out=evaluator(p,pub,now,market_for=lambda m:m)
        result.update(status='mature_evaluated',groups=out['groups'],outcomes=out['outcomes'])
    return result

def aggregate(rows):
    counts={k:Counter() for k in MODELS};states=Counter();days=set();seen=set();ids=set()
    for r in rows:
        if r['cutoff'] in seen or r['receipt']['artifact_id'] in ids:raise ValueError('Duplicate receipt cohort')
        seen.add(r['cutoff']);ids.add(r['receipt']['artifact_id']);states[r['status']]+=1
        if r['status']=='pending':continue
        if r['status'] not in ('mature_no_selection','mature_evaluated'):raise ValueError('Invalid receipt state')
        if set(r['groups'])!=set(MODELS):raise ValueError('Invalid models')
        any_selected=False
        for k in MODELS:
            g=r['groups'][k]
            vals={x:g[x] for x in ('positive','negative','unknown')}
            if any(type(v) is not int or v<0 for v in vals.values()) or sum(vals.values())!=g['selected'] or g['selected']!=len(r['rankings'][k]):
                raise ValueError('Invalid outcome counts')
            counts[k].update(vals);any_selected|=bool(g['selected'])
        if any_selected:days.add(int(r['publication']//86400))
    models={}
    for k,c in counts.items():
        p,n,u=(c[x] for x in ('positive','negative','unknown'));total=p+n+u;known=p+n
        models[k]={'selected':total,'positive':p,'negative':n,'unknown':u,
                   'known_precision':p/known if known else None,
                   'label_coverage':known/total if total else None,
                   'precision_bounds':[p/total,(p+u)/total] if total else None}
    return {'cohorts':len(rows),'receipt_states':dict(states),'mature_selected_days':len(days),
            'models':models,'promotion_allowed':False}

def main():
    root=Path('marketwide-batch-output');root.mkdir(exist_ok=False)
    now=time.time();repo=os.environ['GITHUB_REPOSITORY']
    loaded=[load(repo,p,now) for p in PINS]
    # Validate all receipts before requesting any outcomes.
    if len({r['prediction']['cutoff'] for r in loaded})!=len(loaded):raise ValueError('Duplicate cohort')
    rows=[evaluate_one(r,now) for r in sorted(loaded,key=lambda r:r['publication'])]
    report={'mode':'marketwide_receipt_batch_research_only','evaluated_at':now,'rows':rows,
            'summary':aggregate(rows),'pins':PINS,
            'limitations':['Explicit pinned subset; not lifetime or market-wide event recall.',
                           'No-selection and pending cohorts never become negative predictions.',
                           'One-off top-three comparisons; no independence or profitability claim.',
                           'Mature outcomes use strict observed 5m path, not actual fills.',
                           'No new schedule, trading or live promotion.']}
    (root/'summary.json').write_text(json.dumps(report,allow_nan=False),encoding='utf-8')
    print('MARKETWIDE_BATCH '+json.dumps(report,allow_nan=False),flush=True)
if __name__=='__main__':main()
