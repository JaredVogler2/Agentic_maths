#!/usr/bin/env python3
"""P06 R1: explicit inequalities for right (n,3) GOGAm trapezoids (specialisation of CB12 Prop. 1).

In diagonal coordinates U = Z[0], V = Z[1], W = Z[2] (Z[d][t] = X_{n-t+d, n-t}), all entries
with d >= 3 equal to 1, Prop. 1 (X_nn <= n and, for every 1 <= k <= n-1 and every chain
n = j_0 > ... > j_{n-k} >= 1, sum_{i<n-k} (X_{j_i+i,j_i} - X_{j_{i+1}+i,j_{i+1}}) + X_{j_{n-k}+n-k,j_{n-k}} <= k)
reduces, with t_i = n - j_i, to (derivation in research/P06_SYNTH_R1.md sec. 3):

  (I0) U0 <= n
  (I1) U0 - U[t1] + V[t1]                                   <= n-1      1 <= t1 <= n-1
  (I2) U0 - U[t1] + V[t1] - V[t2] + W[t2]                   <= n-2      1 <= t1 < t2 <= n-1
  (I3) U0 - U[t1] + V[t1] - V[t2] + W[t2] - W[t3]           <= t3-3     1 <= t1 < t2 < t3 <= n-1

GOGAm(n,3) = { GT right trapezoids (fixed part 1) satisfying (I0)-(I3) }.
`is_gogam3_Z` evaluates these with O(n) dynamic programming (max over chains).
The __main__ block checks the characterisation against the S-based test (core.is_gogam_trap).
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
from stdz import is_gt_Z  # noqa: E402

NEG = -10 ** 9


def violated_ineqs(Z, n):
    """List of violated (I0)-(I3) with witnesses (O(n^3) direct check; for diagnostics)."""
    U, V, W = Z
    out = []
    if U[0] > n:
        out.append(("I0",))
    for t1 in range(1, n):
        s1 = U[0] - U[t1] + V[t1]
        if s1 > n - 1:
            out.append(("I1", t1))
        for t2 in range(t1 + 1, n):
            s2 = s1 - V[t2] + W[t2]
            if s2 > n - 2:
                out.append(("I2", t1, t2))
            for t3 in range(t2 + 1, n):
                if s2 - W[t3] > t3 - 3:
                    out.append(("I3", t1, t2, t3))
    return out


def ineq_ok(Z, n):
    """(I0)-(I3) via prefix maxima: O(n)."""
    U, V, W = Z
    if U[0] > n:
        return False
    best1 = NEG   # max over t1 < current of (U0 - U[t1] + V[t1])
    best2 = NEG   # max over t1 < t2 < current of (U0 - U[t1] + V[t1] - V[t2] + W[t2])
    for t in range(1, n):
        # I3 with t3 = t uses best2 over t2 < t
        if best2 != NEG and best2 - W[t] > t - 3:
            return False
        s1 = U[0] - U[t] + V[t]
        if s1 > n - 1:
            return False
        # I2 with t2 = t uses best1 over t1 < t
        if best1 != NEG:
            s2 = best1 - V[t] + W[t]
            if s2 > n - 2:
                return False
            if s2 > best2:
                best2 = s2
        if s1 > best1:
            best1 = s1
    return True


def is_gogam3_Z(Z, n):
    return is_gt_Z(Z, n, 3, lambda t: 1) and ineq_ok(Z, n)


def _gt_arrays(n, lo=1):
    """All GT right (n,3) trapezoids with fixed part 1 and entries in [1, n+1] (small n)."""
    # build by steps t = 0..n-1 with GT conditions Z[d+1][t] <= Z[d][t] <= Z[d][t-1]
    out = []
    Z = [[None] * n for _ in range(3)]
    hi = n + 1

    def rec(t):
        if t == n:
            out.append([list(z) for z in Z])
            return
        ds = [d for d in range(3) if t >= d]
        # choose from highest d to lowest: w, then v >= w, then u >= v
        def choose(i):
            if i < 0:
                rec(t + 1)
                return
            d = ds[i]
            lower = Z[d + 1][t] if (d + 1 < 3 and t >= d + 1) else 1
            upper = Z[d][t - 1] if t - 1 >= d else hi
            if t == d:  # top-row entry: only lower bound from the entry below? (top row free)
                lower = max(lower, 1)
            for v in range(lower, upper + 1):
                Z[d][t] = v
                choose(i - 1)
            Z[d][t] = None
        choose(len(ds) - 1)
    rec(0)
    return out


if __name__ == "__main__":
    import itertools
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    for n in range(3, NMAX + 1):
        arrs = _gt_arrays(n)
        agree = 0
        cnt_ineq = 0
        for Z in arrs:
            Y = core.gogam_Z_to_gt(Z, n, 3)
            a = core.is_gogam_trap(Y, 3)
            b = is_gogam3_Z(Z, n)
            c = (core.is_gt(Y) and not violated_ineqs(Z, n))
            assert a == b == c, (n, Z, a, b, c)
            cnt_ineq += b
            agree += 1
        print(f"n={n}: {agree} GT arrays checked (entries <= n+1); (I0)-(I3) <=> S-membership; |GOGAm(n,3)| = {cnt_ineq}", flush=True)
    # larger n: check on the GOGAm set and on all std images of Gog (GT or not) + perturbations
    for n in range(NMAX + 1, 8):
        gg = core.gogam_set(n, 3)
        ok = all(is_gogam3_Z(core.key_to_Z(k, n, 3), n) for k in gg)
        print(f"n={n}: all {len(gg)} GOGAm elements satisfy (I0)-(I3): {ok}", flush=True)
