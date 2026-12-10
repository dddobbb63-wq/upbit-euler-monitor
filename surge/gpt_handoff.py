"""Read-only GPT handoff: preserve the published model's ranks and fail closed."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re

MAX_AGE = 75 * 60
MIN_COVERAGE = .95
EXCLUDED = frozenset(('KRW-BTC','KRW-EUL','KRW-USDT','KRW-USDC','KRW-USD1',
    'KRW-DAI','KRW-USDS','KRW-USDE','KRW-USDG','KRW-PYUSD','KRW-RLUSD',
    'KRW-EURC','KRW-JPYC','KRW-XAUT'))
TARGETS = ('surge_4h','net_up_4h','24h_10pct','24h_20pct','24h_30pct','24h_50pct')
MARKET = re.compile(r'KRW-[A-Z0-9]+')
EXTERNAL = {'bithumb','binance','coinbase','etherscan'}

def stamp(value):
    d = datetime.fromisoformat(value)
    if d.tzinfo is None:
        raise ValueError('Timestamp must include timezone')
    return d.timestamp()

def number(v):
    return type(v) in (int,float) and math.isfinite(v)

def compact(row):
    flow = row.get('trade_flow') or {}
    return {'market':row['market'],'score':row['score'],
            'price_at_collection':row.get('price'),
            'ticker_timestamp_ms':row.get('ticker_timestamp_ms'),
            'signal':row.get('signal') is True,
            'reasons':row.get('reasons',[]),'risks':row.get('risks',[]),
            'filters':row.get('filters',{}),
            'buy_share':flow.get('buy_value_share') if flow.get('status')=='verified' else None}

def rows(items):
    if not isinstance(items,list):
        raise ValueError('Expected list')
    seen=set()
    for row in items:
        m=row['market']
        if not MARKET.fullmatch(m) or m in seen or not number(row['score']):
            raise ValueError('Invalid or duplicate market/score')
        seen.add(m)
    return items

def build(report,now,source_ref=None,source_sha256=None):
    if report['schema_version']!='2.1':
        raise ValueError('Unsupported source schema')
    t,a,o=(stamp(report[k]) for k in ('as_of_utc','available_at_utc','market_observed_utc'))
    if not number(now) or t%3600 or not t<=o<=a<=now:
        raise ValueError('Invalid report chronology')
    n,f,s=(report[k] for k in ('market_count','fresh_h1_count','signal_count'))
    if any(type(x) is not int for x in (n,f,s)) or not 0<=f<=n or not 0<=s<=n or n<1:
        raise ValueError('Invalid report counts')
    signals=rows(report['signals'])
    if len(signals)!=s or any(r.get('signal') is not True or r.get('signal_eligible') is not True for r in signals):
        raise ValueError('Invalid source signal list')
    top=rows(report['top_eligible'])
    if any(r.get('signal_eligible') is not True for r in top):
        raise ValueError('Invalid eligible list')
    rankings=report['forecast_watch']['rankings']
    reasons=[]
    if now-t>MAX_AGE or int(now//3600)*3600!=t:
        reasons.append('not_current_hour')
    if f/n<MIN_COVERAGE:
        reasons.append('fresh_h1_coverage_below_95pct')
    if report['ticker_error']:
        reasons.append('ticker_error')
    if report['api_errors']:
        reasons.append('api_errors_present')
    if not isinstance(source_ref,str) or not re.fullmatch(r'[0-9a-f]{40}',source_ref):
        reasons.append('publication_ref_unverified')
    groups={}
    exclusions={}
    for target in TARGETS:
        ordered=rows(rankings[target])
        groups[target]=[{'source_rank':i,'market':r['market'],'score':r['score'],
                        'surge_score':r.get('surge_score'),'price_at_collection':r.get('price')}
                        for i,r in enumerate(ordered,1) if r['market'] not in EXCLUDED]
        exclusions[target]=[r['market'] for r in ordered if r['market'] in EXCLUDED]
    actionable=not reasons
    return {'schema':'gpt_handoff_v1','source':'upbit_surge_production_report',
            'source_ref':source_ref,'source_sha256':source_sha256,
            'as_of_utc':report['as_of_utc'],'available_at_utc':report['available_at_utc'],
            'market_observed_utc':report['market_observed_utc'],
            'checked_at_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
            'age_seconds':now-t,'coverage':f/n,'market_count':n,'fresh_h1_count':f,
            'status':'model_ready' if actionable else 'hold',
            'hold_reasons':reasons,'refresh_needed':bool(reasons),
            'source_signal_count':s,'current_signal_count':s if actionable else None,
            'signals':[compact(r) for r in signals] if actionable else [],
            'watch_rankings':groups if actionable else {},
            'historical_watch_rankings':{} if actionable else groups,
            'excluded_from_altcoin_display':exclusions,
            'historical_top_eligible':[compact(r) for r in top if r['market'] not in EXCLUDED],
            'external_evidence':{'status':'not_verified','items':[]},
            'limitations':['Model scores are not probabilities; watch ranks are not signals.',
                           'Prices are collection snapshots, not live quotes.',
                           'Recheck at reading time; never use generated status as permanent freshness.',
                           'External evidence cannot create a model signal or change ranks.']}

def attach_evidence(handoff,items,now):
    """Attach timestamped, externally supplied evidence, not authenticated by this module."""
    if not isinstance(items,list):
        raise ValueError('Evidence must be a list')
    accepted=[]
    rejected=[]
    markets={r['market'] for group in ('watch_rankings','historical_watch_rankings')
             for rs in handoff[group].values() for r in rs}
    markets.update(r['market'] for r in handoff['signals'])
    for item in items:
        try:
            source=item['source'];market=item['market'];observed=stamp(item['observed_at_utc'])
            age=now-observed
            if source not in EXTERNAL or market not in markets or not 0<=age<=900:
                raise ValueError('Unsupported source, market or stale observation')
            # Require the venue instrument or chain+contract, and a traceable URL.
            if source=='etherscan':
                if item.get('chain')!='ethereum' or not re.fullmatch(r'0x[0-9a-fA-F]{40}',item.get('contract','')):
                    raise ValueError('Missing chain/contract identity')
            elif not isinstance(item.get('instrument'),str) or not item['instrument'].strip():
                raise ValueError('Missing exchange instrument')
            if not isinstance(item.get('url'),str) or not item['url'].startswith('https://'):
                raise ValueError('Missing evidence URL')
            if not isinstance(item.get('observation'),str) or not item['observation'].strip():
                raise ValueError('Missing observation')
            accepted.append({**item,'verification':'externally_supplied_unverified'})
        except (KeyError,TypeError,ValueError,AttributeError) as error:
            rejected.append(str(error))
    return {**handoff,'external_evidence':{'status':'unverified_context_only',
             'items':accepted,'rejected':rejected}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--source-ref',help='Verified default-branch commit or report blob SHA')
    p.add_argument('--evidence',type=Path)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    raw=a.source.read_bytes()
    now=datetime.now(timezone.utc).timestamp()
    out=build(json.loads(raw),now,a.source_ref,hashlib.sha256(raw).hexdigest())
    if a.evidence:
        out=attach_evidence(out,json.loads(a.evidence.read_text()),now)
    content=json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2)
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(content+'\n',encoding='utf-8')
    print(content)
if __name__=='__main__':
    main()
