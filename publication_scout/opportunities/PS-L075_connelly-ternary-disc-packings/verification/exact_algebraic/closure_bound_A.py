"""Method A (python-flint tower, exact): (1) r as a polynomial in s; (2) exact closure of the special coronas;
(3) the bundle bound beta = B/pi as an exact algebraic number (minimal polynomial + isolating interval);
(4) certified strict inequality  alpha (competitor density / pi)  >  beta  (triangulated bound / pi).

Bundle (from the corona-counting argument of manuscript/F01_proof.md, Lemma 5):
  case 78 : per special s-disc  11s:1, 1rs:2, rss:1, 1rr:1, rrr:1/3, 111:2/3 ; discs 1:1, r:1, s:1
            B78  = pi (1 + r^2 + s^2) / (A11s + 2 A1rs + Arss + A1rr + Arrr/3 + 2 A111/3)
  case 123: per special s-disc  11r:2, 1rr:1, 1rs:2, rrs:3 ; discs 1:1, r:2, s:1
            B123 = pi (1 + 2 r^2 + s^2) / (2 A11r + A1rr + 2 A1rs + 3 Arrs)
  with A_abc = sqrt(a b c (a+b+c)).  The equality "sum of sectors = pi * sum rho^2" uses that every special corona
  closes EXACTLY (angle sum = 2 pi), which is proved here in exact arithmetic.
Run: python3 closure_bound_A.py
"""
import json, os, csv, time
from fractions import Fraction
import mpmath
import sympy as sp
from flint import fmpq_poly, fmpz_poly, fmpq, arb, ctx
from tower_exact import Tower, charpoly_over_Q, certify_factor, CSV

ctx.prec = 3000
HERE = os.path.dirname(os.path.abspath(__file__))

SPECIAL = {78: {'1': {('1', '1'): 2, ('1', 's'): 2, ('r', 'r'): 1, ('r', 's'): 2},
                'r': {('1', 'r'): 2, ('1', 's'): 2, ('r', 'r'): 1, ('s', 's'): 1},
                's': {('1', '1'): 1, ('1', 'r'): 2, ('r', 's'): 2}},
           123: {'1': {('1', 'r'): 4, ('r', 'r'): 1, ('r', 's'): 2},
                 'r': {('1', '1'): 1, ('1', 'r'): 1, ('1', 's'): 1, ('r', 's'): 3},
                 's': {('1', 'r'): 2, ('r', 'r'): 3}}}
BUNDLE = {78: ({'11s': 1, '1rs': 2, 'rss': 1, '1rr': 1, 'rrr': Fraction(1, 3), '111': Fraction(2, 3)}, {'1': 1, 'r': 1, 's': 1}),
          123: ({'11r': 2, '1rr': 1, '1rs': 2, 'rrs': 3}, {'1': 1, 'r': 2, 's': 1})}

def isolate(poly_coeffs_hi_to_lo, var, approx, eps=10**-40):
    X = sp.Symbol(var)
    P = sp.Poly(poly_coeffs_hi_to_lo, X)
    ivs = P.intervals(eps=sp.Rational(1, 10**40))
    sel = [(a, b) for (a, b), m in ivs if abs(float((a + b) / 2) - approx) < 1e-6]
    assert len(sel) == 1
    return Fraction(int(sel[0][0].p), int(sel[0][0].q)), Fraction(int(sel[0][1].p), int(sel[0][1].q)), len(ivs)

def run(case):
    rows = {int(r['case']): r for r in csv.DictReader(open(CSV))}
    row = rows[case]
    S = sp.Symbol('s')
    ms = sp.Poly(sp.sympify(row['minpoly s'].replace('^', '**')), S)
    mr = sp.Poly(sp.sympify(row['minpoly r'].replace('^', '**').replace('r', 's')), S)
    fz = fmpz_poly([int(c) for c in reversed(ms.all_coeffs())])
    s_ball = [z.real for z, k in fz.complex_roots() if z.imag.contains(0) and abs(float(z.real.mid()) - float(row['s'])) < 1e-5]
    assert len(s_ball) == 1; s_ball = s_ball[0]
    m = fmpq_poly([fmpq(int(c)) for c in reversed(ms.all_coeffs())])
    out = {'case': case}
    # ---- (1) r = P(s): PSLQ guess (search), then EXACT verification m_r(P(s)) = 0 mod m_s and isolation
    mpmath.mp.dps = 400
    s0 = mpmath.findroot(lambda x: sum(int(c) * x**i for i, c in enumerate(reversed(ms.all_coeffs()))), mpmath.mpf(row['s']))
    r0 = mpmath.findroot(lambda x: sum(int(c) * x**i for i, c in enumerate(reversed(mr.all_coeffs()))), mpmath.mpf(row['r']))
    d = ms.degree()
    rel = mpmath.pslq([r0] + [s0**k for k in range(d)], maxcoeff=10**60, maxsteps=10**6)
    assert rel is not None and rel[0] != 0
    P = fmpq_poly([fmpq(-rel[k + 1], rel[0]) for k in range(d)])
    mr_f = fmpq_poly([fmpq(int(c)) for c in reversed(mr.all_coeffs())])
    comp = fmpq_poly([0])
    for c in reversed(mr_f.coeffs()):
        comp = (comp * P + c) % m
    assert comp.is_zero(), "m_r(P(s)) != 0 mod m_s"
    T = Tower(m, s_ball)
    r_el = (0, P % m)
    r_ball = T.ev(r_el)
    rlo, rhi, nr = isolate([int(c) for c in mr.all_coeffs()], 'r', float(row['r']))
    assert arb(fmpq(rlo.numerator, rlo.denominator)) < r_ball and r_ball < arb(fmpq(rhi.numerator, rhi.denominator))
    out['r_in_Q(s)'] = str(P)
    print(f"case {case}: r = P(s) with P = {P}  (exact: m_r(P(s)) = 0 mod m_s; P(s) lies in the isolating interval of r)")
    rad = {'1': T.const(1), 'r': r_el, 's': T.c0([0, 1])}
    # Heron square roots, canonical by unordered triangle type
    Hc = {}
    def H(t):          # sqrt(abc(a+b+c)) for the multiset t
        key = ''.join(sorted(t, key='1rs'.index))
        if key not in Hc:
            a, b, c = (rad[v] for v in key)
            Hc[key] = T.sqrt(T.mul(T.mul(T.mul(a, b), c), T.add(T.add(a, b), c)))
        return Hc[key]
    # ---- (2) exact closure of each special corona: prod (cos + i sin) = 1, and the arb angle sum is within 1 of 2 pi
    closure = {}
    for x, cor in SPECIAL[case].items():
        C = T.const(1); Sn = T.const(0); ang = arb(0)
        X = rad[x]
        for (a, b), k in cor.items():
            A_, B_ = rad[a], rad[b]
            den = T.mul(T.add(X, A_), T.add(X, B_))
            dinv = T.inv(den)
            cth = T.sub(T.const(1), T.mul(T.mul(T.const(2), T.mul(A_, B_)), dinv))
            sth = T.mul(T.mul(T.const(2), H((x, a, b))), dinv)
            ang += k * T.ev(cth).acos()
            for _ in range(k):
                C, Sn = T.sub(T.mul(C, cth), T.mul(Sn, sth)), T.add(T.mul(C, sth), T.mul(Sn, cth))
        re0 = T.sub(C, T.const(1))
        ok_re = T.is_zero(re0); ok_im = T.is_zero(Sn); how = 'normal form'
        if not (ok_re and ok_im):
            # fallback: char-poly zero certificate
            how = 'charpoly certificate'
            for z in (re0, Sn):
                if not T.is_zero(z):
                    F = charpoly_over_Q(T, z, m); f, _ = certify_factor(F, T.ev(z))
                    assert f.degree() == 1 and f.coeffs()[0] == 0
        assert abs(ang - 2 * arb.pi()) < 1
        closure[x] = f"exact ({how}); angle sum in {ang.str(20)}"
        print(f"  special {x}-corona {dict((a + b, k) for (a, b), k in cor.items())}: product of e^(i theta) = 1 exactly ({how}); angle sum {ang.str(25)} -> = 2 pi")
    out['closure'] = closure
    # ---- (3) beta = B / pi
    tri, discs = BUNDLE[case]
    num = T.const(0)
    for x, k in discs.items():
        num = T.add(num, T.mul(T.const(Fraction(k)), T.mul(rad[x], rad[x])))
    den = T.const(0)
    for t, k in tri.items():
        den = T.add(den, T.mul(T.const(Fraction(k)), H(tuple(t))))
    beta = T.mul(num, T.inv(den))
    bb = T.ev(beta)
    # sector form of B (no closure assumption), as a consistency check
    def theta(x, a, b):
        X, A_, B_ = (T.ev(rad[v]) for v in (x, a, b))
        return (1 - 2 * A_ * B_ / ((X + A_) * (X + B_))).acos()
    cov = arb(0); area = arb(0)
    for t, k in tri.items():
        for i, v in enumerate(t):
            o = [t[(i + 1) % 3], t[(i + 2) % 3]]
            cov += arb(Fraction(k).numerator) / Fraction(k).denominator * T.ev(rad[v]) ** 2 * theta(v, o[0], o[1]) / 2
        area += arb(Fraction(k).numerator) / Fraction(k).denominator * T.ev(H(tuple(t)))
    B_sector = cov / area
    assert B_sector.overlaps(bb * arb.pi())
    F = charpoly_over_Q(T, beta, m)
    f, degs = certify_factor(F, bb)
    if f.coeffs()[-1] < 0: f = -f
    X = sp.Symbol('X')
    fP = sp.Poly([int(c) for c in reversed(f.coeffs())], X)
    ivs = fP.intervals(eps=sp.Rational(1, 10**40))
    sel = []
    for (a1, b1), mult in ivs:
        if arb.union(arb(fmpq(int(a1.p), int(a1.q))), arb(fmpq(int(b1.p), int(b1.q)))).overlaps(bb): sel.append((a1, b1))
    assert len(sel) == 1
    a1, b1 = sel[0]
    print(f"  beta = B/pi: tower level {T.level()}, char poly degree {F.degree()}, factor degrees {degs}; minimal polynomial degree {f.degree()}")
    print(f"  beta in [{sp.N(a1, 30)}, {sp.N(b1, 30)}];  B = pi*beta = {(bb * arb.pi()).str(25)}  (sector form: {B_sector.str(20)})")
    csvmp = sp.Poly(sp.sympify(row['minpoly density'].replace('^', '**')), sp.Symbol('x'))
    same_as_csv = sp.Poly(csvmp.as_expr().subs(sp.Symbol('x'), X), X).monic() == fP.monic()
    print(f"  minimal polynomial of beta equals the csv 'minpoly density' (delta_T/pi of the ternary packing): {same_as_csv}")
    out['beta'] = {'minpoly': str(fP.as_expr()), 'degree': f.degree(), 'isolating_interval': [str(a1), str(b1)], 'arb': bb.str(40),
                   'B_arb': (bb * arb.pi()).str(30), 'equals_csv_deltaT_over_pi': bool(same_as_csv)}
    # ---- (4) certified comparison with alpha (Method A results)
    resA = json.load(open(os.path.join(HERE, 'results_A.json')))[str(case)]
    alo, ahi = (Fraction(sp.Rational(v).p, sp.Rational(v).q) for v in resA['alpha']['isolating_interval'])
    blo, bhi = Fraction(int(a1.p), int(a1.q)), Fraction(int(b1.p), int(b1.q))
    strict = alo > bhi
    gap = alo - bhi
    print(f"  COMPARISON (exact rationals): alpha >= {float(alo):.15f} > {float(bhi):.15f} >= beta : {strict}; alpha - beta > {float(gap):.6e}")
    print(f"  i.e. competitor density pi*alpha > every triangulated density <= pi*beta, margin pi*(alpha-beta) > {float(gap) * 3.14159:.6e}")
    out['comparison'] = {'alpha_lower': str(alo), 'beta_upper': str(bhi), 'strict': strict, 'gap_lower': str(gap)}
    return out

if __name__ == '__main__':
    res = {}
    for case in (78, 123):
        t0 = time.time()
        res[case] = run(case)
        print(f"  [case {case}: {time.time() - t0:.1f}s]")
        json.dump(res, open(os.path.join(HERE, 'results_closure_bound_A.json'), 'w'), indent=1)
    print("checked 2 cases: 6 special coronas, 2 bundle bounds, 2 strict comparisons")
