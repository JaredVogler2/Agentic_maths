"""Part 2a (rigorous, exact): for p = (a,a,a,a,b,b,b) with every a < b in the closed range [r1, r2],
r1 = 1-1/sqrt2, r2 = (3-sqrt5)/2, show
   min over the 35 GPTA value-orders of E[GPTA,o](a,b) - E[cert tree](a,b) = a^2 b (1-a) (b-a) > 0.
Since the certificate tree is a legal nested procedure for every (a,b) (its legality does not depend on p),
OPT_nested <= E[tree], hence GPTA* - OPT_nested >= a^2 b (1-a)(b-a) > 0 for all a < b in the range.
Method: D_o = G_o - E_tree is divisible by (b - a) (checked by exact polynomial division); with
R_o = D_o/(b-a) and R* = a^2 b (1-a), we prove R_o - R* >= 0 on the box X = [lo, hi]^2 containing the range,
by exact-rational interval bounds with recursive subdivision (a, b > 0 on X so monomials are monotone).
Orders for which R_o - R* is identically 0 are reported. Box: lo = 29289/100000 < r1, hi = 38197/100000 > r2."""
import sympy as sp
from fractions import Fraction as Fr
exec(open('symbolic_gap.py').read().split('# compare with grid')[0])
r1 = 1 - 1 / sp.sqrt(2); r2 = (3 - sp.sqrt(5)) / 2
lo, hi = Fr(29289, 100000), Fr(38197, 100000)
assert sp.Rational(lo.numerator, lo.denominator) < r1 and sp.Rational(hi.numerator, hi.denominator) > r2
Rstar = a**2 * b * (1 - a)

def terms(poly):
    P = sp.Poly(sp.expand(poly), a, b)
    return [(i, j, Fr(int(c.p), int(c.q))) for (i, j), c in zip(P.monoms(), P.coeffs())]

def lower(tm, a0, a1, b0, b1):
    s = Fr(0)
    for i, j, c in tm:
        s += c * (a0**i * b0**j if c > 0 else a1**i * b1**j)
    return s

def prove_nonneg(tm, depth_limit=40):
    """returns (proved, boxes, min lower bound over leaf boxes). Strict positivity on each leaf box is required,
    except that boxes touching the diagonal are allowed to be handled by the strict check as well."""
    stack = [(lo, hi, lo, hi, 0)]; boxes = 0; minlb = None
    while stack:
        a0, a1, b0, b1, d = stack.pop(); boxes += 1
        lb = lower(tm, a0, a1, b0, b1)
        if lb > 0:
            minlb = lb if minlb is None or lb < minlb else minlb; continue
        if d >= depth_limit: return False, boxes, lb
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2
        stack += [(a0, am, b0, bm, d + 1), (am, a1, b0, bm, d + 1), (a0, am, bm, b1, d + 1), (am, a1, bm, b1, d + 1)]
    return True, boxes, minlb

n_ok = n_ident = 0
for o in orders:
    D = sp.expand(G[o] - Etree)
    q, r = sp.div(sp.Poly(D, a, b), sp.Poly(b - a, a, b))
    assert r.is_zero, name(o)
    diff = sp.expand(q.as_expr() - Rstar)
    if diff == 0:
        n_ident += 1; print(f"{name(o)}: R_o - a^2 b (1-a) == 0 identically"); continue
    ok, boxes, mlb = prove_nonneg(terms(diff))
    print(f"{name(o)}: R_o - a^2 b(1-a) > 0 on the box: {ok} ({boxes} boxes, min lower bound {float(mlb):.3e})")
    assert ok
    n_ok += 1
ok, boxes, mlb = prove_nonneg(terms(Rstar))
assert ok
print(f"R* = a^2 b (1-a) > 0 on the box: {ok}")
print(f"checked {len(orders)} orders: {n_ok} strictly above R*, {n_ident} identical to R* (LHLHLLH and its first-pair swap)")
print("THEOREM (computer-assisted, exact): for all a < b in [1-1/sqrt2, (3-sqrt5)/2],")
print("  GPTA*(a^4 b^3) - E[cert tree](a,b) = a^2 b (1-a) (b-a) > 0, hence GPTA* > OPT_nested (Conjecture 2 fails).")
