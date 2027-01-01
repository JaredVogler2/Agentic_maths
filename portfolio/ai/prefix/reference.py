"""Python reference for scoring a warm path, and the work-budget construction."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations


def score(h,L,order):
    work=delay=0
    last=None
    for i in order:
        work+=h[i]-(L[i][last] if last is not None else 0)
        delay+=work
        last=i
    return work,delay


def direct(h,L):
    """Completely independent enumeration, only for tiny n."""
    indices=tuple(range(len(h)))
    pts=set(score(h,L,o) for o in permutations(indices))
    W,D=min(pts)
    O,T=min((b,a) for a,b in pts)
    return W,D,O,T,*(min(v for w,v in pts if 100*w<=k*W) for k in (101,105)),score(h,L,indices)[1]


def subset(h,L):
    """Independent backward recursion retaining undominated (work,delay) pairs."""
    n=len(h)

    @lru_cache(None)
    def solve(prev,rem):
        if not rem:
            return ((0,0),)
        outcomes={}
        k=rem.bit_count()
        bits=rem
        while bits:
            low=bits & -bits
            j=low.bit_length()-1
            bits-=low
            t=h[j]-(L[prev][j] if prev>=0 else 0)
            for w,c in solve(j,rem-low):
                old=outcomes.get(w+t)
                v=c+k*t
                if old is None or v<old:
                    outcomes[w+t]=v
        ans=[]
        for w in sorted(outcomes):
            if not ans or ans[-1][1]>outcomes[w]:
                ans.append((w,outcomes[w]))
        return tuple(ans)

    frontier=solve(-1,(1<<n)-1)
    W,D=frontier[0]
    T,O=frontier[-1]
    return W,D,O,T,*(min(v for w,v in frontier if 100*w<=k*W) for k in (101,105)),score(h,L,range(n))[1]


def construct(h,L,delta):
    """Budgeted schedule from tree cardinality costs. Returns a leaf permutation."""
    assert delta>=0 and all(x>0 for x in h)

    def build(group,base):
        if len(group)==1:
            cost=h[group[0]]-base
            return cost,group,[(0,()),(cost,group)]
        depth=min(L[i][j] for i in group for j in group if j!=i)
        assert depth>=base
        children=[]
        total=len(group)
        while group:
            p=group[0]
            child=tuple(i for i in group if i==p or L[i][p]>depth)
            assert len(child)<total
            group=tuple(i for i in group if i not in child)
            children.append(build(child,depth))
        children.sort(key=lambda x:F(x[0],len(x[1])))
        order=()
        costs=[(0,())]
        for _,leaves,options in children:
            order+=leaves
            new=[None]*(len(costs)+len(options)-1)
            for i,(c,P) in enumerate(costs):
                for j,(d,Q) in enumerate(options):
                    cand=c+d,P+Q
                    if new[i+j] is None or cand<new[i+j]:
                        new[i+j]=cand
            costs=new
        costs=[(cost+(depth-base if P else 0),P) for cost,P in costs]
        return costs[-1][0],order,costs

    W,dfs,options=build(tuple(range(len(h))),0)
    assert score(h,L,dfs)[0]==W
    if not delta:
        return dfs
    ratio=max(F(2),1+F(1,1)/delta)
    limit=F(delta*W)*(ratio-1)/ratio
    targets=[]
    prev=len(h)+1
    while limit>=min(h):
        m=max(j for j,(cost,_) in enumerate(options) if cost<=limit)
        if m!=prev:
            targets.append(options[m][1])
        prev=m
        # Use the attained minimum cost for the next, smaller target.
        limit=F(options[m][0])/ratio
    taken=set()
    order=[]
    for leaves in targets[::-1]+[dfs]:
        for i in leaves:
            if i not in taken:
                order.append(i)
                taken.add(i)
    assert sorted(order)==list(range(len(h))) and score(h,L,order)[0]<=(1+delta)*W
    return min((dfs,tuple(order)),key=lambda z:score(h,L,z)[1])
