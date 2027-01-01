"""Outward rational bounds for a finite-mean, infinite-variance demand law.

D=0 with probability 1/3, and D=2**k with probability 2/4**k, k>=1.
Take r=1. Forecast dynamics are exact, with the entire remaining demand tail
included as a reset. Stationary probabilities use rigorous enclosures.
"""
from fractions import Fraction as F
import json


def bracket():
    # For q=exp(-xi), q=E[q**D]. Root in (1/4,1/2), other root at 1.
    def sign(x):
        partial = F(1,3)-x
        t = x
        for k in range(1,9):
            t *= t
            partial += F(2,4**k)*t
        remainder = F(2,3*4**8)*t*t
        if partial>0:
            return 1
        if partial+remainder<0:
            return -1
        raise ArithmeticError("Tighter series bound needed")
    a,b = F(1,4),F(1,2)
    assert sign(a)>0 and sign(b)<0
    for _ in range(198):
        m = (a+b)/2
        if sign(m)>0:
            a = m
        else:
            b = m
    assert b-a == F(1,2**200)
    return a,b


def floorq(x):
    return x.numerator//x.denominator


def ceilq(x):
    return -floorq(-x)


def run():
    # Stationary P(B>=j)=q**j since all upward jumps are by one.
    # Bound mass at j by directed rounding on a dyadic mesh.
    q0,q1 = bracket()
    h0,h1 = q0/(1-q0),q1/(1-q1)
    mesh = 2**224
    lo,hi = mesh,mesh
    mass = []
    N,top = 256,128
    for j in range(N+1):
        mass.append((F(floorq(lo*(1-q1)),mesh),F(ceilq(hi*(1-q0)),mesh)))
        lo,hi = floorq(lo*q0),ceilq(hi*q1)
    # Uniform upper domination by (j+1)^2 2^-j for j>N.
    tail = F(2*(N+2)**2,2**N)
    assert F((N+3)**2,2*(N+2)**2)<F(3,4)
    assert sum(x for x,y in mass)<=1<=sum(y for x,y in mass)+tail
    base = 3*4**8
    atoms = [(0,base//3)]+[(2**k,2*base//4**k) for k in range(1,9)]
    assert 2**9>N+top+1
    denom = 1
    f = [1]*(N+top+2)
    g = list(range(len(f)))
    counts = 0
    records = []
    for n in range(1,top+1):
        fs,gs = [],[]
        denom *= base
        for j in range(len(f)-1):
            Fnum,Gnum,rest = 0,0,base
            for size,weight in atoms:
                if size>j+1:
                    break
                idx = j+1-size
                Fnum += weight*f[idx]
                Gnum += weight*g[idx]
                rest -= weight
            assert rest>0
            fs.append(Fnum)
            gs.append(Gnum+rest*g[0])
        f,g = fs,gs
        for j in range(N+1):
            assert g[j+1]-g[j] == f[j]
            counts += 1
        if n & (n-1):
            continue
        M0,M1,E0,E1,A0,A1,P0,P1 = (F(0),)*8
        for j,(a,b) in enumerate(mass):
            sq = F(f[j],denom)**2
            y = F(g[j],denom)
            M0 += a*sq
            M1 += b*sq
            E0 += a*y
            E1 += b*y
            A0 += a*max(0,y-h1,h0-y)**2
            A1 += b*max(y-h0,h1-y)**2
            P0 += a*max(0,y-h1)**2
            P1 += b*max(0,y-h0)**2
        M1 += tail
        E1 += tail
        A1 += tail
        P1 += tail
        assert E0<=h1 and E1>=h0
        def interval(x,y):
            assert 0<x<=y and y-x < x/F(10**20)
            # A transparent outer interval at 10^-10 precision.
            u,v = floorq(x*10**10),ceilq(y*10**10)
            assert v-u<=2
            return [u,v]
        records.append(dict(L=n,EG2_over_M=interval(A0/M1,A1/M0),
                            Epositive2_over_M=interval(P0/M1,P1/M0)))
    return dict(interval_units="1e-10",order=1,mean_demand=2,
                stationary_q=[floorq(10**10*q0),ceilq(10**10*q1)],
                forecast_differences=counts,rows=records)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),indent=2))
