#!/usr/bin/env python3
"""P06 R1: regenerate the cheap result files in results/P06/synth/r1/ (n <= 7 unless stated).

  uimbalance.json   distribution tests (standard-procedure output statistic vs GOGAm statistic),
                    total-variation distances, and the min-cost U'-class transport (move shapes)
  ga_eval.json      the verbatim CB12 generalisation family GA (seq3.make_ga_policy) on n = 4..7
  gb_eval.json      hand-derived policies GB with R* / R*** / R4 on n = 4..7
  variants.json     defect rates of the variant frames (variants.py)
  gogam3_check.json explicit (n,3) GOGAm inequalities vs S-membership
Run:  nice -n 5 python3 src/p06/synth/r1/make_results.py
"""
import json
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402
import gb  # noqa: E402
import variants  # noqa: E402
import gogam3  # noqa: E402
from stdz import std_Z  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "results", "P06", "synth", "r1"))
K = 3


def tv(g, h):
    return sum(abs(g[u] - h[u]) for u in set(g) | set(h)) // 2


def uimbalance(nmax=7):
    from ortools.graph.python import min_cost_flow
    stats = {
        "U'": lambda Y, n: tuple(Y[0]),
        "V'": lambda Y, n: tuple(Y[1][1:]),
        "W'": lambda Y, n: tuple(Y[2][2:]),
        "(U',V')": lambda Y, n: (tuple(Y[0]), tuple(Y[1][1:])),
        "(V',W')": lambda Y, n: (tuple(Y[1][1:]), tuple(Y[2][2:])),
        "(U',W')": lambda Y, n: (tuple(Y[0]), tuple(Y[2][2:])),
        "X11": lambda Y, n: Y[0][n - 1],
        "top row": lambda Y, n: (Y[0][0], Y[1][1], Y[2][2]),
        "row sums": lambda Y, n: tuple(sum(r) for r in core.gogam_Z_to_gt(Y, n, 3)),
        "total": lambda Y, n: sum(Y[d][t] for d in range(3) for t in range(d, n)),
    }
    res = []
    for n in range(4, nmax + 1):
        g = {s: Counter() for s in stats}
        h = {s: Counter() for s in stats}
        for d, X in core.iter_gog_gt(n, K):
            Y = std_Z(core.gt_to_Z(X, K), n, K)
            for s, f in stats.items():
                g[s][f(Y, n)] += 1
        for key in core.gogam_set(n, K):
            Z = core.key_to_Z(key, n, K)
            for s, f in stats.items():
                h[s][f(Z, n)] += 1
        sumU_g = sum(sum(u) * c for u, c in g["U'"].items())
        sumU_h = sum(sum(u) * c for u, c in h["U'"].items())
        row_sum = {"sum_U_entries_std": sumU_g, "sum_U_entries_gogam": sumU_h, "net_U_increase_needed": sumU_h - sumU_g}
        row = {"n": n, "count": sum(g["X11"].values()), **row_sum,
               "TV": {s: tv(g[s], h[s]) for s in stats},
               "classes": {s: len(set(g[s]) | set(h[s])) for s in stats}}
        # transport of U'-classes (min total L1 cost) and histogram of move shapes
        gu, hu = g["U'"], h["U'"]
        src = {u: gu[u] - hu[u] for u in gu if gu[u] > hu[u]}
        dst = {u: hu[u] - gu[u] for u in hu if hu[u] > gu[u]}
        moves = Counter()
        if src:
            S, D = list(src), list(dst)
            mcf = min_cost_flow.SimpleMinCostFlow()
            for i, u in enumerate(S):
                for j, v in enumerate(D):
                    mcf.add_arc_with_capacity_and_unit_cost(i, len(S) + j, 10 ** 6, sum(abs(a - b) for a, b in zip(u, v)))
            for i, u in enumerate(S):
                mcf.set_node_supply(i, src[u])
            for j, v in enumerate(D):
                mcf.set_node_supply(len(S) + j, -dst[v])
            assert mcf.solve() == mcf.OPTIMAL
            for a in range(mcf.num_arcs()):
                if mcf.flow(a) > 0:
                    u = S[mcf.tail(a)]
                    v = D[mcf.head(a) - len(S)]
                    moves[str(tuple(b - x for x, b in zip(u, v)))] += mcf.flow(a)
            row["U_transport_min_L1_cost"] = mcf.optimal_cost()
        row["U_move_shapes"] = dict(moves.most_common(15))
        row["U_moves_all_nonnegative"] = all(min(eval(k)) >= 0 for k in moves)
        res.append(row)
        print("uimbalance", json.dumps({"n": n, "TV": row["TV"]}), flush=True)
    return res


def ga_eval(nmax=7):
    out = []
    for n in range(4, nmax + 1):
        r, _ = seq3.evaluate(seq3.make_ga_policy({}), n, K)
        out.append(r)
        print("GA", n, r["bijection"], r["collisions"], flush=True)
    return out


def gb_eval(nmax=7):
    out = []
    for mode in ("R*", "sigma", "R4"):
        for n in range(4, nmax + 1):
            flags = {"mode": {"R*": "fixed2", "sigma": "sigma", "R4": "R4"}[mode]}
            r = gb.evaluate(gb.make_gb(flags), n)
            r["mode"] = mode
            out.append(r)
            print("GB", mode, n, r["bijection"], r["distinct_valid"], r["total"], flush=True)
    return out


def variants_eval(nmax=7):
    out = []
    for n in range(4, nmax + 1):
        r = variants.run(n)
        tot = core.gm.count_gog_dp(n, 3)
        out.append({"n": n, "total": tot, **{k: {"in_GOGAm": v[0], "rate": round(v[0] / tot, 4),
                                                   "injective_there": v[1]} for k, v in r.items()}})
    return out


def gogam3_check():
    out = []
    for n in range(3, 6):
        arrs = gogam3._gt_arrays(n)
        agree = sum(1 for Z in arrs if core.is_gogam_trap(core.gogam_Z_to_gt(Z, n, 3), 3) == gogam3.is_gogam3_Z(Z, n))
        out.append({"n": n, "gt_arrays_checked": len(arrs), "agree": agree,
                    "gogam_count": sum(1 for Z in arrs if gogam3.is_gogam3_Z(Z, n))})
    for n in (6, 7):
        gg = core.gogam_set(n, 3)
        out.append({"n": n, "gogam_elements": len(gg), "all_satisfy": all(gogam3.is_gogam3_Z(core.key_to_Z(k, n, 3), n) for k in gg)})
    return out


def uimbalance_n(n):
    """U' total variation and net U-sum at a single (larger) n, streaming."""
    g = Counter()
    for d, X in core.iter_gog_gt(n, K):
        g[tuple(std_Z(core.gt_to_Z(X, K), n, K)[0])] += 1
    h = Counter()
    for c, M in core.iter_magog_gt(n, K):
        Y = core.schutz(M)
        h[tuple(Y[n - 1 - t][n - 1 - t] for t in range(n))] += 1
    return {"n": n, "count": sum(g.values()), "TV_U": tv(g, h), "classes": len(set(g) | set(h)),
            "unequal_classes": sum(1 for u in set(g) | set(h) if g[u] != h[u]),
            "net_U_increase_needed": sum(sum(u) * c for u, c in h.items()) - sum(sum(u) * c for u, c in g.items())}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = sys.argv[1:] or ["uimbalance", "ga", "gb", "variants", "gogam3"]   # "uimbalance8" on request
    t0 = time.time()
    if "uimbalance" in jobs:
        json.dump(uimbalance(), open(os.path.join(OUT, "uimbalance.json"), "w"), indent=1)
    if "ga" in jobs:
        json.dump(ga_eval(), open(os.path.join(OUT, "ga_eval.json"), "w"), indent=1)
    if "gb" in jobs:
        json.dump(gb_eval(), open(os.path.join(OUT, "gb_eval.json"), "w"), indent=1)
    if "variants" in jobs:
        json.dump(variants_eval(), open(os.path.join(OUT, "variants.json"), "w"), indent=1)
    if "uimbalance8" in jobs:
        r = uimbalance_n(8)
        print(json.dumps(r))
        json.dump(r, open(os.path.join(OUT, "uimbalance_n8.json"), "w"), indent=1)
    if "gogam3" in jobs:
        json.dump(gogam3_check(), open(os.path.join(OUT, "gogam3_check.json"), "w"), indent=1)
    print("done in %.1fs" % (time.time() - t0))
