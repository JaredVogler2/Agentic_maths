#!/usr/bin/env python3
"""P06 R1: step-level analysis of a sequential policy.

A sequential policy P defines Phi_m : Gog(m,k) -> arrays for every m; Phi_m(X) is the result of
the LAST step t = m-1 (fixed value f = 1) applied to (T, e), where T = state after steps 1..m-2
(= Phi_{m-1}(X restricted), shifted by +1) and e = the leftmost Gog NW-SE diagonal of X.

At size m (with P a bijection at all sizes < m) we compute
    domain   = [(X, T, e)]                          |domain| = |Gog(m,k)|
    std-out  = std_step(T, e)                        (the plain standard step)
    SD_m     = {(X,T,e) : std-out not in GOGAm(m,k)} (step defects)
    SH_m     = GOGAm(m,k) minus {std-out of non-defects}   (step holes)
The last step of any policy that agrees with the standard step off SD_m must map SD_m onto SH_m.
"""
from __future__ import annotations

import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402


def states_before_last(policy, m, k):
    """Yield (d, Zg, T, e) with T = state before the last step (t = m-1)."""
    for d, X in core.iter_gog_gt(m, k):
        Zg = core.gt_to_Z(X, k)
        S = [[None] * m for _ in range(k)]
        S[0][0] = Zg[0][0]
        for t in range(1, m - 1):
            f = m - t
            e = [Zg[dd][t] if t >= dd else None for dd in range(k)]
            S, _ = policy(S, e, f, t, None)
        t = m - 1
        e = [Zg[dd][t] if t >= dd else None for dd in range(k)]
        yield d, Zg, S, e


def step_sets(policy, m, k, gogam=None):
    if gogam is None:
        gogam = core.gogam_set(m, k)
    nondef = {}
    SD = []
    for d, Zg, T, e in states_before_last(policy, m, k):
        t = m - 1
        b = seq3.bits_of(e, k, t, 1)
        O = seq3.std_apply(T, e, b, k, t)
        key = core.Z_key(O, m, k)
        if key in gogam:
            assert key not in nondef, "std step not injective?!"
            nondef[key] = (d, Zg, T, e)
        else:
            SD.append((d, Zg, T, e))
    SH = [core.key_to_Z(key, m, k) for key in gogam if key not in nondef]
    return SD, SH, nondef


def show(Z, n, k=3, upto=None):
    if upto is None:
        upto = n - 1
    return " | ".join(",".join(str(Z[d][t]) for t in range(d, upto + 1)) for d in range(k))


if __name__ == "__main__":
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    k = 3
    pol = seq3.make_ga_policy({})
    SD, SH, _ = step_sets(pol, m, k)
    print(f"m={m}: |SD|={len(SD)} |SH|={len(SH)}")
    for d, Zg, T, e in SD:
        print("  D: T=", show(T, m, k, m - 2), " e=", e, " bits=", seq3.bits_of(e, k, m - 1, 1))
    for H in SH:
        print("  H:", show(H, m, k))
