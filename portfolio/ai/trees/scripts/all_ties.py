"""All robust training optima, including trees outside the ordered search.

Use a checked primal or dual certificate to classify multiple trees at a time.
Every unclassified tree either yields such a certificate or raises an error.
Only the reproducible set of winners, not the search path, enters the record.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction as F
import csv
import io
from itertools import product
from math import prod, lcm
from pathlib import Path
import numpy as np

from .audit import full_lp, tv_full, complete
from .design import threshold, checked_flow, empirical_value, feasible
from .empirical import D,K,marginals,BUDGETS
from .transfer import gather,readtree

WORDS = tuple(w for d in range(1,D+1) for w in product(range(K),repeat=d))
NUMBER = {w:i for i,w in enumerate(WORDS)}
assert (K, D, len(WORDS)) == (2, 6, 126)


@lru_cache(None)
def catalogue(budget):
    """Each child subtree can be empty. Otherwise its root is present."""
    @lru_cache(None)
    def sub(root, count):
        if not count:
            return ((),)
        if len(root)>D:
            return ()
        return tuple((NUMBER[root],)+left+right
                     for leftsize in range(count)
                     for left in sub(root+(0,),leftsize)
                     for right in sub(root+(1,),count-1-leftsize))
    rows = [left+right for k in range(budget+1)
            for left in sub((0,),k) for right in sub((1,),budget-k)]
    sub.cache_clear()
    assert len(set(rows)) == len(rows)
    table=np.array(rows, dtype=np.uint8)
    assert len(rows)==(1,2,5,14,42,132,429,1302,3774,10652,29538,80812,218324)[budget]
    return table


@lru_cache(None)
def atmost(b):
    # A dummy word always scores zero.
    return np.vstack([np.pad(catalogue(j), ((0,0),(0,b-j)),
                             constant_values=len(WORDS)) for j in range(b,-1,-1)])


def decode(row):
    return tuple(sorted((WORDS[i] for i in row if i!=len(WORDS)),key=lambda w:(len(w),w)))


def masses(paths):
    tab=Counter(p[:i] for p in paths for i in range(1,D+1))
    return np.array([tab[w] for w in WORDS],dtype=np.int64)


def independent(q):
    n=sum(q[0])
    assert D*n**D*max(BUDGETS)<2**60
    return np.array([prod(q[i][a] for i,a in enumerate(w))*n**(D-len(w))
                     for w in WORDS],dtype=np.int64)


def scores(table,vector):
    return np.append(vector,0)[table].sum(axis=1,dtype=np.int64)

def law_vector(law, q, score, tree, radius):
    scale=lcm(*(v.denominator for w,v in law))
    denominator=scale*sum(q[0])
    assert denominator * max(BUDGETS)<2**60
    counts=Counter()
    totals=Counter()
    for w,r in law:
        assert len(w)==D
        u=int(r*scale)
        assert u>=0 and u==r*scale
        for i,c in enumerate(w):
            counts[w[:i+1]]+=u
            totals[i,c]+=u
    for i,row in enumerate(q):
        assert sum(abs(totals[i,j]-a*scale) for j,a in enumerate(row))<=2*radius*scale
    assert F(sum(counts[w] for w in tree),denominator)==score
    return np.array([counts[w] for w in WORDS],dtype=np.int64),denominator


def cut(table, ok, index, tree, q, best, radius):
    if radius:
        value,M,c,law=tv_full(tree,q,radius,certificate=True)
    else:
        value,M,c,_=checked_flow(tree,q,True)
    assert value<=best
    if value==best:
        need=threshold(M,c)
        has=np.zeros(len(WORDS),dtype=np.uint8)
        for path in need:
            has[NUMBER[path]]=1
        hit=scores(table[index],has)==len(need)
        ok[index[hit]]=True
    else:
        if not radius:
            cost,law=complete(tree,q)
            assert cost==value
        vec,den=law_vector(law,q,value,tree,radius)
        # Compare integer scores with the exact ceiling of den times best.
        limit=-((-den*best.numerator)//best.denominator)
        hit=scores(table[index],vec)<limit
    assert hit[0]
    return index[~hit]


def winners(train,best,budget,radius=0):
    q=marginals(train)
    n=len(train)
    tab=atmost(budget)
    product_score=scores(tab,independent(q))
    index=np.flatnonzero((scores(tab,masses(train))>=-((-n*best.numerator)//best.denominator))
                         &(product_score>=-((-n**D*best.numerator)//best.denominator)))
    ok=np.zeros(len(tab),dtype=np.bool_)
    # The empirical and product laws both give valid upper bounds.
    # At each subsequent step the first remaining row must be classified.
    while len(index):
        tree=decode(tab[index[0]])
        index=cut(tab,ok,index,tree,q,best,radius)
    assert ok[:len(catalogue(budget))].any()
    return ok,product_score


def panel_table(panels):
    """Classify once per training set, then score on each held-out panel."""
    rows={}
    retests=0
    classified=0
    search_count=0
    for source,(_,decisions,folds) in panels.items():
        for (name,h),(train,unused) in folds.items():
            if name=='pooled':
                continue
            q=marginals(train)
            n=len(train)
            assert n==64
            for b in BUDGETS:
                tab=atmost(b)
                held={target:scores(tab,masses(test[name,h][1]))
                      for target,(_,info,test) in panels.items()}
                for method,key,radius in [('robust','training_robust',0),
                                          ('tv','tv_robust',n//16)]:
                    current=decisions[name,h,b,method]
                    nominal=readtree(current['tree_rank_strings'])
                    best=F(current[key])
                    opt,product_score=winners(train,best,b,radius)
                    tie_score=max(product_score[opt])
                    assert F(int(tie_score),n**D)==F(current['training_product'])
                    strict=opt & (product_score==tie_score)
                    assert np.count_nonzero(strict)>0
                    search_count+=1
                    classified+=len(tab)
                    # Ensure the actual selected tree is present.
                    num=np.zeros(len(WORDS),dtype=np.int64)
                    for v in nominal:num[NUMBER[v]]=1
                    assert len(nominal)==b and (scores(tab[strict],num)==b).any()
                    indices=set()
                    for limit,admit in [('exact',tab[:,-1]!=len(WORDS)),('upto',True)]:
                        for label,mask in [('primary',opt),('secondary',strict)]:
                            mask=mask & admit
                            count=int(mask.sum())
                            for target,vector in held.items():
                                test=panels[target][2][name,h][1]
                                assert len(test)==n
                                selected=empirical_value(nominal,test)
                                lo=int(vector[mask].min())
                                hi=int(vector[mask].max())
                                assert lo<=n*selected<=hi
                                for endpoint in (lo,hi):
                                    index=int(np.flatnonzero(mask & (vector==endpoint))[0])
                                    indices.add(index)
                                    assert empirical_value(decode(tab[index]),test)==F(endpoint,n)
                                rows[source,target,name,h,b,method,label,limit]=(
                                    selected,F(lo,n),F(hi,n),count)
                    # Check witnesses for both ends with direct joint LPs.
                    for i in sorted(indices):
                        choice=decode(tab[i])
                        assert feasible(choice,K,D)
                        value=tv_full(choice,q,radius) if radius else full_lp(choice,q)
                        assert value==best
                        retests+=1
    return rows,(search_count,classified,retests)


def direct_checks():
    """Full-path test for every tree at a small budget, including the empty one."""
    from .design import solve,solve_tv
    # Tail mass, reversed orders and zero cells.
    a=tuple(int(s) for s in '101011')
    b=(0,0,1,1,1,0)
    u=(2,1,0,0,2,1)
    samples=[([a]*8+[b]*5+[u]*3),([u]*16)]
    tab=atmost(4)
    assert len(tab)==64
    checks=0
    for train in samples:
        q=marginals(train)
        for r in [0,1]:
            core,z,_=solve_tv(q,4,r) if r else solve(q,4)
            yes,center=winners(train,z,4,r)
            results=[]
            for row,match in zip(tab,yes,strict=True):
                g=decode(row)
                v=tv_full(g,q,r) if r else full_lp(g,q)
                assert v<=z and (v==z)==bool(match)
                results.append(v)
                checks+=1
            assert max(results)==z
            best=independent(q)
            assert int(max(center[yes]))==sum(int(best[NUMBER[w]]) for w in core)
    return checks


def run(folder):
    labels={'0.8B':folder,'2B':folder/'larger','Dory':folder/'dory'}
    panels={key:gather(f) for key,f in labels.items()}
    return compare(panels)


def compare(panels):
    rows,counts=panel_table(panels)
    details=io.StringIO()
    put=csv.writer(details,lineterminator='\n').writerow
    put(('from','to','task','direction','budget','method','objective','limit',
         'transfer','transfer_min','transfer_max','transfer_count',
         'local','local_min','local_max','local_count','min_gap','chosen_gap','max_gap'))
    stats=defaultdict(list)
    for key,r in rows.items():
        src,dst,t,h,b,kind,level,limit=key
        if src==dst:continue
        native=rows[dst,dst,t,h,b,kind,level,limit]
        gap=(r[1]-native[2],r[0]-native[0],r[2]-native[1])
        assert gap[0]<=gap[1]<=gap[2]
        put((*key,*r,*native,*gap))
        stats[src,dst,kind,level,limit].append((r[3],native[3],*gap))
    lines=["Control tree values checked individually %d." % direct_checks(),
           "Training problems %d. Tree classifications %d. Direct endpoint LP checks %d."%counts,
           "All feasible binary prefix trees of size equal to (exact) or at most (upto) the budget, with arbitrary orientations.",
           "Positive gaps favor transfer. Secondary requires maximum center product among primary winners.",
           "Direction-wise hindsight bounds may choose a different source optimum for each destination.",
           "from to method level limit source_nonunique local_nonunique max_source_count max_local_count "
           "mean_low mean_selected mean_high strict_transfer_losses strict_transfer_wins"]
    for k,values in stats.items():
        assert len(values)==40
        cols=list(zip(*values))
        n=[sum(v>1 for v in a) for a in cols[:2]]
        largest=[max(a) for a in cols[:2]]
        means=[sum(v)/len(v) for v in cols[2:]]
        losses=sum(h<0 for h in cols[-1])
        wins=sum(l>0 for l in cols[2])
        lines.append(' '.join(map(str,(*k,*n,*largest,*means,losses,wins))))
    return details.getvalue(),'\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled.')
    print(run(Path(__file__).resolve().parents[1]/'evidence')[1],end='')
