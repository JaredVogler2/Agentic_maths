#!/usr/bin/env python3
"""Numerical check of the Jacobian decompositions of research/P02_ORDER4.md, section 3.

For an order-4 labelled triple (A, B, C) (2R = T_A) and many primes p of good reduction:

  (1) #X_T(F_p) is counted DIRECTLY from the definition  X_T : w^2 = f(P) = x(P) x(P + 2R) + 1
      on E_T : y^2 = (Ax+1)(Bx+1)(Cx+1): 2R is computed by doubling R = (1/ABC, rst/ABC) over F_p
      (not from the closed form), every affine P != T_A contributes 1 + chi(f(P)) (1 if f(P) = 0),
      and each of the two double poles O, T_A contributes 1 + chi(-BC) (local analysis in the note).
      It is compared with p + 1 - a_p(E_T) - a_p(F_Y) - a_p(F_Z), where a_p comes from PARI (ellap)
      on the Weierstrass models of o4lib.curves_of:
          F_Z : z^2 = u Delta(u),   F_Y : z^2 = -u L(u) Delta(u),
          Delta(u) = (ABC u - kappa)^2 - 4B^2C^2(u-1),  L(u) = BC(u-1) - 1,  kappa = ABC + A - B - C.
  (2) #Y_T(F_p) on the sextic eta^2 = -L(w^2) Delta(w^2) is compared with p+1 - a_p(E') - a_p(F_Y),
      #Z_T(F_p) on z^2 = (1+BC)(tau^2+BC)[(ABC(1+BC) - kappa(tau^2+BC))^2 - 4B^2C^2(1-tau^2)(tau^2+BC)]
      with p+1 - a_p(E') - a_p(F_Z).
  (3) a_p(E') = a_p(E_T), a_p(F1) = a_p(F_Z), a_p(F2) = a_p(F_Y) (isogenies).

Output: results/P02/order4_theory/frobenius_check.json.  Run time: about 1-3 minutes.
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402

TRIPLES = [
    ("T1 Gamma-family k=1", ("-64/255", "119/120", "225/136")),
    ("T2 sporadic", ("-1189/280", "-567/290", "-3200/1827")),
    ("T3 sporadic", ("-2560/1157", "-10591/9360", "1053/7120")),
    ("T4 sporadic", ("-12800/38181", "-979/3120", "16731/7120")),
    ("C8 n=2 regular", ("-36/35", "49/60", "-85/84")),
]


def modp(q: Fr, p: int) -> int:
    return q.numerator * pow(q.denominator, -1, p) % p


def chi(v: int, p: int) -> int:
    v %= p
    if v == 0:
        return 0
    return 1 if pow(v, (p - 1) // 2, p) == 1 else -1


def ec_add(P, Q, A3, A2, A1, p):
    """Addition on y^2 = A3 x^3 + A2 x^2 + A1 x + 1 over F_p; None = O."""
    if P is None:
        return Q
    if Q is None:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2:
        if (y1 + y2) % p == 0:
            return None
        lam = (3 * A3 * x1 * x1 + 2 * A2 * x1 + A1) * pow(2 * y1, -1, p) % p
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = ((lam * lam - A2) * pow(A3, -1, p) - x1 - x2) % p
    return (x3, (-(y1 + lam * (x3 - x1))) % p)


def sqrt_mod(v, p):
    v %= p
    if v == 0:
        return 0
    # Tonelli-Shanks (p odd prime), assumes v is a QR
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(v, q, p), pow(v, (q + 1) // 2, p)
    while t != 1:
        i, tt = 0, t
        while tt != 1:
            tt = tt * tt % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    return r


def count_XT(lab, p):
    A, B, C = lab
    a, b, c = (modp(v, p) for v in (A, B, C))
    A3, A2, A1 = a * b * c % p, (a * b + a * c + b * c) % p, (a + b + c) % p
    T = L.Curve(*lab)
    xR, yR = T.R()
    R = (modp(xR, p), modp(yR, p))
    R2 = ec_add(R, R, A3, A2, A1, p)
    assert R2 is not None and R2[1] == 0, "2R is not 2-torsion mod p"
    xTa = R2[0]
    total = 0
    for x in range(p):
        h = (a * x + 1) * (b * x + 1) * (c * x + 1) % p
        k = chi(h, p)
        if k < 0:
            continue
        ys = [0] if k == 0 else [sqrt_mod(h, p)]
        if k > 0:
            ys.append((-ys[0]) % p)
        for y in ys:
            P = (x, y)
            if x == xTa and y == 0:
                continue  # T_A: handled below (double pole)
            Q = ec_add(P, R2, A3, A2, A1, p)
            assert Q is not None
            fval = (x * Q[0] + 1) % p
            total += 1 if fval == 0 else 1 + chi(fval, p)
    total += 2 * (1 + chi(-(b * c), p))
    return total


def count_hyper(coeffs, p):
    """#C(F_p) for the smooth genus-2 model y^2 = g(x), deg g = 6 (coeffs high -> low, Fractions)."""
    cs = [modp(Fr(v), p) for v in coeffs]
    tot = 0
    for x in range(p):
        v = 0
        for co in cs:
            v = (v * x + co) % p
        tot += 1 + chi(v, p)
    lc = cs[0]
    tot += 1 + chi(lc, p) if lc != 0 else 1
    return tot


def poly_coeffs_sympy(expr, var):
    import sympy as sp
    P = sp.Poly(sp.expand(expr), var)
    return [Fr(int(sp.numer(c)), int(sp.denom(c))) for c in P.all_coeffs()]


def main():
    import sympy as sp
    pari = L.pari()
    out = []
    for name, T in TRIPLES:
        T = [Fr(v) for v in T]
        lab = L.order4_labels(T)[0]
        A, B, C = lab
        cv = L.curves_of(lab)
        ud = L.uline(lab)
        kap = ud["kappa"]
        w, tau = sp.symbols("w tau")
        As, Bs, Cs, ks = (sp.Rational(v.numerator, v.denominator) for v in (A, B, C, kap))
        Dl = lambda u: (As * Bs * Cs * u - ks) ** 2 - 4 * Bs ** 2 * Cs ** 2 * (u - 1)  # noqa: E731
        Ll = lambda u: Bs * Cs * (u - 1) - 1  # noqa: E731
        Y_T = poly_coeffs_sympy(-Ll(w ** 2) * Dl(w ** 2), w)
        Z_T = poly_coeffs_sympy((1 + Bs * Cs) * (tau ** 2 + Bs * Cs) * (
            (As * Bs * Cs * (1 + Bs * Cs) - ks * (tau ** 2 + Bs * Cs)) ** 2
            - 4 * Bs ** 2 * Cs ** 2 * (1 - tau ** 2) * (tau ** 2 + Bs * Cs)), tau)
        bad = set()
        for key in ("E_T", "F_Y", "F_Z", "E'", "F1", "F2"):
            bad |= set(int(q) for q in pari.factor(abs(pari.numerator(cv[key][11])))[0])
        vals = [A, B, C, A - B, A - C, B - C, 1 + A * B, 1 + A * C, 1 + B * C, kap, kap * kap + 4 * B * B * C * C]
        for v in vals:
            for q in (v.numerator, v.denominator):
                if q not in (0, 1, -1):
                    bad |= set(int(r) for r in pari.factor(abs(q))[0])
        for coeffs in (Y_T, Z_T):
            for v in (coeffs[0], coeffs[-1]):
                for q in (v.numerator, v.denominator):
                    if q not in (0, 1, -1):
                        bad |= set(int(r) for r in pari.factor(abs(q))[0])
        rec = {"name": name, "triple_labelled": [L.fmt(v) for v in lab], "primes": [], "fails": []}
        for p in [int(q) for q in pari.primes(90)]:
            if p < 5 or p in bad:
                continue
            ap = {k: int(pari.ellap(cv[k], p)) for k in ("E_T", "F_Y", "F_Z", "E'", "F1", "F2")}
            nX = count_XT(lab, p)
            nY = count_hyper(Y_T, p)
            nZ = count_hyper(Z_T, p)
            ok = {
                "X_T": nX == p + 1 - ap["E_T"] - ap["F_Y"] - ap["F_Z"],
                "Y_T": nY == p + 1 - ap["E'"] - ap["F_Y"],
                "Z_T": nZ == p + 1 - ap["E'"] - ap["F_Z"],
                "isog": ap["E'"] == ap["E_T"] and ap["F1"] == ap["F_Z"] and ap["F2"] == ap["F_Y"],
            }
            rec["primes"].append(p)
            if not all(ok.values()):
                rec["fails"].append({"p": p, "counts": [nX, nY, nZ], "ap": ap, "ok": ok})
        rec["n_primes"] = len(rec["primes"])
        rec["all_ok"] = not rec["fails"]
        print(name, "primes checked:", rec["n_primes"], "(%d..%d)" % (rec["primes"][0], rec["primes"][-1]),
              "ALL OK" if rec["all_ok"] else "FAILS: %s" % rec["fails"][:3], flush=True)
        out.append(rec)
    with open(os.path.join(HERE, "frobenius_check.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
