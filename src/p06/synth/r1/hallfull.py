#!/usr/bin/env python3
"""P06 R1: model-free locality test.  Is there ANY bijection Phi: Gog(n,3) -> GOGAm(n,3) such that
every Phi(X) lies in GLOC_sf(w, D) of Y = std(X), i.e. Phi(X)[d][s] - Y[d][s] = delta_d (|delta_d| <= D)
for s < p, arbitrary for p <= s < p+w, and 0 for s >= p+w, for some window start p?
(Non-defects may move too.)  Computed as a maximum bipartite matching Gog -> GOGAm."""
import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
from stdz import std_Z  # noqa: E402

K = 3


def sig(Z, n, p, w):
    s_, o_ = [], []
    for d in range(K):
        pre = [Z[d][s] for s in range(d, min(p, n))]
        suf = tuple(Z[d][s] for s in range(max(p + w, d), n))
        s_.append(tuple(x - pre[0] for x in pre) if pre else ())
        s_.append(suf)
        o_.append(pre[0] if pre else None)
    return tuple(s_), tuple(o_)


def run(n, w, D):
    from ortools.graph.python import max_flow
    G = [core.key_to_Z(k, n, K) for k in sorted(core.gogam_set(n, K))]
    Ys = [std_Z(core.gt_to_Z(X, K), n, K) for d, X in core.iter_gog_gt(n, K)]
    N = len(G)
    mf = max_flow.SimpleMaxFlow()
    S_, T_ = 2 * N, 2 * N + 1
    for i in range(N):
        mf.add_arc_with_capacity(S_, i, 1)
        mf.add_arc_with_capacity(N + i, T_, 1)
    nedges = 0
    seen = set()
    for p in range(0, n - w + 1):
        idx = defaultdict(list)
        for j, H in enumerate(G):
            s_, o_ = sig(H, n, p, w)
            idx[s_].append((j, o_))
        for i, Y in enumerate(Ys):
            s_, o_ = sig(Y, n, p, w)
            for j, oh in idx.get(s_, []):
                if all(o_[d] is None or abs(oh[d] - o_[d]) <= D for d in range(K)):
                    if (i, j) not in seen:
                        seen.add((i, j))
                        mf.add_arc_with_capacity(i, N + j, 1)
                        nedges += 1
        del idx
    mf.solve(S_, T_)
    return {"n": n, "w": w, "D": D, "objects": N, "edges": nedges, "max_matching": mf.optimal_flow(),
            "hall_deficiency": N - mf.optimal_flow()}


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1].split(",")]
    ws = [int(x) for x in sys.argv[2].split(",")]
    D = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    out = []
    for n in ns:
        for w in ws:
            t0 = time.time()
            r = run(n, w, D)
            r["seconds"] = round(time.time() - t0, 1)
            print(json.dumps(r), flush=True)
            out.append(r)
    if "--out" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)
