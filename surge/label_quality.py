"""Conservative parent/child coverage classification for research labels."""
from surge.ingest import subframe_mismatches
from surge.market import FRAMES


def reconcile(store,market,parent,child,start,end):
    frame=FRAMES[parent];step=frame.seconds
    if not step or start%step or end%step or start>=end:
        raise ValueError('Unaligned reconciliation interval')
    parents=store.bars(market,parent,start,end)
    children=store.bars(market,child,start,end)
    ranges=(store.ranges(market,parent),store.ranges(market,child))
    mismatches={t for t,_ in subframe_mismatches(parent,child,parents,children,*ranges,start,end)}
    covered={b.t for b in parents if b.t not in mismatches and
             all(any(a<=b.t and b.t+step<=z for a,z in rr) for rr in ranges)}
    bars={b.t:b for b in children if frame.floor(b.t) in covered}
    return bars,covered,mismatches
