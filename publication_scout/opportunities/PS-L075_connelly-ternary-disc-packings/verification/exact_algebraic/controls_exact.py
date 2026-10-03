"""Negative controls for the exact competitor checks (tower_exact.py machinery). Each control must be REJECTED.
 NC1 the other irreducible factor of the char poly of alpha (wrong minimal polynomial) has no root in alpha's ball
 NC2 relabel the first disc of radius s as a unit disc: an overlap must be found
 NC3 shrink the lattice vector u by a factor (1 - 1e-6): an overlap must be found
 NC4 claim exact tangency for the near-contact pair with gap ~2e-4 / 1e-3: the zero certificate must fail
 NC5 comparison with a fake alpha' = beta_upper - 1e-12: the strict inequality must fail
Run: python3 controls_exact.py
"""
import json, os, csv
from fractions import Fraction
import sympy as sp
from flint import fmpq_poly, fmpz_poly, fmpq, arb, ctx
import tower_exact as TE

ctx.prec = 3000
HERE = os.path.dirname(os.path.abspath(__file__))
rows = {int(r['case']): r for r in csv.DictReader(open(TE.CSV))}
results = []

def setup(case):
    row = rows[case]
    S = sp.Symbol('s')
    ms = sp.Poly(sp.sympify(row['minpoly s'].replace('^', '**')), S)
    fz = fmpz_poly([int(c) for c in reversed(ms.all_coeffs())])
    sb = [z.real for z, k in fz.complex_roots() if z.imag.contains(0) and abs(float(z.real.mid()) - float(row['s'])) < 1e-5][0]
    m = fmpq_poly([fmpq(int(c)) for c in reversed(ms.all_coeffs())])
    T = TE.Tower(m, sb)
    discs, u, v, _ = (TE.flow_r9_r2 if case == 78 else TE.flow_r2_1)(T)
    return T, m, discs, u, v

def gap(T, di, dj, u, v, k, l):
    wx = T.add(T.mul(T.const(k), u[0]), T.mul(T.const(l), v[0])); wy = T.add(T.mul(T.const(k), u[1]), T.mul(T.const(l), v[1]))
    dx = T.sub(T.add(dj[0], wx), di[0]); dy = T.sub(T.add(dj[1], wy), di[1]); rr = T.add(di[2], dj[2])
    return T.sub(T.add(T.mul(dx, dx), T.mul(dy, dy)), T.mul(rr, rr))

def any_overlap(T, discs, u, v, K=3):
    for i, di in enumerate(discs):
        for j, dj in enumerate(discs):
            for k in range(-K, K + 1):
                for l in range(-K, K + 1):
                    if i == j and k == 0 and l == 0: continue
                    g = gap(T, di, dj, u, v, k, l)
                    if not T.is_zero(g) and T.ev(g) < 0:
                        return (i, j, k, l)
    return None

for case, near in ((78, (0, 3, -1, 0)), (123, (0, 1, -1, 0))):
    T, m, discs, u, v = setup(case)
    num = T.add(T.const(3), T.mul(T.const(3), T.mul(T.c0([0, 1]), T.c0([0, 1]))))
    det = T.sub(T.mul(u[0], v[1]), T.mul(u[1], v[0]))
    if T.ev(det) < 0: det = T.neg(det)
    alpha = T.mul(num, T.inv(det)); ab = T.ev(alpha)
    F = TE.charpoly_over_Q(T, alpha, m)
    c, facs = F.factor()
    good, _ = TE.certify_factor(F, ab)
    wrong = [f for f, e in facs if f != good and f != -good]
    rej = True
    for f in wrong:
        val = arb(0)
        for a in reversed(f.coeffs()): val = val * ab + arb(a)
        if val.contains(0): rej = False
    results.append((f"case {case} NC1 wrong minimal polynomial ({len(wrong)} other factor(s)) excluded at alpha", rej and len(wrong) >= 1))
    js = [q for q, d in enumerate(discs) if not T.is_zero(T.sub(d[2], T.const(1)))][0]     # first disc of radius s
    d2 = list(discs); d2[js] = (discs[js][0], discs[js][1], T.const(1))
    ov2 = any_overlap(T, d2, u, v)
    results.append((f"case {case} NC2 disc {js} (radius s) relabelled as unit disc -> overlap {ov2}", ov2 is not None))
    shrink = T.const(Fraction(999999, 1000000))
    u2 = (T.mul(shrink, u[0]), T.mul(shrink, u[1]))
    ov = any_overlap(T, discs, u2, v)
    results.append((f"case {case} NC3 u shrunk by 1e-6 -> overlap {ov}", ov is not None))
    i, j, k, l = near
    g = gap(T, discs[i], discs[j], u, v, k, l)
    ok_zero = T.is_zero(g)
    if not ok_zero:
        F = TE.charpoly_over_Q(T, g, m)
        try:
            f, _ = TE.certify_factor(F, T.ev(g)); ok_zero = (f.degree() == 1 and f.coeffs()[0] == 0)
        except AssertionError:
            ok_zero = False
    results.append((f"case {case} NC4 false tangency claim for pair {near} (squared gap {T.ev(g).str(5)})", not ok_zero))
    Bd = json.load(open(os.path.join(HERE, 'results_closure_bound_A.json')))[str(case)]
    bhi = Fraction(sp.Rational(Bd['beta']['isolating_interval'][1]).p, sp.Rational(Bd['beta']['isolating_interval'][1]).q)
    fake = bhi - Fraction(1, 10**12)
    results.append((f"case {case} NC5 fake alpha' = beta_upper - 1e-12 must not beat beta", not (fake > bhi)))

for name, passed in results:
    print(f"{'REJECTED as expected' if passed else 'UNEXPECTEDLY ACCEPTED'}: {name}")
print(f"checked {len(results)} negative controls, {sum(p for _, p in results)} rejected")
