#!/usr/bin/env python3
"""P06 R1: for EVERY realisable m = 5 behaviour of the 1440-action library (rulesearch_tree),
compute the maximum matching of the m = 6 bipartite graph  step defects -> step holes  reachable by
ANY library action (no feature consistency required).  Writes results/P06/synth/r1/library_hall_m6.json."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import rulesearch as rs  # noqa: E402
import rulesearch_tree as rt  # noqa: E402

K = 3


def deficiency(pol, m=6):
    from ortools.graph.python import max_flow
    t = m - 1
    f = 1
    defects, holes = rs.step_problem(pol, m)
    hl = sorted(holes)
    hidx = {h: i for i, h in enumerate(hl)}
    nd = len(defects)
    mf = max_flow.SimpleMaxFlow()
    S_, T_ = nd + len(hl), nd + len(hl) + 1
    for i in range(nd):
        mf.add_arc_with_capacity(S_, i, 1)
    for j in range(len(hl)):
        mf.add_arc_with_capacity(nd + j, T_, 1)
    for i, (Zg, S, e) in enumerate(defects):
        seen = set()
        for act in rs.ACTIONS:
            O = rs.apply_action(S, e, t, f, act)
            if O is None:
                continue
            j = hidx.get(core.Z_key(O, m, K))
            if j is not None and j not in seen:
                seen.add(j)
                mf.add_arc_with_capacity(i, nd + j, 1)
    mf.solve(S_, T_)
    return nd, mf.optimal_flow()


if __name__ == "__main__":
    pol4 = rt.FrozenPolicy()
    beh4, al4, _ = next(rt.enumerate_behaviours(pol4, {}, 4, max_sol=1))
    pol = rt.FrozenPolicy()
    pol.beh.update(beh4)
    behs = list(rt.enumerate_behaviours(pol, al4, 5, max_sol=100000))
    out = {"m5_behaviours": len(behs), "per_behaviour": []}
    for bi, (beh, al5, cy) in enumerate(behs):
        t0 = time.time()
        p2 = rt.FrozenPolicy()
        p2.beh = dict(pol.beh)
        p2.beh.update(beh)
        nd, mm = deficiency(p2)
        row = {"behaviour": bi, "m6_defects": nd, "max_matching": mm, "hall_deficiency": nd - mm,
               "seconds": round(time.time() - t0, 1)}
        print(json.dumps(row), flush=True)
        out["per_behaviour"].append(row)
    out["min_deficiency"] = min(r["hall_deficiency"] for r in out["per_behaviour"])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, "..", "..", "..", "..", "results", "P06", "synth", "r1", "library_hall_m6.json"), "w"), indent=1)
    print("min deficiency over all m=5 behaviours:", out["min_deficiency"])
