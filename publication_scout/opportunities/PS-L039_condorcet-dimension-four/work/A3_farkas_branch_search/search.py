#!/usr/bin/env python3
"""Branch-and-Farkas search for elections of Condorcet dimension >= 4 with m candidates
(fractional profiles = arbitrary finite electorates, by homogeneity).

Dimension >= 4  <=>  there is a distribution x over rankings such that for EVERY 3-set W some c not in W
has P_x(c,W) := x{ s : c above all of W in s } >= 1/2.
Equivalently: there is a challenger map f : W -> c such that the LP
     x >= 0, sum x = 1, P_x(f(W),W) >= 1/2 for all W
is feasible.  We branch on f (choosing at each node the committee that the current LP optimum covers
worst) and prune a node with partial map f when
     t*(f) = max_x min_{W in dom f} P_x(f(W),W) < 1/2,
recording the Farkas/LP-dual certificate y >= 0 on dom f (integers) with
     max_s sum_W y_W [f(W) >_s W]  <  (1/2) sum_W y_W ,
verified here in exact integer arithmetic over prefix classes. A node whose certificate fails exact
verification is NOT pruned (it is branched further), so pruning is sound.
Root symmetry: WLOG f({0,1,2}) = 3 (relabel candidates).

Rankings are grouped by their top (m-3) prefix: whether c >_s W (|W| = 3) depends only on that prefix.

Usage: python3 search.py m [out.json]
"""
import sys, json, time
from itertools import combinations, permutations
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog

m = int(sys.argv[1])
out = sys.argv[2] if len(sys.argv) > 2 else f"tree_m{m}.json"
K = 3
cands = range(m)
committees = list(combinations(cands, K))
cidx = {W: i for i, W in enumerate(committees)}
prefixes = list(permutations(cands, m - K))
N = len(prefixes)
# cover[W][c] = boolean vector over prefixes
cover = {}
for W in committees:
    for c in cands:
        if c in W:
            continue
        v = np.zeros(N, dtype=np.int64)
        for j, p in enumerate(prefixes):
            if c in p:
                pc = p.index(c)
                if all((w not in p) or p.index(w) > pc for w in W):
                    v[j] = 1
        cover[(W, c)] = v
print(f"m={m}: {len(committees)} committees, {N} prefix classes", flush=True)

stats = dict(lp=0, nodes=0, leaves=0, cert_fail=0, found=0)
t0 = time.time()


AGG = True
aggrow = {W: sum(cover[(W, c)] for c in cands if c not in W) for W in committees}


def rowvec(key):
    W, c = key
    return aggrow[W] if c is None else cover[(W, c)]


def solve_lp(assign):
    """max t s.t. A x >= t, sum x = 1. Returns t*, x*, y (dual weights on rows)."""
    keys = list(assign.items())
    if AGG:
        keys += [(W, None) for W in committees if W not in assign]
    A = np.array([rowvec(k) for k in keys], dtype=float)
    r = len(keys)
    cobj = np.zeros(N + 1); cobj[-1] = -1.0
    A_ub = np.hstack([-A, np.ones((r, 1))])
    b_ub = np.zeros(r)
    A_eq = np.zeros((1, N + 1)); A_eq[0, :N] = 1
    res = linprog(cobj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=[1.0],
                  bounds=[(0, None)] * N + [(None, None)], method="highs",
                  options={"presolve": True})
    stats["lp"] += 1
    assert res.status == 0, res.message
    y = -res.ineqlin.marginals
    return -res.fun, res.x[:N], keys, y


def exact_cert(keys, y):
    """rationalise y and check max coverage < half the mass, exactly."""
    y = np.clip(y, 0, None)
    if y.sum() <= 0:
        return None
    y = y / y.sum()
    for den in (10**4, 10**6, 10**8):
        fr = [Fraction(float(v)).limit_denominator(den) for v in y]
        L = 1
        for f in fr:
            L = L * f.denominator // np.gcd(L, f.denominator)
        yi = [int(f * L) for f in fr]
        if L > 2**40:
            continue
        cov = np.zeros(N, dtype=object)
        cov = sum(yi[i] * rowvec(keys[i]).astype(object) for i in range(len(keys)) if yi[i])
        if isinstance(cov, int):
            continue
        if 2 * max(cov) < sum(yi):
            return [[list(keys[i][0]), (-1 if keys[i][1] is None else keys[i][1]), yi[i]] for i in range(len(keys)) if yi[i]]
    return None


def worst_committee(x, assign):
    best = None
    for W in committees:
        if W in assign:
            continue
        val = max(float(cover[(W, c)] @ x) for c in cands if c not in W)
        if best is None or val < best[0]:
            best = (val, W)
    return best


def node(assign):
    stats["nodes"] += 1
    if stats["nodes"] % 200 == 0:
        print(f"  nodes={stats['nodes']} leaves={stats['leaves']} lp={stats['lp']} depth={len(assign)} "
              f"t={time.time()-t0:.0f}s", flush=True)
    t, x, keys, y = solve_lp(assign)
    if t < 0.5 - 1e-7:
        cert = exact_cert(keys, y)
        if cert is not None:
            stats["leaves"] += 1
            return {"cert": cert}
        stats["cert_fail"] += 1
    wc = worst_committee(x, assign)
    if wc is None:
        # all committees assigned and t >= 1/2 (approximately): candidate dimension-4 election
        stats["found"] += 1
        return {"candidate": True, "t": t, "x_support": [[list(prefixes[j]), float(x[j])] for j in range(N) if x[j] > 1e-9],
                "assign": [[list(W), c] for W, c in assign.items()]}
    if wc[0] >= 0.5 - 1e-9:
        stats["found"] += 1
        return {"candidate": True, "t": t, "partial": True,
                "x_support": [[list(prefixes[j]), float(x[j])] for j in range(N) if x[j] > 1e-9]}
    W = wc[1]
    children = {}
    for c in cands:
        if c in W:
            continue
        a2 = dict(assign); a2[W] = c
        children[str(c)] = node(a2)
    return {"W": list(W), "children": children}


root_assign = {(0, 1, 2): 3}
tree = {"m": m, "k": K, "root_assign": [[[0, 1, 2], 3]], "tree": node(root_assign)}
tree["stats"] = stats
tree["seconds"] = time.time() - t0
json.dump(tree, open(out, "w"))
print("DONE", stats, f"{time.time()-t0:.1f}s", flush=True)
