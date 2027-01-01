"""All masks over small feasible release curves, including an exact nominal peak.
No construction of extremal event vectors in the reference answer.
"""
from collections import Counter
from itertools import accumulate, combinations, product
import json
from random import Random
if __package__:
    from . import count_sweep, exact_counts
else:
    import count_sweep, exact_counts


def rowdata(lengths, dates, private):
    rows = []
    for t in sorted(set(dates)):
        g = [i for i,r in enumerate(dates) if r==t]
        later = [i for i,r in enumerate(dates) if r>t]
        P = sum(private[i][t] for i in later+g)
        B = sum(private[i][t+1] for i in later)
        A = max([lengths[i] for i in later]+[0])
        M = max([lengths[i] for i in g]+[A])
        items = [(lengths[i], private[i][t+1]) for i in g]
        rows.append((g,P,B,M,A,sum(lengths[i] for i in g),items))
    return rows


def evaluate(rows, curve, gamma):
    """A2 for all subsets and A3 by direct integer search for one extension."""
    lo = hi = peak = 0
    for j,(g,P,B,M,A,u,items) in enumerate(rows):
        S, T = curve[j], curve[j+1]
        peak = max(peak,P+S)
        for subset in combinations(items,min(gamma,len(items))):
            high = sum(v for a,v in subset)
            add = sum(a for a,v in subset)
            longest = max([a for a,v in subset]+[A])
            hi = max(hi,B+high+min(T+add,S-M+longest))
        if gamma==1:
            k = max(v+max(0,a-A) for a,v in items)
            while sum(min(a,k-v) for a,v in items)<S-T:
                k += 1
            lo = max(lo,B+T+k)
    return peak,max(peak,lo),max(peak,hi)


def reference(values, limit, counts, fixed, *, exact=False, certificate=None):
    n = len(next(iter(values)))-1
    best = None
    matches = None
    cert = {}
    for m in range(n+1):
        for ix in combinations(range(n),m):
            groups = {}
            for y,(p,lo,hi) in values.items():
                if p>limit or (exact and p!=limit):
                    continue
                key = tuple(y[i] for i in ix)
                groups.setdefault(key,[]).append((y,lo,hi))
            assert groups
            sufficient = True
            for members in groups.values():
                conservative = {hi>limit for y,lo,hi in members}
                if len(conservative)>1:
                    sufficient = False
                if certificate is not None:
                    if min(lo for y,lo,hi in members)>limit:
                        reason = 'positive_'+str(m)
                    elif max(hi for y,lo,hi in members)<=limit:
                        reason = 'zero_'+str(m)
                    else:
                        reason = None
                    if reason:
                        for y,lo,hi in members:
                            cert.setdefault(y,reason)
            if sufficient and best is None:
                best = m
            if ix==fixed:
                matches = sufficient
            counts['exact_masks' if exact else 'upper_masks'] += 1
    assert matches and best==len(fixed),(limit,fixed,best)
    if certificate is not None:
        for y,(p,lo,hi) in values.items():
            if p>limit or (exact and p!=limit):
                continue
            assert certificate[y]==cert.get(y,'unknown')
            counts['exact_certificates' if exact else 'upper_certificates'] += 1


def check(rows, count, all_gammas):
    choices = [range(M-A,u+1) for _,_,_,M,A,u,_ in rows]
    curves = [tuple(accumulate(reversed(ds),initial=0))[::-1] for ds in product(*choices)]
    one = {y:evaluate(rows,y,1) for y in curves}
    budgets = sorted(set(v[0] for v in one.values()))
    n = sum(len(g) for g,*_ in rows)
    fit = max(v+a for *_,items in rows for a,v in items)
    for C in budgets:
        if C<fit:
            continue
        m = exact_counts.Model(rows,C)
        regular,exact = m.fixed()
        assert regular==count_sweep.rule(rows,C)
        known = {}
        for y,(p,lo,hi) in one.items():
            if p>C:
                continue
            x = [y[j]-r[3] for j,r in enumerate(rows)]+[0]
            assert m.endpoints(x)==(max(0,lo-C),max(0,hi-C))
            known[y] = m.readings(x)
        for mode,which in enumerate((regular,exact)):
            reference(one,C,count,which,exact=bool(mode),certificate={y:t[mode] for y,t in known.items()})
        count['budgets'] += 1
        count['changed_minimum'] += len(regular)>len(exact)
    for g in range(2,n+1 if all_gammas else 2):
        values = {y:evaluate(rows,y,g) for y in curves}
        for C in budgets:
            if C>=fit:
                reference(values,C,count,count_sweep.rule(rows,C,g))
                count['multiple_budgets'] += 1
    count['profiles'] += 1


def run():
    count = Counter()
    rng = Random(1702027)
    # Both readings can be needed even with an exact nominal peak.
    charges = [[1+t//2 for t in range(20)] for i in range(5)]
    rows = rowdata([1,1,1,1,0], [1,1,2,2,18], charges)
    assert evaluate(rows,(3,2,0,0),1)==(10,11,11)
    assert evaluate(rows,(2,2,0,0),1)==evaluate(rows,(3,1,0,0),1)==(10,10,10)
    assert exact_counts.Model(rows,10).readings([2,1,0,0])==('positive_2','positive_2')
    check(rows,count,True)
    for k in range(80):
        B = rng.randint(2,6)
        n = rng.randint(3,5)
        a = [rng.randrange(3) for _ in range(n)]
        d = [rng.randint(1,4) for _ in range(n)]
        z = [rng.randrange(B) for _ in range(n)]
        charges = [[1+(r+t-1)//B for t in range(max(d)+2)] for r in z]
        check(rowdata(a,d,charges),count,True)
        general = [[0]+list(accumulate((rng.randrange(2) for _ in range(max(d))),
                                      initial=rng.randint(1,7))) for i in range(n)]
        check(rowdata(a,d,general),count,False)
    return dict(count)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
