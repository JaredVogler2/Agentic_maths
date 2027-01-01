"""Checking rank j requires checking every lower numerical rank at that parent."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import product,permutations
import csv,io

from .design import feasible,checked_flow,shifted,ideals,restore,ordered


def hull(tree):
    return ordered({w[:-1]+(j,) for w in tree for j in range(w[-1]+1)})


def compress(tree,k):
    """Pointwise 2k-1 comparison. The output fits max(k,len(tree))."""
    out={(j,) for j in range(k)}
    for v in tree:
        for t in range(1,len(v)//k+1):
            out.update(v[:t-1]+(j,) for j in range(v[t-1]+1))
    return ordered(out)


def binary_masks(depth):
    if depth==0:
        return [()]
    sub=binary_masks(depth-1)
    options=[None]+sub
    return [tuple((j,)+v for j,c in enumerate(children) if c is not None for v in ((),*c))
            for children in product(options,repeat=2)]


def small():
    """Verify the pathwise lower bound on all prefixes, including zero reward."""
    tests=nodes=0
    for k,depth in ((2,3),(3,2),(4,2)):
        if k==2:
            trees=binary_masks(depth)
        else:
            opts=[None]+[a for a in product((False,True),repeat=k)]
            def shape(row):
                for i,A in enumerate(row):
                    if A is not None:
                        yield (i,)
                        for j,bit in enumerate(A):
                            if bit:
                                yield i,j
            trees=(tuple(shape(row)) for row in product(opts,repeat=k))
        for t in trees:
            assert feasible(t,k,depth)
            z=compress(t,k)
            assert feasible(z,k,depth) and hull(z)==z and len(z)<=max(k,len(t))
            assert all((i,) in z for i in range(k))
            # For an input stopping at length d in t these are exactly the
            # prefixes required to ensure reward at least max(1,floor(d/k)).
            for path in t:
                r=max(1,len(path)//k)
                assert path[:r] in z and len(path)<=(2*k-1)*r
                nodes+=1
            tests+=1
    for k in range(1,26):
        d=2*k-1
        t=tuple((k-1,)*j for j in range(1,d+1))
        assert len(hull(t))==d*k and len(compress(t,k))==k
        assert 2*k>d
    return tests,nodes


def extensions(row):
    """Possible penalty orders, honoring earlier native labels of at least equal mass."""
    k=len(row)-1
    for p in permutations(range(k)):
        if all(p.index(i)<p.index(j) for i in range(k) for j in range(i+1,k)
               if row[i]>=row[j]):
            yield p+(k,)


@lru_cache(maxsize=7)
def pool(k,d,maximum):
    """Selectable-coordinate ideals for all sizes. Keep actual rank order separate."""
    return tuple(T for b in range(min(maximum,sum(k**x for x in range(1,d+1)))+1)
                   for T in ideals(k,d,b))


def choices(q,budgets):
    """Enumerate (ordered core, legal extension). Every value is a lower certificate."""
    k=len(q[0])-1
    levels=len(q)
    maximum=max(budgets)
    P=pool(k,levels,maximum)
    for orientation in product(*(extensions(r) for r in q)):
        permuted=tuple(tuple(row[i] for i in order) for row,order in zip(q,orientation))
        if k==2:
            # The smallest legal extension of a binary ideal is itself an
            # ideal in that orientation. Keep all individually legal ideals.
            reverse=sum(1<<d for d,p in enumerate(orientation) if p[0]==1)
            for core in legal_binary(levels,maximum,reverse):
                yield core,permuted,orientation,len(core)
        else:
            for core in P:
                extended=hull(restore(core,orientation))
                if len(extended)<=maximum:
                    yield core,permuted,orientation,len(extended)


@lru_cache(maxsize=16)
def singles(levels,maximum):
    result=[]
    for t in pool(2,levels,maximum):
        mask=0
        for w in t:
            if w[-1]==0 and w[:-1]+(1,) not in t:
                mask|=1<<(len(w)-1)
        result.append((mask,t))
    return tuple(result)


@lru_cache(maxsize=256)
def legal_binary(levels,maximum,reverse):
    return tuple(t for mask,t in singles(levels,maximum) if not mask&reverse)


def best(q,budgets,radii):
    """Max of lower certificates over all feasible completions is the exact value."""
    z={(b,r):(F(0),()) for b in budgets for r in radii}
    programs=0
    for core,p,o,n in choices(q,budgets):
        if not core:
            continue
        for radius in radii:
            worst=shifted(p,radius)
            v=checked_flow(core,worst)
            programs+=1
            if any(n<=b and v>z[b,radius][0] for b in budgets):
                extension=hull(restore(core,o))
                assert len(extension)==n
                for b in budgets:
                    if n<=b and v>z[b,radius][0]:
                        z[b,radius]=v,extension
    return z,programs


def two(q,budget,r):
    """Independent two-level formula. Here masses and radius have common scale."""
    a,b=q
    n=sum(a)
    k=len(a)-1
    value=0
    for t in range(min(k,budget)+1):
        top=sorted(a[:t],reverse=True)
        first=max(0,sum(top)-r)
        value=max(value,first)
        for s in range(1,k+1):
            rows=min(t,(budget-t)//s)
            value=max(value,first+max(0,sum(top[:rows])+sum(b[:s])-2*r-n))
    return F(value,n)


def tiny_direct(tree,q,r):
    """Full 2-level LP using every subset TV inequality, checked rationally."""
    from scipy.optimize import linprog
    from .audit import path_score
    a,b=q
    n=sum(a)
    k=len(a)
    paths=list(product(range(k),repeat=2))
    cost=[path_score(tree,path) for path in paths]
    rows=[]
    rhs=[]
    for d,x in enumerate(q):
        for t in range(1,(1<<k)-1):
            rows.append([int(t>>path[d]&1) for path in paths])
            rhs.append(sum(v for i,v in enumerate(x) if t>>i&1)+r)
    lp=linprog(cost,A_ub=rows,b_ub=rhs,A_eq=[[1]*len(cost)],b_eq=[n],method='highs-ds')
    assert lp.success
    cast=lambda x:F(float(x)).limit_denominator(1_000_000)
    x=[cast(y) for y in lp.x]
    assert min(x)>=0 and sum(x)==n
    assert all(sum(x[i] for i,bit in enumerate(row) if bit)<=u for row,u in zip(rows,rhs))
    c=[cast(y) for y in lp.ineqlin.marginals]
    h=cast(lp.eqlin.marginals[0])
    assert max(c)<=0
    assert all(h+sum(dual for row,dual in zip(rows,c) if row[i])<=v for i,v in enumerate(cost))
    v=sum(mass*score for mass,score in zip(x,cost))
    assert v==n*h+sum(u*y for u,y in zip(rhs,c))
    return v/n


def tests():
    import random
    rng=random.Random(1375)
    shapes,prefixes=small()
    cases=lp_total=certs=0
    for k in (2,3):
        native=[]
        for t in range(k+1):
            for c in product(range(k+1),repeat=t):
                tr=ordered([(i,) for i in range(t)]+[(i,j) for i,a in enumerate(c)
                                                       for j in range(a)])
                assert hull(tr)==tr
                native.append(tr)
        budgets=range(1+k+k*k)
        n=9
        points=[tuple([0]*(k-1)+[n,0]),tuple([n]+[0]*k),tuple([0]*k+[n])]
        points+= [tuple(r.count(j) for j in range(k+1))
                  for r in (rng.choices(range(k+1),k=n) for _ in range(18))]
        for a,b in zip(points,points[1:]+points[:1]):
            q=(a,b)
            radii=(0,2)
            val,programs=best(q,budgets,radii)
            certs+=programs
            for r in radii:
                ref={tr:tiny_direct(tr,q,r) for tr in native}
                lp_total+=len(native)
                for t in budgets:
                    v,z=val[t,r]
                    assert len(z)<=t and ref[z]==v==two(q,t,r)
                    assert v==max(score for tree,score in ref.items() if len(tree)<=t)
                    cases+=1
    return (f"Compression checked on {shapes} trees, {prefixes} nonempty prefixes and 25 sharp examples.\n"
            f"Top-k: {cases} optimal values agree across the two-level formula, ordered cores "
            f"({certs} LPs) and every permitted tree ({lp_total} full LPs).\n")


def readtree(x):
    return ordered(tuple(int(i)-1 for i in v) for v in x.split())


def audit(folder):
    from collections import defaultdict
    from .empirical import designs,read,marginals,BUDGETS,format_tree
    from .audit import full_lp,tv_full
    with (folder/'designs.csv').open(encoding='utf-8') as f:
        rows={(v["task"],v["training_half"],int(v["budget"]),v["method"]):v
              for v in csv.DictReader(f)}
    data=read(folder/'qwen_ranks.csv')
    stats=defaultdict(list)
    stream=io.StringIO()
    put=csv.writer(stream,lineterminator="\n").writerow
    put(("task","training_half","budget","method","unrestricted_illegal","unrestricted",
         "required_siblings","loss","legal_witness"))
    lp_total=checks=0
    for task,fold,train,test in designs(data):
        q=marginals(train)
        group='unseen' if fold=='unseen' else ('pooled' if task=='pooled' else 'within')
        gap={}
        for b in BUDGETS:
            for method in ("robust","tv"):
                y=rows[task,fold,b,method]
                v=F(y['training_robust' if method=='robust' else 'tv_robust'])
                t=readtree(y['tree_rank_strings'])
                gap[b,method]=(t!=hull(t),v,t)
        opt={}
        for method,r in [('robust',0),('tv',len(train)//16)]:
            need=[b for b in BUDGETS if gap[b,method][0]]
            if need:
                solutions,count=best(q,need,[r])
                lp_total+=count
                opt.update({(b,method):solutions[b,r] for b in need})
            for b in BUDGETS:
                illegal,free,T=gap[b,method]
                legal,S=opt[b,method] if illegal else (free,T)
                assert hull(S)==S and len(S)<=b and free>=legal>=free/3
                if illegal:
                    assert (tv_full(S,q,r) if r else full_lp(S,q))==legal
                    checks+=1
                stats[group,method].append((int(illegal),free-legal))
                put((task,fold,b,method,int(illegal),free,legal,free-legal,format_tree(S)))
    report=[f"Additional ordered-core LPs {lp_total}, full LP retests {checks}",
            "group method cases illegal strict_loss mean_loss max_loss"]
    for (g,m),a in stats.items():
        v=[x[1] for x in a]
        report.append(f"{g} {m} {len(a)} {sum(x[0] for x in a)} "
                      f"{sum(x>0 for x in v)} {sum(v)/len(v)} {max(v)}")
    return stream.getvalue(),"\n".join(report)+"\n"
