"""Upper bound on the density of EVERY triangulated packing by discs of radii {1, r, s} (cases 78, 123):
a local redistribution ("dual") certificate, checked exactly / in two interval arithmetics.

Notation.  Triangle types t = multisets {a,b,c} of radii.  For a face of three mutually tangent discs:
  area A_t = sqrt(abc(a+b+c))  (Heron),  angle at the a-vertex theta_a(b,c), covered area D_t = sum_v rho_v^2 theta_v / 2.
Corona of an x-disc: the cyclic list of its tangent neighbours; its count vector m over the 6 unordered pairs
{11,1r,1s,rr,rs,ss} must satisfy  sum_p m_p theta_x(p) = 2 pi  and the parity condition (each letter occurs in an
even number of pair slots).  ADMISSIBLE(x) = all count vectors for which the 2 pi equation is NOT excluded by
interval arithmetic (an over-approximation of the coronas that occur).
Certificate (lambda rational, y rational):
  (T) for every triangle type t:  D_t - lambda A_t + sum_{x in t} k_x(t) y[x,t] < 0       (arb AND mpmath.iv)
  (C) for every x and every m in ADMISSIBLE(x):  sum_p m_p y[x, {x}+p] >= 0             (exact Fractions)
Lemma (manuscript/F01_proof.md): (T)+(C) imply  upper density <= lambda  for every triangulated packing.
Run: python3 tri_bound_exact.py   -> stdout + results_bound.json
"""
import json, os, sys, csv, itertools, time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
from flint import arb, ctx, fmpz_poly
import mpmath
from mpmath import iv

ctx.prec = 300
iv.dps = 60
CSV = '/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'
HERE = os.path.dirname(os.path.abspath(__file__))
L = ['1', 'r', 's']
PAIRS = [('1', '1'), ('1', 'r'), ('1', 's'), ('r', 'r'), ('r', 's'), ('s', 's')]
TRI = sorted(set(tuple(sorted(c, key=L.index)) for c in itertools.combinations_with_replacement(L, 3)), key=lambda t: [L.index(a) for a in t])

def tname(t): return ''.join(t)
def tri_of(x, p): return tuple(sorted((x,) + p, key=L.index))

def root_ball(poly_str, var, approx):
    import sympy as sp
    X = sp.Symbol(var)
    P = sp.Poly(sp.sympify(poly_str.replace('^', '**')), X)
    fz = fmpz_poly([int(c) for c in reversed(P.all_coeffs())])
    cands = [z.real for z, mlt in fz.complex_roots() if z.imag.contains(0) and abs(float(z.real.mid()) - approx) < 1e-5]
    assert len(cands) == 1
    ivs = P.intervals(eps=sp.Rational(1, 10**40))
    sel = [(a, b) for (a, b), mult in ivs if abs(float((a + b) / 2) - approx) < 1e-5]
    assert len(sel) == 1
    a, b = sel[0]
    return cands[0], (Fraction(int(a.p), int(a.q)), Fraction(int(b.p), int(b.q)))

# ------------------------------------------------------------------ geometry, two independent formulas
def geo_arb(rad):
    """arb: theta via acos(1 - 2ab/((x+a)(x+b))), area via Heron."""
    th = {}
    for x in L:
        for p in PAIRS:
            a, b = rad[p[0]], rad[p[1]]; X = rad[x]
            th[(x, p)] = (1 - 2 * a * b / ((X + a) * (X + b))).acos()
    A = {}; D = {}
    for t in TRI:
        a, b, c = (rad[v] for v in t)
        A[t] = (a * b * c * (a + b + c)).sqrt()
        cov = arb(0)
        for i, v in enumerate(t):
            others = tuple(sorted((t[(i + 1) % 3], t[(i + 2) % 3]), key=L.index))
            cov += rad[v] ** 2 * th[(v, others)] / 2
        D[t] = cov
    return th, A, D

def geo_iv(radiv):
    """mpmath.iv: theta via 2 atan(sqrt(ab/(x(x+a+b)))) (half-angle / incircle formula), area via sqrt(x a b (x+a+b))."""
    th = {}
    for x in L:
        for p in PAIRS:
            a, b = radiv[p[0]], radiv[p[1]]; X = radiv[x]
            th[(x, p)] = 2 * iv.atan2(iv.sqrt(a * b / (X * (X + a + b))), iv.mpf(1))
    A = {}; D = {}
    for t in TRI:
        a, b, c = (radiv[v] for v in t)
        A[t] = iv.sqrt(a * b * c * (a + b + c))
        cov = iv.mpf(0)
        for i, v in enumerate(t):
            others = tuple(sorted((t[(i + 1) % 3], t[(i + 2) % 3]), key=L.index))
            cov += radiv[v] ** 2 * th[(v, others)] / 2
        D[t] = cov
    return th, A, D

# ------------------------------------------------------------------ corona enumeration
USE_PARITY = False   # the parity filter is not needed: without it the admissible sets are the same (and the lemma is simpler)

def parity_ok(m):
    if not USE_PARITY:
        return sum(m) >= 1
    for a in L:
        tot = 0
        for p, k in zip(PAIRS, m):
            tot += k * ((p[0] == a) + (p[1] == a))
        if tot % 2: return False
    return sum(m) >= 3

def enumerate_coronas(th, twopi, contains, lower_gt, x):
    """all count vectors m (parity ok) whose angle sum is not certified != 2 pi. Returns (admissible, n_tested, n_excluded)."""
    angs = [th[(x, p)] for p in PAIRS]
    out = []; tested = 0; excluded = 0
    def rec(i, m, acc):
        nonlocal tested, excluded
        if i == len(PAIRS):
            if not parity_ok(m): return
            tested += 1
            if contains(acc, twopi): out.append(tuple(m))
            else: excluded += 1
            return
        k = 0
        while True:
            val = acc + angs[i] * k if k else acc
            if lower_gt(val, twopi):        # certified > 2 pi: larger k only increases it
                # still count the vector with remaining zeros as tested/excluded if parity ok
                mm = m + [k] + [0] * (len(PAIRS) - i - 1)
                if parity_ok(mm): tested += 1; excluded += 1
                break
            rec(i + 1, m + [k], val)
            k += 1
    rec(0, [], angs[0] * 0)
    return out, tested, excluded

# ------------------------------------------------------------------ LP (search only; certificates are checked afterwards)
def var_index():
    V = []
    for t in TRI:
        for x in sorted(set(t), key=L.index):
            V.append((x, t))
    return {v: i for i, v in enumerate(V)}, V

def solve_dual(Af, Df, adm, lam, delta=1e-7, ybound=5.0):
    idx, V = var_index()
    n = len(V) + 1                                  # last = eps
    A_ub = []; b_ub = []
    for t in TRI:                                   # D - lam A + sum k y + eps <= 0
        row = np.zeros(n)
        for x in set(t): row[idx[(x, t)]] = t.count(x)
        row[-1] = 1.0
        A_ub.append(row); b_ub.append(-(Df[t] - lam * Af[t]))
    for x in L:                                     # -sum m y <= -delta
        for m in adm[x]:
            row = np.zeros(n)
            for p, k in zip(PAIRS, m):
                if k: row[idx[(x, tri_of(x, p))]] -= k
            A_ub.append(row); b_ub.append(-delta)
    c = np.zeros(n); c[-1] = -1.0
    bounds = [(-ybound, ybound)] * len(V) + [(None, 1.0)]
    res = linprog(c, A_ub=np.array(A_ub), b_ub=np.array(b_ub), bounds=bounds, method='highs')
    if res.status != 0: return None, None, V
    return res.x[:-1], res.x[-1], V

def solve_primal(Af, Df, adm, xs=('1', 'r', 's')):
    """max sum n_t D_t s.t. sum n_t A_t = 1, k_x(t) n_t = sum_m m(t) z_{x,m} for x in xs."""
    cols = [('n', t) for t in TRI] + [('z', x, m) for x in xs for m in adm[x]]
    ci = {c: i for i, c in enumerate(cols)}
    A_eq = []; b_eq = []
    row = np.zeros(len(cols))
    for t in TRI: row[ci[('n', t)]] = Af[t]
    A_eq.append(row); b_eq.append(1.0)
    for x in xs:
        for t in TRI:
            if x not in t: continue
            row = np.zeros(len(cols)); row[ci[('n', t)]] = t.count(x)
            for m in adm[x]:
                cnt = sum(k for p, k in zip(PAIRS, m) if tri_of(x, p) == t)
                if cnt: row[ci[('z', x, m)]] -= cnt
            A_eq.append(row); b_eq.append(0.0)
    c = np.array([-Df[t] if col[0] == 'n' else 0.0 for col in cols for t in [col[1]] if True]) if False else None
    c = np.zeros(len(cols))
    for t in TRI: c[ci[('n', t)]] = -Df[t]
    res = linprog(c, A_eq=np.array(A_eq), b_eq=np.array(b_eq), bounds=[(0, None)] * len(cols), method='highs')
    sol = {cols[i]: res.x[i] for i in range(len(cols)) if res.x[i] > 1e-12}
    return -res.fun, sol

# ------------------------------------------------------------------ certificate check
def check_certificate(lam, y, adm, A_a, D_a, A_i, D_i, label=''):
    """lam Fraction, y dict (x,t)->Fraction. Returns (ok, details)."""
    det = {'corona_checks': 0, 'triangle_checks': 0}
    for x in L:                                       # (C) exact
        for m in adm[x]:
            val = sum(Fraction(k) * y[(x, tri_of(x, p))] for p, k in zip(PAIRS, m) if k)
            det['corona_checks'] += 1
            if val < 0:
                return False, f"corona inequality fails for centre {x}, m={m}: {val}"
    worst_a = None; worst_i = None
    lam_a = arb(lam.numerator) / lam.denominator
    lam_i = iv.mpf(lam.numerator) / lam.denominator
    for t in TRI:                                     # (T) arb and iv
        sa = D_a[t] - lam_a * A_a[t]; si = D_i[t] - lam_i * A_i[t]
        for x in set(t):
            q = y[(x, t)]
            sa += t.count(x) * arb(q.numerator) / q.denominator
            si += t.count(x) * iv.mpf(q.numerator) / q.denominator
        det['triangle_checks'] += 1
        if not (sa < 0): return False, f"triangle {tname(t)} not certified (arb {sa})"
        if not (si.b < 0): return False, f"triangle {tname(t)} not certified (iv {si})"
        if worst_a is None or sa.upper() > worst_a: worst_a = sa.upper()
        if worst_i is None or si.b > worst_i: worst_i = si.b
    det['worst_triangle_slack_arb'] = float(worst_a); det['worst_triangle_slack_iv'] = float(worst_i)
    return True, det

def rationalize(yv, V, den=10**9):
    return {v: Fraction(round(float(yv[i]) * den), den) for i, v in enumerate(V)}

def certify_at(lam, Af, Df, adm, A_a, D_a, A_i, D_i, den=10**9, delta=1e-7):
    yv, eps, V = solve_dual(Af, Df, adm, float(lam), delta=delta)
    if yv is None or eps <= 0:
        return None, f"dual LP infeasible / eps={eps}"
    y = rationalize(yv, V, den)
    ok, det = check_certificate(lam, y, adm, A_a, D_a, A_i, D_i)
    return (y if ok else None), det

def run_case(case, rows, control_s=None):
    row = rows[case]
    r_ball, r_iv_ends = root_ball(row['minpoly r'], 'r', float(row['r']))
    if control_s is None:
        s_ball, s_iv_ends = root_ball(row['minpoly s'], 's', float(row['s']))
    else:
        s_ball, s_iv_ends = control_s
    rad = {'1': arb(1), 'r': r_ball, 's': s_ball}
    def ivfrac(ends):   # outward-rounded interval hull of an exact rational interval
        lo = iv.mpf(ends[0].numerator) / ends[0].denominator; hi = iv.mpf(ends[1].numerator) / ends[1].denominator
        return iv.mpf([lo.a, hi.b])
    radiv = {'1': iv.mpf(1), 'r': ivfrac(r_iv_ends), 's': ivfrac(s_iv_ends)}
    th_a, A_a, D_a = geo_arb(rad)
    th_i, A_i, D_i = geo_iv(radiv)
    twopi_a = 2 * arb.pi(); twopi_i = 2 * iv.pi
    adm = {}; adm_iv = {}; stats = {}
    for x in L:
        adm[x], nt, ne = enumerate_coronas(th_a, twopi_a, lambda v, w: v.overlaps(w), lambda v, w: v > w, x)
        adm_iv[x], nt2, ne2 = enumerate_coronas(th_i, twopi_i, lambda v, w: not (v.b < w.a or v.a > w.b), lambda v, w: v.a > w.b, x)
        stats[x] = dict(tested_arb=nt, excluded_arb=ne, admissible_arb=len(adm[x]), tested_iv=nt2, excluded_iv=ne2, admissible_iv=len(adm_iv[x]))
        if sorted(adm[x]) != sorted(adm_iv[x]): print("DIFF", x, adm[x], adm_iv[x], stats[x]); raise SystemExit(1)
    Af = {t: float(A_a[t].mid()) for t in TRI}; Df = {t: float(D_a[t].mid()) for t in TRI}
    return dict(rad=rad, A_a=A_a, D_a=D_a, A_i=A_i, D_i=D_i, adm=adm, stats=stats, Af=Af, Df=Df, th_a=th_a)

def mstr(m): return '{' + ', '.join(f"{a}{b}:{k}" for (a, b), k in zip(PAIRS, m) if k) + '}'

if __name__ == '__main__':
    rows = {int(r['case']): r for r in csv.DictReader(open(CSV))}
    results = {}
    TARGET = {78: (Fraction(9105, 10000), Fraction(91158783, 10**8)), 123: (Fraction(9100, 10000), Fraction(91135784, 10**8))}
    for case in (78, 123):
        t0 = time.time()
        R = run_case(case, rows)
        print(f"case {case}: r = {R['rad']['r'].str(25)}, s = {R['rad']['s'].str(25)}")
        for x in L:
            st = R['stats'][x]
            print(f"  centre {x}: {st['tested_arb']} count vectors tested (arb), {st['excluded_arb']} excluded; "
                  f"iv: {st['tested_iv']} tested, {st['excluded_iv']} excluded; admissible (both): {[mstr(m) for m in R['adm'][x]]}")
        for t in TRI:
            print(f"    triangle {tname(t):4s} area {R['A_a'][t].str(15)}  covered {R['D_a'][t].str(15)}  density {(R['D_a'][t] / R['A_a'][t]).str(12)}")
        res = {'stats': R['stats'], 'admissible': {x: [mstr(m) for m in R['adm'][x]] for x in L}}
        lp_full, sol_full = solve_primal(R['Af'], R['Df'], R['adm'])
        lp_rs, sol_rs = solve_primal(R['Af'], R['Df'], R['adm'], xs=('r', 's'))
        print(f"  LP value (float, search only): all coronas {lp_full:.10f}; r,s coronas only {lp_rs:.10f}")
        print(f"     optimal support (all): {{{', '.join(f'{k[1] if k[0]==chr(110) else k}' for k in sol_full)}}}")
        res['lp_full_float'] = lp_full; res['lp_rs_float'] = lp_rs
        res['lp_full_support'] = {('n_' + tname(k[1]) if k[0] == 'n' else f"z_{k[1]}_{mstr(k[2])}"): v for k, v in sol_full.items()}
        # certificates at three levels
        certs = {}
        lam_clean, lam_comp = TARGET[case]
        lam_tight = Fraction(round(lp_full * 10**9) + 2, 10**9)
        for name, lam in (('clean', lam_clean), ('tight', lam_tight), ('competitor', lam_comp)):
            y, det = certify_at(lam, R['Af'], R['Df'], R['adm'], R['A_a'], R['D_a'], R['A_i'], R['D_i'],
                                den=(10**4 if name == 'clean' else 10**12), delta=(2e-4 if name == 'clean' else 1e-10))
            ok = y is not None
            print(f"  certificate lambda = {lam} ({float(lam):.10f}) [{name}]: {'PROVED' if ok else 'NOT PROVED'}  {det}")
            certs[name] = {'lambda': str(lam), 'lambda_float': float(lam), 'proved': ok, 'details': det if ok else str(det),
                           'y': ({f"{x}@{tname(t)}": str(q) for (x, t), q in y.items()} if ok else None)}
        res['certificates'] = certs
        # negative controls
        nc = []
        lam_bad = Fraction(round(lp_full * 10**9) - 1000, 10**9)          # 1e-6 below the LP optimum
        y, det = certify_at(lam_bad, R['Af'], R['Df'], R['adm'], R['A_a'], R['D_a'], R['A_i'], R['D_i'], den=10**12, delta=1e-10)
        nc.append(('lambda 1e-6 below LP optimum must not certify', y is None))
        yc = {k: Fraction(v) for k, v in ((tuple([a.split('@')[0], tuple(a.split('@')[1])]), b) for a, b in certs['clean']['y'].items())}
        # corrupt: make one corona inequality negative by lowering the y entry of a tight corona
        x0 = 's'; m0 = R['adm'][x0][0]
        p0 = [p for p, k in zip(PAIRS, m0) if k][0]
        yc2 = dict(yc); key = (x0, tri_of(x0, p0)); yc2[key] = yc2[key] - 10
        ok2, d2 = check_certificate(lam_clean, yc2, R['adm'], R['A_a'], R['D_a'], R['A_i'], R['D_i'])
        nc.append(('y entry lowered by 10 must fail (C)', not ok2))
        yc3 = dict(yc); key3 = ('1', ('1', '1', '1')); yc3[key3] = yc3[key3] + Fraction(1, 2)
        ok3, d3 = check_certificate(lam_clean, yc3, R['adm'], R['A_a'], R['D_a'], R['A_i'], R['D_i'])
        nc.append(('y[1@111] raised by 1/2 must fail (T)', not ok3))
        ok4, d4 = check_certificate(Fraction(8, 10), yc, R['adm'], R['A_a'], R['D_a'], R['A_i'], R['D_i'])
        nc.append(('clean y with lambda = 0.8 must fail (T)', not ok4))
        for n_, passed in nc:
            print(f"  negative control: {n_}: {'REJECTED as expected' if passed else 'UNEXPECTEDLY ACCEPTED'}")
        res['negative_controls'] = nc
        results[case] = res
        print(f"  [case {case}: {time.time() - t0:.1f}s]")
        json.dump(results, open(os.path.join(HERE, 'results_bound.json'), 'w'), indent=1, default=str)
    # positive control: s := r2 (the b2 ratio, triangulated binary packing of density 0.9116274775), r = r of case 78
    import sympy as sp
    r2poly = 'x^8 - 8*x^7 - 44*x^6 - 232*x^5 - 482*x^4 - 24*x^3 + 388*x^2 - 120*x + 9'
    r2_ball, r2_ends = root_ball(r2poly, 'x', 0.545151)
    R = run_case(78, rows, control_s=(r2_ball, r2_ends))
    lp_full, sol = solve_primal(R['Af'], R['Df'], R['adm'])
    y, det = certify_at(Fraction(9115, 10000), R['Af'], R['Df'], R['adm'], R['A_a'], R['D_a'], R['A_i'], R['D_i'], den=10**12, delta=1e-10)
    print(f"control radii (1, r78, r2): admissible s-coronas {[mstr(m) for m in R['adm']['s']]}; LP value {lp_full:.10f} "
          f"(delta(b2) = 0.9116274775); certificate at 0.9115: {'PROVED (BAD)' if y else 'NOT PROVED (expected)'}")
    results['control_r2'] = {'lp': lp_full, 'certified_0.9115': y is not None}
    json.dump(results, open(os.path.join(HERE, 'results_bound.json'), 'w'), indent=1, default=str)
    print("checked 2 cases + 1 control")
