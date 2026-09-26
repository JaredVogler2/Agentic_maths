#!/usr/bin/env python3
"""P06 R1: hole-side (inverse) classification of step holes at size m.

For each step hole H (GOGAm(m,3) element not produced by the standard step on non-defects),
apply the inverse of the three natural moves to its last NW-SE diagonal (u', v', w'):
  inv-std : add back the inversion pattern P' of (u', v', w') (the plain standard inverse);
  inv-L0  : H came from L0 iff v' = w' (b := c) -> add back (p0,1,p2), new b := ? (unknown: any b > c
            with a = b ... i.e. (a,b,c) = (u', u', w'), requires u' > v');
  inv-L1  : H came from L1 iff w' = f and v' > f -> add back (p0,p1,1) with (a,b,c) = (u', v', v').
and report, for each inverse, whether the recovered state is (i) GT, (ii) a GOGAm(m-1) element (after
the shift), (iii) in the image of the history policy at size m-1 with a Gog-compatible diagonal.
Output: histogram of failure signatures over the holes not covered by natural repairs.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402
import incremental as inc  # noqa: E402
from gogam3 import violated_ineqs  # noqa: E402

K = 3


def unshift_state(Hold, t):
    """Old part (steps < t) of an output at size t+1 with fixed 1 -> state with fixed 2 (+1)."""
    return [[(x + 1) if x is not None else None for x in z] for z in Hold]


def analyse(m, pol):
    t = m - 1
    f = 1
    gogam = core.gogam_set(m, K)
    # history images at size m-1 (for validity of recovered states): Phi_{m-1}
    prev = {}
    for d, X in core.iter_gog_gt(m - 1, K):
        Zg = core.gt_to_Z(X, K)
        S, _ = seq3.run(Zg, m - 1, K, pol)
        prev[core.Z_key(S, m - 1, K)] = Zg
    nondef = set()
    natural_out = set()
    for d, Zg, T, e in inc._states(pol, m):
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(T, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            nondef.add(core.Z_key(O, m, K))
        else:
            r = inc.natural_repair(T, e, t, f)
            if r is not None and seq3.gt_ok_state(r[0], K, t, f):
                natural_out.add(core.Z_key(r[0], m, K))
    holes = [h for h in gogam if h not in nondef]
    sig = Counter()
    examples = {}
    for h in holes:
        H = core.key_to_Z(h, m, K)
        u, v, w = H[0][t], H[1][t], H[2][t]
        covered = h in natural_out
        res = []
        for name in ("std", "L0", "L1"):
            if name == "std":
                P = [int(u == v), int(v == w), int(w == f)]
                e = [u, v, w]
            elif name == "L0":
                if not (v == w and u > v):
                    res.append((name, "n/a"))
                    continue
                P = [1, 1, int(w == f)]
                e = [u, u, w]
            else:
                if not (w == f and v > f):
                    res.append((name, "n/a"))
                    continue
                P = [int(u == v), 1, 1]
                e = [u, v, v]
            # recovered state (old part + P), as a size-(m-1) GOGAm candidate with fixed 1:
            Sold = [list(z) for z in H]
            for d in range(K):
                for s in range(d, t):
                    Sold[d][s] += P[d]
                Sold[d][t] = None
            # shift down by 1 (fixed 2 -> 1) to compare with Phi_{m-1} images
            Sm1 = [[(x - 1) if x is not None else None for x in z[:m - 1]] for z in Sold]
            if not seq3.gt_ok_state([z + [None] for z in Sm1], K, t - 1, 1):
                res.append((name, "notGT"))
                continue
            key = core.Z_key(Sm1, m - 1, K)
            if key not in prev:
                vi = violated_ineqs(Sm1, m - 1)
                kinds = sorted({x[0] for x in vi})
                res.append((name, "notGOGAm:" + ",".join(kinds)))
                continue
            Zg = prev[key]
            # compatibility of e with the Gog prefix Zg (size m-1, shifted +1 into size m)
            ok = _compatible(Zg, e, m)
            res.append((name, "valid" if ok else "incompatible"))
        s = (("covered" if covered else "LEFTOVER"),) + tuple(f"{a}={b}" for a, b in res)
        sig[s] += 1
        examples.setdefault(s, h)
    return sig, examples


def _compatible(Zg_prev, e, m):
    """Is the diagonal e (at step t = m-1, f = 1) compatible with the Gog prefix Zg_prev
    (size m-1 Gog diagonals, to be shifted +1)?  Checks the Gog conditions between step t and t-1."""
    t = m - 1
    f = 1
    Z = [[None] * m for _ in range(K)]
    for d in range(K):
        for s in range(d, m - 1):
            Z[d][s] = Zg_prev[d][s] + 1
        Z[d][t] = e[d]
    a, b, c = e
    # within the diagonal
    if not (a >= b >= c >= f):
        return False
    # GT with previous step
    if not (a <= Z[0][t - 1] and b <= Z[1][t - 1] and (t < 3 or c <= Z[2][t - 1])):
        return False
    # strict rows: e[d] < Z[d-1][t-1]
    if not (b < Z[0][t - 1] and c < Z[1][t - 1] and (t < 3 or f < Z[2][t - 1])):
        return False
    return True


if __name__ == "__main__":
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    pol = inc.TablePolicy()
    for m in range(3, M):
        inc.synth_size(pol, m, core.gogam_set(m, K))
    sig, ex = analyse(M, pol)
    for s, c in sorted(sig.items(), key=lambda x: -x[1]):
        print(c, s, " e.g.", inc.show(core.key_to_Z(ex[s], M, K), M))
