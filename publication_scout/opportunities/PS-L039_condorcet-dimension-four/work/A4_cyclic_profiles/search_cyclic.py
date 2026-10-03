#!/usr/bin/env python3
"""Branch-and-Farkas search restricted to CYCLIC profiles: x(s) = x(rho s) where rho relabels every candidate
v -> v+1 (mod m) in the ranking.  For such x, P_x(c,W) = P_x(c+j, W+j), so the dimension >= k+1 condition need
only hold for one committee per rotation orbit, with an equivariant challenger map.

Variables: x_o = total mass of a rotation orbit o of top-(m-k) prefixes (orbits are free, size m).
P_x(c,W) = (1/m) sum_o x_o * A[(W,c)][o]   with A[(W,c)][o] = #{s in o : c above all of W}.
Rows: pair rows A[(W,f(W))] (W an orbit representative in dom f) and aggregated rows sum_c A[(W,c)]
for representatives not in dom f; all >= t.  Prune if t* < m/2 with exact integer certificate
   2 * max_o (sum_r y_r A_r[o]) < m * sum_r y_r.
No symmetry fixing at the root (the root branches over all challengers of the orbit of {0..k-1}).
Usage: python3 search_cyclic.py m k out.json [time_limit_s]
"""
import sys, json, time
from itertools import combinations, permutations
from fractions import Fraction
from math import gcd
import numpy as np
import highspy

m = int(sys.argv[1]); K = int(sys.argv[2]); out = sys.argv[3]
TL = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
cands = list(range(m))


def rot(W, j):
    return tuple(sorted((w + j) % m for w in W))


reps = []
seen = set()
for W in combinations(cands, K):
    if W in seen:
        continue
    orb = {rot(W, j) for j in range(m)}
    seen |= orb
    reps.append(min(orb))
# prefix orbit representatives: canonical = rotate so that first element is 0
L = m - K
orbs = [p for p in permutations(cands, L) if p[0] == 0]
N = len(orbs)
print(f"m={m} k={K}: {len(reps)} committee orbits, {N} prefix orbits", flush=True)
pairs = [(W, c) for W in reps for c in cands if c not in W]
pidx = {p: i for i, p in enumerate(pairs)}
A = np.zeros((len(pairs), N), dtype=np.int64)
orbarr = np.array(orbs, dtype=np.int64)            # N x L
for j in range(m):
    q = (orbarr + j) % m
    pos = np.full((N, m), L, dtype=np.int64)        # absent from prefix -> position L (below all prefix entries)
    rows_ = np.arange(N)
    for t in range(L):
        pos[rows_, q[:, t]] = t
    for i, (W, c) in enumerate(pairs):
        A[i] += (pos[:, c] < np.minimum.reduce([pos[:, w] for w in W])).astype(np.int64)
widx = {W: i for i, W in enumerate(reps)}
AGG = np.zeros((len(reps), N), dtype=np.int64)
for i, (W, c) in enumerate(pairs):
    AGG[widx[W]] += A[i]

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
P = len(pairs)
stats = dict(lp=0, nodes=0, leaves=0, cert_fail=0, found=0)
t0 = time.time()


class Timeout(Exception):
    pass


def rows_of(assign):
    rows = [(1 + pidx[(W, c)], A[pidx[(W, c)]], ("p", W, c)) for W, c in assign.items()]
    rows += [(1 + P + widx[W], AGG[widx[W]], ("a", W, -1)) for W in reps if W not in assign]
    return rows


def solve(assign):
    rows = rows_of(assign)
    act = {r for r, _, _ in rows}
    for r in range(1, 1 + P + len(reps)):
        h.changeRowBounds(r, 0.0 if r in act else -inf, inf)
    h.run(); stats["lp"] += 1
    assert h.getModelStatus() == highspy.HighsModelStatus.kOptimal
    sol = h.getSolution()
    return sol.col_value[tcol], np.array(sol.col_value[:N]), rows, np.abs(np.array([sol.row_dual[r] for r, _, _ in rows]))


def exact_cert(rows, y):
    y = np.clip(y, 0, None)
    if y.sum() <= 0:
        return None
    y = y / y.sum()
    for den in (10**4, 10**6, 10**8):
        fr = [Fraction(float(v)).limit_denominator(den) for v in y]
        Lc = 1
        for f in fr:
            Lc = Lc * f.denominator // gcd(Lc, f.denominator)
        if Lc > 2**36:
            continue
        yi = [int(f * Lc) for f in fr]
        cov = np.zeros(N, dtype=np.int64)
        for (r, vec, tag), w in zip(rows, yi):
            if w:
                cov += w * vec
        if 2 * int(cov.max()) < m * sum(yi):
            return [[tag[0], list(tag[1]), tag[2], w] for (r, vec, tag), w in zip(rows, yi) if w]
    return None


def node(assign):
    stats["nodes"] += 1
    if time.time() - t0 > TL:
        raise Timeout()
    if stats["nodes"] % 500 == 0:
        print(f"  nodes={stats['nodes']} leaves={stats['leaves']} depth={len(assign)} t={time.time()-t0:.0f}s", flush=True)
    t, x, rows, y = solve(assign)
    if t < m / 2 - 1e-6:
        cert = exact_cert(rows, y)
        if cert is not None:
            stats["leaves"] += 1
            return {"cert": cert}
        stats["cert_fail"] += 1
    best = None
    for W in reps:
        if W in assign:
            continue
        val = max(float(A[pidx[(W, c)]] @ x) for c in cands if c not in W)
        if best is None or val < best[0]:
            best = (val, W)
    if best is None or best[0] >= m / 2 - 1e-6:
        stats["found"] += 1
        sup = [[list(orbs[j]), float(x[j])] for j in range(N) if x[j] > 1e-9]
        json.dump({"m": m, "k": K, "orbit_profile": sup, "t_over_m": t / m}, open(out + ".candidate.json", "w"))
        raise StopIteration
    W = best[1]
    ch = {}
    for c in cands:
        if c in W:
            continue
        a2 = dict(assign); a2[W] = c
        ch[str(c)] = node(a2)
    return {"W": list(W), "children": ch}


status = "refuted"
try:
    tr = node({})
except StopIteration:
    status = "candidate_found"; tr = None
except Timeout:
    status = "timeout"; tr = None
res = {"m": m, "k": K, "class": "cyclic", "status": status, "stats": stats, "seconds": time.time() - t0, "tree": tr}
json.dump(res, open(out, "w"))
print("DONE", status, stats, f"{time.time()-t0:.1f}s", flush=True)
