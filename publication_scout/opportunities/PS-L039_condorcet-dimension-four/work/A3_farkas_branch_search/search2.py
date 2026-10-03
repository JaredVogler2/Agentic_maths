#!/usr/bin/env python3
"""Branch-and-Farkas search (v2: warm-started HiGHS + isomorphism caching) for an election with
m candidates and Condorcet dimension >= 4 (fractional profiles, i.e. any finite electorate).

dimension >= 4  <=>  exists x in Delta(rankings) and a challenger map f: W -> c (|W|=3, c not in W) with
P_x(f(W), W) >= 1/2 for all W, where P_x(c,W) = x{ s : c above every member of W }.

Node = partial map f.  LP(f):  max t  s.t.  P_x(f(W),W) >= t        (W in dom f)
                                              sum_{c not in W} P_x(c,W) >= t   (W not in dom f; valid relaxation
                                                                                 of max_c P_x(c,W) >= 1/2)
Prune if t* < 1/2 with an exact integer dual certificate y (rows of LP(f)):
      max over rankings of  sum_r y_r a_r(s)  <  (1/2) sum_r y_r.
Isomorphism: candidate relabellings act on maps f; a node whose map is the image of an already refuted
node's map is refuted (stored as an 'iso' leaf with the permutation).
Root: WLOG f({0,1,2}) = 3.
Rankings grouped by their top (m-3) prefix (c >_s W for |W|=3 depends only on it).
Usage: python3 search2.py m out.json
"""
import sys, json, time
from itertools import combinations, permutations
from fractions import Fraction
from math import gcd
import numpy as np
import highspy

m = int(sys.argv[1]); out = sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 3
cands = list(range(m))
committees = list(combinations(cands, K))
pairs = [(W, c) for W in committees for c in cands if c not in W]
pidx = {p: i for i, p in enumerate(pairs)}
widx = {W: i for i, W in enumerate(committees)}
prefixes = list(permutations(cands, m - K))
N = len(prefixes)
P = len(pairs)
A = np.zeros((P, N), dtype=np.int64)
for j, p in enumerate(prefixes):
    pos = {c: i for i, c in enumerate(p)}
    for i, (W, c) in enumerate(pairs):
        if c in pos and all(w not in pos or pos[w] > pos[c] for w in W):
            A[i, j] = 1
AGG = np.zeros((len(committees), N), dtype=np.int64)
for i, (W, c) in enumerate(pairs):
    AGG[widx[W]] += A[i]
print(f"m={m}: {len(committees)} committees, {P} pairs, {N} prefix classes", flush=True)

# permutation action on pairs for isomorphism
perms = np.array(list(permutations(cands)), dtype=np.int64)
ptab = np.zeros((len(perms), P), dtype=np.int32)
for i, (W, c) in enumerate(pairs):
    imgW = np.sort(perms[:, list(W)], axis=1)
    imgc = perms[:, c]
    for r in range(len(perms)):
        ptab[r, i] = pidx[(tuple(int(v) for v in imgW[r]), int(imgc[r]))]
print("perm table built", flush=True)

# ---- HiGHS model: cols x_0..x_{N-1}, t ; rows: 0 = sum x ; 1..P pair rows ; P+1.. agg rows
h = highspy.Highs()
h.setOptionValue("output_flag", False)
h.setOptionValue("threads", 1)
h.setOptionValue("presolve", "off")
inf = highspy.kHighsInf
for j in range(N):
    h.addCol(0.0, 0.0, inf, 0, [], [])
h.addCol(-1.0, -inf, inf, 0, [], [])
tcol = N
h.addRow(1.0, 1.0, N, np.arange(N, dtype=np.int32), np.ones(N))
for M in (A, AGG):
    for i in range(M.shape[0]):
        nz = np.nonzero(M[i])[0]
        idx = np.append(nz, tcol).astype(np.int32)
        val = np.append(M[i][nz].astype(float), -1.0)
        h.addRow(-inf, inf, len(idx), idx, val)
ROW_PAIR0 = 1
ROW_AGG0 = 1 + P


def set_row(r, active):
    h.changeRowBounds(r, 0.0 if active else -inf, inf)


stats = dict(lp=0, nodes=0, leaves=0, iso=0, cert_fail=0, found=0)
t0 = time.time()
cache = {}      # canonical form -> (node id, perm index)
next_id = [0]


def canon(pair_ids):
    img = np.sort(ptab[:, pair_ids], axis=1)
    # lexicographic min row
    order = np.lexsort(img.T[::-1])
    r = int(order[0])
    return img[r].tobytes(), r


def lp_rows(assign):
    rows = [(ROW_PAIR0 + pidx[(W, c)], A[pidx[(W, c)]], ("p", W, c)) for W, c in assign.items()]
    rows += [(ROW_AGG0 + widx[W], AGG[widx[W]], ("a", W, -1)) for W in committees if W not in assign]
    return rows


def solve(assign):
    rows = lp_rows(assign)
    for r in range(1, 1 + P + len(committees)):
        pass
    active = set(r for r, _, _ in rows)
    for r in range(1, 1 + P + len(committees)):
        set_row(r, r in active)
    h.run()
    stats["lp"] += 1
    assert h.getModelStatus() == highspy.HighsModelStatus.kOptimal, h.getModelStatus()
    sol = h.getSolution()
    x = np.array(sol.col_value[:N])
    t = sol.col_value[tcol]
    rd = np.array(sol.row_dual)
    y = np.array([abs(rd[r]) for r, _, _ in rows])
    return t, x, rows, y


def exact_cert(rows, y):
    y = np.clip(y, 0, None)
    if y.sum() <= 0:
        return None
    y = y / y.sum()
    for den in (10**4, 10**6, 10**8):
        fr = [Fraction(float(v)).limit_denominator(den) for v in y]
        L = 1
        for f in fr:
            L = L * f.denominator // gcd(L, f.denominator)
        if L > 2**40:
            continue
        yi = [int(f * L) for f in fr]
        cov = np.zeros(N, dtype=np.int64)
        for (r, vec, tag), w in zip(rows, yi):
            if w:
                cov += w * vec
        if 2 * int(cov.max()) < sum(yi):
            return [[tag[0], list(tag[1]), tag[2], w] for (r, vec, tag), w in zip(rows, yi) if w]
    return None


def node(assign):
    nid = next_id[0]; next_id[0] += 1
    stats["nodes"] += 1
    if stats["nodes"] % 500 == 0:
        print(f"  nodes={stats['nodes']} leaves={stats['leaves']} iso={stats['iso']} depth={len(assign)} "
              f"t={time.time()-t0:.0f}s", flush=True)
    pids = sorted(pidx[(W, c)] for W, c in assign.items())
    key, r = canon(pids)
    if key in cache:
        ref, rref = cache[key]
        # sigma = perm_ref^{-1} o perm_r maps this map onto the referenced map
        inv = np.argsort(perms[rref])
        sigma = [int(inv[perms[r][v]]) for v in range(m)]
        stats["iso"] += 1
        return {"id": nid, "iso": ref, "sigma": sigma}
    t, x, rows, y = solve(assign)
    res = None
    if t < 0.5 - 1e-7:
        cert = exact_cert(rows, y)
        if cert is not None:
            stats["leaves"] += 1
            res = {"id": nid, "cert": cert}
        else:
            stats["cert_fail"] += 1
    if res is None:
        best = None
        for W in committees:
            if W in assign:
                continue
            val = max(float(A[pidx[(W, c)]] @ x) for c in cands if c not in W)
            if best is None or val < best[0]:
                best = (val, W)
        if best is None or best[0] >= 0.5 - 1e-9:
            stats["found"] += 1
            sup = [[list(prefixes[j]), float(x[j])] for j in range(N) if x[j] > 1e-9]
            json.dump({"candidate_profile": sup, "t": t}, open(out + f".candidate{stats['found']}.json", "w"))
            return {"id": nid, "candidate": True}
        W = best[1]
        ch = {}
        for c in cands:
            if c in W:
                continue
            a2 = dict(assign); a2[W] = c
            ch[str(c)] = node(a2)
        res = {"id": nid, "W": list(W), "children": ch}
    if stats["found"] == 0:
        cache[key] = (nid, r)
    return res


R0 = tuple(range(K))
tree = {"m": m, "k": K, "root_assign": [[list(R0), K]], "tree": node({R0: K})}
tree["stats"] = stats
tree["seconds"] = time.time() - t0
json.dump(tree, open(out, "w"))
print("DONE", stats, f"{time.time()-t0:.1f}s", flush=True)
