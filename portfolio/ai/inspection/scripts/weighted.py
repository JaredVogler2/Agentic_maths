"""Tests for WEIGHTED.md. Offline, rational comparisons, no LP library.

The proof uses an LP. The tiny end-to-end check explicitly searches a finite
set of points containing all integral sets, not all fractional LP vertices.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import log1p, prod
from pathlib import Path
from random import Random
import json

DATA = Path(__file__).resolve().parents[1] / "evidence"
ALPHA = F(12,5)
RATIO = F(17,16)


def check_dp():
    """Compact rows versus direct residual maximization for a fixed x.

    The small weight and M values here test the algebraic DP identity.
    """
    stats = Counter()
    rng = Random(4917)
    for trial in range(50):
        n = rng.randint(1,7)
        w = [rng.randrange(8) for _ in range(n)]
        den = 16
        x = [rng.randrange(den+1) for _ in w]
        M = rng.randint(5,14)
        W = sum(w)
        b = F(M+1,M)
        all_rows = F(0)
        dp_rows = F(0)
        pw = [b**(-j) for j in range(4*W+M+1)]
        for l in range(1,3*W+M+1):
            v = [min(t,l)*z for t,z in zip(w,x)]
            dist = {0:0}
            for t,z in zip(w,v):
                new = {s:y+z for s,y in dist.items()}
                for s,y in dist.items():
                    new[s+t] = min(new.get(s+t, y),y)
                dist = new
            check = {}
            for mask in range(1<<n):
                s = sum(t for j,t in enumerate(w) if mask>>j&1)
                y = sum(z for j,z in enumerate(v) if not mask>>j&1)
                check[s] = min(check.get(s,y),y)
                all_rows = max(all_rows,(den*l-y)*pw[l+s])
                stats["explicit_rows"] += 1
            assert dist == check
            dp_rows = max(dp_rows, max((den*l-y)*pw[l+s] for s,y in dist.items()))
            stats["layers_checked"] += 1
        assert dp_rows == all_rows
        stats["profiles"] += 1
    return dict(stats)


def levels(w, y, big):
    """Compute H using runs of sorted weights instead of counting levels."""
    run = [i for i in big if y[i]<1]
    run.sort(key=lambda i: (-w[i], i))
    mass = F(0)
    H = h = 0
    for j,i in enumerate(run):
        mass += y[i]
        following = w[run[j+1]] if j+1<len(run) else 0
        H += (mass//1)*(w[i]-following)
        if mass >= 1 and h == 0:
            h = w[i]
    left = [max(0, w[i]-h) if i in big else w[i] for i in range(len(w))]
    return tuple(run), H, h, left


def witness(x,w,big,stats):
    """One exact inequality (2) must already certify the initial potential.

    Floating point proposes l. Its validity is checked in integers and the
    final comparison is between rational numbers with no tolerance.
    """
    M = 100*len(x)
    b = F(M+1,M)
    a = F(37*(M+1),100)
    y = [min(1,ALPHA*v) for v in x]
    idx = [i for i,v in enumerate(y) if v<1]
    run,H,h,left = levels(w,y,big)
    assert all(b**w[i] <= 2 for i in idx if i not in big)
    assert H == sum(sum(y[i] for i in run if w[i]>=j)//1 for j in range(1,h+1))
    factors = [y[i]*(1-b**(-left[i])) for i in idx]
    l = M+H+int(sum(map(float,factors))/log1p(1/M))
    assert 1 <= l <= 3*sum(w)+M
    lhs = prod(1-z for z in factors)
    deficit = l-sum(min(w[i],l)*x[i] for i in idx)
    rhs = F(102,100)*deficit*b**(H-l)/a
    assert lhs <= rhs
    stats["trials"] += 1
    stats["active_cutoffs"] += int(h>0)
    stats["saturated"] += int(len(idx) < len(w))
    stats["largest_fraction_of_bound_ppm"] = max(
        stats["largest_fraction_of_bound_ppm"], lhs*1000000//rhs)


def check_witnesses():
    stats = Counter()
    rng = Random(44811)
    for n in (2,3,4,6,8):
        M = 100*n
        u = log1p(1/M)
        half = int(log1p(1)/u)
        for _ in range(24):
            x = [F(rng.choice([0,1,2,4,7,9,11,12,13,20,30]),30) for _ in range(n)]
            w = [rng.choice([0,1,half-1,half,half+1,M,2*M,3*M]) for _ in range(n)]
            big = [i for i,v in enumerate(w) if v>half]
            witness(x,w,big,stats)
        for q in (F(0),F(1,100),F(1,5),F(399,1000),F(2,5),F(1)):
            w = [3*M]*n
            witness([q]*n,w,list(range(n)),stats)
    return dict(stats)


def weights(dice,cost):
    n,d = len(dice),len(dice[0])
    b = 1+F(1,100*n)
    def integer(p):
        limit = 1/(1-p) if p < 1 else F(1000*d*sum(cost),min(cost))
        l,u = 0,1
        while b**u <= limit:
            l,u = u,2*u
        while l+1<u:
            mid = (l+u)//2
            if b**mid <= limit:
                l = mid
            else:
                u = mid
        return u if p==1 and b**l < limit else l
    return [[integer(p) for p in row] for row in dice], b


def configuration(x,dice,w,b):
    y = [min(F(1),ALPHA*v) for v in x]
    sat = [i for i,p in enumerate(y) if p==1]
    groups = []
    color = []
    for j in range(len(w[0])):
        big = [i for i,row in enumerate(dice) if row[j]>F(1,2)]
        col = [row[j] for row in w]
        run,H,_,res = levels(col,y,big)
        if run:
            groups.append(run)
        color.append((b**(-sum(col[i] for i in sat)-H),
                      [0 if i in sat else 1-b**(-z) for i,z in enumerate(res)]))

    def cap(z):
        return min(F(1),sum(p*prod(1-r*t for r,t in zip(a,z)) for p,a in color))
    return y,groups,cap


def dot(x,c):
    return sum(t*p for t,p in zip(x,c))


def rounded(cfg,cost,g,j,stats):
    y,groups,cap = cfg
    n = len(y)
    initial = g*dot(y,cost)+j*cap(y)
    def value(z):
        return g*dot(z,cost)+j*cap(z)
    def ok(z):
        for row in groups:
            u,v = F(0),F(0)
            for i in row:
                u += y[i]
                v += z[i]
                assert u//1 <= v <= -(-u//1)
    z = y[:]
    while True:
        frac = [i for i,v in enumerate(z) if 0 < v < 1]
        if not frac:
            break
        row = next((r for r in groups if frac[0] in r), (frac[0],))
        turn = [i for i in row if i in frac]
        x1,x2 = z[:],z[:]
        if len(turn) >= 2:
            a,b = turn[:2]
            t1,t2 = min(z[a],1-z[b]), min(z[b],1-z[a])
            x1[a] -= t1
            x1[b] += t1
            x2[a] += t2
            x2[b] -= t2
            stats["pair_moves"] += 1
        else:
            a = turn[0]
            x1[a],x2[a] = F(0),F(1)
            t1,t2 = z[a],1-z[a]
            stats["single_moves"] += 1
        ok(x1)
        ok(x2)
        v1,v2 = value(x1),value(x2)
        assert t2*v1+t1*v2 <= (t1+t2)*value(z)
        z = x1 if v1 <= v2 else x2
    assert value(z) <= initial
    return [i for i,u in enumerate(z) if u], cap(z)


def miss_all(dice):
    # Exact survival on every subset from all outcomes, independent of (1).
    n,d = len(dice),len(dice[0])
    out = [0]*(1<<n)
    for z in product(range(d),repeat=n):
        p = prod(row[j] for row,j in zip(dice,z))
        if p:
            for s in range(1<<n):
                if len(set(z[i] for i in range(n) if s>>i&1)) < d:
                    out[s] += p
    return out


def finite(dice,cost):
    n,d = len(dice),len(dice[0])
    w,b = weights(dice,cost)
    R = miss_all(dice)
    stats = Counter()
    def price(order):
        s = result = 0
        for i in order:
            result += R[s]*cost[i]
            s |= 1<<i
        assert s == (1<<n)-1
        return result

    exact = min(price(p) for p in permutations(range(n)))
    # Include every integral set. Additional fractional points exercise
    # rounding, with their own budget, in the end-to-end test.
    rng = Random(9817)
    profile = list(product((F(0),F(1)),repeat=n))
    for _ in range(32):
        profile.append([F(rng.choice((0,1,2,3,5,8)),8) for _ in range(n)])
    profile.extend([[q]*n for q in (F(1,5),F(39,100),F(2,5))])
    pool = []
    for x in profile:
        cfg = configuration(x,dice,w,b)
        y,_,cap = cfg
        P = cap(y)
        pool.append((dot(x,cost),P,cfg))
        selected,bound = rounded(cfg,cost,F(1),F(2),stats)
        assert R[sum(1<<i for i in selected)] <= bound
    m,C = min(cost),sum(cost)
    lists = [[] for _ in range(16)]
    k,i = F(m),0
    while k < C:
        admissible = [item for item in pool if item[0] <= k]
        _,P,cfg = min(admissible,key=lambda item:(item[1],item[0]))
        for s,r in enumerate(R):
            if sum(c for j,c in enumerate(cost) if s>>j&1) <= k:
                assert P <= F(162,100)*r+F(102,100000)*m/C
        lists[i%16].append((k,P,cfg))
        k,i = k*RATIO,i+1
    stats["budgets"] = i
    orders = []
    upper = F(0)
    for items in lists:
        groups = [(list(range(n)),F(0))]
        rhs = C*items[-1][1] if items else C
        for i in range(len(items)-1,-1,-1):
            k,P,cfg = items[i]
            g = items[i-1][1] if i else F(1)
            j = sum(cost[t] for t in groups[-1][0])
            selected,bound = rounded(cfg,cost,g,j,stats)
            assert g*sum(cost[t] for t in selected)+j*bound <= g*ALPHA*k+j*P
            assert R[sum(1<<i for i in selected)] <= bound
            groups.append((selected,bound))
            rhs += ALPHA*k*g
        order,cert,prior = [],F(0),F(1)
        for group,A in reversed(groups):
            cert += prior*sum(cost[i] for i in group)
            prior = A
            order += [i for i in group if i not in order]
        assert price(order) <= cert <= rhs
        orders.append((cert,tuple(order)))
        upper += rhs
    assert upper <= 16*11*exact
    cert,order = min(orders)
    assert exact <= price(order) <= cert <= 11*exact
    return dict(stats,n=n,d=d,cost=cost,order=order,achieved=str(price(order)),
                optimum=str(exact),certificate_ppm=-(-cert*10**6//exact))


def run():
    u,v,h = F(1,4),F(3,4),F(1,2)
    examples = [
        ([[v,u],[u,v],[v,u],[v,u]], [1,1,2,3]),
        ([[F(1),F(0)],[h,h],[u,v]], [4,1,2]),
        ([[v,u,0],[u,v,0],[0,h,h],[0,u,v],[u,0,v]], [1,4,1,2,2]),
        ([[u,u,h],[u,h,u],[h,u,u],[u,h,u]], [1,1,1,1]),
    ]
    return {"residual":check_dp(),"witness":check_witnesses(),
            "orders":[finite([[F(p) for p in row] for row in dice],cost)
                      for dice,cost in examples]}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    result = json.loads(json.dumps(run()))
    assert result == json.loads((DATA/"weighted.json").read_text())
    print("PASS",result["witness"]["trials"],"potential checks")
