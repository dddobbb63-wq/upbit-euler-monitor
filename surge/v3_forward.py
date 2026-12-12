"""Freeze V3 comparison before remote receipt publication; research only."""
from hashlib import sha256
import json
from surge.setup_trigger_risk import VERSION, plan
from surge.frozen_hypothesis_comparison import BUDGET

def freeze(source):
    rows=plan(source)
    pool={m:r for m,r in rows.items() if r is not None}
    proposed=sorted(pool,key=lambda m:(-pool[m]['combined'],m))[:BUDGET]
    baseline=sorted(pool,key=lambda m:(-pool[m]['baseline'],m))[:BUDGET]
    digest=sha256(json.dumps(pool,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    return {'mode':'v3_forward_research_only','version':VERSION,'feature_ready':len(pool),
            'status':'ready_for_comparison' if len(pool)>=BUDGET else 'insufficient_support',
            'pool_sha256':digest,'proposed':proposed,'baseline':baseline,
            'selected_scores':{m:pool[m] for m in proposed},'promotion_allowed':False}

def verify(source,report):
    """The caller must authenticate the enclosing artifact and immutable source."""
    if 'v3_forward' not in report:return False
    saved=report['v3_forward']
    if saved!=freeze(source):raise ValueError('V3 frozen comparison mismatch')
    return saved['status']=='ready_for_comparison'
