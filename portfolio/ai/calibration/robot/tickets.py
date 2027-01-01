"""Equal ticket values from the deterministic value at every budget."""
from fractions import Fraction as F
from itertools import combinations,product
from fixed import read,pure_curve


def rebalance(lists,k):
    # Place copies of each attempt cyclically. Each occurs at most once per
    # ticket. The total number of copies is a multiple of the ticket count.
    m=len(lists)
    s=[set() for _ in range(m)]
    j=0
    for e in sorted(set().union(*lists)):
        for _ in range(sum(e in x for x in lists)):
            assert e not in s[j%m]
            s[j%m].add(e)
            j+=1
    assert j==m*k and all(len(x)==k for x in s)
    return s


def value(D,k,m):
    # Exact dynamic programming with reachable budget range pruning.
    n=len(D)-1
    opt={0:(0,())}
    for i in range(m):
        q={}
        for u,(y,t) in opt.items():
            for j in range(max(0,m*k-u-(m-i-1)*n),min(n,k*m-u)+1):
                v=y+D[j]
                if u+j not in q or q[u+j][0]<v:
                    q[u+j]=(v,t+(j,))
        opt=q
    h,weights=opt[m*k]
    return F(h,m),weights


def bit_sets(n,k):
    for I in combinations(range(n),k):
        yield sum(1<<i for i in I)


def brute(hidden,n,k,m):
    # Enumerate review multisets independently. A ticket is an ordinary
    # list of k distinct attempts, sampled with probability 1/m.
    from itertools import combinations_with_replacement
    best=0
    for combo in combinations_with_replacement(bit_sets(n,k),m):
        g=min(sum((v&x).bit_count() for x in combo) for v in hidden)
        best=max(g,best)
    return F(best,m)


def direct(hidden,n,k,m):
    # Alternative enumeration by total inclusion count for each item.
    best=0
    candidates=[]
    for p in product(range(m+1),repeat=n):
        if sum(p)!=m*k:
            continue
        h=min(sum(v for i,v in enumerate(p) if x>>i&1) for x in hidden)
        if h>best:
            best=h
            candidates=[p]
        elif h==best:
            candidates.append(p)
    return F(best,m)


def deterministic(hidden,n):
    out=[]
    choose=[]
    for j in range(n+1):
        h,x=max((min((v&a).bit_count() for v in hidden),a) for a in bit_sets(n,j))
        out.append(h)
        choose.append({i for i in range(n) if x>>i&1})
    return out,choose


def verify(hidden,n,k,m,check_direct=False):
    d,lists=deterministic(hidden,n)
    opt,w=value(d,k,m)
    fixed=rebalance([lists[i] for i in w],k)
    payoff=min(sum((x>>e)&1 for L in fixed for e in L) for x in hidden)
    assert opt==F(payoff,m)==brute(hidden,n,k,m)
    if check_direct:
        assert direct(hidden,n,k,m)==opt
    return opt


def small():
    # Labelled copies include parallel edges. Generate all feasible margin
    # signatures from binary human assignments, then hide distinct subsets.
    from collections import defaultdict
    from random import Random
    rng=Random(20270101)
    tests=0
    for base in ([(0,0)]*5,[(0,0),(0,1),(1,0),(1,1)],[(i,j) for i in range(2) for j in range(3)],
                 [(0,0),(0,0),(0,1),(1,0),(1,1),(1,1)]):
        for take in (range(len(base)),range(0,len(base),2)):
            cases=defaultdict(set)
            for x in product((0,1),repeat=len(base)):
                margins=tuple(sum(a for a,e in zip(x,base) if e[j]==v) for j in range(2)
                              for v in sorted({e[j] for e in base}))
                cases[margins].add(sum(x[i]<<j for j,i in enumerate(take)))
            n=len(take)
            for hidden in sorted({tuple(sorted(s)) for s in cases.values() if len(s)>1}):
                for k in range(n+1):
                    for m in (1,2,3):
                        verify(hidden,n,k,m,m==3 and n<=4)
                        tests+=1
    for _ in range(60):
        n=rng.randrange(2,7)
        edges=[(rng.randrange(2),rng.randrange(2)) for i in range(n)]
        def degree(mask):
            return tuple(sum((mask>>i)&1 for i,p in enumerate(edges) if p[j]==d)
                         for j in range(2) for d in range(2))
        b=degree(rng.randrange(1<<n))
        keep=rng.sample(range(n),rng.randint(1,n))
        H={sum(((x>>i)&1)<<j for j,i in enumerate(keep))
           for x in range(1<<n) if degree(x)==b}
        verify(H,len(keep),rng.randint(0,len(keep)),rng.randint(1,3))
        tests+=1
    return tests


if __name__=='__main__':
    print('PASS direct ticket enumeration',small())
    for key in ['verdict','task']:
        v=pure_curve(read(),key)
        D=[v[j][0] for j in range(390)]
        for m in range(1,13):
            opt,w=value(D,39,m)
            print(key,m,opt,w)
