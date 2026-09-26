#!/usr/bin/env python3
"""P06 R1: tree search over step-level behaviours (extends rulesearch.py).

At each size m the set of step bijections SD_m -> SH_m that are realisable by the action library
with a feature-consistent table (features shared with all smaller sizes, whose behaviour is frozen)
is enumerated with CP-SAT + blocking clauses (projection on the defect -> hole map).  Each
behaviour determines the states of size m+1; the search recurses depth-first.

The rule table found on a branch that survives m = MTRAIN is then frozen and tested on larger n.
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
import rulesearch as rs  # noqa: E402

K = 3


class FrozenPolicy:
    """Step policy defined by a behaviour map per size: (m, normalised key of (T,e)) -> output."""

    def __init__(self):
        self.beh = {}   # (t, tuple T, tuple e) normalised -> normalised output (tuple of tuples)

    @staticmethod
    def nkey(T, e, t, f):
        s = f - 1
        return (t, tuple(tuple(T[d][x] - s for x in range(d, t)) for d in range(K)),
                tuple(x - s if x is not None else None for x in e))

    def __call__(self, S, e, f, t, ctx):
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(S, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            return O, "std"
        k = self.nkey(S, e, t, f)
        if k not in self.beh:
            raise seq3.Fail(("undefined", t))
        out = self.beh[k]
        s = f - 1
        n = len(S[0])
        O = [[None] * n for _ in range(K)]
        for d in range(K):
            for x in range(d, t + 1):
                O[d][x] = out[d][x - d] + s
        return O, "R"


def enumerate_behaviours(pol, allowed, m, max_sol=200, time_limit=60.0):
    """Yield (behaviour dict, new_allowed) for size m."""
    from ortools.sat.python import cp_model
    t = m - 1
    f = 1
    defects, holes = rs.step_problem(pol, m)
    hole_list = sorted(holes)
    hidx = {h: i for i, h in enumerate(hole_list)}
    feats = []
    cand = []
    for (Zg, S, e) in defects:
        phi = rs.features(S, e, t, f)
        feats.append(phi)
        acts = allowed[phi] if phi in allowed else range(len(rs.ACTIONS))
        lst = []
        for ai in acts:
            O = rs.apply_action(S, e, t, f, rs.ACTIONS[ai])
            if O is None:
                continue
            key = core.Z_key(O, m, K)
            if key in hidx:
                lst.append((ai, hidx[key]))
        cand.append(lst)
    if any(not c for c in cand):
        return
    model = cp_model.CpModel()
    y = {}
    for i, phi in enumerate(feats):
        for ai, hi in cand[i]:
            if (phi, ai) not in y:
                y[(phi, ai)] = model.NewBoolVar("")
    for phi in set(feats):
        model.AddExactlyOne([v for (pp, ai), v in y.items() if pp == phi])
    for i, phi in enumerate(feats):
        ok = {ai for ai, hi in cand[i]}
        for (pp, ai), v in y.items():
            if pp == phi and ai not in ok:
                model.Add(v == 0)
    # z[i,h] : defect i -> hole h
    z = {}
    by_hole = defaultdict(list)
    for i, phi in enumerate(feats):
        per_h = defaultdict(list)
        for ai, hi in cand[i]:
            per_h[hi].append(y[(phi, ai)])
        for hi, lits in per_h.items():
            zv = model.NewBoolVar("")
            model.Add(sum(lits) == zv)  # at most one action per feature => sum in {0,1}
            z[(i, hi)] = zv
            by_hole[hi].append(zv)
    for hi in range(len(hole_list)):
        model.Add(sum(by_hole.get(hi, [])) == 1)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 2
    nsol = 0
    while nsol < max_sol:
        st = solver.Solve(model)
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return
        chosen = [k_ for k_, v in z.items() if solver.Value(v)]
        chosen_y = {phi: ai for (phi, ai), v in y.items() if solver.Value(v)}
        beh = {}
        for (i, hi) in chosen:
            Zg, S, e = defects[i]
            beh[FrozenPolicy.nkey(S, e, t, f)] = _tuple_Z(core.key_to_Z(hole_list[hi], m, K), m)
        # allowed sets consistent with this behaviour (per feature, actions reproducing outputs)
        new_allowed = dict(allowed)
        fdef = defaultdict(list)
        for (i, hi) in chosen:
            fdef[feats[i]].append((i, hi))
        for phi, lst in fdef.items():
            keep = set()
            for ai in (allowed[phi] if phi in allowed else range(len(rs.ACTIONS))):
                good = True
                for (i, hi) in lst:
                    if (ai, hi) not in cand[i]:
                        good = False
                        break
                if good:
                    keep.add(ai)
            new_allowed[phi] = keep
        yield beh, new_allowed, chosen_y
        nsol += 1
        model.AddBoolOr([z[k_].Not() for k_ in chosen])


def _tuple_Z(Z, m):
    return tuple(tuple(Z[d][x] for x in range(d, m)) for d in range(K))


def dfs(pol, allowed, m, mmax, stats, path, max_sol):
    if m > mmax:
        return pol, allowed
    t0 = time.time()
    count = 0
    for beh, new_allowed, chosen_y in enumerate_behaviours(pol, allowed, m, max_sol=max_sol):
        count += 1
        stats[m] = stats.get(m, 0) + 1
        pol2 = FrozenPolicy()
        pol2.beh = dict(pol.beh)
        pol2.beh.update(beh)
        print(f"{'  ' * (m - 4)}m={m} behaviour #{count} ({len(beh)} repairs, {len(new_allowed)} features) "
              f"[{time.time() - t0:.1f}s]", flush=True)
        res = dfs(pol2, new_allowed, m + 1, mmax, stats, path + [count], max_sol)
        if res is not None:
            return res
    print(f"{'  ' * (m - 4)}m={m}: {count} behaviours enumerated, none extends", flush=True)
    return None


if __name__ == "__main__":
    MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    MAXSOL = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    stats = {}
    res = dfs(FrozenPolicy(), {}, 4, MMAX, stats, [], MAXSOL)
    print("stats (behaviours tried per size):", stats)
    if res is None:
        print("RESULT: no feature-consistent rule up to m =", MMAX)
    else:
        pol, allowed = res
        print("RESULT: consistent behaviours found up to m =", MMAX,
              "; features:", len(allowed), "; allowed-action set sizes:",
              sorted(len(v) for v in allowed.values()))
        # extract one table and test it on larger n
        table = {phi: min(v) for phi, v in allowed.items()}
        rp = rs.RulePolicy(table)
        for n in range(4, MMAX + 2):
            print(json.dumps(rs.check_bijection(rp, n)), flush=True)
        if "--out" in sys.argv:
            with open(sys.argv[sys.argv.index("--out") + 1], "w") as fh:
                json.dump({str(phi): [rs.describe(rs.ACTIONS[a]) for a in sorted(v)][:20] for phi, v in allowed.items()}, fh, indent=1)
