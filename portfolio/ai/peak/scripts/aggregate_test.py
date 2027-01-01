"""Enumerate unlabeled prefix trees, every launch time and every overrun subset."""
from collections import defaultdict,Counter
from functools import cache
from itertools import combinations_with_replacement,product
from random import Random
import json
if __package__:
    from . import aggregate
else:
    import aggregate

OUT=aggregate.sharing.BASE/'aggregate_test.json'


@cache
def assignments(lengths):
    """Each new job follows an existing path for any length then forks.
    Integer labels are assigned on birth. Edges identify complete pages.
    """
    if not lengths:return ((),)
    n=len(lengths)
    ans=[]
    for earlier in assignments(lengths[:-1]):
        length=lengths[-1]
        options={()}
        for p in earlier:
            for k in range(1,min(length,len(p))+1):
                options.add(p[:k])
        for p in sorted(options):
            future=tuple((n,k) for k in range(len(p),length))
            ans.append(earlier+(p+future,))
    return tuple(ans)


def solve(batch,B,q,counts):
    n=len(batch)
    a,d=zip(*batch)
    coords=tuple(x//B for x in a)
    rows=aggregate.groups(a,d,B,q)
    lab=tuple(sorted(set(d)))
    trees=assignments(coords)
    groups=defaultdict(set)
    for tr in trees:
        static=lambda live:len({z for i in live for z in tr[i]})
        curve=tuple(static(i for i in range(n) if d[i]>=t) for t in lab)+(0,)
        allsets=[]
        for y in product((0,1),repeat=n):
            peak=0
            for t in range(1,max(d)+2):
                live=[i for i in range(n) if d[i]+y[i]>=t]
                use=static(live)+sum(q-1+(a[i]%B+t+B-1)//B for i in live)
                peak=max(peak,use)
            allsets.append((sum(y),peak))
        counts['subsets']+=len(allsets)
        counts['trees']+=1
        p=tuple(max(v for k,v in allsets if k<=budget) for budget in range(n+1))
        groups[curve].add(p)
    for curve,results in groups.items():
        counts['curves']+=1
        for j in range(1,n+1):
            nominal,lo,hi=aggregate.maxima(rows,curve,j)
            assert all(x[0]==nominal for x in results)
            assert hi==max(x[j] for x in results),(batch,tr,curve,j,hi,results)
            if j==1:
                assert lo==min(x[1] for x in results)
                counts['curves_with_multiple_peaks']+=int(lo<hi)
    points=sorted({x for v in groups.values() for x in v})
    for c in sorted({x[0] for x in points}):
        counts['capacities']+=1
        curve=aggregate.dominant(rows,c)
        assert tuple(curve) in groups
        assert all(all(a<=b for a,b in zip(v,curve,strict=True))
                   for v,res in groups.items() if min(res)[0]<=c)
        for j in range(1,n+1):
            nominal,lo,hi=aggregate.maxima(rows,curve,j)
            ok=[x[j] for x in points if x[0]<=c]
            assert hi==max(ok) and nominal==c
            bottom=[r[3] for r in rows]+[0]
            _,_,lower=aggregate.maxima(rows,bottom,j)
            assert lower==min(ok)
            counts['budget_comparisons']+=1
    counts['batches']+=1


def run():
    counts=Counter()
    for n in (1,2,3,4):
        for batch in combinations_with_replacement(product(range(6),range(1,4)),n):
            solve(batch,2,1,counts)
    rnd=Random(20270101)
    for _ in range(100):
        b=rnd.randrange(3,12)
        n=4
        batch=[(rnd.randrange(3*b),rnd.randint(1,5)) for _ in range(n)]
        solve(batch,b,rnd.randint(1,5),counts)
    return dict(counts)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),indent=2,sort_keys=True))
