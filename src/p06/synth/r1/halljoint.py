#!/usr/bin/env python3
"""P06 R1: history-independent window-locality test for sizes 5 and 6 (joint CP-SAT).

Question: does there exist ANY sequential algorithm of the R1 form
    * standard step whenever its output is GT (as in CB12),
    * otherwise an output in LOC(w, D) of the standard-step output
      (uniform shift |delta_d| <= D of the old part of each diagonal outside the last w
       NW-SE diagonals; arbitrary values inside the window),
such that the maps are bijections Gog(m,3) -> GOGAm(m,3) for m = 4, 5, 6 ?
(At m = 4 the unique step defect has a unique hole, so the m = 4 step is forced.)

Model: x5[i,h] (size-5 step defect i -> GOGAm(5) element h within LOC), bijective onto the size-5
holes; for every size-6 object X, its state is fixed if its size-5 prefix is not a size-5 step
defect, otherwise it is the chosen x5 image (shifted); its standard step then either occupies a
GOGAm(6) element or X is a size-6 step defect and chooses y[.., g] within LOC; every GOGAm(6)
element is covered exactly once.  Infeasible => no such algorithm (for these w, D) even at n <= 6.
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
from hallwindow import prefix_signature  # noqa: E402

K = 3


def std_step(T, e, t, f):
    p = seq3.bits_of(e, K, t, f)
    O = seq3.std_apply(T, e, p, K, t)
    return O, seq3.gt_ok_state(O, K, t, f)


def loc_index(keys, m, t, w):
    idx = defaultdict(list)
    for g in keys:
        Z = core.key_to_Z(g, m, K)
        sig, offs = prefix_signature(Z, t, w)
        idx[sig].append((g, offs))
    return idx


def loc_candidates(O, idx, t, w, D):
    sig, offs = prefix_signature(O, t, w)
    out = []
    for g, goffs in idx.get(sig, []):
        if all(offs[d] is None or abs(goffs[d] - offs[d]) <= D for d in range(K)):
            out.append(g)
    return out


def run(w, D, time_limit=3000.0):
    from ortools.sat.python import cp_model
    t0 = time.time()
    # ---- size 4: forced (std everywhere except one defect -> the one hole)
    m = 4
    g4 = core.gogam_set(4, K)
    phi4 = {}
    used4 = set()
    def4 = []
    for d, X in core.iter_gog_gt(4, K):
        Zg = core.gt_to_Z(X, K)
        S = [[None] * 4 for _ in range(K)]
        S[0][0] = Zg[0][0]
        for tt in range(1, 3):
            e = [Zg[dd][tt] if tt >= dd else None for dd in range(K)]
            S, ok = std_step(S, e, tt, 4 - tt)
            assert ok
        e = [Zg[dd][3] if 3 >= dd else None for dd in range(K)]
        O, ok = std_step(S, e, 3, 1)
        if ok:
            phi4[core.Z_key(Zg, 4, K)] = O
            used4.add(core.Z_key(O, 4, K))
        else:
            def4.append(Zg)
    holes4 = [g for g in g4 if g not in used4]
    assert len(def4) == len(holes4) == 1
    phi4[core.Z_key(def4[0], 4, K)] = core.key_to_Z(holes4[0], 4, K)

    def state_from_prev(Zg, m, prevmap):
        """State before the last step at size m: prev-size image of the prefix, shifted +1."""
        pre = [[(Zg[d][s] - 1) if (s >= d and Zg[d][s] is not None) else None for s in range(m - 1)] for d in range(K)]
        img = prevmap[core.Z_key(pre, m - 1, K)]
        return [[(img[d][s] + 1) if s >= d else None for s in range(m - 1)] + [None] for d in range(K)]

    # ---- size 5 domain
    m = 5
    t5 = 4
    g5 = core.gogam_set(5, K)
    idx5 = loc_index(g5, 5, t5, w)
    fixed5 = {}      # prefix key (size-5 Gog) -> output (non-defects)
    occ5 = set()
    def5 = []        # (key5, Zg, T, O)
    for d, X in core.iter_gog_gt(5, K):
        Zg = core.gt_to_Z(X, K)
        T = state_from_prev(Zg, 5, phi4)
        e = [Zg[dd][t5] if t5 >= dd else None for dd in range(K)]
        O, ok = std_step(T, e, t5, 1)
        if ok:
            fixed5[core.Z_key(Zg, 5, K)] = O
            occ5.add(core.Z_key(O, 5, K))
        else:
            def5.append((core.Z_key(Zg, 5, K), Zg, T, O))
    holes5 = [g for g in g5 if g not in occ5]
    model = cp_model.CpModel()
    x5 = {}
    cover5 = defaultdict(list)
    for i, (k5, Zg, T, O) in enumerate(def5):
        cands = [g for g in loc_candidates(O, idx5, t5, w, D) if g not in occ5]
        if not cands:
            return {"w": w, "D": D, "status": "INFEASIBLE(size-5 defect without LOC candidate)"}
        lits = []
        for g in cands:
            v = model.NewBoolVar("")
            x5[(i, g)] = v
            cover5[g].append(v)
            lits.append(v)
        model.AddExactlyOne(lits)
    for g in holes5:
        model.Add(sum(cover5[g]) == 1)
    # ---- size 6
    m = 6
    t6 = 5
    g6 = core.gogam_set(6, K)
    idx6 = loc_index(g6, 6, t6, w)
    cover6 = defaultdict(list)   # g -> list of literals (or 1)
    const6 = defaultdict(int)
    ndef6_fixed = 0
    ndef6_var = 0
    def5_index = {k5: i for i, (k5, _, _, _) in enumerate(def5)}
    # pass 1: fixed-state standard outputs (they occupy GOGAm(6) elements unconditionally)
    for d, X in core.iter_gog_gt(6, K):
        Zg = core.gt_to_Z(X, K)
        pre = [[(Zg[dd][s] - 1) if (s >= dd) else None for s in range(5)] for dd in range(K)]
        kpre = core.Z_key(pre, 5, K)
        if kpre in fixed5:
            e = [Zg[dd][t6] if t6 >= dd else None for dd in range(K)]
            img = fixed5[kpre]
            T = [[(img[dd][s] + 1) if s >= dd else None for s in range(5)] + [None] for dd in range(K)]
            O, ok = std_step(T, e, t6, 1)
            if ok:
                const6[core.Z_key(O, 6, K)] += 1
    free6 = {g for g in g6 if const6.get(g, 0) == 0}
    const6 = defaultdict(int)
    for d, X in core.iter_gog_gt(6, K):
        Zg = core.gt_to_Z(X, K)
        pre = [[(Zg[dd][s] - 1) if (s >= dd) else None for s in range(5)] for dd in range(K)]
        kpre = core.Z_key(pre, 5, K)
        e = [Zg[dd][t6] if t6 >= dd else None for dd in range(K)]
        if kpre in fixed5:
            img = fixed5[kpre]
            T = [[(img[dd][s] + 1) if s >= dd else None for s in range(5)] + [None] for dd in range(K)]
            O, ok = std_step(T, e, t6, 1)
            if ok:
                const6[core.Z_key(O, 6, K)] += 1
            else:
                ndef6_fixed += 1
                cands = [g for g in loc_candidates(O, idx6, t6, w, D) if g in free6]
                if not cands:
                    return {"w": w, "D": D, "status": "INFEASIBLE(size-6 fixed-state defect without candidate)"}
                lits = []
                for g in cands:
                    v = model.NewBoolVar("")
                    cover6[g].append(v)
                    lits.append(v)
                model.AddExactlyOne(lits)
        else:
            i = def5_index[kpre]
            for (ii, g5k), xv in [(k_, v) for k_, v in x5.items() if k_[0] == i]:
                img = core.key_to_Z(g5k, 5, K)
                T = [[(img[dd][s] + 1) if s >= dd else None for s in range(5)] + [None] for dd in range(K)]
                O, ok = std_step(T, e, t6, 1)
                if ok:
                    kO = core.Z_key(O, 6, K)
                    if kO in free6:
                        cover6[kO].append(xv)
                    else:
                        model.Add(xv == 0)   # would collide with a fixed standard output
                else:
                    ndef6_var += 1
                    cands = [g for g in loc_candidates(O, idx6, t6, w, D) if g in free6]
                    lits = []
                    for g in cands:
                        v = model.NewBoolVar("")
                        cover6[g].append(v)
                        lits.append(v)
                    # exactly one candidate iff this option is selected
                    model.Add(sum(lits) == xv)
    for g in g6:
        c = const6.get(g, 0)
        if c > 1:
            return {"w": w, "D": D, "status": "INFEASIBLE(std collision)"}
        model.Add(sum(cover6.get(g, [])) + c == 1)
    build = time.time() - t0
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 2
    st = solver.Solve(model)
    return {"w": w, "D": D, "status": solver.StatusName(st), "size5_defects": len(def5),
            "size5_edges": len(x5), "size6_fixed_defects": ndef6_fixed, "size6_variable_defect_options": ndef6_var,
            "num_vars": len(model.Proto().variables), "build_s": round(build, 1),
            "solve_s": round(solver.WallTime(), 1)}


if __name__ == "__main__":
    out = []
    for w in [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "1,2").split(",")]:
        for D in [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "2").split(",")]:
            r = run(w, D)
            print(json.dumps(r), flush=True)
            out.append(r)
    if "--out" in sys.argv:
        with open(sys.argv[sys.argv.index("--out") + 1], "w") as fh:
            json.dump(out, fh, indent=1)
