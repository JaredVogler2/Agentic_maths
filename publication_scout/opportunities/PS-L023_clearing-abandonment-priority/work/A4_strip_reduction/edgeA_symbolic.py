#!/usr/bin/env python3
"""A4 symbolic: edge A (n1 = 1) with gamma1 = gamma2 = 1, for ALL mu1 = a > 0, mu2 = b > 0 and each fixed n <= NMAX.

M(n) = L(n) - U(n), with L(n) = n (L(n-1) + b/(b+n-1))/(n+a), L(0) = 0, and U(n) = ((n-1) U(n-1) + b L(n-1))/(n+b),
U(1) = 0 (see strip_formulas.py / F07). Edge-A conjecture: (b+1) M(n) <= max(b/a, (b+1)/(a+1)).
We verify, as exact identities of rational functions in a, b:
   E1(n) := (b+1) M(n) - b/a          = (a - b) * P_n(a,b) / D1_n(a,b)
   E2(n) := (b+1) M(n) - (b+1)/(a+1)  = (b - a) * R_n(a,b) / D2_n(a,b)
with P_n, R_n polynomials whose coefficients are all >= 0 (not all zero for n >= 2), and D1_n, D2_n polynomials with
all coefficients >= 0 (positive for a, b > 0). Then for every a, b > 0:  sign(E1) = sign(a-b), sign(E2) = sign(b-a),
i.e. (b+1) M(n) lies between (b+1)/(a+1) and b/a, which implies the edge-A inequality at that n.
Usage: python3 edgeA_symbolic.py NMAX
"""
import sys
import sympy as sp

a, b = sp.symbols("a b", positive=True)


def nonneg_poly(expr):
    p = sp.Poly(sp.expand(expr), a, b)
    cs = p.coeffs()
    return all(c >= 0 for c in cs) and any(c > 0 for c in cs)


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    L = sp.Integer(0)
    U = sp.Integer(0)
    Lprev = sp.Integer(0)
    checked = 0
    for n in range(1, nmax + 1):
        Lprev = L
        L = sp.cancel(n * (L + b / (b + n - 1)) / (n + a))
        U = sp.Integer(0) if n == 1 else sp.cancel(((n - 1) * U + b * Lprev) / (n + b))
        M = sp.cancel(L - U)
        for (target, sgn, name) in (((b / a), (a - b), "E1"), ((b + 1) / (a + 1), (b - a), "E2")):
            E = sp.cancel((b + 1) * M - target)
            num, den = sp.fraction(sp.together(E))
            num, den = sp.expand(num), sp.expand(den)
            if num == 0:
                ok = (n == 1 and name == "E2")
                print("n=%d %s: identically 0 (%s)" % (n, name, "expected at n=1" if ok else "UNEXPECTED"))
                assert ok
                continue
            q, r = sp.div(sp.Poly(num, a, b), sp.Poly(sgn, a, b))
            assert r.is_zero, "numerator not divisible by %s at n=%d" % (sgn, n)
            qe = q.as_expr()
            # make the denominator coefficients non-negative (flip a global sign if needed)
            if not nonneg_poly(den):
                den, qe = -den, -qe
            ok = nonneg_poly(den) and nonneg_poly(qe)
            print("n=%d %s: numerator = (%s) * Q with Q of degree %d, %d terms, all coefficients >= 0: %s; "
                  "denominator coefficients >= 0: %s" % (n, name, sgn, sp.Poly(qe, a, b).total_degree(),
                                                          len(sp.Poly(qe, a, b).terms()), nonneg_poly(qe),
                                                          nonneg_poly(den)))
            assert ok, "sign structure fails at n=%d (%s)" % (n, name)
            checked += 1
    print("edge A sign structure verified symbolically for all a, b > 0 and n = 1..%d (%d identities)"
          % (nmax, checked))


if __name__ == "__main__":
    main()
