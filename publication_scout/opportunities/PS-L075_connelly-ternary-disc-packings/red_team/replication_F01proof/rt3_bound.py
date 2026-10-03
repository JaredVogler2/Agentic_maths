"""Red team of manuscript/F01_proof.md, item (2): Lemma 6 / Theorem B re-derived by a different route.

Given the admissible coronas found by rt3_radii_coronas.py (my own enumeration), write the exact incidence system
    k_x(t) n_t = sum_c N_{x,c} c(t)        (every face type t, every distinct radius x in t)
over Q, compute the cone {z >= 0 : Az = 0} by brute-force extreme-ray enumeration (exact sympy rationals), and
take the maximum over extreme rays of sum n_t D_t / sum n_t A_t (arb).  For any nonnegative combination of rays the
ratio is at most the max ray ratio (mediant inequality), so this is the bound of Theorem B, re-derived without the
manuscript's hand-written bundle bookkeeping.  Also: the manuscript's closed form of B78, and the minimal-polynomial
claims for beta (evaluated at my balls; irreducibility via flint).
"""
import itertools, json
from fractions import Fraction
import sympy as sp
from flint import arb, fmpz_poly, fmpq
from rt3_common import *

rad = json.load(open('rt3_radii.json'))
rows = csv_rows()
res = {}
total_checked = 0


def cone_rays(A, nvar):
    M = sp.Matrix(A)
    ns = M.nullspace()
    d = len(ns)
    rays = []
    for zeros in itertools.combinations(range(nvar), d - 1):
        rows_ = [[1 if j == i else 0 for j in range(nvar)] for i in zeros]
        MM = sp.Matrix(A + rows_)
        nn = MM.nullspace()
        if len(nn) != 1:
            continue
        v = nn[0]
        if all(e >= 0 for e in v) or all(e <= 0 for e in v):
            v = v if all(e >= 0 for e in v) else -v
            g = sp.ilcm(*[sp.Rational(e).q for e in v])
            v = [int(e * g) for e in v]
            gg = sp.igcd(*[e for e in v if e]) if any(v) else 1
            v = tuple(e // gg for e in v)
            if any(v) and v not in rays:
                rays.append(v)
    return d, rays


for case in ('78', '123'):
    print("=" * 80)
    R = ball(*[Fraction(x) for x in rad[case]['r_interval']])
    S = ball(*[Fraction(x) for x in rad[case]['s_interval']])
    val = {'1': arb(1), 'r': R, 's': S}
    cor = rad[case]['coronas']
    corlist = [(x, tuple(m)) for x in '1rs' for m in cor[x]]
    nvar = len(TYPES) + len(corlist)
    A = []
    for ti, t in enumerate(TYPES):
        for x in sorted(set(t)):
            row = [0] * nvar
            row[ti] = t.count(x)
            rest = list(t)
            rest.remove(x)
            p = tsort(''.join(rest))
            for ci, (cx, m) in enumerate(corlist):
                if cx == x:
                    row[len(TYPES) + ci] = -m[PAIRS.index(p)]
            A.append(row)
    d, rays = cone_rays(A, nvar)
    print(f"case {case}: incidence system {len(A)} equations x {nvar} unknowns; nullspace dim {d}; extreme rays {len(rays)}")
    Dt = {t: Dcov(val[t[0]], val[t[1]], val[t[2]]) for t in TYPES}
    At = {t: heron(val[t[0]], val[t[1]], val[t[2]]) for t in TYPES}
    best = None
    for v in rays:
        num = sum((v[i] * Dt[t] for i, t in enumerate(TYPES)), arb(0))
        den = sum((v[i] * At[t] for i, t in enumerate(TYPES)), arb(0))
        if not (den > 0):
            print("   ray with zero face area:", v)
            continue
        dens = num / den
        faces = {t: v[i] for i, t in enumerate(TYPES) if v[i]}
        cs = {f"{cx}:{''.join(p+str(m[j]) for j,p in enumerate(PAIRS) if m[j])}": v[len(TYPES)+ci] for ci, (cx, m) in enumerate(corlist) if v[len(TYPES)+ci]}
        print(f"   ray faces {faces} coronas {cs}: density {dens.str(22)}")
        if best is None or dens > best[0]:
            best = (dens, v)
        total_checked += 1
    B = best[0]
    # all other rays certified strictly below the best ?
    others_below = True
    for v in rays:
        if v == best[1]:
            continue
        num = sum((v[i] * Dt[t] for i, t in enumerate(TYPES)), arb(0))
        den = sum((v[i] * At[t] for i, t in enumerate(TYPES)), arb(0))
        if den > 0 and not (num / den < B):
            others_below = False
    print(f"  BOUND (max over extreme rays) B{case} = {B.str(25)}; all other rays certified strictly below: {others_below}")
    # manuscript's closed form (case 78) / claim B123 = delta_T
    if case == '78':
        r, s = R, S
        cf = arb.pi() * (1 + r * r + s * s) / ((s * (2 + s)).sqrt() + 2 * (r * s * (1 + r + s)).sqrt() + s * (r * (r + 2 * s)).sqrt()
                                              + r * (1 + 2 * r).sqrt() + (r * r + 2) / arb(3).sqrt())
        print(f"  manuscript closed form B78 = {cf.str(25)}; |closed form - B| = {abs(cf - B).str(3)}")
    # csv ternary density from csv triangle counts
    tri = {t: int(rows[case][t]) for t in TYPES}
    dT = sum((tri[t] * Dt[t] for t in TYPES), arb(0)) / sum((tri[t] * At[t] for t in TYPES), arb(0))
    print(f"  csv ternary packing density from its triangle counts {tri}: {dT.str(22)} (csv value {rows[case]['density']}); B - delta_T = {(B - dT).str(5)}")
    # minimal polynomial claims for beta = B/pi
    beta = B / arb.pi()
    claims = {'78': fmpz_poly([-240959673, 807807744, 81951072, 1471488, 6656])}
    pc = poly_from_csv(rows['123']['minpoly density'], 'x')
    claims['123'] = fmpz_poly([int(c) for c in reversed(pc.all_coeffs())])
    P = claims[case]
    fac = P.factor()
    val_at = sum((arb(int(P[i])) * beta**i for i in range(P.degree() + 1)), arb(0))
    print(f"  claimed minpoly of beta{case} (deg {P.degree()}): irreducible over Z: {len(fac[1]) == 1 and fac[1][0][1] == 1}; value at my beta ball: {val_at.str(3)} (contains 0: {not (val_at > 0 or val_at < 0)})")
    if case == '123':
        val_dT = sum((arb(int(P[i])) * dT**i for i in range(P.degree() + 1)), arb(0))
        print(f"  (same csv polynomial at delta_T itself, not divided by pi: {val_dT.str(3)} -> the csv 'minpoly density' is the minpoly of delta/pi)")
    if case == '78':
        lo, hi = Fraction(4384911373593443446, 15134569825042800539), Fraction(1134593445007337499623, 3916061752104983093226)
        print(f"  manuscript isolating interval for beta78 contains my ball: {beta > arb(fmpq(lo.numerator, lo.denominator)) and beta < arb(fmpq(hi.numerator, hi.denominator))}")
    res[case] = {'B_mid': B.mid().str(60, radius=False), 'B_rad': B.rad().str(5, radius=False), 'B': B.str(110), 'deltaT': dT.str(30)}
json.dump(res, open('rt3_bound.json', 'w'), indent=1)
print(f"checked {total_checked} extreme rays")
