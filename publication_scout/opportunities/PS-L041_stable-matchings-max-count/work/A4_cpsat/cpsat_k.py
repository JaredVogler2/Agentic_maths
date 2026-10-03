#!/usr/bin/env python3
"""CP-SAT model: does an order-n stable-marriage instance with at least K stable matchings exist?

Variables: x[k][m][w] (matching k pairs m-w), k = 0..K-1, each a perfect matching;
pm[m][a][b] (man m prefers woman a to b), pw[w][a][b] (woman w prefers man a to b), strict total orders
(antisymmetry + transitivity).  Stability of matching k: for all m != m', w != w':
  not( x[k][m][w'] and x[k][m'][w] and pm[m][w][w'] and pw[w][m][m'] ).
Distinctness and symmetry breaking: code(k) = sum_m partner_k(m) * n^(n-1-m) strictly increasing in k,
and matching 0 = identity (relabel women so that the lexicographically smallest stable matching is the
identity; the identity permutation is lexicographically smallest of all permutations).
Usage: cpsat_k.py n K time_limit workers [outfile]
"""
import sys, time
from ortools.sat.python import cp_model

n, K, tl, workers = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
out = sys.argv[5] if len(sys.argv) > 5 else None
md = cp_model.CpModel()
R = range(n)
pm = [[[None] * n for _ in R] for _ in R]
pw = [[[None] * n for _ in R] for _ in R]
for P in (pm, pw):
    for a in R:
        for b in R:
            for c in R:
                if b < c:
                    P[a][b][c] = md.NewBoolVar("")
                    P[a][c][b] = P[a][b][c].Not()
        for b in R:
            for c in R:
                for d in R:
                    if len({b, c, d}) == 3:
                        md.AddBoolOr([P[a][b][c].Not(), P[a][c][d].Not(), P[a][b][d]])
x = [[[md.NewBoolVar("") for w in R] for m in R] for k in range(K)]
codes = []
for k in range(K):
    for m in R:
        md.AddExactlyOne(x[k][m])
    for w in R:
        md.AddExactlyOne([x[k][m][w] for m in R])
    codes.append(sum(w * n ** (n - 1 - m) * x[k][m][w] for m in R for w in R))
    for m in R:
        for mm in R:
            if mm == m:
                continue
            for w in R:
                for ww in R:
                    if ww == w:
                        continue
                    md.AddBoolOr([x[k][m][ww].Not(), x[k][mm][w].Not(), pm[m][w][ww].Not(), pw[w][m][mm].Not()])
for m in R:
    md.Add(x[0][m][m] == 1)
for k in range(K - 1):
    md.Add(codes[k] + 1 <= codes[k + 1])
s = cp_model.CpSolver()
s.parameters.max_time_in_seconds = tl
s.parameters.num_workers = workers
t = time.time()
st = s.Solve(md)
print(f"n={n} K={K} status={s.StatusName(st)} wall={time.time()-t:.1f}s")
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and out:
    def order(P, a):
        return sorted(R, key=lambda b: -sum(s.Value(P[a][b][c]) for c in R if c != b))
    with open(out, "w") as f:
        f.write(f"# CP-SAT model found an instance with >= {K} stable matchings (n={n})\n{n}\n")
        for m in R:
            f.write(" ".join(str(b + 1) for b in order(pm, m)) + "\n")
        for w in R:
            f.write(" ".join(str(b + 1) for b in order(pw, w)) + "\n")
