"""Point-in-time spot/perpetual research fusion. No trading or live scores."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from surge.cross_market import ASSETS, VENUES, STEP
from surge.cross_publication_eval import stamp, validated_features

MAX_AGE = 2700
MAX_GAP = 1800
HORIZONS = (1,4,24)
FILES = {'spot':'cross_latest.json','binance':'futures_latest.json',
         'alternatives':'derivatives_venues.json','history':'okx_oi_changes.json',
         'flow':'okx_flow.json','liquidation':'okx_liquidation_sample.json'}
SCHEMAS = {'spot':'cross-market-0.3','binance':'futures-0.1','alternatives':'derivatives-0.1',
           'history':'oi-history-0.1','flow':'okx-flow-0.1','liquidation':'okx-liquidation-sample-0.1'}


def number(x):
    return float(x) if type(x) in (float,int) and math.isfinite(x) else None


def fresh(t,decision,age=MAX_AGE):
    return 0 <= decision-t <= age


def source_time(report,decision,field='available_at_utc'):
    if not report or not report.get(field):
        return None
    t=stamp(report[field])
    return t if fresh(t,decision) else None


def change(x):
    v=number(x)
    return v if v is not None and v>-1 else None


def history_changes(history,asset,oi,symbol,available):
    if not history or not history.get('source_available_utc'):
        return {}
    if int(stamp(history['source_available_utc']))!=int(available):
        return {}
    row=history.get('records',{}).get(asset,{})
    if (row.get('status')!='ok' or row.get('symbol')!=symbol
        or row.get('open_interest_base')!=oi.get('open_interest_base')
        or int(stamp(row['timestamp_utc']))!=int(stamp(oi['timestamp_utc']))):
        return {}
    t=int(stamp(oi['timestamp_utc']))
    result={}
    for h in HORIZONS:
        c=row.get('changes',{}).get(str(h))
        if not c:
            continue
        ref=stamp(c['reference_utc'])
        known=stamp(c['reference_available_utc'])
        if (ref<t and ref<=known<=available and
            abs(t-ref-h*3600)<=300 and c['elapsed_seconds']==t-ref):
            result[str(h)]=change(c['change'])
    return result


def derivative(report,venue,asset,decision,spot_cutoff,history):
    available=source_time(report,decision)
    if available is None or spot_cutoff is None:
        return None
    cutoff=stamp(report['as_of_utc'])
    if not (cutoff<=available and abs(cutoff-spot_cutoff)<=MAX_GAP):
        return None
    symbol=asset+'-USDT-SWAP' if venue=='okx' else asset+'USDT'
    row=report.get('records',{}).get(asset,{})
    if row.get('symbol')!=symbol:
        return None
    result={'symbol':symbol,'source_available_utc':report['available_at_utc'],
            'oi':None,'funding':None,'premium':None}
    oi=row.get('oi',{})
    if oi.get('status')=='ok':
        t=stamp(oi['timestamp_utc'])
        base=number(oi.get('open_interest_base'))
        upper=available if venue=='okx' else cutoff
        if (t<=upper and fresh(t,decision) and abs(t-spot_cutoff)<=MAX_GAP
                and base is not None and base>0):
            changes=history_changes(history,asset,oi,symbol,available) if venue=='okx' else {
                str(h):change(oi.get(f'oi_change_{h}h')) for h in HORIZONS}
            result['oi']={'timestamp_utc':oi['timestamp_utc'],'base_quantity':base,
                          'change':{str(h):changes.get(str(h)) for h in HORIZONS}}
    f=row.get('funding',{})
    if f.get('status')=='ok':
        t=stamp(f['settled_at_utc'])
        rate=number(f.get('last_settled_rate'))
        interval=number(f.get('last_interval_hours'))
        if t<=cutoff and fresh(t,decision,86400) and rate is not None:
            result['funding']={'settled_at_utc':f['settled_at_utc'],'rate':rate,
                               'interval_hours':interval if interval and interval>0 else None}
    p=row.get('premium',{})
    if venue=='binance' and p.get('status')=='ok':
        t=stamp(p['timestamp_utc'])
        value=number(p.get('mark_index_premium'))
        if t<=available and fresh(t,decision) and abs(t-spot_cutoff)<=MAX_GAP and value is not None:
            result['premium']={'timestamp_utc':p['timestamp_utc'],'mark_index_premium':value}
    return result


def verified_flow(report,asset,decision,cutoff):
    available=source_time(report,decision)
    if available is None or cutoff is None:
        return None
    row=report.get('records',{}).get(asset,{})
    if row.get('status')!='verified':
        return None
    start,end=map(stamp,(row['start_utc'],row['end_utc']))
    buy,sell,total,expected,cvd,share=[number(row.get(k)) for k in
        ('buy_contracts','sell_contracts','observed_contracts','expected_contracts','cvd_contracts','buy_contract_share')]
    if (end-start!=60 or end>available or not fresh(end,decision)
            or abs(end-cutoff)>MAX_GAP or None in (buy,sell,total,expected,cvd,share)
            or min(buy,sell)<0 or total<=0 or total!=expected
            or not math.isclose(buy+sell,total,rel_tol=1e-10)
            or not math.isclose(buy-sell,cvd,rel_tol=1e-10,abs_tol=1e-10)
            or not 0<=share<=1 or not math.isclose(buy/total,share,rel_tol=1e-10)):
        return None
    return {'start_utc':row['start_utc'],'end_utc':row['end_utc'],
            'cvd_contract_fraction':cvd/total,'buy_contract_share':share,
            'window_seconds':60,'source_available_utc':report['available_at_utc']}


def liquidation_sample(report,decision,cutoff):
    if not report or cutoff is None or report.get('status')!='sampled' or not report.get('subscription_acknowledged') or report.get('error'):
        return None,{}
    start,end=map(stamp,(report['started_utc'],report['ended_utc']))
    if not start<end or not fresh(end,decision) or abs(end-cutoff)>MAX_GAP:
        return None,{}
    events=report['events']
    if report['observed_event_count']!=len(events):
        raise ValueError('Liquidation sample count mismatch')
    counts={}
    for row in events:
        t,received=map(stamp,(row['event_utc'],row['received_utc']))
        symbol=row['symbol']
        if not (t<=received and start<=received<=end and symbol in {a+'-USDT-SWAP' for a in ASSETS}):
            raise ValueError('Invalid liquidation sample observation')
        counts[symbol]=counts.get(symbol,0)+1
    return {'started_utc':report['started_utc'],'ended_utc':report['ended_utc'],
            'meaning':'feed_sample_not_total'},counts


def fuse(inputs,decision):
    for name,report in inputs.items():
        if name not in SCHEMAS:
            raise ValueError('Unknown input')
        if report is not None and report.get('schema_version')!=SCHEMAS[name]:
            # Restricted Binance responses have no version, no usable records.
            if not (name=='binance' and report.get('status')=='unavailable' and not report.get('records')):
                raise ValueError('Unexpected source schema: '+name)
    spot=inputs.get('spot')
    available=source_time(spot,decision)
    cutoff=stamp(spot['as_of_utc']) if available is not None else None
    if cutoff is not None and (cutoff%STEP or cutoff>available or not fresh(cutoff,decision)):
        cutoff=None
    alternatives=(inputs.get('alternatives') or {}).get('venues',{})
    reports={'binance':inputs.get('binance'),'bybit':alternatives.get('bybit'),'okx':alternatives.get('okx')}
    sample,counts=liquidation_sample(inputs.get('liquidation'),decision,cutoff)
    records={}
    for asset in ASSETS:
        prices={}
        if cutoff is not None:
            for v,row in spot['records'].get(asset,{}).items():
                if v not in VENUES:
                    raise ValueError('Unexpected spot venue')
                f=validated_features(row,v,asset,int(cutoff))
                if f['status']=='ok':
                    prices[v]={k:f.get(k) for k in ('return_15m','return_1h','return_4h','volume_ratio_1h','volume_basis')}
        derivatives={v:derivative(report,v,asset,decision,cutoff,inputs.get('history'))
                     for v,report in reports.items()}
        flow=verified_flow(inputs.get('flow'),asset,decision,cutoff)
        local=prices.get('upbit',{}).get('return_1h')
        flags={}
        for v,d in derivatives.items():
            oi=(d or {}).get('oi') or {}
            c=oi.get('change',{}).get('4')
            flags[v]=None if local is None or c is None else -.01<=local<=.02 and c>=.05
        records[asset]={'spot':prices,'derivatives':derivatives,'okx_one_minute_flow':flow,
                        'okx_sample_observed_events':counts.get(asset+'-USDT-SWAP'),
                        'flat_spot_and_oi_growth':flags}
    coverage={'spot_upbit':sum('upbit' in x['spot'] for x in records.values()),
              'oi':{v:sum(bool((x['derivatives'][v] or {}).get('oi')) for x in records.values()) for v in reports},
              'funding':{v:sum(bool((x['derivatives'][v] or {}).get('funding')) for x in records.values()) for v in reports},
              'okx_flow':sum(x['okx_one_minute_flow'] is not None for x in records.values())}
    return {'schema_version':'spot-futures-0.1','status':'research_only' if coverage['spot_upbit'] and any(coverage['oi'].values()) else 'insufficient_data',
            'decision_utc':datetime.fromtimestamp(decision,timezone.utc).isoformat(),
            'spot_cutoff_utc':spot['as_of_utc'] if cutoff is not None else None,
            'spot_available_utc':spot['available_at_utc'] if cutoff is not None else None,
            'coverage':coverage,'liquidation_sample':sample,'records':records,
            'limitations':['Local fusion generation time is not a confirmed publication receipt.',
                'Source age <=45m; spot/derivative observation gap <=30m; funding settlement age <=24h.',
                'OI is unsigned outstanding base quantity, not net longs. No cross-venue summation.',
                'Flat spot [-1%,+2%] 1h with >=5% 4h OI growth is a descriptive heuristic only.',
                'OKX CVD is one reconciled minute of perpetual trades, not spot flow or hourly CVD.',
                'No observed liquidation event is null, not zero market liquidations.',
                'No score, probability, predictive validation or trading action.']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,default=Path('cross-output'))
    p.add_argument('--output',type=Path,default=Path('cross-output/spot_futures.json'))
    a=p.parse_args()
    paths={k:a.input_dir/v for k,v in FILES.items()}
    if any(a.output.resolve()==x.resolve() for x in paths.values()):
        p.error('Output must not overwrite inputs')
    inputs={k:json.loads(x.read_text()) if x.is_file() else None for k,x in paths.items()}
    report=fuse(inputs,datetime.now(timezone.utc).timestamp())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=a.output.parent) as temp:
        path=Path(temp)/'report.json'
        path.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
        path.replace(a.output)
    print('Spot-futures coverage:',json.dumps(report['coverage']))


if __name__=='__main__':
    main()
