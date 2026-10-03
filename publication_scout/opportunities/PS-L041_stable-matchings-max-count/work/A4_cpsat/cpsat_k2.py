#!/usr/bin/env python3
"""CP-SAT model v2: order-n instance with at least K stable matchings, with lattice symmetry breaking.

WLOG: in an instance with at least K > M(n-1) stable matchings, no pair is matched in every stable matching, so the woman-optimal matching Mz is a derangement relative to
the man-optimal matching M0.  (Only M(n-1) < K is needed: removing a fixed pair (m, w) maps distinct stable matchings
to distinct stable matchings of the order-(n-1) instance, so an instance with >= K > M(n-1) stable matchings has no
fixed pair; a pair is fixed iff M0(m) = Mz(m), because all stable partners of m lie between them.)  Relabel women so that M0 = identity, then relabel men and women jointly (which keeps
M0 = identity) so that Mz is a fixed representative sigma of its cycle type.  Constraints:
  matching 0 = identity, matching K-1 = sigma;
  every man weakly prefers his M0 partner and weakly disprefers his Mz partner to his partner in every other listed
  matching; the reverse for women;
  matchings 1..K-2 strictly increasing in lexicographic code and different from sigma.
All listed matchings must be stable (same clause as v1).  K counts M0 and Mz.
NOTE: this model asks for an instance with >= K stable matchings whose (M0, Mz) has the given cycle type; an
infeasible answer for every derangement cycle type, together with the WLOG argument, shows M(n) < K.
Usage: cpsat_k2.py n K cycletype(e.g. 3,2) time_limit workers [outfile]
"""
import sys, time
from ortools.sat.python import cp_model

n, K = int(sys.argv[1]), int(sys.argv[2])
ctype = [int(c) for c in sys.argv[3].split(",")]
tl, workers = float(sys.argv[4]), int(sys.argv[5])
out = sys.argv[6] if len(sys.argv) > 6 else None
assert sum(ctype) == n and min(ctype) >= 2
sigma = [0] * n
pos = 0
for c in ctype:
    for i in range(c):
        sigma[pos + i] = pos + (i + 1) % c
    pos += c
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
    md.Add(x[K - 1][m][sigma[m]] == 1)
sinv = [0] * n
for m in R:
    sinv[sigma[m]] = m
for k in range(1, K - 1):
    for m in R:
        for w in R:
            if w != m:      # man m prefers woman m (M0 partner) to w
                md.AddImplication(x[k][m][w], pm[m][m][w])
            if w != sigma[m]:  # man m prefers w to his Mz partner
                md.AddImplication(x[k][m][w], pm[m][w][sigma[m]])
            if m != w:      # woman w prefers m to her M0 partner (man w)
                md.AddImplication(x[k][m][w], pw[w][m][w])
            if m != sinv[w]:  # woman w prefers her Mz partner to m
                md.AddImplication(x[k][m][w], pw[w][sinv[w]][m])
for m in R:  # M0 vs Mz themselves
    md.Add(pm[m][m][sigma[m]] == 1)
for w in R:
    md.Add(pw[w][sinv[w]][w] == 1)
code_sigma = sum(sigma[m] * n ** (n - 1 - m) for m in R)
for k in range(1, K - 2):
    md.Add(codes[k] + 1 <= codes[k + 1])
code_id = sum(m * n ** (n - 1 - m) for m in R)
if K >= 3:
    md.Add(codes[1] >= code_id + 1)  # identity is the lexicographically smallest permutation
for k in range(1, K - 1):
    md.Add(codes[k] != code_sigma)
s = cp_model.CpSolver()
s.parameters.max_time_in_seconds = tl
s.parameters.num_workers = workers
t = time.time()
st = s.Solve(md)
print(f"n={n} K={K} ctype={ctype} status={s.StatusName(st)} wall={time.time()-t:.1f}s")
sys.stdout.flush()
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and out:
    def order(P, a):
        return sorted(R, key=lambda b: -sum(s.Value(P[a][b][c]) for c in R if c != b))
    with open(out, "w") as f:
        f.write(f"# CP-SAT v2 instance with >= {K} stable matchings (n={n}, Mz cycle type {ctype})\n{n}\n")
        for m in R:
            f.write(" ".join(str(b + 1) for b in order(pm, m)) + "\n")
        for w in R:
            f.write(" ".join(str(b + 1) for b in order(pw, w)) + "\n")
