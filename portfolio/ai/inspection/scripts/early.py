"""Offline exact challenges for EARLY.md. No external packages.

A small finite grid containing all sets replaces the LP in block tests.
Tiny graphs use exact enumeration in place of a DkS approximation.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod
from pathlib import Path
from random import Random
import json

DATA = Path(__file__).resolve().parents[1] / "evidence"


def parts(col):
    mass = sum(col)
    W = sum(p*q for i,p in enumerate(col) for q in col[:i])
    f = mass-1+prod(1-p for p in col)
    g = mass-max(col,default=0)
    return mass,W,f,g


def row(col,x,stats):
    """Min of all explicit (5) right sides. Only upward error is needed."""
    n = len(x)
    jall = range(n)
    delta = F(1,10**5)
    bound = F(n)
    for mask in range(1<<n):
        p = [col[i] for i in jall if mask>>i&1]
        phat = min(F(1), prod(1-q for q in p)+delta)
        v = [col[i]*x[i] for i in jall if not mask>>i&1]
        base = sum(p)-1+phat+sum(v)
        for z in v+[F(0)]:
            bound = min(bound,base-phat*z)
            stats["explicit_rows"] += 1
    assert bound >= 0
    return max(F(0),bound-delta)


def estimate(col,y):
    p = [a*b for a,b in zip(col,y)]
    return sum(p)-1+prod(1-q for q in p)


def check_lp():
    rng = Random(78191)
    stats = Counter()
    for n in range(2,8):
        for _ in range(30):
            col = [F(rng.choice([0,1,3,8,12,15,16]),16) for _ in range(n)]
            x = [F(rng.choice([0,1,2,3,5,6,7,9,12]),12) for _ in range(n)]
            v = row(col,x,stats)
            for B in (1,2,3,8):
                y = [min(1,B*u) for u in x]
                f = estimate(col,y)
                assert f >= F(1,16)*min(v,B*B*v*v)
                stats["amplifications"] += 1
                stats["small_contribution"] += int(0 < v < F(1,B*B))
                stats["saturated_profiles"] += int(1 in y)
    # Removing the distinguished index is unsafe. A singleton of mass e and
    # an optional deterministic die of inclusion x=e can falsely claim z=e.
    for d in (20,100,1000,10000):
        e = F(1,d*d)
        col,x = [e,1],[F(1),e]
        for mask in range(4):
            chosen = [v for i,v in enumerate(col) if mask>>i&1]
            rhs = parts(chosen)[2]+sum(q*v for i,(q,v) in enumerate(zip(col,x))
                                       if not mask>>i&1)
            assert rhs >= e
        assert estimate(col,[1,d*e]) == e/d < e/16
        stats["deleted_index_failures"] += 1
    return dict(stats)


def select(cols,x,B,k):
    """Conditional expectation, including the size penalty."""
    n = len(x)
    y = [min(F(1),B*q) for q in x]
    def score(z):
        return sum(estimate(col,z) for col in cols)-F(n,1<<(16*B*k))*prod(1+t for t in z)
    before = score(y)
    for i in range(n):
        if 0 < y[i] < 1:
            low,high = y[:],y[:]
            low[i],high[i] = F(0),F(1)
            a,b = score(low),score(high)
            assert score(y) == (1-y[i])*a+y[i]*b
            y = high if b > a else low
    assert score(y) >= before
    if before > 0:
        assert sum(y)<16*B*k
    return sum(1<<i for i,t in enumerate(y) if t)


def profile_check():
    """Tiny program maximizing the same LP objective on a finite grid."""
    stats = Counter()
    rows = [(6,3,1),(1,5,4),(4,1,5),(3,4,3)]
    cols = [tuple(F(p,10) for p in col) for col in zip(*rows)]
    n = len(rows)
    grid = []
    for x in product((F(0),F(1,4),F(1,2),F(1)),repeat=n):
        optimum = sum(row(col,x,stats) for col in cols)
        grid.append((sum(x),optimum,x))
        for B in [1,2,3]:
            k = max(1,-(-sum(x)//1))
            select(cols,x,B,k)
            stats["rounded"] += 1
    for k in range(2,n+1):
        value,x = max((v,x) for cost,v,x in grid if cost<=k)
        best = max(sum(estimate(col,z) for col in cols)
                   for z in product((0,1),repeat=n) if sum(z)<=k)
        assert value+F(len(cols),100000)>=best
        for B in [1,2,3]:
            mask = select(cols,x,B,k)
            z = [mask>>i&1 for i in range(n)]
            mean = sum(estimate(col,z) for col in cols)
            assert mean >= min(value/32,F(B*B,64*len(cols))*value*value)-F(1,10000)
            stats["optima_checked"] += 1
    return dict(stats)


def test_law(rows,stats):
    n,d = len(rows),len(rows[0])
    dice = [[F(x,sum(row)) for x in row] for row in rows]
    full = (1<<n)-1
    N = full+1

    def subset(mask):
        return [i for i in range(n) if mask>>i&1]
    @lru_cache(None)
    def seen(mask):
        if mask == 0:
            return {0:F(1)}
        bit = mask & -mask
        i = bit.bit_length()-1
        result = defaultdict(F)
        for old,p in seen(mask-bit).items():
            for c,q in enumerate(dice[i]):
                result[old|1<<c] += p*q
        return result

    sizes = [s.bit_count() for s in range(N)]
    probs,means,pairs = [],[],[]
    for s in range(N):
        dist = defaultdict(F)
        for colors,p in seen(s).items():
            dist[sizes[s]-colors.bit_count()] += p
        assert sum(dist.values())==1
        total=W=F(0)
        for c in range(d):
            lam,w,f,g = parts([dice[i][c] for i in subset(s)])
            assert w/(1+lam) <= f <= w
            assert f >= min(g,g*g)*F(1,4)
            total += f
            W += w
        assert total == sum(k*p for k,p in dist.items())
        assert W <= (2+total)*total
        for q in range(1,n+1):
            assert sum(min(1,F(k,q))*p for k,p in dist.items()) >= total/(q+2+total)
            stats["moment_checks"] += 1
        probs.append(dist)
        means.append(total)
        pairs.append(W)

    # Full Bellman comparison on the truncated threshold convention.
    H = [sum((F(1,j) for j in range(1,i+1)),F(0)) for i in range(n+1)]
    for t in range(1,n):
        r = [sum(p for v,p in dist.items() if v<t) for dist in probs]
        phi = [sum(p*H[max(0,t-v)] for v,p in dist.items()) for dist in probs]
        @lru_cache(None)
        def best(s):
            if s==full:
                return F(0)
            return r[s]+min(best(s|1<<i) for i in subset(full-s))
        @lru_cache(None)
        def candidates(s):
            opts = {1<<i for i in subset(full-s)}
            for k in range(2,n-sizes[s]+1):
                sets = [v for v in range(1,N) if not v&s and sizes[v]<=k]
                # Exact densest subgraph. Also include the exact best repeat
                # block when t>1, a small-instance control on the LP alternative.
                opts.add(max(sets,key=lambda v:pairs[v]))
                if t>1:
                    opts.add(max(sets,key=lambda v:means[v]))
            def gain(v):
                return (phi[s]-phi[s|v])/sizes[v]
            chosen = max(sorted(opts),key=gain)
            return chosen,gain(chosen)
        s = price = 0
        while s != full:
            v,_ = candidates(s)
            for i in subset(v):
                price += r[s]
                s |= 1<<i
        ratio = price/best(0)
        assert ratio>=1
        stats["orders"] += 1
        stats["max_ratio_ppm"] = max(stats["max_ratio_ppm"],-(-ratio*1000000//1))
        for s in range(full):
            if r[s]==0:
                continue
            k = min([sizes[v] for v in range(full) if r[v]<=r[s]/2]+[n])
            if k==n:
                continue
            _,density = candidates(s)
            assert density >= r[s]/(4096*n*k)
            for v in range(full):
                if sizes[v]!=k or r[v]>r[s]/2:
                    continue
                u = v & (full-s)
                g = min(k,n-sizes[s])
                cross = F(0)
                internal = F(0)
                for colors,p in seen(s).items():
                    q = t-sizes[s]+colors.bit_count()
                    if 1<=q<=g:
                        cross += p*sum(dice[i][c] for i in subset(u)
                                       for c in range(d) if colors>>c&1)/q
                        internal += p*min(1,means[u]/q)
                assert cross+internal >= r[s]/2
                stats["comparisons"] += 1
                if cross>=r[s]/4:
                    singleton = max(phi[s]-phi[s|1<<i] for i in subset(u))
                    assert singleton>=r[s]/(4*k)
                    stats["crossing"] += 1
                else:
                    qmax = min(g,(8*means[u])//1)
                    good = sum(p for num,p in probs[s].items() if 1<=t-num<=qmax)
                    assert good>=r[s]/8
                    stats["internal"] += 1


def run():
    stats = Counter()
    rng = Random(16591)
    for n,d in ((4,4),(5,3),(6,5),(6,7),(7,4)):
        for mode in range(3):
            if mode==0:
                rows = [[1]*d for i in range(n)]
            elif mode==1:
                rows = [[rng.randint(1,10) for c in range(d)] for i in range(n)]
            else:
                rows = [[rng.randrange(3) for c in range(d)] for i in range(n)]
                for i,row in enumerate(rows):
                    row[i%d] += 1
            test_law(rows,stats)
    return {"order":dict(stats),"lp":check_lp(),"grid":profile_check()}


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    result = run()
    assert result == json.loads((DATA/"early.json").read_text())
    print("PASS",result["order"]["comparisons"],"threshold comparisons")
