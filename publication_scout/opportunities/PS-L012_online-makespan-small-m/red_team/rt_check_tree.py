#!/usr/bin/env python3
"""Red-team independent checker for PS-L012 adversary trees (written from the definitions; imports nothing
from work/A1_minimax).  Differences from check_tree.py:
  * OPT(jobs) computed with OR-tools CP-SAT (minimise makespan, exact integer model), cross-checked with a
    brute-force DFS over labelled assignments (machine symmetry broken only by 'first empty machine').
  * Replay keeps LABELLED machines (unsorted load vectors); for m<=4 every labelled path is enumerated
    (m^depth leaves); for m=5 memoisation keyed on (node id, sorted loads) is used.
  * Ratio comparison done with fractions.Fraction: makespan/OPT >= p/q.
Definition used: deterministic online-list P||Cmax; jobs revealed one by one, irrevocably assigned;
adversary may stop at any time; a tree certifies rho*(m) >= p/q iff along every algorithm path some
reached state has ALG makespan >= (p/q) * OPT(jobs revealed so far)."""
import json, sys, itertools
from fractions import Fraction
from ortools.sat.python import cp_model

def opt_cpsat(jobs, m):
    md = cp_model.CpModel()
    x = [[md.NewBoolVar("") for _ in range(m)] for _ in jobs]
    C = md.NewIntVar(0, sum(jobs), "C")
    for j in range(len(jobs)):
        md.AddExactlyOne(x[j])
    for i in range(m):
        md.Add(sum(jobs[j] * x[j][i] for j in range(len(jobs))) <= C)
    md.Minimize(C)
    s = cp_model.CpSolver(); s.parameters.num_workers = 1
    assert s.Solve(md) == cp_model.OPTIMAL
    return int(s.Value(C))

def opt_brute(jobs, m):
    best = [sum(jobs)]
    loads = [0] * m
    def rec(k):
        if max(loads) >= best[0]: return
        if k == len(jobs): best[0] = max(loads); return
        used_empty = False
        for i in range(m):
            if loads[i] == 0:
                if used_empty: continue
                used_empty = True
            loads[i] += jobs[k]; rec(k + 1); loads[i] -= jobs[k]
    rec(0)
    return best[0]

def check(path):
    T = json.load(open(path)); m = T["m"]; r = Fraction(T["p"], T["q"])
    optc = {}
    def OPT(jobs):
        k = tuple(sorted(jobs))
        if k not in optc:
            a, b = opt_cpsat(list(k), m), opt_brute(list(k), m)
            assert a == b, f"OPT disagreement {k}: {a} vs {b}"
            optc[k] = a
        return optc[k]
    stats = dict(paths=0, nodes=0, wins=0)
    memo = set()
    def go(node, loads, jobs):
        if m >= 5:
            key = (id(node), tuple(sorted(loads)))
            if key in memo: return
            memo.add(key)
        assert isinstance(node, dict) and isinstance(node["s"], int) and node["s"] >= 1, "bad node"
        stats["nodes"] += 1
        s = node["s"]; nj = jobs + (s,); o = OPT(nj)
        for i in range(m):
            ch = node["c"].get(str(loads[i]))
            if ch is None: raise AssertionError(f"no child for machine {i} load {loads[i]}")
            nl = list(loads); nl[i] += s
            if ch == "W":
                if Fraction(max(nl), o) < r: raise AssertionError(f"W leaf not winning: {nl} {nj} OPT={o}")
                stats["wins"] += 1; stats["paths"] += 1
            else:
                go(ch, tuple(nl), nj)
    go(T["root"], tuple([0] * m), ())
    print(f"RT-VALID {path}: m={m} ratio>={r} ({float(r):.6f}); labelled node visits={stats['nodes']}, "
          f"winning leaves={stats['wins']}, distinct OPT instances (CP-SAT==brute)={len(optc)}")

if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]:
        try: check(f)
        except AssertionError as e: bad += 1; print(f"RT-INVALID {f}: {e}")
    print(f"checked {len(sys.argv)-1} trees, {bad} invalid")
    sys.exit(1 if bad else 0)
