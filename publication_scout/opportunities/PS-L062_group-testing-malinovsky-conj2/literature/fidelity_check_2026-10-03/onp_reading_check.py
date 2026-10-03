#!/usr/bin/env python3
"""Statement-fidelity side check for PS-L062 (written 2026-10-03, independent of work/ code).

Question: Malinovsky 2020 computes the comparison column "EN e(T)" of Table 1 with the Kurtz-Sidi (1988)
ORDER-PRESERVING optimal nested procedure (ONP) for each fixed order. One possible (non-literal) reading of
Conjecture 2 is therefore  min_sigma GPTA(sigma) == min_sigma ONP(sigma).  This script computes min_sigma ONP(sigma)
for the F01 instance so the memo can say whether the counterexample also answers that reading.

ONP for a fixed order u_1..u_n (Kurtz-Sidi class, as described in Malinovsky 2020 p.9 and M-S 2025 Def. 1):
remaining unclassified units are always a suffix u_i..u_n; a contaminated set, if any, is a prefix u_i..u_{i+m-1};
tests are prefixes: a proper prefix of the contaminated set, or (no contaminated set) a prefix of the binomial
suffix. Result 1: on a positive test of a proper prefix y of a contaminated prefix m, units i+y..i+m-1 rejoin the
binomial set (order kept). State (i, m), m = 0 means no contaminated set.

GPTA (Malinovsky 2020 Def. 1, v1/v2 wording: "the other item j2 together with the remaining set forms a new
testing order I_j2, I_3, ..., I_N"): returned unit at the front.

Exact rational arithmetic throughout (fractions.Fraction).
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
import sys

def onp_value(p):
    """Optimal order-preserving nested procedure (Kurtz-Sidi) expected #tests for fixed order p (tuple)."""
    n = len(p); q = [1 - x for x in p]
    def Q(i, x):  # prob that u_i..u_{i+x-1} all good (0-based i)
        r = F(1)
        for k in range(i, i + x): r *= q[k]
        return r
    @lru_cache(maxsize=None)
    def G(i):  # no contaminated set, units i..n-1 binomial
        if i >= n: return F(0)
        if i == n - 1: return F(1)
        best = None
        for x in range(1, n - i + 1):
            qx = Q(i, x)
            v = 1 + qx * G(i + x) + (1 - qx) * H(i, x)
            if best is None or v < best: best = v
        return best
    @lru_cache(maxsize=None)
    def H(i, m):  # prefix u_i..u_{i+m-1} known contaminated, rest binomial
        if m == 1: return G(i + 1)
        best = None
        qm = Q(i, m)
        for y in range(1, m):
            qy = Q(i, y)
            ppos = (1 - qy) / (1 - qm)
            v = 1 + ppos * H(i, y) + (1 - ppos) * H(i + y, m - y)
            if best is None or v < best: best = v
        return best
    return G(0)

def onp_singleton_free(p):
    """MUTANT (negative control): ONP forbidden to test single units from the binomial set (x >= 2 unless 1 left)."""
    n = len(p); q = [1 - x for x in p]
    def Q(i, x):
        r = F(1)
        for k in range(i, i + x): r *= q[k]
        return r
    @lru_cache(maxsize=None)
    def G(i):
        if i >= n: return F(0)
        if i == n - 1: return F(1)
        return min(1 + Q(i, x) * G(i + x) + (1 - Q(i, x)) * H(i, x) for x in range(2, n - i + 1))
    @lru_cache(maxsize=None)
    def H(i, m):
        if m == 1: return G(i + 1)
        qm = Q(i, m)
        return min(1 + (1 - Q(i, y)) / (1 - qm) * H(i, y) + (1 - (1 - Q(i, y)) / (1 - qm)) * H(i + y, m - y)
                   for y in range(1, m))
    return G(0)

@lru_cache(maxsize=None)
def gpta_value(seq):
    """GPTA on remaining order seq (tuple of p's), returned unit to the front."""
    if len(seq) == 0: return F(0)
    if len(seq) == 1: return F(1)
    a, b, rest = seq[0], seq[1], seq[2:]
    qa, qb = 1 - a, 1 - b
    # test the unit with larger q (smaller p); ties: exchangeable
    t, o = (a, b) if a <= b else (b, a)
    qt = 1 - t
    # outcomes: pair negative (qa qb): 1 test; pair positive & tested good: 2 tests, both classified;
    # tested defective (prob 1-qt): 2 tests, other returned to front
    return (qa * qb * (1 + gpta_value(rest))
            + (qt - qa * qb) * (2 + gpta_value(rest))
            + (1 - qt) * (2 + gpta_value((o,) + rest)))

def distinct_orders(ps):
    return sorted(set(permutations(ps)))

checks = 0
def check(cond, msg):
    global checks
    checks += 1
    if not cond:
        print("FAIL:", msg); sys.exit(1)

# ---- Positive control: Malinovsky 2020 v3 Table 1 (q-orders), EP (GPTA) and ENe (Kurtz-Sidi ONP), 4 decimals
T1 = [((0.68,0.65,0.62,0.62),3.8576,3.8576),((0.68,0.62,0.65,0.62),3.8449,3.8454),((0.68,0.62,0.62,0.65),3.8545,3.8754),
      ((0.65,0.68,0.62,0.62),3.8576,3.8691),((0.65,0.62,0.68,0.62),3.8449,3.8454),((0.65,0.62,0.62,0.68),3.8659,3.9054),
      ((0.62,0.65,0.68,0.62),3.8449,3.8655),((0.62,0.65,0.62,0.68),3.8659,3.9255),((0.62,0.68,0.65,0.62),3.8449,3.8610),
      ((0.62,0.68,0.62,0.65),3.8545,3.8910),((0.62,0.62,0.68,0.65),3.8749,3.8736),((0.62,0.62,0.65,0.68),3.8863,3.9036)]
nmatch_ep = nmatch_ne = 0
nmut_match = 0
for qs, ep, ne in T1:
    p = tuple(1 - F(str(x)) for x in qs)
    g, o = gpta_value(p), onp_value(p)
    nmatch_ep += abs(float(g) - ep) < 5.1e-5
    nmatch_ne += abs(float(o) - ne) < 5.1e-5
    nmut_match += abs(float(onp_singleton_free(p)) - ne) < 5.1e-5
    print(f"  Table1 order q={qs}: GPTA={float(g):.4f} (paper {ep})  ONP={float(o):.4f} (paper {ne})")
print(f"Table 1 reproduction: GPTA {nmatch_ep}/12, ONP(Kurtz-Sidi) {nmatch_ne}/12")
check(nmatch_ep == 12 and nmatch_ne == 12, "Table 1 not reproduced")
print(f"Negative control (mutant ONP without singleton tests) matches ENe column in {nmut_match}/12 rows (must be < 12)")
check(nmut_match < 12, "mutant ONP indistinguishable from ONP on Table 1")

# ---- Control: homogeneous p in R-range, ONP(any order) == GPTA == Yao-Hwang pairwise
nh = 0
for p0 in (F(3,10), F(1,3), F(3,8), F(19,50)):
    for n in range(2, 10):
        p = (p0,) * n
        check(onp_value(p) == gpta_value(p), f"homogeneous mismatch p={p0} n={n}"); nh += 1
print(f"Homogeneous controls ONP == GPTA: {nh}/{nh}")

# ---- Negative control: out of range p = 1/10, N = 6: GPTA* must be strictly worse than ONP*
p = (F(1,10),) * 6
check(onp_value(p) < gpta_value(p), "out-of-range control not detected")
print(f"Out-of-range control p=1/10,N=6: ONP={float(onp_value(p)):.4f} < GPTA={float(gpta_value(p)):.4f} (detected)")

# ---- Main: F01 instance
ps = (F(3,10),)*4 + (F(3,8),)*3
orders = distinct_orders(ps)
gstar = min(gpta_value(o) for o in orders)
onp_vals = {o: onp_value(o) for o in orders}
ostar = min(onp_vals.values())
argo = [o for o in orders if onp_vals[o] == ostar]
OPT = F(33126821, 5120000)       # F01 claimed nested optimum (Sobel-Groll class)
GSTAR_CLAIM = F(33135893, 5120000)
print(f"F01 instance p=(3/10 x4, 3/8 x3): distinct value-orders checked: {len(orders)} (covers all 5040 labelled orders)")
print(f"  GPTA*  = {gstar} = {float(gstar):.10f}  (F01 claim {GSTAR_CLAIM}: {'match' if gstar == GSTAR_CLAIM else 'MISMATCH'})")
print(f"  ONP*   = min over orders of Kurtz-Sidi order-preserving optimum = {ostar} = {float(ostar):.10f}")
print(f"  argmin orders (as p): {[tuple(str(x) for x in o) for o in argo]}")
print(f"  OPT_nested (F01 claim, Sobel-Groll class) = {OPT} = {float(OPT):.10f}")
print(f"  GPTA* - ONP* = {gstar - ostar} = {float(gstar - ostar):.3e}")
print(f"  ONP* - OPT   = {ostar - OPT} = {float(ostar - OPT):.3e}")
check(gstar == GSTAR_CLAIM, "GPTA* differs from F01 claim")
check(ostar >= OPT, "ONP* below claimed nested optimum (would contradict OPT being optimal)")
if gstar > ostar:
    print("RESULT: GPTA* > ONP*: the instance violates Conjecture 2 ALSO under the order-preserving-comparator reading.")
elif gstar == ostar:
    print("RESULT: GPTA* == ONP*: under the order-preserving-comparator reading this instance is NOT a counterexample.")
else:
    print("RESULT: GPTA* < ONP*: under the order-preserving-comparator reading this instance is NOT a counterexample.")
print(f"Total assertions passed: {checks}")
