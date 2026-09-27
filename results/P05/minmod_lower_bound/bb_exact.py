#!/usr/bin/env python3
"""Branch-and-bound non-existence proof with exact LP-dual leaves.

Claim: no IRDCS of [1, n] has all moduli >= M.  Proof tree: at a node some classes are fixed (their points and moduli
are used).  Branch on the uncovered point with the fewest usable classes, one child per class that could cover it
(this is exhaustive).  A node is closed when (a) some uncovered point has no usable class, or (b) the LP relaxation of
the residual instance is infeasible, witnessed by an exact rational dual certificate (Lemma 1 of
research/P05_MINMOD_LOWER_BOUND_2026-09-27.md applied to the residual points and the unused moduli).  Every leaf is
re-verified in exact arithmetic, so only the branching logic and the exact check are trusted, not the LP solver.

Usage: bb_exact.py N M            writes bb_N###_M###.json (the tree) and prints a summary.
       bb_exact.py --check FILE    re-checks a stored tree (.json or .json.gz) in exact arithmetic.
"""
import gzip, json, sys
from fractions import Fraction as Fr
from pathlib import Path
from ortools.linear_solver import pywraplp
HERE = Path(__file__).resolve().parent


def usable(n, M, covered, used_mods):
    """Classes (a, m) with m >= M unused, >= 2 points, all points uncovered."""
    out = []
    for m in range(M, n):
        if m in used_mods:
            continue
        for a in range(1, m + 1):
            if a + m > n:
                break
            pts = range(a, n + 1, m)
            if all(p not in covered for p in pts):
                out.append((a, m))
    return out


def lp_dual(n, pts, cls, box=100.0):
    s = pywraplp.Solver.CreateSolver("GLOP")
    w = {x: s.NumVar(-box, box, "") for x in pts}
    mods = sorted({m for _, m in cls})
    z = {m: s.NumVar(0, s.infinity(), "") for m in mods}
    for a, m in cls:
        s.Add(sum(w[x] for x in range(a, n + 1, m)) <= z[m])
    obj = sum(w.values()) - sum(z.values())
    s.Add(obj <= 1)
    s.Maximize(obj)
    s.Solve()
    return {x: w[x].solution_value() for x in pts}, s.Objective().Value()


def exact_value(n, pts, cls, w):
    zs = {}
    for a, m in cls:
        v = sum(w[x] for x in range(a, n + 1, m))
        zs[m] = max(zs.get(m, Fr(0)), v)
    return sum(w[x] for x in pts) - sum(zs.values())


def leaf_certificate(n, pts, cls):
    wf, obj = lp_dual(n, pts, cls)
    if obj < 1e-6:
        return None
    for den in (10**3, 10**5, 10**7):
        w = {x: Fr(v).limit_denominator(den) for x, v in wf.items()}
        if exact_value(n, pts, cls, w) > 0:
            return {str(x): f"{v.numerator}/{v.denominator}" for x, v in w.items()}
    return None


def prove(n, M, covered=frozenset(), used=frozenset(), depth=0, stats=None):
    stats = stats if stats is not None else {"nodes": 0, "lp_leaves": 0, "empty_leaves": 0}
    stats["nodes"] += 1
    pts = [x for x in range(1, n + 1) if x not in covered]
    if not pts:
        raise RuntimeError("found a cover: the claim is false")
    cls = usable(n, M, covered, used)
    cand = {x: [] for x in pts}
    for a, m in cls:
        for p in range(a, n + 1, m):
            cand[p].append((a, m))
    x0 = min(pts, key=lambda x: len(cand[x]))
    if not cand[x0]:
        stats["empty_leaves"] += 1
        return {"leaf": "no_class_for_point", "point": x0}
    cert = leaf_certificate(n, pts, cls)
    if cert is not None:
        stats["lp_leaves"] += 1
        return {"leaf": "exact_lp_dual", "w": cert}
    children = []
    for a, m in cand[x0]:
        newc = covered | frozenset(range(a, n + 1, m))
        children.append({"fix": [a, m], "node": prove(n, M, newc, used | {m}, depth + 1, stats)})
    return {"branch_point": x0, "children": children}


def check(n, M, tree, covered=frozenset(), used=frozenset()):
    """Independent re-check of a stored tree in exact arithmetic."""
    pts = [x for x in range(1, n + 1) if x not in covered]
    cls = usable(n, M, covered, used)
    if "leaf" in tree:
        if tree["leaf"] == "no_class_for_point":
            x = tree["point"]
            return x in pts and not any((x - a) % m == 0 and x >= a for a, m in cls)
        w = {int(k): Fr(v) for k, v in tree["w"].items()}
        return set(w) == set(pts) and exact_value(n, pts, cls, w) > 0
    x0 = tree["branch_point"]
    need = sorted((a, m) for a, m in cls if x0 >= a and (x0 - a) % m == 0)
    got = sorted(tuple(c["fix"]) for c in tree["children"])
    if need != got:
        return False
    return all(check(n, M, c["node"], covered | frozenset(range(c["fix"][0], n + 1, c["fix"][1])),
                     used | {c["fix"][1]}) for c in tree["children"])


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        f = sys.argv[2]
        d = json.load(gzip.open(f, "rt") if f.endswith(".gz") else open(f))
        sys.setrecursionlimit(100000)
        print(d["n"], d["M"], d["stats"], "exact re-check:", check(d["n"], d["M"], d["tree"]))
        sys.exit(0)
    n, M = int(sys.argv[1]), int(sys.argv[2])
    stats = {"nodes": 0, "lp_leaves": 0, "empty_leaves": 0}
    tree = prove(n, M, stats=stats)
    ok = check(n, M, tree)
    out = HERE / f"bb_N{n:03d}_M{M:03d}.json"
    out.write_text(json.dumps({"n": n, "M": M, "stats": stats, "rechecked": ok, "tree": tree}) + "\n")
    print(n, M, stats, "exact re-check:", ok)
