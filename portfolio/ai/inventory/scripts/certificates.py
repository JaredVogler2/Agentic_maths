"""Rational checks of the lead-one certificate and the constant-order result."""
from fractions import Fraction as F
from itertools import product
from math import ceil


def residual(a, b, c, M, v, u, mark):
    """Use h+p=1. The paper also gives a worked version scaled by 92."""
    D = 1-b*c+a*b*c*(1-c)
    theta = a*b*c**3/D
    h = c + theta
    p = 1 - h
    K = b*(1-b*c)/D
    ell = c*(1-c)/(1-b*c)
    r = a/(1-b)
    vx = [max(0,v-x) for x in (0,1,M)]
    mu = sum(z*w for z,w in zip(vx,(a,b,c)))
    vals = [u+x-mu for x in vx]
    d, n, z = max(0,1-v), max(0,-v), max(0,v-M)
    def phi(x,i):
        return K*(max(0,1-x)+ell*i*(x-u))
    expected = sum(w*phi(x,i) for w,x,i in zip((a,b,c),vals,(1,mark,0)))
    cost = h*mu + p*sum(w*max(0,x-v) for w,x in zip((a,b,c),(0,1,M)))
    left = cost + expected - phi(v, mark)
    base = p*(b+c*M)-b + a*b*c*(1-b*c)/D
    A = theta+K*ell*a*c
    Q = K*(c-ell*b)*(1-b-c*u)
    central = base+A*(v-u)+Q*(mark-r)
    slack = sum(w*max(0,1-x) for w,x in zip((a,b,c),vals)) - c*mark*(1-vals[2])
    terms = (K*slack, (a+K*(ell*a*(1-a)+a*(c-ell*b)*mark))*n,
             K*(c*b+ell*b*(1-b))*mark*d,
             (c-K*(ell*a*c+c*(1-c+ell*b)*mark))*z)
    assert all(x>=0 for x in terms)
    assert left == central + sum(terms)
    return vals, sum(terms)


def family_checks():
    laws = {(F(i,n), F(j,n), F(n-i-j,n)) for n in range(3,9)
            for i in range(1,n-1) for j in range(1,n-i)}
    checked = equality = 0
    for a,b,c in sorted(laws):
        target = (1-b)/c
        end = (target+b)/(1-c)
        M = F(ceil(end)+1)
        points = (-F(1), F(0), F(1,4), F(1), target, (target+end)/2, end, M, M+1)
        for v,u,mark in product(points, (-F(1),F(0),F(1),target,target+1,M+2), (0,1)):
            vals, slack = residual(a,b,c,M,v,u,mark)
            checked += 1
            if u == target and ((mark and target<=v<=end) or (not mark and 0<=v<=target)):
                assert not slack
                assert target <= vals[0] <= end and 0 <= vals[2] <= target
                assert target <= vals[1] <= end if mark else 0 <= vals[1] <= target
                equality += 1
    return {"laws": len(laws), "identity_evaluations": checked, "invariant_tests": equality}


def moments():
    # First seven depths from the full tree, versus a two-moment recursion.
    u = F(3,2)
    tree = [(F(1,2),u,i) for i in (0,1)]
    s = d = F(0)
    count = 0
    for t in range(8):
        assert sum(w*(v-u)*i for w,v,i in tree) == s
        assert sum(w*max(0,1-v) for w,v,i in tree) == d
        assert sum(w*v for w,v,i in tree) == u
        count += len(tree)
        if t == 7:
            break
        nxt = []
        for w,v,i in tree:
            z = [max(v-x,F(0)) for x in (0,1,5)]
            avg = (z[0]+3*z[1]+2*z[2])/6
            for rem,j,num in zip(z,(1,i,0),(1,3,2)):
                nxt.append((w*num/6,u+rem-avg,j))
        tree = nxt
        s,d = (1-d/2+s)/6, 2*s/9
    for _ in range(93):
        s,d = (1-d/2+s)/6, 2*s/9
    assert abs(s-F(9,46))+abs(d-F(1,23)) < F(1,10**60)
    return {"tree_nodes":count, "recursion_steps":100}


def comparator():
    # Root isolation, balance equations for individual levels, and subgradients.
    def f(x):
        return sum(x**i for i in range(1,5))-F(1,2)
    lo,hi = F(1,3), F(38,113)
    assert f(lo) < 0 < f(hi)
    for _ in range(64):
        mid = (lo+hi)/2
        if f(mid)<0:
            lo = mid
        else:
            hi = mid
    def first(x):
        return x/((1-x)*(F(1,2)-F(5,3)*x**4))
    assert 1 < first(lo) < first(hi) < F(61,31)
    assert F(61,31) < first(lo)+1
    # Reverse transition calculation at each positive stock level.
    for j in range(1,65):
        r = (lo+hi)/2
        scale = r**(j-1)
        incoming = (scale + 3*scale*r + 2*scale*r**5)/6
        assert abs(incoming/scale - r) < F(1,10**20)
    cost = lambda r: 31*r/(1-r)+F(61*7,6)
    return {"root_bracket_width": str(hi-lo), "rho": f"{float(lo):.11f}",
            "positive_levels":64,"constant_cost":f"{float(cost(lo)):.11f}",
            "relative_gap":f"{float(F(266,3)/cost(hi)-1):.11f}"}
