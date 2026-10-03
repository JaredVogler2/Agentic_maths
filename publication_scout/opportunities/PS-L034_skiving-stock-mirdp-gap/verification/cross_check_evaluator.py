"""Cross-check of the search evaluator (work/ssp_core.py) against a second, independent implementation:
z_LP by scipy/HiGHS (1 thread) over ALL packing patterns enumerated by brute force, then rationalised and checked
exactly by complementary reasoning is NOT attempted here: we compare floats to 1e-7; z_IP by CP-SAT (1 worker)
maximisation with OPTIMAL status. Random sample from the exhaustive region L in [3,16], n in [2,8].
usage: python3 cross_check_evaluator.py N seed"""
import sys, random, itertools, math
from collections import Counter
import numpy as np
from scipy.optimize import linprog
from ortools.sat.python import cp_model
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/work')
from ssp_core import solve_lp, solve_ip

def lp2(l, L, b):
    pats = []
    for a in itertools.product(*[range(math.ceil(L / v) + 1) for v in l]):
        s = sum(x * y for x, y in zip(a, l))
        if s >= L and all(s - l[i] < L for i in range(len(l)) if a[i]):
            pats.append(a)
    A = np.array(pats, dtype=float).T
    r = linprog(-np.ones(len(pats)), A_ub=A, b_ub=np.array(b, float), bounds=(0, None), method="highs")
    return -r.fun

def ip2(l, L, b):
    m = len(l); K = sum(x * y for x, y in zip(l, b)) // L
    md = cp_model.CpModel()
    use = [md.NewBoolVar(f"u{k}") for k in range(K)]
    c = [[md.NewIntVar(0, b[i], "") for i in range(m)] for k in range(K)]
    for i in range(m): md.Add(sum(c[k][i] for k in range(K)) <= b[i])
    for k in range(K): md.Add(sum(l[i] * c[k][i] for i in range(m)) >= L).OnlyEnforceIf(use[k])
    md.Maximize(sum(use))
    s = cp_model.CpSolver(); s.parameters.num_workers = 1
    st = s.Solve(md); assert st == cp_model.OPTIMAL
    return int(round(s.ObjectiveValue()))

N, seed = int(sys.argv[1]), int(sys.argv[2]); rng = random.Random(seed); bad = 0
for t in range(N):
    L = rng.randint(3, 16); n = rng.randint(2, 8)
    items = [rng.randint(1, L - 1) for _ in range(n)]
    cnt = Counter(items); l = tuple(sorted(cnt, reverse=True)); b = tuple(cnt[v] for v in l)
    z1 = solve_lp(l, L, b)[0]; i1 = solve_ip(l, L, b)[0]
    z2 = lp2(l, L, b); i2 = ip2(l, L, b) if sum(x*y for x,y in zip(l,b)) >= L else 0
    if abs(float(z1) - z2) > 1e-7 or i1 != i2:
        bad += 1; print("MISMATCH", L, l, b, z1, z2, i1, i2)
print(f"instances cross-checked: {N}, mismatches: {bad}")
