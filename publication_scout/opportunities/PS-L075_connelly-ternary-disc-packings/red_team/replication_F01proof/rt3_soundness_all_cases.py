"""Red team soundness control for the method of Theorem B (corona enumeration + incidence cone/LP).
For EVERY one of the 164 csv cases, the triangulated ternary packing of the csv exists, so any valid upper bound on
triangulated packings must be >= its density delta_T.  If my enumeration missed coronas, or the incidence bookkeeping
were wrong, some case would give LP bound < delta_T (or an infeasible LP).
Enumeration: pruned recursion in floating point with tolerance 1e-6 (prefilter), survivors confirmed in arb (ball
contains 2pi).  LP: scipy HiGHS, floating point (this is a control, not a certificate).
Also reports, for information, which cases have B == delta_T (to 1e-9).
"""
import json, math, sys, time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
from flint import arb
from rt3_common import *

rows = csv_rows()
t0 = time.time()


def fth(a, b, c):
    return 2 * math.asin(math.sqrt(b * c / ((a + b) * (a + c))))


def enum(th, tol=1e-6):
    out = []
    target = 2 * math.pi
    def rec(i, m, tot):
        if i == 6:
            if abs(tot - target) < tol:
                out.append(list(m))
            return
        k = 0
        while tot + k * th[i] <= target + tol:
            m.append(k); rec(i + 1, m, tot + k * th[i]); m.pop(); k += 1
    rec(0, [], 0.0)
    return out


bad = []; badcsv = []; eq = []; nvec = 0; ncases = 0
for case, row in rows.items():
    pr = poly_from_csv(row['minpoly r'], 'r'); ps = poly_from_csv(row['minpoly s'], 's')
    rr, ss = float(row['r']), float(row['s'])
    Ir = min(real_roots_in(pr, Fraction(0), Fraction(1), eps=Fraction(1, 10**40)), key=lambda iv: abs(float(iv[0]) - rr))
    Is = min(real_roots_in(ps, Fraction(0), Fraction(1), eps=Fraction(1, 10**40)), key=lambda iv: abs(float(iv[0]) - ss))
    R, S = ball(*Ir), ball(*Is)
    val = {'1': arb(1), 'r': R, 's': S}
    fv = {'1': 1.0, 'r': float(Ir[0]), 's': float(Is[0])}
    corlist = []
    for x in '1rs':
        th = [fth(fv[x], fv[p[0]], fv[p[1]]) for p in PAIRS]
        cand = enum(th)
        nvec += len(cand)
        tha = [theta(val[x], val[p[0]], val[p[1]]) for p in PAIRS]
        for m in cand:
            d = sum((m[i] * tha[i] for i in range(6)), arb(0)) - 2 * arb.pi()
            if not (d > 0 or d < 0):
                corlist.append((x, m))
    nv = len(TYPES) + len(corlist)
    Aeq = []
    for ti, t in enumerate(TYPES):
        for x in sorted(set(t)):
            rowv = [0.0] * nv; rowv[ti] = t.count(x)
            rest = list(t); rest.remove(x); p = tsort(''.join(rest))
            for ci, (cx, m) in enumerate(corlist):
                if cx == x:
                    rowv[len(TYPES) + ci] = -m[PAIRS.index(p)]
            Aeq.append(rowv)
    Dt = [float(Dcov(val[t[0]], val[t[1]], val[t[2]]).mid()) for t in TYPES]
    At = [float(heron(val[t[0]], val[t[1]], val[t[2]]).mid()) for t in TYPES]
    Aeq.append(At + [0.0] * len(corlist))
    beq = [0.0] * (len(Aeq) - 1) + [1.0]
    res = linprog(-np.array(Dt + [0.0] * len(corlist)), A_eq=np.array(Aeq), b_eq=np.array(beq), bounds=[(0, None)] * nv, method='highs')
    dT = float(row['density'])
    tri = {t: int(row[t]) for t in TYPES}
    dTx = sum(tri[t] * Dt[i] for i, t in enumerate(TYPES)) / sum(tri[t] * At[i] for i, t in enumerate(TYPES))
    ncases += 1
    if res.status != 0:
        bad.append((case, 'LP status %d' % res.status)); continue
    B = -res.fun
    if B < dTx - 1e-9:
        bad.append((case, B, dTx))
    if B < dT - 1e-6:
        badcsv.append((case, B, dT))
    if abs(B - dTx) < 1e-9:
        eq.append(case)
    if case in ('78', '123', '73', '53'):
        print(f"case {case}: coronas {len(corlist)}; LP bound {B:.10f}; delta_T {dTx:.10f} (csv {dT})")
print(f"cases tested {ncases}; candidate count vectors {nvec}; cases with LP bound < delta_T - 1e-9 or failed LP: {len(bad)} {bad}")
print(f"cases with LP bound < csv 'density' column - 1e-6 (6-digit csv rounding): {len(badcsv)} {badcsv}")
print(f"cases where the bound equals delta_T (1e-9): {len(eq)}")
print(f"time {time.time() - t0:.1f}s")
print(f"checked {ncases} cases")
