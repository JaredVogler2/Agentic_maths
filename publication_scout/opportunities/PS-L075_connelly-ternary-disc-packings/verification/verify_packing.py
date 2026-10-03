#!/usr/bin/env python3
"""Definition-level verifier for a periodic disc-packing certificate (shares no code with work/).

Checks, for a certificate JSON (lattice basis u, v; centres; radii 1 or s) and a ternary case row of
cases.csv (Fernique-Hashemi-Sizova numbering, as distributed in github.com/tooticki/ternary_triangulated_disc_packings):
 1. s is pinned: the integer polynomial minpoly_s has exactly one real root in [s_lower, s_upper] (Sturm count,
    exact) and exactly one root within 1e-5 of the csv value of s for the case (so it is the same s).
 2. packing: for every pair of discs (i, j) and every lattice translate t = k u + l v that could matter,
    |c_j + t - c_i|^2 >= (R_i + R_j)^2, in exact rational arithmetic, using R = 1 or R = s_upper >= s
    (a packing with radius s_upper stays a packing when the radius is decreased to s).
    The translate range is exhaustive: |t| <= D := 2 + max|c_i - c_j| implies k^2 + l^2 <= D^2 * tr(G) / det(G),
    G the Gram matrix of (u, v); all such (k, l) are enumerated.
 3. density: delta_comp >= pi * (n_1 + n_s * s_lower^2) / |det(u, v)|  (exact rationals, times pi).
 4. ternary triangulated density of the case from its triangle counts:
    delta_T = pi * (n1 + nr r^2 + ns s^2) / sum_T sqrt(a b c (a + b + c))   (area of a triangle of three
    mutually tangent discs of radii a, b, c), evaluated in arb ball arithmetic (python-flint) on certified
    brackets of r and s.  Cross-check: the csv value '3 discs density' lies in the ball (to 1e-6).
 5. verdict: STRICTLY_DENSER iff lower(delta_comp)/pi > upper(delta_T)/pi rigorously.
Prints how many pair/translate checks it made; fails on empty input.
"""
import sys, json, csv, math
from fractions import Fraction as Q
import sympy as sp
import flint

CSV_DEFAULT = '/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'

def F(sx):
    return Q(sx)

def int_poly(poly_str, var):
    x = sp.Symbol(var)
    return sp.Poly(sp.sympify(poly_str.replace('^', '**')), x)

def pin_root(poly_str, var, lo, hi, approx):
    P = int_poly(poly_str, var)
    n_bracket = P.count_roots(sp.Rational(lo.numerator, lo.denominator), sp.Rational(hi.numerator, hi.denominator))
    a = sp.Rational(approx) - sp.Rational(1, 10**5); b = sp.Rational(approx) + sp.Rational(1, 10**5)
    n_window = P.count_roots(a, b)
    assert n_bracket == 1, f"{var}: {n_bracket} roots in certified bracket"
    assert n_window == 1, f"{var}: {n_window} roots within 1e-5 of csv value"
    assert a <= lo and hi <= b, f"{var}: bracket not inside csv window"
    return True

def bracket_root(poly_str, var, approx, bits=200):
    """rigorous bracket by exact bisection on a sign change, starting from the 1e-5 window around approx"""
    P = int_poly(poly_str, var)
    coeffs = [Q(int(c)) for c in P.all_coeffs()]
    ev = lambda t: sum(c * t**(len(coeffs) - 1 - i) for i, c in enumerate(coeffs))
    lo = Q(approx) - Q(1, 10**5); hi = Q(approx) + Q(1, 10**5)
    assert P.count_roots(sp.Rational(lo.numerator, lo.denominator), sp.Rational(hi.numerator, hi.denominator)) == 1
    flo, fhi = ev(lo), ev(hi)
    assert flo * fhi < 0
    for _ in range(bits):
        m = (lo + hi) / 2
        fm = ev(m)
        if fm == 0:
            return m, m
        if (fm < 0) == (flo < 0): lo, flo = m, fm
        else: hi, fhi = m, fm
    return lo, hi

def check_packing(cert):
    s_up = F(cert['s_upper']); s_lo = F(cert['s_lower'])
    assert 0 < s_lo < s_up < 1
    u = (F(cert['u'][0]), F(cert['u'][1])); v = (F(cert['v'][0]), F(cert['v'][1]))
    discs = [(F(d['x']), F(d['y']), d['radius']) for d in cert['discs']]
    assert len(discs) >= 1, "empty certificate"
    R = lambda lab: Q(1) if lab == '1' else s_up if lab == 's' else None
    for d in discs: assert R(d[2]) is not None
    det = u[0] * v[1] - u[1] * v[0]
    assert det != 0
    G11 = u[0]**2 + u[1]**2; G22 = v[0]**2 + v[1]**2
    # D = 2*Rmax + max centre distance (Rmax = 1); use squared bound with a rational upper bound of the sqrt
    maxc2 = max((a[0]-b[0])**2 + (a[1]-b[1])**2 for a in discs for b in discs)
    sq = Q(math.isqrt(int(maxc2.numerator * 10**12 // maxc2.denominator)) + 1, 10**6)  # >= sqrt(maxc2)
    assert sq * sq >= maxc2
    D = 2 + sq
    bound = D * D * (G11 + G22) / (det * det)
    K = math.isqrt(int(bound)) + 1
    checks = 0; tight = 0; minslack = None
    for i, a in enumerate(discs):
        for j, b in enumerate(discs):
            for k in range(-K, K + 1):
                for l in range(-K, K + 1):
                    if k * k + l * l > bound + 1: continue
                    if i == j and k == 0 and l == 0: continue
                    dx = b[0] + k * u[0] + l * v[0] - a[0]; dy = b[1] + k * u[1] + l * v[1] - a[1]
                    d2 = dx * dx + dy * dy
                    need = (R(a[2]) + R(b[2]))**2
                    checks += 1
                    if d2 < need:
                        return dict(ok=False, checks=checks, why=f"overlap discs {i},{j} translate ({k},{l})")
                    slack = d2 - need
                    if minslack is None or slack < minslack: minslack = slack
    assert checks > 0
    n1 = sum(1 for d in discs if d[2] == '1'); ns = sum(1 for d in discs if d[2] == 's')
    dens_lower_over_pi = (n1 + ns * s_lo**2) / abs(det)
    return dict(ok=True, checks=checks, K=K, n1=n1, ns=ns, det=abs(det), min_slack=float(minslack),
                dens_lower_over_pi=dens_lower_over_pi)

def ternary_density_over_pi(row):
    rlo, rhi = bracket_root(row['minpoly r'], 'r', row['r'])
    slo, shi = bracket_root(row['minpoly s'], 's', row['s'])
    def ball(lo, hi):
        mid = (lo + hi) / 2; rad = (hi - lo) / 2
        return flint.arb(flint.fmpq(mid.numerator, mid.denominator), flint.arb(flint.fmpq(rad.numerator, rad.denominator)).upper() + flint.arb(2)**-300)
    flint.ctx.prec = 300
    r = ball(rlo, rhi); s = ball(slo, shi); one = flint.arb(1)
    Rv = {'1': one, 'r': r, 's': s}
    num = int(row['1-discs']) + int(row['r-discs']) * r**2 + int(row['s-discs']) * s**2
    area = flint.arb(0); ntri = 0
    for t in ['111', '11r', '11s', '1rr', '1rs', '1ss', 'rrr', 'rrs', 'rss', 'sss']:
        n = int(row[t])
        if n:
            a, b, c = Rv[t[0]], Rv[t[1]], Rv[t[2]]
            area += n * (a * b * c * (a + b + c)).sqrt(); ntri += n
    assert ntri > 0
    # Euler check for a triangulated torus: #triangles = 2 * #discs
    ndisc = int(row['1-discs']) + int(row['r-discs']) + int(row['s-discs'])
    assert ntri == 2 * ndisc, (ntri, ndisc)
    dT = num / area
    csvd = flint.arb(row['3 discs density'])
    assert abs(float((dT * flint.arb.pi()).mid()) - float(row['3 discs density'])) < 1.5e-6, "csv density mismatch"
    return dT, (slo, shi)

def main(cert_path, csv_path=CSV_DEFAULT, case_override=None):
    cert = json.load(open(cert_path))
    case = case_override or cert['case']
    rows = {int(r['case']): r for r in csv.DictReader(open(csv_path))}
    row = rows[case]
    assert cert['minpoly_s'].replace('x', 's') == row['minpoly s'] or case_override, "certificate s polynomial differs from case"
    pin_root(cert['minpoly_s'], 'x', F(cert['s_lower']), F(cert['s_upper']), row['s'])
    pk = check_packing(cert)
    print(f"[{cert_path}] case {case}: {pk['checks']} pair/translate checks (K={pk.get('K')})", end='; ')
    if not pk['ok']:
        print("REJECTED:", pk['why']); return False
    dT, _ = ternary_density_over_pi(row)
    lowc = flint.arb(flint.fmpq(pk['dens_lower_over_pi'].numerator, pk['dens_lower_over_pi'].denominator))
    pi = flint.arb.pi()
    denser = bool(lowc > dT)
    print(f"packing OK ({pk['n1']} unit + {pk['ns']} s-discs per cell, min squared slack {pk['min_slack']:.3e}); "
          f"delta_comp >= {float((lowc*pi).mid()):.10f}, delta_T in {(dT*pi).str(12)}; "
          f"{'STRICTLY_DENSER' if denser else 'NOT_DENSER'}")
    return denser

if __name__ == '__main__':
    args = sys.argv[1:]
    assert args, "usage: verify_packing.py cert.json [cert2.json ...]"
    res = [main(a) for a in args]
    print(f"verified {len(res)} certificate(s); strictly denser: {sum(res)}")
    sys.exit(0 if all(res) else 1)
