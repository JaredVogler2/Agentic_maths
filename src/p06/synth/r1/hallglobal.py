#!/usr/bin/env python3
"""P06 R1: Hall test for the GLOBAL repair model with a sliding window (history-free).

Model: Phi(X) = std(X) for X not in D_n (global standard procedure), and Phi restricted to D_n is a
bijection onto H_n.  Locality class GLOC(w, D): Phi(X) = H may differ from Y = std(X) only by
    H[d][s] - Y[d][s] = delta_d^-  for s <  p        (uniform shift before the window)
    H[d][s] - Y[d][s] = delta_d^+  for s >= p + w    (uniform shift after the window)
    arbitrary                        for p <= s < p+w
for some window start p (0 <= p <= n-w) and |delta| <= D.  We compute the maximum matching of the
bipartite graph D_n -> H_n given by GLOC(w, D); a Hall deficiency > 0 excludes every repair in the
class, for that n (no dependence on scan order or on choices at smaller n).
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
from defects import analyse  # noqa: E402

K = 3


def split_sig(Z, n, p, w):
    """Signature for window [p, p+w): per diagonal, normalized prefix and suffix + offsets."""
    sig = []
    offs = []
    for d in range(K):
        pre = [Z[d][s] for s in range(d, min(p, n))]
        suf = [Z[d][s] for s in range(max(p + w, d), n)]
        if pre:
            sig.append(tuple(x - pre[0] for x in pre))
            offs.append(pre[0])
        else:
            sig.append(())
            offs.append(None)
        if suf:
            sig.append(tuple(x - suf[0] for x in suf))
            offs.append(suf[0])
        else:
            sig.append(())
            offs.append(None)
    return tuple(sig), tuple(offs)


SUFFIX_FIXED = "--suffix-fixed" in sys.argv


def hall(n, w, D, Dset=None, Hset=None):
    from ortools.graph.python import max_flow
    if Dset is None:
        _, Dz, Hz = analyse(n, K, keep=True)
    else:
        Dz, Hz = Dset, Hset
    from stdz import std_Z
    Ys = [std_Z(Z, n, K) for Z in Dz]
    nd = len(Dz)
    mf = max_flow.SimpleMaxFlow()
    S_, T_ = 2 * nd, 2 * nd + 1
    for i in range(nd):
        mf.add_arc_with_capacity(S_, i, 1)
        mf.add_arc_with_capacity(nd + i, T_, 1)
    has_edge = [False] * nd
    narcs = 0
    for p in range(0, n - w + 1):
        idx = defaultdict(list)
        for hi, H in enumerate(Hz):
            sig, offs = split_sig(H, n, p, w)
            idx[sig].append((hi, offs))
        for di, Y in enumerate(Ys):
            sig, offs = split_sig(Y, n, p, w)
            for hi, hoffs in idx.get(sig, []):
                ok = True
                for j in range(len(offs)):
                    if offs[j] is None:
                        continue
                    lim = 0 if (SUFFIX_FIXED and j % 2 == 1) else D
                    if abs(hoffs[j] - offs[j]) > lim:
                        ok = False
                        break
                if ok:
                    mf.add_arc_with_capacity(di, nd + hi, 1)   # parallel duplicates are harmless
                    has_edge[di] = True
                    narcs += 1
        del idx
    mf.solve(S_, T_)
    edges_count = narcs
    return {"n": n, "w": w, "D": D, "suffix_fixed": SUFFIX_FIXED, "defects": nd, "arcs_with_multiplicity": edges_count,
            "defects_without_edge": nd - sum(has_edge),
            "max_matching": mf.optimal_flow(), "hall_deficiency": nd - mf.optimal_flow()}


if __name__ == "__main__":
    ns = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "5,6,7").split(",")]
    ws = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1,2,3").split(",")]
    D = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    out = []
    for n in ns:
        _, Dz, Hz = analyse(n, K, keep=True)
        for w in ws:
            t0 = time.time()
            r = hall(n, w, D, Dz, Hz)
            r["seconds"] = round(time.time() - t0, 1)
            print(json.dumps(r), flush=True)
            out.append(r)
    if "--out" in sys.argv:
        with open(sys.argv[sys.argv.index("--out") + 1], "w") as fh:
            json.dump(out, fh, indent=1)
