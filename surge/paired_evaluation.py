"""Paired evaluation of existing authenticated shadow outcomes. No model fitting."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
from random import Random

NAMES=('baseline','logistic','lightgbm','xgboost','ensemble')
K=3
MIN_DAYS=10
MIN_SELECTED=30
MIN_POSITIVES=20
MIN_COVERAGE=.95


def ratio(a,b):
    return a/b if b else None


def bootstrap(blocks):
    if len(blocks)<MIN_DAYS:return None
    rng=Random(42027)
    samples=[]
    for _ in range(2000):
        chosen=rng.choices(blocks,k=len(blocks))
        total=sum(x[2] for x in chosen)
        if total:samples.append(sum(x[0] for x in chosen)/total)
    samples.sort()
    return [samples[int((len(samples)-1)*q)] for q in (.025,.975)] if samples else None


def compare(report):
    if report.get('mode')!='authenticated_shadow_evaluation_research_only':
        raise ValueError('Expected authenticated evaluation report')
    results=report.get('results',[])
    audit=report.get('miss_audit',{}).get('cohorts',[])
    if len({r['artifact_id'] for r in results})!=len(results) or len({r['as_of'] for r in results})!=len(results):
        raise ValueError('Duplicate results')
    if len({r['artifact_id'] for r in audit})!=len(audit):
        raise ValueError('Duplicate audit')
    by_id={r['artifact_id']:r for r in results}
    counts={n:Counter() for n in NAMES};daily={n:defaultdict(lambda:[0,0,0]) for n in NAMES}
    positives=unknown=known=cohorts=0;days=set();excluded=Counter()
    for a in audit:
        r=by_id.get(a['artifact_id'])
        if r is None or a['as_of']!=r['as_of'] or a['published_at']!=r['published_at']:
            raise ValueError('Audit and prediction mismatch')
        if any(v['status']=='pending' for v in r['outcomes'].values()):
            excluded['pending']+=1;continue
        ranks=r['rankings']
        if set(ranks)!=set(NAMES) or any(len(v)!=K or len(set(v))!=K for v in ranks.values()):
            raise ValueError('Invalid paired rankings')
        union=set(m for v in ranks.values() for m in v)
        selected=a['selected_outcomes']
        if set(selected)!=union or any(selected[m]!=r['outcomes'][m]['status'] for m in union):
            excluded['audit_label_mismatch']+=1;continue
        c=a['counts'];p=c.get('positive',0);neg=c.get('negative',0);u=c.get('unknown',0)
        if any(type(x) is not int or x<0 for x in (p,neg,u)) or any(s not in ('positive','negative','unknown') for s in selected.values()):
            raise ValueError('Invalid outcome counts')
        if any(c.get(s,0)<n for s,n in Counter(selected.values()).items()):
            raise ValueError('Selected outcomes exceed universe')
        positives+=p;unknown+=u;known+=p+neg;cohorts+=1
        day=int(r['published_at']//86400);days.add(day)
        for n,picks in ranks.items():
            counts[n].update(selected[m] for m in picks)
            # Identical selections cancel exactly, even when the label is unknown.
            a_only=set(picks)-set(ranks['baseline'])
            b_only=set(ranks['baseline'])-set(picks)
            low=sum(selected[m]=='positive' for m in a_only)-sum(selected[m]!='negative' for m in b_only)
            high=sum(selected[m]!='negative' for m in a_only)-sum(selected[m]=='positive' for m in b_only)
            block=daily[n][day];block[0]+=low;block[1]+=high;block[2]+=K
    out={}
    selected_n=cohorts*K
    coverage=ratio(known,known+unknown)
    for n,c in counts.items():
        tp,fp,un=c['positive'],c['negative'],c['unknown']
        blocks=list(daily[n].values())
        lo=sum(x[0] for x in blocks);hi=sum(x[1] for x in blocks)
        # Worst-case and best-case recall for unknown universe labels.
        recall=[ratio(tp,positives+unknown-un),ratio(tp+un,positives+un)]
        sufficient=(len(days)>=MIN_DAYS and selected_n>=MIN_SELECTED and positives>=MIN_POSITIVES
                    and coverage is not None and coverage>=MIN_COVERAGE
                    and ratio(tp+fp,selected_n)>=MIN_COVERAGE)
        ci=bootstrap(blocks) if sufficient and lo==hi else None
        out[n]={'selected':selected_n,'true_positive':tp,'false_positive':fp,'unknown_selected':un,
                'known_precision':ratio(tp,tp+fp),'precision_bounds':[ratio(tp,selected_n),ratio(tp+un,selected_n)],
                'known_recall':ratio(tp,positives),'recall_bounds':recall,
                'known_missed_hits':positives-tp,'known_false_positive_rate':ratio(fp,known-positives),
                'paired_precision_delta_bounds':[ratio(lo,selected_n),ratio(hi,selected_n)],
                'paired_delta_95pct_day_bootstrap':ci,
                'sample_gate':'sufficient_for_exploratory_comparison' if sufficient else 'insufficient',
                'promotion_allowed':False}
    return {'mode':'paired_shadow_comparison_research_only','target':'4h_5pct',
            'cohorts':cohorts,'mature_days':len(days),'known_universe_positives':positives,
            'known_universe_labels':known,'unknown_universe_labels':unknown,'label_coverage':coverage,
            'excluded':dict(excluded),'audit_mature_total':report.get('miss_audit',{}).get('mature_total',0),
            'models':out,'limitations':['Only the bounded audited cohorts, not lifetime performance.',
                'Unknown labels remain unknown; recall bounds include unselected unknowns.',
                'Paired delta uses identical cohort budgets and cancels common picks.',
                'Day bootstrap is descriptive and suppressed when paired differences are uncertain.',
                'No threshold fitting, newer model evaluation or live promotion.']}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    result=compare(json.loads(a.input.read_text()))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    print('PAIRED_COMPARISON '+json.dumps(result),flush=True)

if __name__=='__main__':main()
