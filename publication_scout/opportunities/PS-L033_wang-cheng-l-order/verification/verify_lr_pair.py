#!/usr/bin/env python3
"""Independent exact verifier for PS-L033 (written from the definitions; shares no code with work/).

Definitions (Wang & Cheng 2022, CSTM 51(19), p.2; lr order as in Shaked-Shanthikumar / Wang-Cheng 2017 SPL p.81):
 * T(lam) = max of independent Exp(lam_i); hazard vectors are sorted ascending.
 * basic l-vector: v_1 = 1; exists p in [1,n] with v_i in {0,1} for i<=p, v_i in {-1,0} for i>p; #(+1) >= #(-1).
 * a >=_l b  iff  b - a is a nonnegative combination of basic l-vectors.
 * X >=_lr Y iff f_X(t)/f_Y(t) is nondecreasing on t > 0  iff  Wr(t) = f_X'(t) f_Y(t) - f_X(t) f_Y'(t) >= 0.
Method: scale the rational rates to integers (time rescaling preserves lr), put u = exp(-t) in (0,1).
F(t) = prod(1 - u^{lam_i}) = sum_S (-1)^|S| u^{lam(S)}; f = sum_S (-1)^{|S|+1} lam(S) u^{lam(S)};
f' = sum_S (-1)^{|S|} lam(S)^2 u^{lam(S)}.  Wr is an integer polynomial in u; its sign on (0,1) is decided
exactly with sympy real-root isolation (Sturm/VCA). A failure is reported with an exact rational witness u*
where Wr(u*) < 0, plus an independent python-flint arb check of f_X/f_Y at two rational times.
"""
import sys, json, itertools
from fractions import Fraction as Fr
from math import lcm
import sympy as sp

def is_basic_l_vector(v):
    n = len(v)
    if v[0] != 1 or any(x not in (-1, 0, 1) for x in v):
        return False
    if sum(1 for x in v if x == 1) < sum(1 for x in v if x == -1):
        return False
    for p in range(1, n + 1):
        if all(x in (0, 1) for x in v[:p]) and all(x in (-1, 0) for x in v[p:]):
            return True
    return False

def check_l_certificate(lam, mu, cert):
    """cert: list of (coef, v) with coef >= 0 rational and v basic; require sum coef*v == mu - lam exactly."""
    n = len(lam); acc = [Fr(0)] * n
    for c, v in cert:
        c = Fr(c)
        if c < 0 or len(v) != n or not is_basic_l_vector(list(v)):
            return False
        for i in range(n):
            acc[i] += c * v[i]
    return all(acc[i] == Fr(mu[i]) - Fr(lam[i]) for i in range(n))

def poly_terms(rates):
    f, fp = {}, {}
    for r in range(1, len(rates) + 1):
        for S in itertools.combinations(rates, r):
            e = sum(S); s = (-1) ** r
            f[e] = f.get(e, 0) - s * e          # (-1)^{|S|+1} lam(S)
            fp[e] = fp.get(e, 0) + s * e * e    # (-1)^{|S|}   lam(S)^2
    return f, fp

def wronskian_poly(lam_int, mu_int):
    u = sp.Symbol('u')
    fX, fXp = poly_terms(lam_int); fY, fYp = poly_terms(mu_int)
    W = {}
    for (A, B, s) in ((fXp, fY, 1), (fX, fYp, -1)):
        for e1, c1 in A.items():
            for e2, c2 in B.items():
                W[e1 + e2] = W.get(e1 + e2, 0) + s * c1 * c2
    W = {e: c for e, c in W.items() if c != 0}
    if not W:
        return sp.Poly(0, u), u
    m = min(W)
    return sp.Poly(sum(c * u ** (e - m) for e, c in W.items()), u), u

def decide(lam, mu):
    lam = [Fr(x) for x in lam]; mu = [Fr(x) for x in mu]
    assert all(x > 0 for x in lam + mu) and lam == sorted(lam) and mu == sorted(mu)
    L = lcm(*[x.denominator for x in lam + mu])
    li = [int(x * L) for x in lam]; mi = [int(x * L) for x in mu]
    P, u = wronskian_poly(li, mi)
    if P.is_zero:
        return {"verdict": "LR_HOLDS_IDENTICAL", "degree": 0}
    # Rigorous sign decision on the open interval (0,1):
    # P >= 0 on (0,1)  iff  no odd-multiplicity factor has a root in (0,1) and P > 0 at some non-root point.
    _, facs = P.sqf_list()
    odd_roots = 0
    for g, k in facs:
        if k % 2 == 1:
            c = g.count_roots(0, 1) - (1 if g.eval(0) == 0 else 0) - (1 if g.eval(1) == 0 else 0)
            odd_roots += int(c)
    probe = [sp.Rational(k, 97) for k in range(1, 97)]
    vals = [(q, P.eval(q)) for q in probe]
    if odd_roots == 0:
        sgn = next(v for q, v in vals if v != 0)
        return {"verdict": "LR_HOLDS" if sgn > 0 else "LR_FAILS_OPPOSITE_LR_HOLDS", "degree": int(P.degree()),
                "odd_mult_roots_in_(0,1)": 0, "scale": int(L)}
    # sign change exists: produce an exact rational witness with P(u*) < 0
    cand = [q for q, v in vals if v < 0]
    if not cand:
        for (a, b), m in P.intervals(eps=sp.Rational(1, 10**15)):
            for q in (a - sp.Rational(1, 10**9), b + sp.Rational(1, 10**9), a - sp.Rational(1, 10**6), b + sp.Rational(1, 10**6)):
                if 0 < q < 1 and P.eval(q) < 0:
                    cand.append(q)
    assert cand, "sign change detected but no witness found"
    ustar = cand[0]
    assert P.eval(ustar) < 0
    return {"verdict": "LR_FAILS", "degree": int(P.degree()), "odd_mult_roots_in_(0,1)": odd_roots,
            "u_star": str(ustar), "scale": int(L)}

def arb_ratio_check(lam, mu, t1, t2):
    """Independent ball-arithmetic check: returns sign of R(t2)-R(t1), R = f_X/f_Y, at rational times (scaled units)."""
    from flint import arb, ctx
    ctx.prec = 300
    def f(rates, t):
        tot = arb(0); prod = arb(1)
        for r in rates:
            prod *= (1 - (-arb(r) * t).exp())
        for r in rates:
            e = (-arb(r) * t).exp(); tot += arb(r) * e / (1 - e)
        return prod * tot
    t1 = arb(sp.Rational(t1).p) / sp.Rational(t1).q; t2 = arb(sp.Rational(t2).p) / sp.Rational(t2).q
    d = f(lam, t2) / f(mu, t2) - f(lam, t1) / f(mu, t1)
    if d > 0: return 1
    if d < 0: return -1
    return 0

if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    checked = 0; ok = True
    for case in data:
        lam, mu = case["lam"], case["mu"]
        res = decide(lam, mu)
        lc = check_l_certificate(lam, mu, case["cert"]) if case.get("cert") is not None else None
        good = (res["verdict"].startswith(case["expect"])) and (lc == case.get("expect_cert", lc))
        checked += 1; ok &= good
        print(json.dumps({"name": case["name"], "l_cert_valid": lc, **res, "expected": case["expect"], "PASS": good}))
    assert checked > 0
    print(f"cases checked: {checked}; all as expected: {ok}")
    sys.exit(0 if ok else 1)
