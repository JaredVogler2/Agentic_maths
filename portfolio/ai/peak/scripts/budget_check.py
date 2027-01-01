"""All curves, all observation masks, all relevant common budgets on small inputs."""
from collections import Counter
from itertools import combinations, product, accumulate
import json
from random import Random
if __package__:
    from . import before_budget
else:
    import before_budget


def check(rows,totals):
    n = len(rows)
    ready = before_budget.plan(rows)
    which = ready[0]
    I = max(a+v for *_,items in rows for a,v in items)
    records = []
    for e in product(*(range(M-A,u+1) for _,_,_,M,A,u,_ in rows)):
        S = list(accumulate(reversed(e),initial=0))[::-1]
        nominal = max(I,max(P+S[j] for j,(_,P,*_) in enumerate(rows)))
        top = max([nominal]+[
            B+v+min(S[j+1]+a,S[j]-M+max(A,a))
            for j,(_,P,B,M,A,u,items) in enumerate(rows) for a,v in items])
        known = {i:S[i]-rows[i][3] for i in which}
        for C in range(nominal,top+2):
            assert before_budget.reserve(ready,C,known)==max(0,top-C)
            totals['decoded_budgets']+=1
        records.append((S,nominal,top))
    best = None
    for k in range(n+1):
        for ix in combinations(range(n),k):
            # If one member has R>N and greater R than another, choose
            # C=max(N of the former, R of the latter) to force a conflict.
            groups = {}
            for x,N,R in records:
                members = groups.setdefault(tuple(x[i] for i in ix),[R,0])
                members[0] = min(members[0],R)
                if R>N:
                    members[1] = max(members[1],R)
            sufficient = all(high<=low for low,high in groups.values())
            if ix==which:
                assert sufficient
            if sufficient and best is None:
                best=k
            totals['candidate_masks']+=1
    assert best==len(which)
    totals['curves']+=len(records)
    totals['profiles']+=1
    totals['selected_'+str(best)]+=1


def run():
    totals=Counter()
    rng=Random(3701001)
    for trial in range(420):
        B=rng.randint(2,7)
        n=rng.randint(2,5)
        a=[rng.randint(0,2) for i in range(n)]
        d=[rng.randint(1,6) for i in range(n)]
        z=[rng.randrange(B) for i in range(n)]
        if trial%2==0:
            p=[[1+(t+r-1)//B for t in range(max(d)+2)] for r in z]
        else:
            p=[[0]+list(accumulate((rng.randrange(2) for _ in range(max(d))),
                                  initial=rng.randint(1,5))) for i in range(n)]
        rows=[]
        for t in sorted(set(d)):
            g=[i for i,T in enumerate(d) if T==t]
            later=[i for i,T in enumerate(d) if T>t]
            A=max([a[i] for i in later]+[0])
            M=max([a[i] for i in g]+[A])
            P=sum(p[i][t] for i in g+later)
            L=sum(p[i][t+1] for i in later)
            rows.append((g,P,L,M,A,sum(a[i] for i in g),[(a[i],p[i][t+1]) for i in g]))
        check(rows,totals)
    return dict(totals)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
