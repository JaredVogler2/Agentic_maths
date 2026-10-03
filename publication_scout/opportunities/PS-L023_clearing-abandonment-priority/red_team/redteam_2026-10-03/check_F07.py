#!/usr/bin/env python3
"""Red-team checks of F07 (PS-L023): gamma1 = gamma2 edge reductions, edge-B induction, general-rate edge B.
Exact (Fraction). Usage: python3 check_F07.py [NSETS] [NMAX]"""
import random
import sys
from fractions import Fraction as F
from rt_dp import solve_fast

NSETS = int(sys.argv[1]) if len(sys.argv) > 1 else 120
NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 200
NDIRECT = 50
random.seed(7071003)


def rq(hi=30, dhi=12):
    return F(random.randint(1, hi), random.randint(1, dhi))


def Lseq(N, A, AL):
    """L(n; A, AL) for n=0..N via L(n) = n/(n+AL) (L(n-1) + A/(A+n-1))."""
    L = [F(0)]
    for n in range(1, N + 1):
        L.append(F(n) / (n + AL) * (L[-1] + A / (A + n - 1)))
    return L


def M_direct(n, a, b, L):
    """M(n) = L(n) - E[(K'/n) L(K'-1)], K' = survivors among n during a rate-b service (gamma = 1)."""
    cdf = {}
    p = F(1)
    cdf[n] = F(1)
    for j in range(n - 1, -1, -1):
        p *= F(j + 1) / (j + 1 + b)
        cdf[j] = p
    s = F(0)
    for k in range(1, n + 1):
        s += (cdf[k] - cdf[k - 1]) * F(k, n) * L[k - 1]
    return L[n] - s


cnt = dict(setsA=0, edgeA_id=0, edgeA_direct=0, edgeA_rec=0, edgeB_id=0, Qbetween=0, genB_id=0,
           Cholds_sets=0, Cholds_states=0, betweenA=0)
for s in range(NSETS):
    tight = s % 3 == 0
    g = rq()
    mu1, mu2 = rq(), rq()
    a, b = mu1 / g, mu2 / g
    thr = max(b / a, (b + 1) / (a + 1))
    if tight:
        r = thr                         # exactly on the (C) boundary
    elif s % 3 == 1:
        r = thr * F(random.randint(1000, 1100), 1000)
    else:
        r = rq()                        # arbitrary (C may fail)
    w2 = rq()
    w1 = r * w2
    p = (mu1, mu2, g, g, w1, w2)
    RA, DA, CA = solve_fast(p, 1, NMAX)
    RB, DB, CB = solve_fast(p, NMAX, 1)
    # --- edge A identity ---
    LA = Lseq(NMAX, b, a)                      # L(n; mu2, mu1), gamma = 1 units
    U = [F(0), F(0)]
    for n in range(2, NMAX + 1):
        U.append(((n - 1) * U[-1] + b * LA[n - 1]) / (n + b))
    ok_below = True
    for n in range(1, NMAX + 1):
        M = LA[n] - U[n]
        if n <= NDIRECT:
            assert M == M_direct(n, a, b, LA)
            cnt["edgeA_direct"] += 1
        cnt["edgeA_rec"] += 1
        if (b + 1) * M > max(b / a, (b + 1) / (a + 1)) or (b + 1) * M < min(b / a, (b + 1) / (a + 1)):
            raise AssertionError(("edge-A betweenness fails", p, n))
        cnt["betweenA"] += 1
        if ok_below:
            assert DA[(1, n)] == w2 * (r / (b + 1) - M), (p, n)
            cnt["edgeA_id"] += 1
            ok_below = DA[(1, n)] >= 0
    # --- edge B identity and Q betweenness ---
    LB = Lseq(NMAX, a, b)
    ok_below = True
    for n in range(1, NMAX + 1):
        Q = (a + n) * LB[n] / n
        lo, hi = min(a / b, (a + 1) / (b + 1)), max(a / b, (a + 1) / (b + 1))
        assert lo <= Q <= hi
        cnt["Qbetween"] += 1
        if ok_below:
            assert DB[(n, 1)] == w2 * (r * LB[n] - F(n) / (a + n))
            assert DB[(n, 1)] == w2 * F(n) / (a + n) * (r * Q - 1)
            cnt["edgeB_id"] += 1
            ok_below = DB[(n, 1)] >= 0
    # --- (C) holds => both edges non-negative up to NMAX ---
    if r >= thr:
        assert all(DA[(1, n)] >= 0 for n in range(1, NMAX + 1))
        assert all(DB[(n, 1)] >= 0 for n in range(1, NMAX + 1))
        cnt["Cholds_sets"] += 1
        cnt["Cholds_states"] += 2 * NMAX
    cnt["setsA"] += 1

# --- general-rate edge-B identity (item 4 of F07) ---
gen_sets = 0
for s in range(NSETS):
    mu1, mu2, g1, g2, w1, w2 = (rq() for _ in range(6))
    p = (mu1, mu2, g1, g2, w1, w2)
    N = 80
    R, D, C = solve_fast(p, N, 1)
    L1 = Lseq(N, mu1 / g1, mu2 / g1)
    psi = F(1)
    for n in range(1, N + 1):
        psi *= (mu1 + (n - 1) * g1) / (mu1 + (n - 1) * g1 + g2)    # psi(n-1) = prod_{i=0}^{n-1}
        assert D[(n, 1)] == w1 * L1[n] - w2 * (1 - psi), (p, n)
        cnt["genB_id"] += 1
        if D[(n, 1)] < 0:
            break
    gen_sets += 1

for k, v in cnt.items():
    print("%-14s %d" % (k, v))
print("general-rate edge-B parameter sets: %d" % gen_sets)
assert cnt["setsA"] == NSETS and gen_sets == NSETS and cnt["Qbetween"] == NSETS * NMAX
