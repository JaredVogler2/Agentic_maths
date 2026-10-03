#!/usr/bin/env python3
"""Red-team independent packing verifier (PS-L075).  Written from the definition, not from the
discovery code.  Nothing is imported from ../../verification or ../../work.

Definition checked: a periodic packing is given by a lattice L = Z u + Z v and finitely many discs
(centre p_i, radius rho_i) in a fundamental cell.  It is a packing iff for every pair (i, j) and every
lattice vector w (w != 0 when i == j):  |p_j + w - p_i|^2 > (rho_i + rho_j)^2  (strict: interiors disjoint
and, here, no contact at all; strictness is stronger than needed).  Its density is
  pi * sum rho_i^2 / |det(u, v)|.

Differences from the discovery verifiers:
 * s is isolated with sympy's Poly.intervals (Vincent-Collins-Akritas style real-root isolation)
   from the minimal polynomial read from the AUTHORS' cases.csv (not from the certificate);
 * the lattice-vector range comes from an exact Lagrange-Gauss reduction of (u, v) and the bound
   |k u' + l v'|^2 >= |u'|^2 (k^2 + l^2)/2 valid for a Gauss-reduced basis;
 * pi is bounded below by a rational constant; everything else is exact Fraction arithmetic.

Usage: rt_packing.py CASES_CSV CERT.json [CERT.json ...]
Prints a verdict per certificate; exits non-zero on empty input.
"""
import json, sys, csv
from fractions import Fraction as Fr
import sympy as sp

PI_LO = Fr(3141592653589793, 10**15)          # pi > 3.141592653589793
PI_HI = Fr(3141592653589794, 10**15)


def load_cases(path):
    with open(path) as f:
        return {int(row['case']): row for row in csv.DictReader(f)}


def isolate(minpoly_str, approx, var, width=Fr(1, 10**45)):
    x = sp.Symbol(var)
    P = sp.Poly(sp.sympify(minpoly_str.replace('^', '**')), x)
    ivs = P.intervals(eps=sp.Rational(1, 10**45))
    hits = [(Fr(int(a.p), int(a.q)), Fr(int(b.p), int(b.q))) for (a, b), m in ivs
            if a - sp.Rational(1, 10**6) <= sp.Rational(str(approx)) <= b + sp.Rational(1, 10**6)]
    if len(hits) != 1:
        raise ValueError('root of %s near %s not uniquely isolated: %s' % (minpoly_str, approx, hits))
    lo, hi = hits[0]
    assert hi - lo <= width * 10, (lo, hi)
    return lo, hi, P


def gauss_reduce(u, v):
    def dot(a, b): return a[0]*b[0] + a[1]*b[1]
    while True:
        if dot(u, u) > dot(v, v):
            u, v = v, u
        mu = dot(u, v) / dot(u, u)
        k = round(mu)
        if k == 0:
            return u, v
        v = (v[0] - k*u[0], v[1] - k*u[1])


def check(cert, cases, verbose=True):
    case = int(cert['case'])
    row = cases[case]
    s_lo, s_hi, P = isolate(row['minpoly s'], row['s'], 's')
    # sanity: certificate's own minpoly must be the same polynomial (up to variable name)
    Pc = sp.Poly(sp.sympify(cert['minpoly_s'].replace('^', '**')), sp.Symbol('x'))
    assert Pc.all_coeffs() == P.all_coeffs(), 'certificate minpoly differs from cases.csv'
    rad_hi = {'1': Fr(1), 's': s_hi}
    rad_lo = {'1': Fr(1), 's': s_lo}
    discs = cert['discs']
    if not discs:
        raise ValueError('empty disc list')
    pts = [(Fr(d['x']), Fr(d['y'])) for d in discs]
    lab = [d['radius'] for d in discs]
    for l in lab:
        if l not in rad_hi:
            raise ValueError('unknown radius label %r' % l)
    u = tuple(Fr(c) for c in cert['u']); v = tuple(Fr(c) for c in cert['v'])
    det = abs(u[0]*v[1] - u[1]*v[0])
    if det == 0:
        raise ValueError('degenerate lattice')
    ur, vr = gauss_reduce(u, v)
    assert abs(ur[0]*vr[1] - ur[1]*vr[0]) == det
    nu2 = ur[0]**2 + ur[1]**2
    # D = max |p_j - p_i| (upper bound on its square), R = max radius sum (upper bound 2)
    D2 = max((a[0]-b[0])**2 + (a[1]-b[1])**2 for a in pts for b in pts)
    # |w + d| >= |w| - |d| ; we need |w| >= sqrt(D2) + 2 to skip.  Use (|w|^2 >= (sqrtD+2)^2):
    # bound sqrt(D2) <= Dhi rational
    Dhi = Fr(int(sp.ceiling(sp.sqrt(sp.Rational(D2.numerator, D2.denominator)) * 10**6)), 10**6)
    need = (Dhi + 2)**2
    # |k u + l v|^2 >= nu2 (k^2+l^2)/2 ; iterate while nu2 (k^2+l^2)/2 < need
    K = 0
    while nu2 * (K*K) / 2 < need:
        K += 1
    nchecks = 0; min_gap = None
    for k in range(-K, K+1):
        for l in range(-K, K+1):
            if nu2 * (k*k + l*l) / 2 >= need:
                continue
            w = (k*ur[0] + l*vr[0], k*ur[1] + l*vr[1])
            for i in range(len(pts)):
                for j in range(len(pts)):
                    if i == j and k == 0 and l == 0:
                        continue
                    dx = pts[j][0] + w[0] - pts[i][0]; dy = pts[j][1] + w[1] - pts[i][1]
                    d2 = dx*dx + dy*dy
                    rs = rad_hi[lab[i]] + rad_hi[lab[j]]
                    nchecks += 1
                    gap = d2 - rs*rs
                    if gap <= 0:
                        return dict(case=case, ok=False, reason='overlap/contact i=%d j=%d k=%d l=%d gap=%.3e' % (i, j, k, l, float(gap)), checks=nchecks)
                    if min_gap is None or gap < min_gap:
                        min_gap = gap
    area_lo = sum(rad_lo[l]**2 for l in lab)
    dens_lo = PI_LO * area_lo / det
    return dict(case=case, ok=True, checks=nchecks, K=K, n_discs=len(pts),
                counts={'1': lab.count('1'), 's': lab.count('s')},
                min_sq_gap=float(min_gap), density_lower=dens_lo, density_lower_float='%.10f' % float(dens_lo),
                s_interval=('%.15f' % float(s_lo), '%.15f' % float(s_hi)))


def main(argv):
    if len(argv) < 3:
        print('usage: rt_packing.py CASES_CSV CERT [CERT...]'); sys.exit(2)
    cases = load_cases(argv[1])
    n_ok = 0
    for path in argv[2:]:
        cert = json.load(open(path))
        try:
            res = check(cert, cases)
        except Exception as e:
            res = dict(ok=False, reason='ERROR %s' % e)
        res.pop('density_lower', None)
        print(path.split('/')[-1], res)
        n_ok += bool(res.get('ok'))
    print('checked %d certificates, %d valid packings' % (len(argv) - 2, n_ok))
    if len(argv) - 2 == 0:
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv)
