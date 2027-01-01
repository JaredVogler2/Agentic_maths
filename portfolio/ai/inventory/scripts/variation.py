"""Exact lattice and finite-path checks for the projected inventory theorem."""
from fractions import Fraction as F
from math import exp, log
from functools import lru_cache
import json

# Walk X has support (+u,-d), P(X=u)=v/D. Set r=u so demand is nonnegative.
# Stationary mass at j is sum a*w**j over the coefficient pairs.
GEOM = ((F(1, 2), F(1, 2)),)
MIX = ((F(2, 5), F(1, 2)), (F(4, 15), F(-1, 3)))
LAWS = ((1, 2, 3, 7, GEOM), (1, 1, 1, 3, GEOM), (2, 1, 1, 7, MIX))


def rounded(x):
    return float(f"{float(x):.11g}")


def forecast_scale(u, d, v, D, mass):
    """Compute pair maximum and projected-stock moments by integer recurrences."""
    assert v*2**(u+d) + D-v == D*2**d
    drift = d*(D-v)-v*u
    assert drift > 0
    H = sum(a*w/(1-w)**2 for a,w in mass)
    assert sum(a/(1-w) for a,w in mass) == 1

    def pi(j):
        return sum(a*w**j for a,w in mass) if j >= 0 else 0
    assert D*pi(0) == (D-v)*sum(pi(k) for k in range(d+1))
    for j in range(1,100):
        assert D*pi(j) == v*pi(j-u) + (D-v)*pi(j+d)
    tau = log(d*(D-v)/(u*v))/(u+d)
    theta = min(tau, log(2)/2)
    rho = ((v*exp(u*theta)+(D-v)*exp(-d*theta))/D)**2
    sign = 2**(u+d)*(u*v)**2 - (d*(D-v))**2
    power = 3 if sign > 0 else 0.5 if sign < 0 else 1.5
    f, g, den = [1]*8, list(range(8)), 1
    table = []
    checks = 0
    for n in range(1,513):
        m = d*n
        den *= D
        f = [v*f[j+u] + ((D-v)*f[j-d] if j>=d else 0) for j in range(m)] + [den]*8
        offset = n*drift*(den//D)
        g = [v*g[j+u] + (D-v)*g[max(0,j-d)] for j in range(m)] + [
            j*den-offset for j in range(m,m+8)]
        for j in range(m+7):
            assert g[j+1]-g[j] == f[j]
            checks += 1
        if n & (n-1):
            continue
        # M = E[2^(-max)] from the square of the displacement CDF.
        M = F(sum((f[j]**2-(f[j-1]**2 if j else 0)) << (m-j)
                  for j in range(m+1)), den**2 << m)
        start = m+2
        delta = F(offset,den)+H
        assert start >= delta
        EG, EG2, Epos2 = F(0),F(0),F(0)
        for j in range(start):
            y = F(g[j], den)-H
            pj = pi(j)
            EG += pj*y
            EG2 += pj*y*y
            if y>0:
                Epos2 += pj*y*y
        for a,w in mass:
            # Tail from start uses G_L(j) = j - delta.
            z = start-delta
            tail0 = a*w**start/(1-w)
            EG += tail0*(z+w/(1-w))
            tail2 = tail0*(z*z+2*z*w/(1-w)+w*(1+w)/(1-w)**2)
            EG2 += tail2
            Epos2 += tail2
        assert EG == 0
        assert 0 < Epos2 <= EG2
        scale = exp(power*log(n)-n*log(rho))
        table.append(dict(L=n, scaled_M=rounded(float(M)*scale),
                          EG2_over_M=rounded(EG2/M), Epos2_over_M=rounded(Epos2/M)))
    return dict(law=[u,d,v,D],H=str(H),power=power,rho=rounded(rho),
                gradient_identities=checks, table=table)


def finite_paths(u,d,v,D,mass):
    """Exhaust every placement history for T=8 and integrate all L future demands."""
    r = F(u)
    H = sum(a*w/(1-w)**2 for a,w in mass)
    U = H+r
    zero = F(0)
    demands = ((zero,F(v,D)), (F(u+d),F(D-v,D)))
    checks = miss_K = miss_G = trunc_underflow = lost_abs = 0
    for L in (1,2,3,4):
        @lru_cache(None)
        def project(J,B,pipe):
            if not pipe:
                return J,B,max(zero,B-J),abs(J-B),(J-B)**2
            a,b,c,f,e = (zero,)*5
            for demand,prob in demands:
                i,j,k,h,m = project(max(zero,J+pipe[0]-demand),max(zero,B+r-demand),pipe[1:])
                a,b,c,f,e = a+prob*i,b+prob*j,c+prob*k,f+prob*h,e+prob*m
            return a,b,c,f,e

        def visit(J,B,pipe,n):
            nonlocal checks,miss_K,miss_G,trunc_underflow,lost_abs
            EJ, EB, EZ, W, EA2 = project(J,B,pipe)
            q = U-EJ
            assert 0 <= q <= U
            assert J+sum(pipe)+q <= U+L*F((D-v)*(u+d),D)
            delta = q-r
            G = EB-H
            assert max(0,G) <= max(0,-delta)+EZ
            assert W == -delta-G+2*EZ
            lost_abs += int(W != abs(EJ-EB))
            trunc_underflow += int(max(0,G) > max(0,-delta))
            # Project one step further with the computed order, summing edge losses.
            def loss(J,B,buf):
                ans = zero
                for demand,prob in demands:
                    a = max(zero,J+buf[0]-demand)
                    b = max(zero,B+r-demand)
                    if len(buf)==1:
                        ans += prob*((J-B+delta)**2 - (a-b)**2)
                    else:
                        ans += prob*loss(a,b,buf[1:])
                return ans
            K = loss(J,B,pipe+(q,))
            assert K >= 0
            next_A2 = project(J,B,pipe+(q,))[-1]
            assert next_A2-EA2+K+delta*delta+2*delta*G == 0
            miss_K += int(K != 0)
            miss_G += int(delta*G != 0)
            checks += 1
            if n > 1:
                for demand,_ in demands:
                    visit(max(zero,J+pipe[0]-demand),max(zero,B+r-demand),
                          pipe[1:]+(q,),n-1)
        for initial in (zero,F(1,2),F(3)):
            visit(zero,initial,(zero,)*L,8)
    assert miss_K and miss_G and trunc_underflow and lost_abs
    return dict(law=[u,d,v,D], checks=checks, omit_K=miss_K, omit_G=miss_G,
                omit_EZ=trunc_underflow, absolute_of_mean=lost_abs)


def run():
    return dict(forecast=[forecast_scale(*law) for law in LAWS],
                paths=[finite_paths(*law) for law in LAWS])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    print(json.dumps(run(),indent=2,sort_keys=True))
