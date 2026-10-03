"""Second, independent comparison of the exact algebraic numbers alpha (competitor density / pi) and beta (bound / pi).
Inputs: the minimal polynomials only (results_A.json, results_closure_bound_A.json; both confirmed by PARI).
Method: all complex roots of each minimal polynomial enclosed by flint/arb (rigorous); the relevant real root is the
unique one whose enclosure contains an independent 100-digit mpmath evaluation of the construction (flows ported in
work/A1_binary_flow_competitors/binflows.py; bundle formula with mpmath acos); root separation is checked so the
identification is unambiguous.  Then: alpha_ball > beta_ball, and the rational levels of tri_bound_exact.py.
Also: the all-three-sizes variant (in an N x N block of cells one unit disc is shrunk to radius r).
Run: python3 final_compare.py
"""
import json, os, sys
from fractions import Fraction
import mpmath as mp
from flint import fmpz_poly, arb, ctx, fmpq
import sympy as sp

ctx.prec = 2000
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'work', 'A1_binary_flow_competitors'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'work', 'A2_b2_flow_certificates'))
mp.mp.dps = 100
from construct import flow_r9_r2, flow_r2_1          # float construction (independent of the exact towers)

def roots_of(poly_str):
    X = sp.Symbol('X')
    P = sp.Poly(sp.sympify(poly_str), X)
    f = fmpz_poly([int(c) for c in reversed(P.all_coeffs())])
    return [z for z, m in f.complex_roots()]

def pick(roots, val):
    v = arb(mp.nstr(val, 90))
    hits = [z for z in roots if z.imag.contains(0) and (z.real - v).abs_upper() < arb('1e-60')]
    assert len(hits) == 1
    others = [z for z in roots if z is not hits[0]]
    sep = min(float((z - hits[0]).abs_lower()) for z in others)
    return hits[0].real, sep

A = json.load(open(os.path.join(HERE, 'results_A.json')))
Bd = json.load(open(os.path.join(HERE, 'results_closure_bound_A.json')))
BD = json.load(open(os.path.join(HERE, 'results_bound.json')))
checked = 0
for case, flow, csvs, csvr in ((78, flow_r9_r2, '0.545069', '0.729594'), (123, flow_r2_1, '0.54548', '0.733046')):
    ms = A[str(case)]['s']['minpoly'].replace('s', 'x'); mr = A[str(case)]['r']['minpoly'].replace('r', 'x')
    fs = sp.lambdify(sp.Symbol('x'), sp.sympify(ms), 'mpmath'); fr = sp.lambdify(sp.Symbol('x'), sp.sympify(mr), 'mpmath')
    s = mp.findroot(fs, mp.mpf(csvs)); r = mp.findroot(fr, mp.mpf(csvr))
    discs, u, v = flow(s)
    alpha_num = (3 + 3 * s**2) / abs(u[0] * v[1] - u[1] * v[0])
    def th(x, a, b): return mp.acos(1 - 2 * a * b / ((x + a) * (x + b)))
    def Ar(a, b, c): return mp.sqrt(a * b * c * (a + b + c))
    rad = {'1': mp.mpf(1), 'r': r, 's': s}
    tri = {78: {'11s': 1, '1rs': 2, 'rss': 1, '1rr': 1, 'rrr': mp.mpf(1) / 3, '111': mp.mpf(2) / 3},
           123: {'11r': 2, '1rr': 1, '1rs': 2, 'rrs': 3}}[case]
    cov = 0; area = 0
    for t, k in tri.items():
        R = [rad[c] for c in t]
        for i in range(3):
            cov += k * R[i]**2 * th(R[i], R[(i + 1) % 3], R[(i + 2) % 3]) / 2
        area += k * Ar(*R)
    beta_num = cov / area / mp.pi            # sector form, no closure assumption
    ra, sepa = pick(roots_of(A[str(case)]['alpha']['minpoly']), alpha_num)
    rb, sepb = pick(roots_of(Bd[str(case)]['beta']['minpoly']), beta_num)
    pi = arb.pi()
    print(f"case {case}: alpha = {ra.str(30)} (root separation {sepa:.2e}); beta = {rb.str(30)} (root separation {sepb:.2e})")
    print(f"  competitor density pi*alpha = {(pi * ra).str(25)};  triangulated bound pi*beta = {(pi * rb).str(25)}")
    strict = bool(ra > rb)
    print(f"  alpha > beta certified by disjoint arb balls: {strict};  pi*(alpha - beta) in {(pi * (ra - rb)).str(10)}")
    checked += 1
    for name in ('clean', 'tight', 'competitor'):
        c = BD[str(case)]['certificates'][name]
        lam = Fraction(c['lambda'])
        lam_b = arb(fmpq(lam.numerator, lam.denominator))
        print(f"  rational dual-certificate level {name}: lambda = {lam} = {float(lam):.10f}; certificate proved: {c['proved']}; "
              f"lambda < pi*alpha: {bool(lam_b < pi * ra)}; lambda >= pi*beta: {bool(lam_b >= pi * rb)}")
    # all-three-sizes variant: shrink one unit disc per N x N block of cells to radius r
    sb, _ = pick(roots_of(ms.replace('x', 'X')), s)        # rigorous enclosures of s and r (roots of their minpolys)
    rr, _ = pick(roots_of(mr.replace('x', 'X')), r)
    det_ball = (3 + 3 * sb**2) / ra                       # |det(u,v)| = (3 + 3 s^2) / alpha
    N = 1
    while True:
        dens = pi * ra - pi * (1 - rr**2) / (N * N * det_ball)
        if dens > pi * rb: break
        N += 1
    print(f"  all-three-sizes variant: one unit disc per {N}x{N} block of cells replaced by a concentric r-disc: density in {dens.str(12)} > pi*beta "
          f"(N-1 = {N - 1} would give {(pi * ra - pi * (1 - rr**2) / ((N - 1)**2 * det_ball)).str(8)})")
print(f"checked {checked} cases")
