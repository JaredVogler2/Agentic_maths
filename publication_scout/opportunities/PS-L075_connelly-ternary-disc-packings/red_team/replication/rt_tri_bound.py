#!/usr/bin/env python3
"""Red-team independent upper bound on the density of EVERY triangulated packing by discs of radii
{1, r, s} (PS-L075, cases 78 and 123).  Written from the definition; nothing imported from the
discovery code.

Method (different from the discovery agent's "bundle" argument):
 1. In a triangulated packing every face of the contact graph is a triangle of three mutually tangent
    discs, and around each disc of radius x the neighbours form a cycle in which consecutive neighbours
    are tangent; the angles at x of the triangles around it sum to 2*pi.  A corona of x is therefore
    described (over-approximately) by a count vector m over unordered neighbour pairs
    {11,1r,1s,rr,rs,ss} with sum_m m_yz * theta_x(y,z) = 2*pi.  We enumerate ALL count vectors (up
    to the geometric maximum number of neighbours) whose arb-ball angle sum contains 2*pi and that pass
    the cyclic-word parity condition, for x = 1, r, s.  Over-approximation only weakens the bound.
 2. For a periodic triangulated packing let n_t be the number of triangles of type t per cell and
    N_{x,c} the number of x-discs with corona c.  Incidence counting gives, for every x and every
    triangle type t containing x:   k_x(t) * n_t = sum_c N_{x,c} * m_c(t).
    density = sum n_t D_t / sum n_t A_t  (D_t = disc area inside t, A_t = area of t).
    The maximum over the cone is an LP (Charnes-Cooper).  We solve it in floating point (HiGHS) and
    then CERTIFY "density <= lam" with a rational dual vector y checked in arb ball arithmetic:
      D_t - lam*A_t + sum_x k_x(t) y_{x,t} < 0   for all t,
      sum_t y_{x,t} m_c(t) >= 0                  for all x, c (exact rationals).
    Then sum n_t (D_t - lam A_t) <= 0 for every feasible (n, N) != 0.
 3. Extension from periodic to arbitrary triangulated packings: the same inequalities hold for the
    triangle/disc counts inside a large disc of radius R up to boundary terms O(R) / O(R^2) -> 0, so the
    upper density of any triangulated packing is <= lam (standard averaging; written out in the report).

Usage: rt_tri_bound.py CASES_CSV CASE COMPETITOR_LOWER_BOUND
"""
import sys, csv, itertools
from fractions import Fraction as Fr
import numpy as np
import sympy as sp
from flint import arb, ctx
from scipy.optimize import linprog

ctx.prec = 300

LABELS = ['1', 'r', 's']
PAIRS = [('1', '1'), ('1', 'r'), ('1', 's'), ('r', 'r'), ('r', 's'), ('s', 's')]
TYPES = sorted(set(tuple(sorted(c, key=LABELS.index)) for c in itertools.combinations_with_replacement(LABELS, 3)),
               key=lambda t: [LABELS.index(z) for z in t])


def isolate(poly, approx, var):
    x = sp.Symbol(var)
    P = sp.Poly(sp.sympify(poly.replace('^', '**')), x)
    hits = [(a, b) for (a, b), m in P.intervals(eps=sp.Rational(1, 10**80))
            if a - sp.Rational(1, 10**6) <= sp.Rational(approx) <= b + sp.Rational(1, 10**6)]
    assert len(hits) == 1, hits
    a, b = hits[0]
    a = arb(str(sp.Float(a, 100))); b = arb(str(sp.Float(b, 100)))
    mid = (a + b) / 2
    rad = abs(b - a) / 2 + arb('1e-90')
    return arb(mid.mid(), rad.mid() + arb('1e-90').mid()), (Fr(int(sp.Rational(a.mid().str(80, radius=False)).p), 1) if False else None)


def angle(rad, x, y, z):
    a, b, c = rad[x] + rad[y], rad[x] + rad[z], rad[y] + rad[z]
    return ((a * a + b * b - c * c) / (2 * a * b)).acos()


def tri_data(rad, t):
    x, y, z = (rad[q] for q in t)
    A = (x * y * z * (x + y + z)).sqrt()
    D = (x * x * angle(rad, t[0], t[1], t[2]) + y * y * angle(rad, t[1], t[0], t[2]) + z * z * angle(rad, t[2], t[0], t[1])) / 2
    return D, A


def coronas(rad, x):
    twopi = 2 * arb.pi()
    th = {p: angle(rad, x, p[0], p[1]) for p in PAIRS}
    min_th = min(float(th[p].mid()) for p in PAIRS)
    nmax = int(2 * np.pi / min_th) + 1
    out = []
    for n in range(3, nmax + 1):
        for comb in itertools.combinations_with_replacement(range(len(PAIRS)), n):
            m = [comb.count(i) for i in range(len(PAIRS))]
            tot = sum((th[PAIRS[i]] * m[i] for i in range(len(PAIRS))), arb(0))
            if not tot.overlaps(twopi):
                continue
            # parity: ends at each label must be even
            okp = True
            for y in LABELS:
                ends = sum(m[i] * ((PAIRS[i][0] == y) + (PAIRS[i][1] == y)) for i in range(len(PAIRS)))
                if ends % 2:
                    okp = False
            if okp:
                out.append(tuple(m))
    return out, nmax


def corona_tri_counts(x, m):
    cnt = {t: 0 for t in TYPES}
    for i, p in enumerate(PAIRS):
        t = tuple(sorted((x,) + p, key=LABELS.index))
        cnt[t] += m[i]
    return cnt


def main():
    csvp, case, comp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    row = dict({int(r['case']): r for r in csv.DictReader(open(csvp))}[case])
    if len(sys.argv) > 5:   # control mode: replace s by another algebraic number (minpoly, approx)
        row['minpoly s'], row['s'] = sys.argv[4], sys.argv[5]
        print('CONTROL MODE: s replaced by root of', sys.argv[4], 'near', sys.argv[5])
    rad = {'1': arb(1), 'r': isolate(row['minpoly r'], row['r'], 'r')[0], 's': isolate(row['minpoly s'], row['s'], 's')[0]}
    print('case', case, 'r =', rad['r'].str(20), 's =', rad['s'].str(20))
    cor = {}
    for x in LABELS:
        cs, nmax = coronas(rad, x)
        cor[x] = cs
        print('  centre %s: max neighbours %d, closing count vectors: %d' % (x, nmax, len(cs)))
        for m in cs:
            if x != '1' or len(cs) <= 12:
                print('     ', dict((PAIRS[i][0] + PAIRS[i][1], m[i]) for i in range(6) if m[i]))
    DA = {t: tri_data(rad, t) for t in TYPES}
    # csv ternary density as sanity check (feasible point)
    cnt_csv = {t: int(row[''.join(t)]) for t in TYPES}
    num = sum((DA[t][0] * cnt_csv[t] for t in TYPES), arb(0)); den = sum((DA[t][1] * cnt_csv[t] for t in TYPES), arb(0))
    if len(sys.argv) <= 5:
     print('  ternary triangulated density from csv triangle counts:', (num / den).str(15), ' csv:', row['3 discs density'])

    for use_unit in (False, True):
        centres = ['r', 's'] + (['1'] if use_unit else [])
        # variables: n_t (len TYPES), then N_{x,c}
        var_N = [(x, c) for x in centres for c in cor[x]]
        nv = len(TYPES) + len(var_N)
        rows = []; keys = []
        for x in centres:
            for ti, t in enumerate(TYPES):
                k = t.count(x)
                if k == 0:
                    continue
                a = np.zeros(nv); a[ti] = k
                for j, (xx, c) in enumerate(var_N):
                    if xx == x:
                        a[len(TYPES) + j] = -corona_tri_counts(x, c)[t]
                rows.append(a); keys.append((x, t))
        Df = np.array([float(DA[t][0].mid()) for t in TYPES]); Af = np.array([float(DA[t][1].mid()) for t in TYPES])
        A_eq = np.array(rows + [np.concatenate([Af, np.zeros(len(var_N))])])
        b_eq = np.zeros(len(rows) + 1); b_eq[-1] = 1
        res = linprog(-np.concatenate([Df, np.zeros(len(var_N))]), A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * nv, method='highs')
        lp = -res.fun
        sol = {''.join(t): round(res.x[i] / max(res.x[:len(TYPES)]), 4) for i, t in enumerate(TYPES) if res.x[i] > 1e-12}
        print('  LP (%s corona constraints): max density %.10f  triangles at optimum (relative): %s'
              % ('1,r,s' if use_unit else 'r,s only', lp, sol))
        # rigorous dual certificate for lam = lp + 1e-9 and lam = competitor lower bound
        for lam_s in ('%.12f' % (lp + 1e-9), comp):
            lam = Fr(lam_s)
            ok, info = certify(lam, keys, var_N, centres, DA, cor)
            print('     certify density <= %s : %s %s' % (lam_s, 'PROVED' if ok else 'not proved', info))


def certify(lam, keys, var_N, centres, DA, cor):
    """find y via LP: maximise delta s.t. D_t - lam A_t + sum k y <= -delta*A_t ; sum_t y m_c(t) >= 0"""
    lamf = float(lam)
    ny = len(keys)
    Df = {t: float(DA[t][0].mid()) for t in TYPES}; Af = {t: float(DA[t][1].mid()) for t in TYPES}
    A_ub = []; b_ub = []
    for t in TYPES:
        a = np.zeros(ny + 1)
        for j, (x, tt) in enumerate(keys):
            if tt == t:
                a[j] = t.count(x)
        a[-1] = Af[t]
        A_ub.append(a); b_ub.append(-(Df[t] - lamf * Af[t]))
    for x in centres:
        for c in cor[x]:
            cc = corona_tri_counts(x, c)
            a = np.zeros(ny + 1)
            for j, (xx, tt) in enumerate(keys):
                if xx == x:
                    a[j] = -cc[tt]
            A_ub.append(a); b_ub.append(0)
    res = linprog(np.concatenate([np.zeros(ny), [-1]]), A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                  bounds=[(-10, 10)] * ny + [(None, 1)], method='highs')
    if res.status != 0 or res.x[-1] <= 0:
        return False, '(dual LP margin %s)' % (None if res.status != 0 else res.x[-1])
    y = [Fr(v).limit_denominator(10**12) for v in res.x[:ny]]
    # exact check of corona inequalities
    for x in centres:
        for c in cor[x]:
            cc = corona_tri_counts(x, c)
            s = sum(y[j] * cc[tt] for j, (xx, tt) in enumerate(keys) if xx == x)
            if s < 0:
                return False, 'corona inequality fails after rounding'
    lam_a = arb(lam.numerator) / arb(lam.denominator)
    worst = None
    for t in TYPES:
        s = DA[t][0] - lam_a * DA[t][1]
        for j, (x, tt) in enumerate(keys):
            if tt == t:
                s += arb(y[j].numerator) / arb(y[j].denominator) * t.count(x)
        if not (s < 0):
            return False, 'triangle inequality fails for %s: %s' % (t, s.str(5))
        worst = s if worst is None or float(s.mid()) > float(worst.mid()) else worst
    return True, '(arb-verified; dual margin %.3e, worst triangle slack %s)' % (res.x[-1], worst.str(5))


if __name__ == '__main__':
    main()
