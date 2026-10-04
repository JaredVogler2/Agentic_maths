"""Stable-set bound (Ickstadt-Theobald-von Stengel 2025, Thm 3 of arXiv:2609.24878) for simple 4-polytopes that are
duals of simplicial 4-polytopes given by facet lists. Vertices of P = facets of the simplicial polytope; edges of P =
pairs of facets sharing 3 vertices (a ridge). Bound = 2 * max{ k : two disjoint stable sets of size k }.
Solved exactly with CP-SAT (optimality proved by the solver)."""
import sys, ast
import numpy as np
from itertools import combinations
from ortools.sat.python import cp_model
from multiprocessing import Pool
def graph(facets):
    idx = {}
    for i, f in enumerate(facets):
        for r in combinations(f, 3): idx.setdefault(r, []).append(i)
    E = set()
    for r, L in idx.items():
        assert len(L) == 2, "ridge not in exactly two facets"
        E.add(tuple(sorted(L)))
    return len(facets), sorted(E)
def solve(facets):
    V, E = graph(facets)
    m = cp_model.CpModel()
    a = [m.NewBoolVar("") for v in range(V)]; b = [m.NewBoolVar("") for v in range(V)]
    for v in range(V): m.Add(a[v] + b[v] <= 1)
    for u, v in E: m.Add(a[u] + a[v] <= 1); m.Add(b[u] + b[v] <= 1)
    m.Add(sum(a) == sum(b)); m.Maximize(sum(a))
    s = cp_model.CpSolver(); s.parameters.num_workers = 1; s.parameters.max_time_in_seconds = 600
    st = s.Solve(m)
    assert st == cp_model.OPTIMAL, st
    k = int(round(s.ObjectiveValue()))
    A = [v for v in range(V) if s.Value(a[v])]; B = [v for v in range(V) if s.Value(b[v])]
    # independent re-check of the witness
    Es = set(E)
    assert len(A) == len(B) == k and not set(A) & set(B)
    assert all((min(u, v), max(u, v)) not in Es for X in (A, B) for u in X for v in X if u < v)
    return V, len(E), 2 * k
def work(line):
    parts = line.split(' ', 3); tag = parts[0]; facets = [tuple(int(v) for v in f) for f in eval(parts[3], {"np": np})]
    return (tag,) + solve(facets)
if __name__ == '__main__':
    lines = [l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
    out = open(sys.argv[2], 'w'); hist = {}; cnt = 0
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 1) as pool:
        for tag, V, nE, bound in pool.imap_unordered(work, lines, chunksize=50):
            cnt += 1; hist[(V, bound)] = hist.get((V, bound), 0) + 1
            out.write(f"{tag} V={V} E={nE} ssb={bound}\n")
    print("polytopes checked:", cnt)
    print("histogram (vertices of P, stable-set bound): count")
    for k in sorted(hist): print(" ", k, hist[k])
    print("max stable-set bound:", max(b for (_, b) in hist), " attained by", sum(c for (v, b), c in hist.items() if b == max(bb for (_, bb) in hist)))
