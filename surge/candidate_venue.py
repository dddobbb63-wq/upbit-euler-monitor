"""Candidate-linked matched exchange evidence, with diagnostic controls.
No automatic ticker-only identity mapping, FX mixing or production scoring.
"""
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from urllib.error import HTTPError
import json
import time
from surge.marketwide_close import collect as collect_market,predict as predict_market
from surge.altcoin_coverage import discover,RESTRICTED
from surge.candidate_identity import NAMES,VERSION,EVIDENCE,discover_binance,mapped,pair
from surge.cross_venue import STEP,fetch_pair,iso
from surge.integrated_shadow import market_observation,digest,timestamp,MAX_MARKET_AGE
from surge.venue_volume import anomaly
from surge.venue_fusion import overseas_bonus,OVERSEAS
from surge.onchain_erc20 import TOKENS

MODE='candidate_venue_matched_diagnostic_v1'
VENUES=('bithumb','binance','coinbase')
CONTROLS=('LINK','BIGTIME','UNI','AAVE')
MAX_POOL=4
MAX_EXTERNAL=2+(MAX_POOL+len(CONTROLS))*4
MARGIN=45

def pool(pred):
    if pred['status']!='ready':return []
    return [r['asset'] for r in sorted((r for r in pred['rows'] if r['accepted']['close_040']),
                                      key=lambda r:(-r['score'],r['asset']))[:MAX_POOL]]

def domestic_identity(source,m):
    a=m.removeprefix('KRW-')
    row=source['listing'].get(m,{})
    name=row.get('english_name')
    return a in NAMES and isinstance(name,str) and name.strip().casefold() in NAMES[a]

def targets(source,pred):
    selected=pool(pred)
    controls=['KRW-'+a for a in CONTROLS if 'KRW-'+a in pred['ready_assets'] and 'KRW-'+a not in selected]
    return selected,controls,[m for m in selected+controls if domestic_identity(source,m)]

def external_collect(source,pred):
    t=pred['cutoff'];_,_,markets=targets(source,pred)
    listings={};rows={m:{} for m in markets};halted={};errors={};calls=0
    def request(v,fn):
        nonlocal calls
        if v in halted:return 'venue_halted',None
        if time.time()>=t+MAX_MARKET_AGE-MARGIN:return 'deadline_not_collected',None
        if calls>=MAX_EXTERNAL:raise RuntimeError('External request budget exceeded')
        calls+=1
        try:return 'received',fn()
        except HTTPError as e:
            if e.code in RESTRICTED:halted[v]=e.code
            return 'http_error',None
        except (ValueError,OSError,KeyError,TypeError,IndexError,AttributeError):return 'unavailable',None
        finally:time.sleep(.25)
    if markets:
        for v in ('bithumb','coinbase'):
            status,entries=request(v,lambda v=v:discover(v))
            listings[v]={'status':status,'entries':entries,'received_at_utc':iso(time.time())}
    for m in markets:
        a=m[4:]
        for v in VENUES:
            if v=='binance':
                ls,entries=request(v,lambda:discover_binance(a))
                meta={'status':ls,'entries':entries,'received_at_utc':iso(time.time())}
            else:meta=listings[v]
            state=mapped(a,v,meta['entries']) if meta['status']=='received' else meta['status']
            r={'market':pair(a,v),'mapping_status':state,'status':state,'listing':meta}
            if state=='provisional_mapping':
                status,bars=request(v,lambda:fetch_pair(v,pair(a,v),t-24*STEP,t))
                r['status']=status
                if status=='received':
                    r.update(status='ready' if anomaly(bars,t) is not None else 'insufficient',
                             observed_bars=len(bars),received_at_utc=iso(time.time()),
                             bars=[asdict(bars[k]) for k in sorted(bars)])
            rows[m][v]=r
    return {'rows':rows,'calls':calls,'halted':halted,'budget':MAX_EXTERNAL}

def observe(a,v,r,t,now):
    if r['market']!=pair(a,v):raise ValueError('Wrong pair identity')
    meta=r['listing']
    if not t<=timestamp(meta['received_at_utc'])<=now:raise ValueError('Listing chronology')
    state=mapped(a,v,meta['entries']) if meta['status']=='received' else meta['status']
    if state!=r['mapping_status']:raise ValueError('Listing state mismatch')
    if state!='provisional_mapping':
        if r['status']!=state:raise ValueError('Unexpected unmapped observation')
        return state,None
    status,bars=market_observation(r,t,now)
    if status!='ready':return status,None
    if timestamp(meta['received_at_utc'])>timestamp(r['received_at_utc']):raise ValueError('Candle precedes listing')
    metrics=anomaly(bars,t)
    return ('observed',metrics) if metrics is not None else ('insufficient',None)

def assemble(snapshot,now):
    source=snapshot['market'];pred=snapshot['domestic_prediction']
    if pred!=predict_market(source,pred['generated_at']):raise ValueError('Domestic prediction mismatch')
    t=pred['cutoff']
    if not t<=pred['generated_at']<=now:raise ValueError('Invalid decision chronology')
    selected,controls,expected=targets(source,pred)
    ext=snapshot['external']
    if set(ext['rows'])!=set(expected) or not 0<=ext['calls']<=MAX_EXTERNAL:raise ValueError('External universe or budget mismatch')
    scores={r['asset']:r['score'] for r in pred['rows']}
    rows=[];counts=Counter()
    for m in selected+controls:
        a=m[4:];states={};metrics={}
        if m not in expected:
            states={v:'identity_unconfirmed' for v in VENUES}
            metrics=dict.fromkeys(VENUES)
        else:
            if set(ext['rows'][m])!=set(VENUES):raise ValueError('Missing venue')
            for v in VENUES:states[v],metrics[v]=observe(a,v,ext['rows'][m][v],t,now)
        bonus=overseas_bonus(metrics)
        role='candidate' if m in selected else 'control'
        counts[role+'_rows']+=1
        counts[role+'_both_overseas_observed']+=int(bonus is not None)
        for v in VENUES:counts[role+'_'+v+'_'+states[v]]+=1
        rows.append({'asset':m,'role':role,'domestic_score':scores.get(m),'states':states,
                     'observations':metrics,'overseas_bonus':bonus if role=='candidate' else None,
                     'fusion_score':scores[m]+bonus if role=='candidate' and bonus is not None else None,
                     'chain_mapping':TOKENS.get(a) if m in expected else None,
                     'chain_activity_status':'not_collected'})
    common=[r for r in rows if r['role']=='candidate' and r['overseas_bonus'] is not None]
    def top(key):return [r['asset'] for r in sorted(common,key=lambda r:(-r[key],r['asset']))[:1]]
    status='stale' if now-t>MAX_MARKET_AGE else 'diagnostic' if pred['status']!='ready' else 'ready'
    ranking={'domestic_all':selected[:1],'domestic_common':top('domestic_score'),'overseas_common':top('fusion_score')}
    return {'mode':MODE,'identity_registry':VERSION,'identity_evidence':EVIDENCE,'source_sha256':digest(snapshot),'cutoff':t,'generated_at':now,'status':status,
            'rows':rows,'counts':dict(counts),'rankings':ranking,'competitive':len(common)>=2,
            'rank_changed':ranking['domestic_common']!=ranking['overseas_common'],
            'market_requests':source['logical_requests'],'external_requests':ext['calls'],
            'promotion_allowed':False,'limitations':['Provisional reviewed project name and spot pair identity; no token contract equivalence proof.',
                'Control assets are never candidates. Missing data is not zero or negative evidence.',
                'Both Binance and Coinbase required on exactly the same closed 5m window; Bithumb is diagnostic.',
                'Unsigned volume/return evidence is not signed buying; different currencies not pooled.',
                'Onchain address mapping only, no current chain activity or flow score.',
                'Diagnostic capture, not validated predictive performance or live trading.']}

def main():
    root=Path('candidate-venue-output');root.mkdir(exist_ok=False)
    market=collect_market();pred=predict_market(market,time.time())
    source={'market':market,'domestic_prediction':pred,'external':external_collect(market,pred)}
    report=assemble(source,time.time())
    for name,x in [('snapshot',source),('summary',report)]:
        (root/(name+'.json')).write_text(json.dumps(x,allow_nan=False),encoding='utf-8')
    print('CANDIDATE_VENUE '+json.dumps(report,allow_nan=False),flush=True)
if __name__=='__main__':main()
