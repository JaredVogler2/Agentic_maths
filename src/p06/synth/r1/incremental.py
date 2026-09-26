#!/usr/bin/env python3
"""P06 R1: incremental step-level synthesis (EXPERIMENTAL tool, produces TABLES, not rules).

For m = 3, 4, ..., M the last step (t = m-1, f = 1) of the sequential algorithm is defined by
  1. std step if its output is GT (checked: GT => GOGAm is asserted);
  2. otherwise a "natural repair" N(T, e) (the verbatim level-0 / level-1 analogues of CB12 (iiib),
     no cascades) if N lands in a step hole and no other defect's N lands there;
  3. otherwise a TABLE entry chosen by a min-cost matching of the leftover defects to the leftover
     holes (cost = L1 distance between the std output and the hole, ties broken canonically).
Steps inside larger sizes use the same data, shifted so that the fixed value is 1 (a step at time
t with fixed value f is the last step of size t+1 after subtracting f-1 from every entry).

The number of table entries per size is the "irreducible leftover" of the natural rules; a genuine
rule must explain them.  Tables grow with m: this is an EXPERIMENTAL_SIGNAL, never a solution.
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402

K = 3


def norm_key(T, e, t, f):
    """Shift-normalised key of (state, new diagonal) at step t with fixed value f."""
    s = f - 1
    parts = []
    for d in range(K):
        parts.append(tuple(T[d][x] - s for x in range(d, t)))
    parts.append(tuple((x - s) if x is not None else None for x in e))
    return (t, tuple(parts))


def denorm_output(Onorm, f, length):
    s = f - 1
    out = []
    for z in Onorm:
        row = [(x + s) if x is not None else None for x in z]
        out.append(row + [None] * (length - len(row)))
    return out


def natural_repair(T, e, t, f):
    """Level-0 then level-1 verbatim (iiib) analogues (as in seq3.make_ga_policy, no cascades).
    Returns (output, tag) or None if no repair condition holds."""
    U, V, W = T
    a, b, c = e
    p = seq3.bits_of(e, K, t, f)
    tags = []
    if p[0] and not p[1] and t >= 2 and any(U[s] == V[s] for s in range(1, t)):
        p[1] = 1
        b = c
        tags.append("L0")
    if p[1] and not p[2] and t >= 3 and any(V[s] == W[s] for s in range(2, t)):
        p[2] = 1
        c = f
        tags.append("L1")
    if not tags:
        return None
    return seq3.std_apply(T, [a, b, c], p, K, t), "+".join(tags)


class TablePolicy:
    def __init__(self):
        self.table = {}        # norm_key -> normalised output (list of lists)
        self.natural = set()   # norm_keys where the natural repair is used
        self.stats = Counter()

    def __call__(self, S, e, f, t, ctx):
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(S, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            return O, "std"
        key = norm_key(S, e, t, f)
        if key in self.natural:
            O, tag = natural_repair(S, e, t, f)
            return O, tag
        if key in self.table:
            return denorm_output(self.table[key], f, len(S[0])), "TAB"
        raise seq3.Fail(("undefined", t))


def l1dist(A, B, m):
    return sum(abs(A[d][x] - B[d][x]) for d in range(K) for x in range(d, m))


def synth_size(pol, m, gogam):
    """Extend pol to size m.  Returns a report dict."""
    t = m - 1
    f = 1
    nondef = {}
    defects = []
    for d, Zg, T, e in _states(pol, m):
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(T, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            key = core.Z_key(O, m, K)
            assert key in gogam, ("GT but not GOGAm", m, Zg)
            assert key not in nondef
            nondef[key] = Zg
        else:
            defects.append((Zg, T, e, O))
    holes = {key for key in gogam if key not in nondef}
    # natural repairs
    nat_out = defaultdict(list)
    for i, (Zg, T, e, O) in enumerate(defects):
        r = natural_repair(T, e, t, f)
        if r is None:
            continue
        R, tag = r
        if not seq3.gt_ok_state(R, K, t, f):
            continue
        key = core.Z_key(R, m, K)
        if key in holes:
            nat_out[key].append((i, tag))
    used = set()
    nat_ok = 0
    tagc = Counter()
    for key, lst in nat_out.items():
        if len(lst) == 1:
            i, tag = lst[0]
            Zg, T, e, O = defects[i]
            pol.natural.add(norm_key(T, e, t, f))
            used.add(i)
            holes.discard(key)
            nat_ok += 1
            tagc[tag] += 1
    left = [defects[i] for i in range(len(defects)) if i not in used]
    lefth = sorted(holes)
    assert len(left) == len(lefth), (len(left), len(lefth))
    # min-cost matching of leftovers (Hungarian via scipy if available, else greedy)
    pairs = []
    if left:
        H = [core.key_to_Z(k_, m, K) for k_ in lefth]
        from ortools.graph.python import linear_sum_assignment as lsa
        C = [[l1dist(O, h, m) for h in H] for (_, _, _, O) in left]
        solver = lsa.SimpleLinearSumAssignment()
        for i in range(len(left)):
            for j in range(len(H)):
                solver.add_arc_with_cost(i, j, C[i][j])
        assert solver.solve() == solver.OPTIMAL
        ri = list(range(len(left)))
        ci = [solver.right_mate(i) for i in ri]
        for i, j in zip(ri, ci):
            Zg, T, e, O = left[i]
            pol.table[norm_key(T, e, t, f)] = [list(z) for z in H[j]]
            pairs.append((Zg, T, e, O, H[j], int(C[i][j])))
    return {"m": m, "domain": len(nondef) + len(defects), "std": len(nondef), "defects": len(defects),
            "natural": nat_ok, "natural_tags": dict(tagc), "leftover": len(left),
            "leftover_cost_hist": dict(Counter(p[-1] for p in pairs))}, pairs


def _greedy(C):
    import numpy as np
    n = C.shape[0]
    ri, ci = [], []
    usedc = set()
    for i in range(n):
        j = min((j for j in range(n) if j not in usedc), key=lambda j: C[i, j])
        usedc.add(j)
        ri.append(i)
        ci.append(j)
    return ri, ci


def _states(pol, m):
    for d, X in core.iter_gog_gt(m, K):
        Zg = core.gt_to_Z(X, K)
        S = [[None] * m for _ in range(K)]
        S[0][0] = Zg[0][0]
        for t in range(1, m - 1):
            f = m - t
            e = [Zg[dd][t] if t >= dd else None for dd in range(K)]
            S, _ = pol(S, e, f, t, None)
        t = m - 1
        e = [Zg[dd][t] if t >= dd else None for dd in range(K)]
        yield d, Zg, S, e


def show(Z, n, upto=None):
    if upto is None:
        upto = n - 1
    return " | ".join(",".join(str(Z[d][x]) for x in range(d, upto + 1)) for d in range(K))


if __name__ == "__main__":
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    SHOW = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    pol = TablePolicy()
    reports = []
    for m in range(3, M + 1):
        t0 = time.time()
        gogam = core.gogam_set(m, K)
        rep, pairs = synth_size(pol, m, gogam)
        rep["seconds"] = round(time.time() - t0, 1)
        print(json.dumps(rep), flush=True)
        reports.append(rep)
        for (Zg, T, e, O, Hh, c) in pairs[:SHOW]:
            print(f"    T={show(T, m, m - 2)} e={e} std={show(O, m)} -> {show(Hh, m)} cost={c}")
        # sanity: full forward map is a bijection at size m
        seen = set()
        for d, X in core.iter_gog_gt(m, K):
            Zg = core.gt_to_Z(X, K)
            S, _ = seq3.run(Zg, m, K, pol)
            key = core.Z_key(S, m, K)
            assert key in gogam and key not in seen
            seen.add(key)
    if "--out" in sys.argv:
        with open(sys.argv[sys.argv.index("--out") + 1], "w") as fh:
            json.dump(reports, fh, indent=1)
