"""Universal positions by exhaustive enumeration of all possible count disclosures."""
from itertools import combinations,combinations_with_replacement,product
from collections import Counter
from random import Random
import json
if __package__:
    from . import aggregate,aggregate_test,fixed_counts
else:
    import aggregate,aggregate_test,fixed_counts

OUT=aggregate.sharing.BASE/'fixed_counts_test.json'


def direct(batch,B,totals):
    a,d=zip(*batch)
    dates=sorted(set(d))
    n=len(a)
    paths=aggregate_test.assignments(tuple(v//B for v in a))
    groups={}
    for tr in paths:
        def status(t,add=-1):
            live=[i for i in range(n) if d[i]>=t or i==add]
            pages=len({z for i in live for z in tr[i]})
            load=pages+sum((a[i]%B+t+B-1)//B for i in live)
            return pages,load
        obs=[status(t) for t in dates]
        y=tuple(v for v,_ in obs)
        R=max(max(w for _,w in obs),max(status(t+1,i)[1] for i,t in enumerate(d)))
        groups[y]=max(groups.get(y,0),R)
    p=[sum((a[i]%B+t+B-1)//B for i in range(n) if d[i]>=t) for t in dates]
    loads={y:max(u+v for u,v in zip(y,p,strict=True)) for y in groups}
    rows=aggregate.groups(a,d,B)
    for C in range(min(loads.values()),max(loads.values())+2):
        if max((t+v+B)//B for t,v in batch)>C:continue
        actual={y:(r>C) for y,r in groups.items() if loads[y]<=C}
        which=fixed_counts.rule(rows,C)
        best=None
        for k in range(len(dates)+1):
            for mask in combinations(range(len(dates)),k):
                splits={}
                for y,v in actual.items():splits.setdefault(tuple(y[i] for i in mask),set()).add(v)
                sufficient=all(len(z)==1 for z in splits.values())
                if mask==which:assert sufficient
                if sufficient and best is None:best=k
                totals['masks']+=1
        assert best==len(which),(batch,C,best,which)
        totals['budgets']+=1
        totals['essential_'+str(best)]+=1
    totals['batches']+=1


def run():
    counts=Counter()
    for n in range(1,5):
        for batch in combinations_with_replacement(product(range(6),range(1,4)),n):
            direct(batch,2,counts)
    rnd=Random(3171)
    for _ in range(100):
        batch=[(rnd.randrange(9),rnd.randint(1,5)) for _ in range(4)]
        direct(batch,3,counts)
    return dict(counts)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),indent=2,sort_keys=True))
