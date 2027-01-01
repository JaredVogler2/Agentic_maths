"""Exact minimum fixed readings before the nominal budget is supplied.
The planner receives group summaries only. It never receives a prefix tree.
After choosing indices, decoding uses the selected counts and the budget.
"""
from collections import Counter
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path


def plan(rows):
    """Compute a minimum fixed set and the maximal unsafe scenarios."""
    n = len(rows)
    I = max(a+v for *_,items in rows for a,v in items)
    N = [P+M for _,P,_,M,*_ in rows]+[I]
    H = list(accumulate((u-M+A for _,_,_,M,A,u,_ in rows),initial=0))
    prefix = list(accumulate(N,max))
    suffix = list(accumulate([p-h for p,h in zip(N,H,strict=True)][::-1],max))[::-1]
    block = [0]
    candidates = {}
    for j,(_,P,B,M,A,u,items) in enumerate(rows):
        block.append(j+1 if H[j]<H[j+1] else block[j])
        for a,v in items:
            k = B+v+max(A,a)-1
            z = B+v+A+a-1-H[j+1]
            assert z+H[j]<=k<=z+H[j+1]
            if k>=prefix[j] and z>=suffix[j+1]:
                candidates[k,z] = j
    points = []
    marked = set()
    for k,z in sorted(candidates,reverse=True):
        if points and z<=points[-1][1]:
            continue
        points.append((k,z))
        j = candidates[k,z]
        if H[j]==H[j+1] or k<z+H[j+1]:
            marked.add(block[j])
        if k>z+H[j]:
            marked.add(block[j+1])
    marked.discard(block[n])
    return tuple(sorted(marked)),H,points


def reserve(prepared,C,shown):
    """Exact conservative reserve from a dict of selected X values only."""
    indices,H,points = prepared
    largest = C-1
    for k,z in points:
        threshold = z+H[-1]
        for i in indices:
            threshold = min(threshold,max(k,z+H[i])+shown[i])
        largest = max(largest,threshold)
    return largest+1-C


def run():
    if __package__:
        from . import aggregate, disclosure, fixed_counts, sharing
    else:
        import aggregate, disclosure, fixed_counts, sharing
    results = {}
    for path,kind in (('','primary'),('overlap','overlap')):
        folder = sharing.BASE/path
        results[kind] = {}
        previous = json.loads((sharing.BASE/'fixed_counts.json').read_text())[kind]
        for source in sharing.NAMES:
            totals = Counter()
            hist = Counter()
            checks = sha256()
            for ov,di,p,d,h in sharing.read(folder,source):
                rows = aggregate.groups(p,d)
                prepared = plan(rows)
                wanted = prepared[0]
                # No use of h or C before requested positions are fixed.
                curve,C,W = aggregate.observe(p,d,h,rows)
                fixed = fixed_counts.rule(rows,C)
                assert set(fixed)<=set(wanted)
                shown = {j:curve[j]-rows[j][3] for j in wanted}
                recovered = reserve(prepared,C,shown)
                truth = aggregate.maxima(rows,curve)[2]-C
                assert recovered==truth>=W-C
                lo,hi = disclosure.constrained(rows,curve,C,fixed)
                lower = max(0,aggregate.maxima(rows,lo)[2]-C)
                upper = max(0,aggregate.maxima(rows,hi)[2]-C)
                assert lower<=truth<=upper and (lower>0)==(upper>0)
                totals['groups']+=1
                totals['available']+=len(rows)
                totals['select_before_budget']+=len(wanted)
                totals['select_given_budget']+=len(fixed)
                totals['more_when_budget_unknown']+=len(wanted)>len(fixed)
                totals['ambiguous_amount_given_budget_binary_rule']+=upper>lower
                totals['max_ambiguity_given_budget_binary_rule']=max(
                    totals['max_ambiguity_given_budget_binary_rule'],upper-lower)
                totals['conservative_positive']+=truth>0
                totals['amount_sum_pages']+=truth
                hist[str(len(wanted))]+=1
                checks.update((','.join(map(str,wanted))+' '+str(recovered)+'\n').encode('ascii'))
            assert totals['select_given_budget']==previous[source]['selected']
            assert totals['conservative_positive']==previous[source]['positive']
            results[kind][source]=dict(totals=dict(totals),histogram=dict(hist),digest=checks.hexdigest())
    return results


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    print(json.dumps(run(),indent=2,sort_keys=True))
