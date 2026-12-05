"""Optional finalized tagged-wallet diagnostic, not exchange-wide flow."""
from surge.market import utc
from surge.onchain_erc20 import TOKENS,Client,collect
from surge.wallet_boundary import summarize

def fetch_context(markets):
    if not set(markets)&{'KRW-'+a for a in TOKENS}:return {'status':'no_mapped_selected_asset','source':None}
    try:
        return {'status':'received','source':collect(Client(),block_count=3)}
    except (OSError,RuntimeError,ValueError,KeyError,TypeError) as e:
        return {'status':'unavailable','source':None,'reason':type(e).__name__}

def context(record,market,cutoff,now):
    a=market[4:]
    if a not in TOKENS:return {'status':'unmapped','direction':None}
    if record.get('status')!='received':return {'status':record.get('status','unavailable'),'direction':None}
    try:
        s=record['source'];start=utc(s['start_utc']).timestamp();end=utc(s['end_utc']).timestamp()
        receipt=utc(s['received_at_utc']).timestamp()
        if not start<=end<=cutoff<=now or not end<=receipt<=now or cutoff-end>3600:
            return {'status':'unaligned_or_stale','direction':None}
        r=summarize(s)['tokens'][a]
        return {'status':'partial_tagged_scope','window_end':end,'received_at':receipt,
                'large_count':r['large_count'],'flows':r['flows'],'direction':None,
                'promotion_allowed':False}
    except (ValueError,KeyError,TypeError,AttributeError):
        return {'status':'invalid_observation','direction':None}
