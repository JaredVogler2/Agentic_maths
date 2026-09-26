#!/usr/bin/env python3
"""P06 R1 task 2: exact defect set D_n and hole set H_n of the plain standard procedure on
right (n,k) Gog trapezoids (default k = 3), with classifications.

  D_n = {X in Gog(n,k) : Y = std(X) not in GOGAm(n,k)}
  H_n = GOGAm(n,k) minus std(Gog(n,k) minus D_n)

Checks: std is injective on Gog minus D_n; |D_n| = |H_n|; (GT => GOGAm) for std images.
Defects are classified by the FIRST failing step t of the sequential scan (BC order: NW-SE
diagonals from the right), the inversion pattern (bits [u=v],[v=w],[w=f] for k = 3) of the new
diagonal, and the violated GT conditions (type A: Z[d+1][t'] > Z[d][t'], type B: Z[d][t'] >
Z[d][t'-1]) with t' relative to t.  Holes are classified by the first (leftmost) step of the
inverse peeling at which the reconstructed partial array stops being a (partial) Gog trapezoid.

Output: JSON summary to stdout (and --out FILE).
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
from stdz import std_Z, std_inverse_Z, inv_bits, is_gt_Z, gt_violations  # noqa: E402


def partial_after_step(Z, n, k, t):
    """Partial triangle (steps <= t) of the sequential standard procedure after step t."""
    P = [list(z) for z in Z]
    for d in range(k):
        cnt = 0
        for s in range(t, d - 1, -1):
            P[d][s] = Z[d][s] - cnt
            up = Z[d + 1][s] if d + 1 < k else n - s
            if s >= d + 1 and Z[d][s] == up:
                cnt += 1
    return P


def first_failure(Z, n, k):
    for t in range(1, n):
        P = partial_after_step(Z, n, k, t)
        v = gt_violations(P, n, k, lambda s: n - t, tmax=t)
        if v:
            return t, inv_bits(Z, n, k, t, n - t), v
    return None


def gog_partial_violations(Z, n, k, tmin):
    """Violations of the Gog conditions (GT, strict rows, top row, fixed part) involving only
    steps >= tmin (the sub-triangle of NW-SE diagonals 1..n-tmin, i.e. the LEFT part).
    Returns list of (kind, d, t)."""
    out = []
    for d in range(k):
        for t in range(max(d + 1, tmin), n):
            lower = Z[d + 1][t] if d + 1 < k else n - t
            if lower > Z[d][t]:
                out.append(("A", d, t))
            if t - 1 >= tmin and Z[d][t] > Z[d][t - 1]:
                out.append(("B", d, t))
            # strict rows: X_{i,j} < X_{i,j+1}: entry (d,t) vs (d-1,t-1)
            if d >= 1 and t - 1 >= tmin and not Z[d][t] < Z[d - 1][t - 1]:
                out.append(("S", d, t))
        if d >= 1 and d >= tmin and Z[d][d] != n - d:  # top row entries
            out.append(("T", d, d))
    if tmin <= 0 and Z[0][0] != n:
        out.append(("T", 0, 0))
    return out


def hole_first_failure(Y, n, k):
    X = std_inverse_Z(Y, n, k)
    for tmin in range(n - 1, -1, -1):
        v = gog_partial_violations(X, n, k, tmin)
        if v:
            t = tmin
            ybits = inv_bits(Y, n, k, t, 1) if t >= 1 else None
            return t, ybits, v, X
    return None


def analyse(n, k=3, keep=False):
    t0 = time.time()
    gogam = core.gogam_set(n, k)
    images = {}
    D = []
    gt_not_gogam = 0
    ff_step_pat = Counter()
    ff_pat = Counter()
    ff_viol = Counter()
    ff_nviol = Counter()
    total = 0
    for d, X in core.iter_gog_gt(n, k):
        total += 1
        Z = core.gt_to_Z(X, k)
        Y = std_Z(Z, n, k)
        key = core.Z_key(Y, n, k)
        gt = is_gt_Z(Y, n, k, lambda t: 1)
        ing = key in gogam
        if gt and not ing:
            gt_not_gogam += 1
        if ing:
            assert key not in images, ("std not injective on non-defects", n, d)
            images[key] = d
        else:
            D.append(Z)
            ff = first_failure(Z, n, k)
            assert ff is not None
            t, bits, viol = ff
            ff_step_pat[(t, bits)] += 1
            ff_pat[bits] += 1
            ff_nviol[len(viol)] += 1
            for (ty, dd, tt) in viol:
                ff_viol[(ty, dd, "new" if tt == t else "old")] += 1
    H = [core.key_to_Z(key, n, k) for key in gogam if key not in images]
    hole_pat = Counter()
    hole_step_pat = Counter()
    hole_viol = Counter()
    for Y in H:
        hf = hole_first_failure(Y, n, k)
        assert hf is not None
        t, ybits, viol, _ = hf
        hole_pat[ybits] += 1
        hole_step_pat[(t, ybits)] += 1
        for (ty, dd, tt) in viol:
            hole_viol[(ty, dd, "at" if tt == t else "right")] += 1
    res = {
        "n": n, "k": k, "count": total, "gogam_count": len(gogam),
        "defects": len(D), "holes": len(H), "defect_rate": round(len(D) / total, 4),
        "std_injective_on_nondefects": True, "GT_but_not_GOGAm": gt_not_gogam,
        "defect_first_fail_pattern": {str(k_): v for k_, v in sorted(ff_pat.items())},
        "defect_first_fail_step_pattern": {f"t={t}:{b}": v for (t, b), v in sorted(ff_step_pat.items())},
        "defect_first_fail_violations": {f"{a}:d{b}:{c}": v for (a, b, c), v in sorted(ff_viol.items())},
        "defect_first_fail_num_violations": dict(sorted(ff_nviol.items())),
        "hole_first_fail_pattern_of_Y": {str(k_): v for k_, v in sorted(hole_pat.items(), key=lambda x: str(x[0]))},
        "hole_first_fail_step_pattern": {f"t={t}:{b}": v for (t, b), v in sorted(hole_step_pat.items(), key=lambda x: (x[0][0], str(x[0][1])))},
        "hole_first_fail_violations": {f"{a}:d{b}:{c}": v for (a, b, c), v in sorted(hole_viol.items())},
        "seconds": round(time.time() - t0, 2),
    }
    assert len(D) == len(H)
    if keep:
        return res, D, H
    return res


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [4, 5, 6, 7]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    out = []
    for n in ns:
        r = analyse(n, k)
        print(json.dumps(r), flush=True)
        out.append(r)
    if "--out" in sys.argv:
        with open(sys.argv[sys.argv.index("--out") + 1], "w") as f:
            json.dump(out, f, indent=1)
