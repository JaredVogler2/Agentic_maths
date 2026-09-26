#!/usr/bin/env python3
"""P06 R1 task 4: defect rates of variant frames/orders for the standard procedure (k = 3).

  V1  right Gog trapezoid X            -> std(X)            in GOGAm(n,3)?   (baseline; then S)
  V2  S before:  X -> S(X) -> std -> Y  in GOGAm(n,3)?     (i.e. S o std o S)
  V3  left frame: canonical d as a BC LEFT trapezoid, completed (min completion, BC Prop 2.5),
      -> std -> Y in GOGAm(n,3)?  (and: Y restricted to the 3 LEFT diagonals equals a left GOGAm?)
  V4  co-standard on the right trapezoid: rho o std o rho applied to the completed triangle
  V5  transpose first (ASM transpose tau preserves Gog(n,3)): identical image multiset as V1.
For each variant: #objects landing in GOGAm(n,3) and injectivity on those.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402


def rho_tri(X):
    n = len(X)
    return tuple(tuple(n + 1 - X[i][i - j] for j in range(i + 1)) for i in range(n))


def gogam_trap_key(Y, k):
    """Return Z_key if Y is a GOGAm(n,k) right trapezoid (via S), else None."""
    if not core.is_gt(Y):
        return None
    if core.is_gogam_trap(Y, k):
        return core.Z_key(core.gt_to_Z(Y, k), len(Y), k)
    return None


def left_completed(d, n, k):
    # canonical Gog trapezoid = first k columns of a monotone triangle = BC left trapezoid;
    # complete by the MIN completion (gm.gog_min_completion) then GT coordinates X_{i,j} = a_{n+1-i, j}
    a = core.gm.gog_min_completion(d, n, k)
    return tuple(tuple(a[n - i]) for i in range(1, n + 1))


def run(n, k=3):
    res = {}
    for name in ("V1", "V2", "V3", "V4"):
        ok = 0
        seen = set()
        inj = True
        for d, X in core.iter_gog_gt(n, k):
            if name == "V1":
                Y = core.std_proc(X)
            elif name == "V2":
                Y = core.std_proc(core.schutz(X))
            elif name == "V3":
                Y = core.std_proc(left_completed(d, n, k))
            else:
                Y = rho_tri(core.std_proc(rho_tri(X)))
            key = gogam_trap_key(Y, k)
            if key is not None:
                ok += 1
                if key in seen:
                    inj = False
                seen.add(key)
        res[name] = (ok, inj)
    return res


if __name__ == "__main__":
    import json
    for n in range(4, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 8):
        r = run(n)
        tot = core.gm.count_gog_dp(n, 3)
        print(json.dumps({"n": n, "total": tot, **{k_: {"in_GOGAm": v[0], "rate": round(v[0] / tot, 4), "injective_there": v[1]} for k_, v in r.items()}}), flush=True)
