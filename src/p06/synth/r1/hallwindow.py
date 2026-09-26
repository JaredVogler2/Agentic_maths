#!/usr/bin/env python3
"""P06 R1: Hall-condition test for the broad "window" locality class (step level).

Locality class LOC(w, D): the repaired output O of a step defect (T, e) at step t may differ from
the standard-step output O_std only by
    * a uniform shift delta_d in [-D, D] of the OLD part of each diagonal outside the window
      (positions s < t - w + 1), and
    * arbitrary values inside the window (the last w NW-SE diagonals, positions s >= t - w + 1);
optionally (--cascades) also any output of a CB12 (ivb)-type cascade on V or W applied to such an O.
For a fixed history (the TablePolicy of incremental.py for smaller sizes, or any bijective policy)
we build the bipartite graph  step defects -> step holes  reachable within LOC(w, D) and compute a
maximum matching.  If max matching < |defects| (Hall deficiency > 0) then NO step rule in LOC(w,D)
(feature-consistent or not) makes the last step at this size a bijection for this history.

This is a statement about the given history only (the history itself is one of many possible).
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402
import incremental as inc  # noqa: E402

K = 3


def prefix_signature(Z, t, w):
    """For each diagonal d: tuple of prefix entries (s = d .. t-w) minus the first one, and the
    first one (offset).  Returns (shape_signature, offsets)."""
    sig = []
    offs = []
    for d in range(K):
        pre = [Z[d][s] for s in range(d, t - w + 1)]
        if pre:
            offs.append(pre[0])
            sig.append(tuple(x - pre[0] for x in pre))
        else:
            offs.append(None)
            sig.append(())
    return tuple(sig), tuple(offs)


def hall_test(pol, m, w, D, verbose=False):
    from ortools.graph.python import max_flow
    t = m - 1
    f = 1
    gogam = core.gogam_set(m, K)
    nondef = set()
    defects = []
    for d, Zg, T, e in inc._states(pol, m):
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(T, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            nondef.add(core.Z_key(O, m, K))
        else:
            defects.append((Zg, T, e, O))
    holes = [h for h in gogam if h not in nondef]
    assert len(holes) == len(defects)
    # index holes by prefix signature
    idx = defaultdict(list)
    for hi, h in enumerate(holes):
        Z = core.key_to_Z(h, m, K)
        sig, offs = prefix_signature(Z, t, w)
        idx[sig].append((hi, offs))
    edges = []
    for di, (Zg, T, e, O) in enumerate(defects):
        sig, offs = prefix_signature(O, t, w)
        for hi, hoffs in idx.get(sig, []):
            ok = True
            for d in range(K):
                if offs[d] is None:
                    continue
                if abs(hoffs[d] - offs[d]) > D:
                    ok = False
                    break
            if ok:
                edges.append((di, hi))
    nd, nh = len(defects), len(holes)
    mf = max_flow.SimpleMaxFlow()
    S_, T_ = nd + nh, nd + nh + 1
    for i in range(nd):
        mf.add_arc_with_capacity(S_, i, 1)
    for (i, h) in edges:
        mf.add_arc_with_capacity(i, nd + h, 1)
    for h in range(nh):
        mf.add_arc_with_capacity(nd + h, T_, 1)
    mf.solve(S_, T_)
    deg0 = nd - len({i for i, h in edges})
    return {"m": m, "w": w, "D": D, "defects": nd, "edges": len(edges), "defects_with_no_edge": deg0,
            "max_matching": mf.optimal_flow(), "hall_deficiency": nd - mf.optimal_flow()}


if __name__ == "__main__":
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    # history: incremental TablePolicy (natural repairs + min-cost leftover tables) for sizes < M
    pol = inc.TablePolicy()
    for m in range(3, M):
        gogam = core.gogam_set(m, K)
        inc.synth_size(pol, m, gogam)
    res = []
    for w in (1, 2, 3, 4):
        for D in (0, 1, 2, 3):
            t0 = time.time()
            r = hall_test(pol, M, w, D)
            r["seconds"] = round(time.time() - t0, 1)
            print(json.dumps(r), flush=True)
            res.append(r)
    if "--out" in sys.argv:
        with open(sys.argv[sys.argv.index("--out") + 1], "w") as fh:
            json.dump(res, fh, indent=1)
