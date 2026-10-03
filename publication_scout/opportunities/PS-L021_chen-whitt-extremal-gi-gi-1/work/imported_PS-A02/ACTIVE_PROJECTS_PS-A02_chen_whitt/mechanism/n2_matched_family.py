"""Exact symbolic analysis at n = 2 of the (b)-lower inequality E[W_2(F_u,G_0)^2] <= E[W_2(F_u,G)^2] along the
'matched-atom' family: G^a(rho) = the two-point service law with mean rho, scv cs2 and lower atom equal to the lower
atom a of F_u (requires a < rho). All quantities are rational functions of rho; W_2 = max(0, D_1, D_0 + D_1) with
D_i = V_i - U_i. The rho-axis (a, 1) is split at every zero of d_1, d_0 + d_1 and d_0 over all atom combinations, so the
max is a fixed branch on each piece; there E[W_2^2] is a rational function and the sign of the difference is decided
by exact real-root isolation of its numerator (sympy). Output: the exact set of rho in (a, 1) where the matched law
VIOLATES (b)-lower, i.e. E(G^a) < E(G_0).
Usage: python3 n2_matched_family.py [ca2] [Ma] [cs2]   (defaults 4 8 1/2, the parameters of the curated certificate)"""
import sys
import sympy as sp

ca2 = sp.Rational(sys.argv[1]) if len(sys.argv) > 1 else sp.Rational(4)
Ma = sp.Rational(sys.argv[2]) if len(sys.argv) > 2 else sp.Rational(8)
cs2 = sp.Rational(sys.argv[3]) if len(sys.argv) > 3 else sp.Rational(1, 2)
r = sp.symbols('rho', positive=True)
a = 1 - ca2 / (Ma - 1); Pa = (Ma - 1) ** 2 / (ca2 + (Ma - 1) ** 2)
F = [(a, Pa), (Ma, 1 - Pa)]
G0 = [(sp.Integer(0), cs2 / (1 + cs2)), (r * (1 + cs2), 1 / (1 + cs2))]
pi = (r - a) ** 2 / ((r - a) ** 2 + r ** 2 * cs2)
b = sp.simplify(a + (r - a) / pi)
Ga = [(a, 1 - pi), (b, pi)]

def combos(G):
    out = []
    for u0, pu0 in F:
        for v0, pv0 in G:
            for u1, pu1 in F:
                for v1, pv1 in G:
                    out.append((sp.simplify(pu0 * pv0 * pu1 * pv1), sp.simplify(v0 - u0), sp.simplify(v1 - u1)))
    return out

CA, C0 = combos(Ga), combos(G0)
lo, hi = a, sp.Integer(1)
bps = set()
for cmb in (CA, C0):
    for p, d0, d1 in cmb:
        for expr in (d1, d0 + d1, d0):
            num = sp.numer(sp.together(expr))
            if num.free_symbols:
                for rt in sp.Poly(num, r).real_roots():
                    if lo < rt < hi:
                        bps.add(rt)
pts = [lo] + sorted(bps, key=lambda z: float(z)) + [hi]

def E_on(cmb, sample):
    tot = 0
    for p, d0, d1 in cmb:
        vals = [sp.Integer(0), d1, d0 + d1]
        best = max(range(3), key=lambda idx: float(vals[idx].subs(r, sample)))
        tot += p * vals[best] ** 2
    return sp.together(sp.expand(tot))

viol = []   # list of (left, right) open intervals (exact endpoints) where E(G^a) < E(G_0)
for L, R in zip(pts, pts[1:]):
    sample = (L + R) / 2 if not isinstance(L, sp.CRootOf) and not isinstance(R, sp.CRootOf) else sp.nsimplify((float(L) + float(R)) / 2, rational=True)
    diff = sp.together(E_on(CA, sample) - E_on(C0, sample))
    num, den = sp.fraction(diff)
    roots = [z for z in sp.Poly(sp.expand(num), r).real_roots() if L < z < R] if sp.expand(num).free_symbols else []
    cuts = [L] + sorted(roots, key=lambda z: float(z)) + [R]
    for A_, B_ in zip(cuts, cuts[1:]):
        s = sp.nsimplify((float(A_) + float(B_)) / 2, rational=True)
        if float(diff.subs(r, s)) < 0:
            viol.append((A_, B_))
# merge adjacent intervals
merged = []
for A_, B_ in viol:
    if merged and merged[-1][1] == A_:
        merged[-1] = (merged[-1][0], B_)
    else:
        merged.append((A_, B_))
print(f"F_u with ca2={ca2}, Ma={Ma} (a = {a}); cs2 = {cs2}; rho in ({a}, 1); {len(pts) - 2} branch breakpoints")
for A_, B_ in merged:
    print(f"  (b)-lower VIOLATED at n = 2 for rho in ({sp.nsimplify(A_) if not isinstance(A_, sp.CRootOf) else A_} ~ {float(A_):.6f}, "
          f"{B_ if not isinstance(B_, sp.CRootOf) else B_} ~ {float(B_):.6f})")
chk = sp.Rational(3, 4)
print("  check at rho = 3/4 (curated certificate): E(G^a) =", E_on(CA, chk).subs(r, chk), " E(G_0) =", E_on(C0, chk).subs(r, chk))
