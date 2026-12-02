"""Event-level evaluation on a common verified five-minute opportunity grid."""
from bisect import bisect_right
from collections import Counter
from surge.evaluation_core import evaluate_path,next_open
from surge.event_dataset import cluster
from surge.second_leg_replay import STEP,HORIZON,DELAY,TARGET

def event_grid(bars,decisions,signals):
    """All decision slots are labelled, independently of model selections.
    Use full observed paths to keep the event denominator comparable.
    A cluster is a transitive overlap of positive entry-to-hit intervals.
    An event can be captured by a selected positive window; early capture
    requires the signal to have been available before the cluster's first hit.
    """
    labels={};windows=[];unknown=0
    for t in decisions:
        decision=t+DELAY
        o=evaluate_path(bars,decision,next_open(decision,STEP),decision+HORIZON,
                        STEP,TARGET,missing_policy='full_horizon')
        if o is None:unknown+=1;continue
        labels[t]=o
        if o.hit:windows.append((o.entry,o.exit))
    events=cluster(windows)
    starts=[e[0] for e in events]
    result={}
    for name,selected in signals.items():
        captures=Counter();early={};late=set();n_unknown=0
        for t in selected:
            o=labels.get(t)
            if o is None:n_unknown+=1;continue
            if not o.hit:continue
            i=bisect_right(starts,o.entry)-1
            if i<0 or not events[i][0]<=o.entry<o.exit<=events[i][2]:
                raise ValueError('Positive window not assigned to an event')
            captures[i]+=1
            # First hit is the close of a 5m candle, not actual tick time.
            lead=events[i][1]-STEP-(t+DELAY)
            if lead>0:early[i]=max(early.get(i,0),lead)
            else:late.add(i)
        result[name]={'known_events':len(events),'captured_events':len(captures),
                      'early_captured_events':len(early),
                      'late_only_events':len(set(captures)-set(early)),
                      'duplicate_positive_signals':sum(max(0,n-1) for n in captures.values()),
                      'unknown_selected':n_unknown,'lead_seconds':list(early.values())}
    return {'grid':len(decisions),'unknown_grid':unknown,'positive_windows':len(windows),
            'known_events':len(events),'strategies':result}


def summarize_events(rows,strategies):
    total=sum(r['known_events'] for r in rows)
    grid=sum(r['grid'] for r in rows);unknown=sum(r['unknown_grid'] for r in rows)
    output={}
    for k in strategies:
        values=[r['strategies'][k] for r in rows]
        counts={name:sum(v[name] for v in values) for name in
                ('captured_events','early_captured_events','late_only_events',
                 'duplicate_positive_signals','unknown_selected')}
        leads=sorted(x for v in values for x in v['lead_seconds'])
        counts.update(event_recall=counts['captured_events']/total if total else None,
                      early_event_recall=counts['early_captured_events']/total if total else None,
                      mean_conservative_lead_seconds=sum(leads)/len(leads) if leads else None)
        output[k]=counts
    return {'known_events':total,'grid':grid,'unknown_grid':unknown,
            'label_coverage':(grid-unknown)/grid if grid else None,
            'positive_windows':sum(r['positive_windows'] for r in rows),
            'strategies':output,'promotion_allowed':False,
            'limitations':['Conditional recall on observable positive windows, not market-wide recall.',
                           'Transitive overlapping entry-to-hit clusters may merge nearby moves.',
                           'Early lead uses opening time of first hit candle, not trade timestamp.',
                           'Five-minute common grid includes both hourly and five-minute strategies.',
                           'No live eligibility, execution or independent validation claim.']}
