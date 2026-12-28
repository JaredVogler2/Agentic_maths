"""Recover integer margins without EBGM. All displayed statistics scaled by 200."""
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from typing import NamedTuple


class Row(NamedTuple):
    a: int
    r: int
    p: int
    x: int
    h: int = 1
    hx: int = 1


def bounds(rows):
    """Bounds on D from all R,P and on the first c from P,X."""
    assert all(p-h > 200 and r-p+2*h > 0 for a,r,p,x,h,hx in rows)
    lo = max(max(t.a for t in rows)+1,
             max(ceil(F(a*(r+h-200), r-p+2*h)) for a,r,p,x,h,hx in rows))
    hi = min(a*(r-h-200)//(r-p-2*h) for a,r,p,x,h,hx in rows if r-p > 2*h)
    a,r,p,x,h,hx = rows[0]
    L = F(a*(p-h-200)**2, p-h)
    U = F(a*(p+h-200)**2*lo, (p+h)*(lo-a))
    assert 0 < x-hx <= x+hx < L
    return lo, hi, ceil(a*(x-hx)/(U-x+hx)), floor(a*(x+hx)/(L-x-hx))


def chi_delta(D, M, a, c, target):
    """Sign of 200*Pearson minus target."""
    return 200*(D+M)*(a*M-D*c)**2 - target*D*M*(a+c)*(D+M-a-c)


def initial(rows):
    low,high,cmin,cmax = bounds(rows)
    a,r,p,x,h,hx = rows[0]
    for D in range(low,high+1):
        for c in range(cmin,cmax+1):
            lo = max(c+1, -(-c*((r-h)*(D-a)+200*a)//(200*a)), -(-c*(p-h)*D//(200*a)))
            hi = min(c*((r+h)*(D-a)+200*a)//(200*a), c*(p+h)*D//(200*a))
            # Pearson increases with M on aM > Dc.
            if lo > hi or chi_delta(D,lo,a,c,x+hx)>0 or chi_delta(D,hi,a,c,x-hx)<0:
                continue
            for M in range(lo,hi+1):
                if chi_delta(D,M,a,c,x-hx)>=0 and chi_delta(D,M,a,c,x+hx)<=0:
                    yield D,M


def ratios(D,M,a,r,p,h=1):
    """Integer interval of c for the two ratios. Valid on either side of 1."""
    lo = max(1, -(-200*a*M//((r+h)*(D-a)+200*a)), -(-200*a*M//((p+h)*D)))
    hi = min(M-1, 200*a*M//((r-h)*(D-a)+200*a), 200*a*M//((p-h)*D))
    return lo,hi


def choices(D,M,row):
    """All feasible c, exploiting that Pearson falls with c for aM > Dc."""
    a,r,p,x,h,hx = row
    lo,hi = ratios(D,M,a,r,p,h)
    right = hi
    while lo < right:
        m = (lo+right)//2
        if chi_delta(D,M,a,m,x+hx)>0:
            lo = m+1
        else:
            right = m
    for c in range(lo,hi+1):
        if chi_delta(D,M,a,c,x-hx)<0:
            break
        if chi_delta(D,M,a,c,x+hx)<=0:
            yield c


def solve(rows):
    return {(D,M) for D,M in set(initial(rows))
            if all(next(choices(D,M,t), None) is not None for t in rows[1:])}


def direct(D,M,c,row):
    a,r,p,x,h,hx = row
    b,d,N = D-a,M-c,D+M
    return min(a,b,c,d)>0 and all(abs(200*v-y)<=err for v,y,err in (
        (F(a*d,b*c),r,h), (F(a*(c+d),c*(a+b)),p,h),
        (F(N*(a*d-b*c)**2,(a+b)*(c+d)*(a+c)*(b+d)),x,hx)))


def controls():
    count = 0
    for a,b,c,d in product(range(1,6),range(1,5),range(1,5),range(1,12)):
        D,M = a+b,c+d
        r,p = F(a*d,b*c), F(a*M,D*c)
        x = F((D+M)*(a*d-b*c)**2,D*M*(a+c)*(b+d))
        if p<=F(11,10):
            continue
        for hx in (1,10):
            row = Row(a,2*round(100*r),2*round(100*p),2*hx*round(100*x/hx),1,hx)
            if row.r-row.p <= 2 or row.x<=hx or (row.x+hx)*(row.p-1)>=a*(row.p-201)**2:
                continue
            assert (D,M) in set(initial([row]))
            assert list(choices(D,M,row)) == [j for j in range(1,M) if direct(D,M,j,row)]
            count += 1
    return count


def wang(path):
    """Optional comparison against the separate four-statistic inversion."""
    import denominators as four
    import xml.etree.ElementTree as ET
    for i,table in enumerate(list(ET.parse(path).iter('table'))[3:],4):
        raw = list(four.records(table))
        for h in (1,2):
            rows = [Row(a,r,p,x,h,h) for a,r,p,x,e in raw]
            three = solve(rows)
            other = {(D,M) for D,M,_ in four.solve(raw,h)}
            assert other <= three
            print('Wang table',i, 'half-width',h/200, 'three',len(three), 'four',len(other),
                  'extra (D,N)',sorted((D,D+M) for D,M in three-other))


if __name__ == '__main__':
    import sys
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('synthetic controls',controls())
    if len(sys.argv)>1:
        wang(sys.argv[1])
