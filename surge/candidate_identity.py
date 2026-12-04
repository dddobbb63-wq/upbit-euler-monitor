"""Versioned, provisional candidate-only identity extension.
Existing frozen PROJECTS and their retrospective comparisons remain unchanged.
Public price pages and project names do not prove a spot listing or network equivalence.
"""
import json
from urllib.error import HTTPError
from surge.altcoin_coverage import PROJECTS,pair as old_pair,mapped as old_mapped,discover_binance as old_binance,listing
from surge.cross_venue import BASE,QUOTE,get

VERSION='candidate-identity-2026-12-03-v2'
ADDITIONS={'PROM':('prom',),'XPL':('plasma',)}
NAMES={**PROJECTS,**ADDITIONS}
EVIDENCE={
 'PROM':{'upbit':'https://datalab.upbit.com/assets/PROM/summary','project':'https://prom.io/',
         'binance':'https://www.binance.com/en/support/announcement/detail/1aede0b598724f359c1e273c63568277',
         'network_scope':'Prom native token; Ethereum and other representations not established by this registry'},
 'XPL':{'upbit':'https://datalab.upbit.com/assets/XPL/summary',
        'project':'https://www.plasma.to/insights/plasma-mainnet-beta-and-xpl',
        'binance':'https://www.binance.com/en/support/announcement/detail/b00f28d55c924614b1953484c64dd6f9',
        'coinbase_reference':'https://www.coinbase.com/price/xpl',
        'network_scope':'Plasma native token; not an Ethereum ERC20 mapping'}
}

def pair(asset,venue):
    if asset in PROJECTS:return old_pair(asset,venue)
    if asset not in ADDITIONS or venue not in BASE:raise ValueError('Unmapped pair')
    return 'KRW-'+asset if venue in ('upbit','bithumb') else asset+'USDT' if venue=='binance' else asset+'-USD'

def mapped(asset,venue,entries):
    if asset in PROJECTS:return old_mapped(asset,venue,entries)
    market=pair(asset,venue)
    if entries is None:return 'listing_unavailable'
    row=entries.get(market)
    if row is None:return 'pair_not_listed'
    if row['status'] is not True:return 'pair_not_trading'
    if venue in ('upbit','bithumb'):
        name=row.get('name')
        if not isinstance(name,str) or name.strip().casefold() not in ADDITIONS[asset]:
            return 'project_name_unconfirmed'
        c=row.get('caution')
        if c=='CAUTION' or isinstance(c,dict) and (c.get('warning') is True or any(x is True for x in (c.get('caution') or {}).values())):
            return 'market_caution'
    elif row.get('base')!=asset or row.get('quote')!=QUOTE[venue]:
        return 'pair_identity_mismatch'
    return 'provisional_mapping'

def discover_binance(asset):
    if asset in PROJECTS:return old_binance(asset)
    symbol=pair(asset,'binance')
    try:
        rows=listing('binance',get('binance','/exchangeInfo',symbol=symbol,showPermissionSets='false'))
    except HTTPError as e:
        if e.code==400:
            try:body=json.loads(e.read(4096))
            except (ValueError,OSError):body={}
            if isinstance(body,dict) and body.get('code')==-1121:return {}
        raise
    if set(rows)!={symbol}:raise ValueError('Unexpected symbol response')
    return rows
