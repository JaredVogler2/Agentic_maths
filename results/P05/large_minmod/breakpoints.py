#!/usr/bin/env python3
"""Exploratory: CP-SAT IRDCS of [1,n], all moduli >= M, minimising the number of 'breakpoints' where the
first point a(m) is not affine along m-2, m, m+2 (or the class size h changes).  Usage: n M timelimit"""
import sys
from ortools.sat.python import cp_model
n, M, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
md = cp_model.CpModel()
y = {(a, m): md.NewBoolVar("") for m in range(M, n) for a in range(1, m + 1) if a + m <= n}
H = lambda a, m: len(range(a, n + 1, m))
U, A, Hm = {}, {}, {}
for m in range(M, n):
    l = [(a, y[a, m]) for a in range(1, m + 1) if (a, m) in y]
    md.AddAtMostOne([v for _, v in l])
    U[m] = sum(v for _, v in l); A[m] = sum(a * v for a, v in l); Hm[m] = sum(H(a, m) * v for a, v in l)
for p in range(1, n + 1):
    md.AddExactlyOne([v for (a, m), v in y.items() if a <= p and (p - a) % m == 0])
bs = []
for m in range(M + 2, n - 2):
    b = md.NewBoolVar(f"b{m}")
    # if not b: (all used, affine, same h) or (all unused)
    allu = md.NewBoolVar(""); md.Add(U[m-2] + U[m] + U[m+2] == 3).OnlyEnforceIf(allu)
    alln = md.NewBoolVar(""); md.Add(U[m-2] + U[m] + U[m+2] == 0).OnlyEnforceIf(alln)
    md.AddBoolOr([b, allu, alln])
    md.Add(A[m+2] - 2 * A[m] + A[m-2] == 0).OnlyEnforceIf([allu, b.Not()])
    md.Add(Hm[m+2] == Hm[m]).OnlyEnforceIf([allu, b.Not()])
    md.Add(Hm[m-2] == Hm[m]).OnlyEnforceIf([allu, b.Not()])
    bs.append(b)
md.Minimize(sum(bs))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 2
st = s.Solve(md)
print(s.StatusName(st), s.ObjectiveValue(), s.BestObjectiveBound())
for m in range(M, n):
    for a in range(1, m + 1):
        if (a, m) in y and s.Value(y[a, m]):
            print(m, a, list(range(a, n + 1, m)))
