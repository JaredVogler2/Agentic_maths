"""Conditional subsampling without replacement. No fresh model calls needed.

Freeze old trees and compare with a refit on a uniform m-subset of the new training
half. All subset expectations below are exact. Hindsight envelopes are controls.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import prod, comb
from pathlib import Path
import sys, io, csv

from .ties import solve
from .design import (empirical_tree, product_tree, empirical_value, shifted,
                     ideals, sorted_marginals, restore, checked_flow)
from .empirical import D,K,marginals,BUDGETS
from .transfer import gather,readtree


def prefix_counts(paths):
    return Counter(p[:d] for p in paths for d in range(D+1))


def nominees(train, test):
    # Hindsight extremes over all source-trained optima of the two plug-in rules.
    held=prefix_counts(test)
    fit=prefix_counts(train)
    n=len(train)
    p=marginals(train)
    def value(w):
        return prod(p[d][j] for d,j in enumerate(w))*n**(D-len(w))
    for method,primary in [('joint',fit.__getitem__),('product',value)]:
        tab=solve((),max(BUDGETS)+1,primary,held.__getitem__)
        for b in BUDGETS:
            _,lo,hi,count=tab[b+1]
            yield method,b,(F(lo,len(test))-1,F(hi,len(test))-1,count)


def worst_nominees(train, test, catalog):
    # Restrict the robust control to the class actually searched.
    q,order=sorted_marginals(marginals(train))
    held=prefix_counts(test)
    for method,rows in [('robust',q),('tv',shifted(q,len(train)//16))]:
        for b in BUDGETS:
            values=[(checked_flow(t,rows),sum(held[v] for v in restore(t,order)))
                    for t in catalog[b]]
            score=max(a for a,v in values)
            same=[v for a,v in values if a==score]
            yield method,b,(F(min(same),len(test)),F(max(same),len(test)),len(same))


def possibilities(train, test, catalog):
    opts=dict()
    for m,b,r in nominees(train,test):
        opts[m,b]=r
    for m,b,r in worst_nominees(train,test,catalog):
        opts[m,b]=r
    assert len(opts)==20
    return opts


def subsets(train, m):
    tab=Counter(train)
    for x in combinations_with_replacement(sorted(tab),m):
        mass=prod(comb(tab[t],k) for t,k in Counter(x).items())
        if mass:
            yield x,mass


def subset_means(train,test,m,distribution=None):
    # Score just the first 12 selected nodes for each method, using the same
    # deterministic rule as the full-calibration comparison. Scaling the product
    # objective by m^D makes all priorities integral.
    held=prefix_counts(test)
    weights=Counter()
    scores=Counter()
    groups=0
    for x,mass in subsets(train,m):
        groups+=1
        # For the empirical joint method anything below the first tail is irrelevant.
        clipped=tuple(sorted(p[:p.index(K)] if K in p else p for p in x))
        weights['joint',clipped]+=mass
        weights['product',marginals(x)]+=mass
    denom=comb(len(train),m)
    allprefix=[a for d in range(1,D+1) for a in product(range(K),repeat=d)]
    total=Counter()
    control=Counter()
    for (method,stats),mass in weights.items():
        total[method]+=mass
        if method=='joint':
            counts=Counter(w[:d] for w in stats for d in range(1,len(w)+1))
            order=sorted(allprefix,key=lambda w:-counts[w])
        else:
            # Equal scores preserve shortest then lexicographic order.
            priorities={():1}
            for w in allprefix:
                priorities[w]=priorities[w[:-1]]*stats[len(w)-1][w[-1]]
            powers=[m**(D-d) for d in range(D+1)]
            order=sorted(allprefix,key=lambda w:-priorities[w]*powers[len(w)])
        if control[method]<12:
            if method=='joint':
                tree=empirical_tree([v+(K,)*(D-len(v)) for v in stats],K,max(BUDGETS))
            else:
                tree=product_tree(stats,max(BUDGETS))
            assert set(tree)==set(order[:max(BUDGETS)])
            control[method]+=1
        v=0
        for j,w in enumerate(order[:max(BUDGETS)],1):
            v+=held[w]
            if j in BUDGETS:
                scores[method,j]+=v*mass
                if distribution is not None:
                    distribution[method,j,v]+=mass
    assert total['joint']==total['product']==denom
    return ({k:F(v,denom*len(test)) for k,v in scores.items()},
            (groups,denom,sum(control.values())))


def run(evidence):
    panels={'0.8B':gather(evidence),'2B':gather(evidence/'larger')}
    data=io.StringIO()
    put=csv.writer(data,lineterminator='\n').writerow
    put(('source','destination','template','fit','budget','method',
         'source_on_destination','native','source_low','source_high','source_optima',
         'native_low','native_high','native_optima','new_1','new_2','new_4'))
    by=defaultdict(list)
    rows={}
    catalog={b:ideals(K,D,b) for b in BUDGETS}
    groups=sets=tests=0
    for target,(_,native,folds) in panels.items():
        source=next(k for k in panels if k!=target)
        _,old,original=panels[source]
        for (task,h),(train,test) in folds.items():
            if task=='pooled':continue
            other=original[task,h][0]
            assert len(train)==len(test)==len(other)==64
            old_bounds=possibilities(other,test,catalog)
            native_bounds=possibilities(train,test,catalog)
            recalc={}
            for count in (1,2,4):
                scores,stat=subset_means(train,test,count)
                groups+=stat[0];sets+=stat[1];tests+=stat[2]
                recalc[count]=scores
            for (method,b),interval in old_bounds.items():
                key=(task,h,b,method)
                src=old[key]
                dst=native[key]
                reported=empirical_value(readtree(src['tree_rank_strings']),test)
                fitted=F(dst['test_observed'])
                lo,hi,n=interval
                a,z,k=native_bounds[method,b]
                assert lo<=reported<=hi and a<=fitted<=z
                small=tuple(recalc[j][method,b] for j in (1,2,4)) if method in ('joint','product') else ()
                put((source,target,task,h,b,method,reported,fitted,lo,hi,n,a,z,k)+
                    (small if small else ('','','')))
                by[target,method].append((reported,fitted,lo-z,hi-a,*small))
                rows[source,task,h,b,method]=(reported,fitted)
    assert len(rows)==320
    with (evidence/'transfer.csv').open(encoding='utf-8') as f:
        for rec in csv.DictReader(f):
            if rec['template']=='pooled':continue
            key=(rec['from'],rec['template'],rec['fit'],int(rec['budget']),rec['method'])
            assert rows.pop(key)==(F(rec['new_observed']),F(rec['native_observed']))
    assert not rows
    lines=[f"Matched subsets {sets}, grouped multisets {groups}, ranking controls {tests}",
           "Within template only. Every line averages 40 budget and half comparisons.",
           "Bounds concern old minus refit. Count forced losses when even the best old optimum loses.",
           "Robust and TV ties range over ordered candidates. Product and joint range over all exact-budget trees.",
           "target method old full min_delta max_delta forced_losses subset1 subset2 subset4"]
    for (target,method),v in by.items():
        assert len(v)==40
        roots=list(zip(*v))
        averages=[sum(s)/40 for s in roots]
        forced=sum(t<0 for t in roots[3])
        lines.append(' '.join(map(str,(target,method,*averages[:4],forced,*averages[4:]))))
    return data.getvalue(),'\n'.join(lines)+'\n'


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=1:raise SystemExit("Use python -B -m scripts.refresh")
    a,b=run(Path(__file__).resolve().parents[1]/'evidence')
    print(b,end='')
    print(a,end='')
