"""Time-aligned diagnostic combination; no production score or historical signal."""
from collections import Counter
import math
from surge.realtime_trades import MINUTE, MAX_LAG

MAX_CUTOFF_AGE=90_000
MAX_EVIDENCE_AGE=120_000
REQUIRED=('1','3')
OPTIONAL=('5','15')

def index(rows):
    out={}
    for r in rows:
        m=r['market']
        if not isinstance(m,str) or not m.startswith('KRW-') or m in out:
            raise ValueError('Invalid or duplicate market')
        out[m]=r
    return out

def valid_int(x):return type(x) is int and x>=0

def flow_state(row,width):
    w=(row.get('accumulation_research') or {}).get(width) or {}
    if w.get('status')!='aggregate_checked_research':return None
    if type(w.get('research_flag')) is not bool:raise ValueError('Invalid flow flag')
    return w['research_flag']

def combine(tape,checked,book,now):
    if tape.get('mode')!='research_only' or checked.get('mode')!='post_capture_research_only' or book.get('mode')!='orderbook_research_only':
        raise ValueError('Unexpected source mode')
    end=tape['closed_end_ms'];decision=tape['decision_at_ms'];ready=checked['reconciled_at_ms'];bt=book['decision_at_ms']
    if (not all(valid_int(v) for v in (end,decision,ready,bt,now)) or end%MINUTE
        or not end<=decision<=ready<=now or not bt<=now
        or checked['closed_end_ms']!=end or checked['source_decision_at_ms']!=decision):
        raise ValueError('Mismatched source chronology')
    source=index(tape['rows']);verified=index(checked['rows']);books=index(book['rows'])
    unchecked=checked['unchecked_markets']
    if len(set(unchecked))!=len(unchecked) or set(verified)&set(unchecked) or set(verified)|set(unchecked)!=set(source):
        raise ValueError('Incomplete reconciliation ledger')
    if not set(books)<=set(source):raise ValueError('Unexpected book market')
    rows=[]
    for m in sorted(source):
        r=verified.get(m) or {};b=books.get(m) or {}
        flags={w:flow_state(r,w) for w in REQUIRED+OPTIONAL} if r.get('status')=='checked' else dict.fromkeys(REQUIRED+OPTIONAL)
        wall=None;reason='book_missing_or_stale'
        if (book.get('termination')=='duration_limit' and b.get('status')=='observed_unreconciled'
            and valid_int(b.get('book_event_at_ms')) and valid_int(b.get('book_received_at_ms'))):
            event=b['book_event_at_ms'];received=b['book_received_at_ms']
            if (end<=event<=decision and end<=received<=bt<=decision
                and -1000<=received-event<=MAX_LAG and 0<=bt-received<=MAX_LAG
                and decision-received<=MAX_CUTOFF_AGE and now-received<=MAX_EVIDENCE_AGE):
                w=b.get('wall_research') or {}
                if w.get('status') not in (None,'first_book','unknown_pair','ambiguous_trade_timing','conflicting_trade'):
                    if type(w.get('persistent_research_flag')) is not bool:raise ValueError('Invalid wall flag')
                    wall=w['persistent_research_flag'];reason='book_observed'
            else:reason='book_time_alignment_failed'
        stale=decision-end>MAX_CUTOFF_AGE or now-decision>MAX_EVIDENCE_AGE
        if stale:status='stale_source'
        elif any(flags[k] is None for k in REQUIRED):status='flow_unknown'
        elif not all(flags[k] for k in REQUIRED):status='flow_not_confirmed'
        elif wall is None:status='flow_only_book_unknown'
        elif not wall:status='flow_only_book_not_confirmed'
        else:status='joint_research_watch'
        rows.append({'market':m,'status':status,'flow_flags':flags,'wall_flag':wall,'book_reason':reason,
                     'baseline_flow_watch':not stale and all(flags[k] is True for k in REQUIRED),
                     'joint_research_watch':status=='joint_research_watch','promotion_allowed':False})
    return {'mode':'aligned_accumulation_book_research_v1','closed_end_ms':end,
            'original_trade_decision_ms':decision,'book_decision_ms':bt,
            'available_at_ms':now,'reconciled_at_ms':ready,'market_count':len(rows),
            'counts':dict(Counter(r['status'] for r in rows)),'rows':rows,
            'promotion_allowed':False,
            'limitations':['Separate public streams; aggregate checking is not proof of individual trade completeness.',
                           'REST reconciliation occurs after capture. No backdated signal or causal attribution.',
                           '1m and 3m flow windows required; 5m and 15m are context only.',
                           'No calibrated probability, execution, or production ranking.']}
