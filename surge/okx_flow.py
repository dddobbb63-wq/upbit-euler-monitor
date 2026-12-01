"""OKX taker trade flow with completed candle reconciliation. Research only."""
import argparse,json,time
from decimal import Decimal,InvalidOperation
from pathlib import Path
from surge.derivatives_venues import PublicClient,okx_contract
from surge.futures import iso
from surge.cross_market import ASSETS

MINUTE=60000
# Small explicit subset for bounded public REST pagination.
FLOW_ASSETS=('BTC','ETH','SOL','EUL','AVNT','SUI','ARB','OP')
def missing(reason,**info):
    return dict(status='missing',reason=reason,cvd_contracts=None,buy_contract_share=None,**info)
def dec(x):
    v=Decimal(str(x))
    if not v.is_finite() or v<0: raise ValueError('invalid size')
    return v

def reconcile(rows,candles,symbol,start,end):
    cs=[r for r in candles if int(r[0])==start and len(r)>=9 and str(r[8])=='1']
    if len(cs)!=1 or end-start!=MINUTE:
        return missing('completed_candle_missing')
    expected=dec(cs[0][5])
    seen={};buy=Decimal(0);sell=Decimal(0)
    for r in rows:
        if r['instId']!=symbol: raise ValueError('trade instrument mismatch')
        t=int(r['ts'])
        if not start<=t<end: continue
        key=r['tradeId']
        side=r['side'];sz=dec(r['sz'])
        if not key or side not in ('buy','sell') or sz<=0: raise ValueError('invalid trade')
        signature=(t,side,sz,dec(r['px']))
        if key in seen:
            if seen[key]!=signature: raise ValueError('conflicting duplicate trade')
            continue
        seen[key]=signature
        if side=='buy': buy+=sz
        else: sell+=sz
    total=buy+sell
    info={'trade_count':len(seen),'observed_contracts':float(total),'expected_contracts':float(expected)}
    # Exact contract quantity reconciliation; partial pages never produce a CVD.
    if total!=expected or expected<=0:
        return missing('trade_volume_not_reconciled',**info)
    return dict(status='verified',reason=None,cvd_contracts=float(buy-sell),
                buy_contract_share=float(buy/total),buy_contracts=float(buy),
                sell_contracts=float(sell),**info)

def collect_one(client,asset,start,end,max_pages=12):
    symbol=asset+'-USDT-SWAP'
    try:
        inst=client.get('/api/v5/public/instruments',{'instType':'SWAP','instId':symbol})
        if not okx_contract(inst,asset,symbol):
            return missing('no_verified_perpetual')
        candles=client.get('/api/v5/market/candles',{'instId':symbol,'bar':'1m','limit':10})
        trades=[];cursor=None;pages=0
        for _ in range(max_pages):
            params={'instId':symbol,'limit':100,'type':'1'}
            if cursor is not None: params['after']=cursor
            page=client.get('/api/v5/market/history-trades',params)
            pages+=1
            if not page: break
            trades.extend(page)
            result=reconcile(trades,candles,symbol,start,end)
            if result['status']=='verified': return dict(result,pages=pages)
            if min(int(r['ts']) for r in page)<start: break
            new=page[-1]['tradeId']
            if new==cursor: break
            cursor=new
        return dict(reconcile(trades,candles,symbol,start,end),pages=pages)
    except (OSError,RuntimeError,ValueError,TypeError,KeyError,IndexError,InvalidOperation) as e:
        return missing(str(e)[:200])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path('cross-output'))
    args=p.parse_args()
    client=PublicClient('okx')
    records={}
    for asset in FLOW_ASSETS:
        # Allow exchange publication lag; every instrument carries its own window.
        end=(int(time.time()*1000)//MINUTE-1)*MINUTE
        start=end-MINUTE
        records[asset]=dict(collect_one(client,asset,start,end),
                            start_utc=iso(start),end_utc=iso(end))
    coverage=sum(r['status']=='verified' for r in records.values())
    report={'schema_version':'okx-flow-0.1','status':'experimental_not_validated',
            'available_at_utc':iso(int(time.time()*1000)),'verified_count':coverage,
            'records':records,'notes':['One completed minute per asset; windows can differ.',
             'CVD is signed taker contract volume, not USD, not liquidation data.',
             'Only exact candle volume reconciliation is accepted; no missing-data imputation.']}
    args.output.mkdir(parents=True,exist_ok=True)
    path=args.output/'okx_flow.json';tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)
    print('OKX flow verified:',coverage,'of',len(records))
    for a,r in records.items(): print('OKX flow status:',a,r['status'],r['reason'])
if __name__=='__main__': main()
