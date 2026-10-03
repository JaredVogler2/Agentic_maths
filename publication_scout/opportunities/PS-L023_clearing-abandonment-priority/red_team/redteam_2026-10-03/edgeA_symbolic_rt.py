#!/usr/bin/env python3
"""Independent red-team re-run of the F07 edge-A symbolic claim (gamma1 = gamma2 = 1, a = mu1, b = mu2).
Written without reading the project's implementation details beyond the claim itself; uses sympy's sparse
rational-function field (not sp.cancel) and computes U(n) = E[(K'/n) L(K'-1)] by the first-step recursion that the
red-team report derives independently:  U(n) = (b L(n-1) + (n-1) U(n-1))/(n+b), U(1) = 0.
Claim checked for each n:  E1 = (b+1)M(n) - b/a = (a-b) P/D1,  E2 = (b+1)M(n) - (b+1)/(a+1) = (b-a) R/D2,
with P, R, D1, D2 having only non-negative coefficients (and P, R, D not zero) => for all a,b>0 (b+1)M(n) lies
between b/a and (b+1)/(a+1) (inclusive; equality only if a=b, or n=1 for E2).
Also checks numerically-exact sanity at random rational (a,b) against the Fraction recursion.
Usage: python3 edgeA_symbolic_rt.py NMAX"""
import sys
import time
from fractions import Fraction as Fr
import random
from sympy import QQ
from sympy.polys.fields import field

K, a, b = field("a,b", QQ)
R_ = K.ring


def nonneg(poly):
    cs = list(poly.coeffs())
    return len(cs) > 0 and all(c >= 0 for c in cs)


def certify(E, factor):
    """E = factor * Q / D with Q, D non-negative-coefficient polynomials. Returns (ok, nterms)."""
    num, den = E.numer, E.denom
    if num == 0:
        return None, 0
    q, rem = num.div([factor.numer])
    assert rem == 0, "not divisible"
    q = q[0]
    if not nonneg(den):
        q, den = -q, -den
    return (nonneg(q) and nonneg(den)), len(q.terms())


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    t0 = time.time()
    L, U = K(0), K(0)
    idents = 0
    random.seed(1)
    samples = [(Fr(random.randint(1, 50), random.randint(1, 20)), Fr(random.randint(1, 50), random.randint(1, 20)))
               for _ in range(5)]
    Lf = {s: Fr(0) for s in samples}
    Uf = {s: Fr(0) for s in samples}
    for n in range(1, nmax + 1):
        Lprev = L
        L = n * (L + b / (b + n - 1)) / (n + a)
        U = K(0) if n == 1 else (b * Lprev + (n - 1) * U) / (n + b)
        M = L - U
        for s in samples:
            sa, sb = s
            Lp = Lf[s]
            Lf[s] = Fr(n) * (Lp + sb / (sb + n - 1)) / (n + sa)
            Uf[s] = Fr(0) if n == 1 else (sb * Lp + (n - 1) * Uf[s]) / (n + sb)
            assert M.numer(sa, sb) / M.denom(sa, sb) == Lf[s] - Uf[s]
        for name, target, fac in (("E1", b / a, a - b), ("E2", (b + 1) / (a + 1), b - a)):
            ok, nt = certify((b + 1) * M - target, K(fac))
            if ok is None:
                assert n == 1 and name == "E2"
                print("n=%d %s identically zero (n=1: C2 endpoint)" % (n, name))
                continue
            print("n=%d %s: quotient terms %d, non-negative certificate: %s  (%.1fs)" % (n, name, nt, ok, time.time() - t0))
            assert ok
            idents += 1
    print("RED-TEAM edge A symbolic: %d sign identities certified for n=1..%d, all a,b>0; %d rational sample "
          "cross-checks" % (idents, nmax, nmax * len(samples)))


if __name__ == "__main__":
    main()
