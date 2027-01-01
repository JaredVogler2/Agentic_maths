"""Exact small-instance audit of HARD.md. Standard library, no data files.

Enumerates the original subset problem directly. Independently solves every
permutation by dynamic programming on paid sets. A separate full truth-table
calculation checks the uncertainty events on smaller examples.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations
from math import prod
from random import Random
import json


def table(p,d,m):
    n=len(p)
    f=[int(1<=t<=m+2) for t in range(n+1)]
    powers=[d**k for k in range(n+1)]
    distributions=[(1,)]
    uncert=[]
    for mask in range(1<<n):
        if mask:
            i=mask.bit_length()-1
            prev=distributions[mask^(1<<i)]
            a=[0]*(len(prev)+1)
            for t,v in enumerate(prev):
                a[t]+=(d-p[i])*v
                a[t+1]+=p[i]*v
            distributions.append(tuple(a))
        k=len(distributions[mask])-1
        assert sum(distributions[mask])==powers[k]
        uncert.append(powers[n-k]*sum(
            u for t,u in enumerate(distributions[mask])
            if len(set(f[t:t+n-k+1]))>1))
    return uncert


def direct(p,d,m,uncert):
    n=len(p)
    # For each revealed bit pattern, enumerate the full input assignments
    # consistent with it and see whether both answers occur.
    values=[]
    for x in range(1<<n):
        bits=[(x>>i)&1 for i in range(n)]
        cost=prod(t if a else d-t for a,t in zip(bits,p))
        values.append((cost,1<<int(1<=sum(bits)<=m+2)))
    assert sum(t for t,v in values)==d**n
    for mask in range(1<<n):
        seen={}
        mass=Counter()
        for i,(w,v) in enumerate(values):
            y=i&mask
            seen[y]=seen.get(y,0)|v
            mass[y]+=w
        assert sum(w for y,w in mass.items() if seen[y]==3)==uncert[mask]
    return len(values)**2


def audit(a,T,deep):
    m=len(a)//2
    n=2*m+1
    A=sum(a)
    assert len(a)==2*m and min(a)>0 and 0<=T<=A and m>=2
    H=100*A**3
    d=H*H
    p=[H*t for t in a]+[d-1]
    # Actual costs and budget are integers after scaling by 2d.
    c=[2*(H*t+4*A*A+t*t-2*T*t) for t in a]+[2*d]
    assert all(0<t<d for t in p) and min(c)>0
    U=table(p,d,m)
    mass=d**n
    rhs=(2*d+2*(4*m*A*A-T*T)+1)*mass
    full=(1<<n)-1
    best=[0]*(full+1)
    for mask in range(full-1,-1,-1):
        best[mask]=min(U[mask]*w+best[mask|(1<<j)] for j,w in enumerate(c)
                       if not (mask>>j)&1)
    candidates={sum(1<<j for j in S) for S in combinations(range(2*m),m)
                if sum(a[j] for j in S)==T}
    passed=set()
    intervals=special_first=0
    max_residual=Fraction()
    for S in combinations(range(n),m):
        head=sum(c[i] for i in S)*mass
        mask=sum(1<<j for j in S)
        risk=head+best[mask]
        if risk<=rhs:
            passed.add(mask)
        if 2*m in S:
            special_first+=1
            assert head>rhs
            continue
        intervals+=1
        s=sum(a[i] for i in S)
        leading=(2*d+2*(4*m*A*A-T*T+(s-T)**2))*mass
        # Reconstruct H1 from the full DP, using its uncertainty table.
        lower=head+U[mask]*c[-1]
        assert 0<=risk-lower and 100*(risk-lower)<=6*mass
        assert 0<=leading-lower and 100*(leading-lower)<=mass
        max_residual=max(max_residual,Fraction(abs(risk-leading),2*mass))
        # Stronger check. Every other next item loses at least the proof's
        # premium surplus, so the special test is the unique best next one.
        for j in range(n):
            if not (mask>>j)&1:
                value=head+U[mask]*c[j]+best[mask|(1<<j)]
                if j==2*m:
                    assert value==risk
                else:
                    assert value>=lower+2*A*A*mass and value>risk
    assert passed==candidates and (best[0]<=rhs)==bool(candidates)
    counts=Counter(instances=1,yes=int(bool(candidates)),no=int(not candidates),
                   item_heads=intervals,special_heads=special_first,
                   optimum_subproblems=1<<n,winning_item_heads=len(candidates))
    if deep:
        counts["full_pattern_checks"]=direct(p,d,m,U)
        minimum=None
        for order in permutations(range(n)):
            mask=cost=0
            for i in order:
                cost+=U[mask]*c[i]
                mask|=1<<i
            counts["permutations"]+=1
            minimum=cost if minimum is None else min(cost,minimum)
        assert best[0]==minimum
    return counts,max_residual


def cases():
    for m in (2,3,4):
        for w in combinations_with_replacement((1,2,5),m):
            for t in range(sum(w)+1):
                # Exactly the padding in the reduction.
                yield [x+1 for x in w]+[1]*m,t+m,(w==(1,)*m and t==m and m<=3)
    rng=Random(295521)
    for m in (3,4,5):
        for j in range(16):
            a=[rng.randrange(1,1+(1<<(2+j%7))) for _ in range(2*m)]
            if j==14:
                a[-1]=2**60+11
            T=(0 if j==0 else sum(a) if j==1 else sum(a[:m])
               if j%2==0 else rng.randrange(sum(a)+1))
            yield a,T,False


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    counts=Counter()
    r=Fraction()
    for a,T,deep in cases():
        stats,v=audit(a,T,deep)
        counts.update(stats)
        r=max(r,v)
    assert counts["yes"] and counts["no"]
    # Upper bound on the absolute deviation in units of theta squared.
    counts["max_deviation_trillionths_rounded_up"]=-(-r.numerator*10**12//r.denominator)
    return dict(counts)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
