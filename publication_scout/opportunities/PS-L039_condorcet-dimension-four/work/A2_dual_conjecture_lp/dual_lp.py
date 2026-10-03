#!/usr/bin/env python3
"""Simplified dual LP of Zilberstein-Berker-Li-Martins (arXiv:2604.19851v1, Sec. 5.3, eqs. (14)-(15),
Conjecture 5.2 version with c ranging over C \\ W):

    u*_k(m) = min u  s.t.  gamma >= 0 on pairs (W, c), |W| = k, c not in W, sum gamma = 1,
                           for every ranking s:  sum_{(W,c): c >_s W} gamma_{W,c} <= u.

Claim checked here: u*_k(m) = 1/(k+1) exactly for every m >= k+1, by two exact certificates:
  (upper) gamma uniform on the k+1 pairs (T\\{c}, c) of one (k+1)-set T: every ranking covers exactly one
          pair (the pair whose challenger is the top element of T within s)  => u <= 1/(k+1);
  (lower) LP dual: x uniform over all m! rankings: every pair (W,c) is covered by exactly m!/(k+1)
          rankings, so any gamma has average coverage 1/(k+1)        => u >= 1/(k+1).
Both are verified with exact integer arithmetic for small m, k, and HiGHS's floating LP optimum is printed
for comparison. Also checked: with the literal eq. (14) (c ranging over all of C, including c in W)
the optimum is 0, because a pair (W, c) with c in W is never covered.
"""
from itertools import combinations, permutations
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog


def covered(rank_pos, W, c):
    return all(rank_pos[c] < rank_pos[w] for w in W)


def check(m, k, run_lp=True):
    perms = list(permutations(range(m)))
    pos = [{c: i for i, c in enumerate(p)} for p in perms]
    pairs = [(W, c) for W in combinations(range(m), k) for c in range(m) if c not in W]
    # upper certificate
    T = tuple(range(k + 1))
    cert = [(tuple(x for x in T if x != c), c) for c in T]
    worst = max(sum(1 for (W, c) in cert if covered(ps, W, c)) for ps in pos)
    best = min(sum(1 for (W, c) in cert if covered(ps, W, c)) for ps in pos)
    assert worst == 1 and best == 1          # each ranking covers exactly one certificate pair
    upper = Fraction(worst, k + 1)
    # lower certificate: every pair covered by exactly m!/(k+1) rankings
    counts = {sum(1 for ps in pos if covered(ps, W, c)) for (W, c) in pairs}
    assert len(counts) == 1
    lower = Fraction(counts.pop(), len(perms))
    assert upper == lower == Fraction(1, k + 1)
    lpval = None
    if run_lp:
        A = np.array([[1.0 if covered(ps, W, c) else 0.0 for (W, c) in pairs] for ps in pos])
        nP = len(pairs)
        # vars: gamma (nP), u ; minimize u
        cobj = np.zeros(nP + 1); cobj[-1] = 1
        A_ub = np.hstack([A, -np.ones((A.shape[0], 1))])
        b_ub = np.zeros(A.shape[0])
        A_eq = np.zeros((1, nP + 1)); A_eq[0, :nP] = 1
        res = linprog(cobj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=[1], bounds=[(0, None)] * nP + [(None, None)],
                      method="highs")
        lpval = res.fun
    return upper, lpval, len(perms), len(pairs)


if __name__ == "__main__":
    print("m k  exact_u*  HiGHS_float  2/k   #rankings #pairs")
    for m in range(3, 7):
        for k in range(1, m):
            u, lp, nr, npairs = check(m, k, run_lp=(m <= 6))
            print(f"{m} {k}  {str(u):7s}  {lp:.6f}    {str(Fraction(2, k)):4s}  {nr:6d} {npairs:6d}")
    # literal eq. (14): pairs (W,c) with c in W are allowed -> u* = 0
    m, k = 4, 2
    perms = list(permutations(range(m)))
    W, c = (0, 1), 0
    assert all(not covered({x: i for i, x in enumerate(p)}, W, c) for p in perms)
    print("literal (14) with c in W: pair ((0,1),0) is covered by 0 rankings -> u* = 0")
    # m = 7 exact certificates only (no LP)
    for k in range(1, 7):
        u, _, nr, npairs = check(7, k, run_lp=False)
        print(f"7 {k}  {u}  (exact certificates only, {nr} rankings, {npairs} pairs)")
    print("ALL EXACT CERTIFICATES VERIFIED: u*_k(m) = 1/(k+1)")
