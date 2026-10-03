#!/usr/bin/env python3
"""A5 (2026-10-03): orbit pruning of challenger maps under S_m for the general m = 8 branch-and-Farkas search,
evaluated with Knuth's tree-size estimator (random root-to-leaf probes).

Same node semantics as work/A3_farkas_branch_search/search2.py (LP(f) with pair rows for f and aggregated rows
sum_{c not in W} P_x(c,W) >= t for W not in dom f; prune iff t* < 1/2; branch on the committee W minimising
max_c P_x(c,W)), root f({0,1,2}) = 3.
New: at a node with partial map f and branching committee W, children c and c' are equivalent when some
pi in Stab(f) with pi(W) = W maps c to c' (then f+{W->c} and f+{W->c'} are isomorphic maps, so only one orbit
representative per orbit needs a subtree).  Stab(f) is computed exactly over all m! relabellings.

A probe picks a child c uniformly among the m-3 challengers; the plain-tree estimate weights each level by m-3,
the orbit-pruned estimate by (m-3)/|orbit(c)| (unbiased Knuth/importance estimator for both trees, because the
subtrees below equivalent children are isomorphic).  Pruning decisions in the probe use the LP value only
(t* < 1/2 - 1e-7); no certificates are produced: this is an ESTIMATE, not a proof.
Usage: python3 knuth_orbit.py m seconds seed out.json
"""
import sys, json, time, random
from itertools import combinations, permutations
import numpy as np
import highspy

m = int(sys.argv[1]); TL = float(sys.argv[2]); seed = int(sys.argv[3]); out = sys.argv[4]
K = 3
rnd = random.Random(seed)
cands = list(range(m))
committees = list(combinations(cands, K))
pairs = [(W, c) for W in committees for c in cands if c not in W]
pidx = {p: i for i, p in enumerate(pairs)}
widx = {W: i for i, W in enumerate(committees)}
prefixes = list(permutations(cands, m - K))
N = len(prefixes); P = len(pairs)
pre = np.array(prefixes, dtype=np.int64)
pos = np.full((N, m), m, dtype=np.int64)
for t in range(m - K):
    pos[np.arange(N), pre[:, t]] = t
A = np.zeros((P, N), dtype=np.int64)
for i, (W, c) in enumerate(pairs):
    A[i] = (pos[:, c] < np.minimum.reduce([pos[:, w] for w in W])).astype(np.int64)
AGG = np.zeros((len(committees), N), dtype=np.int64)
for i, (W, c) in enumerate(pairs):
    AGG[widx[W]] += A[i]
# permutation action on pairs (vectorised): code(W,c) = bitmask(W) * m + c
perms = np.array(list(permutations(cands)), dtype=np.int64)
lut = -np.ones((1 << m) * m, dtype=np.int64)
for i, (W, c) in enumerate(pairs):
    lut[sum(1 << w for w in W) * m + c] = i
ptab = np.zeros((len(perms), P), dtype=np.int32)
for i, (W, c) in enumerate(pairs):
    mask = sum((1 << perms[:, w]) for w in W)
    ptab[:, i] = lut[mask * m + perms[:, c]]
assert (ptab >= 0).all()
print(f"m={m}: N={N} prefix classes, P={P} pairs, perm table built", flush=True)

h = highspy.Highs()
h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1); h.setOptionValue("presolve", "off")
inf = highspy.kHighsInf
for j in range(N):
    h.addCol(0.0, 0.0, inf, 0, [], [])
h.addCol(-1.0, -inf, inf, 0, [], [])
tcol = N
h.addRow(1.0, 1.0, N, np.arange(N, dtype=np.int32), np.ones(N))
for M in (A, AGG):
    for i in range(M.shape[0]):
        nz = np.nonzero(M[i])[0]
        h.addRow(-inf, inf, len(nz) + 1, np.append(nz, tcol).astype(np.int32), np.append(M[i][nz].astype(float), -1.0))
nlp = [0]


def solve(assign):
    act = {1 + pidx[(W, c)] for W, c in assign.items()} | {1 + P + widx[W] for W in committees if W not in assign}
    for r in range(1, 1 + P + len(committees)):
        h.changeRowBounds(r, 0.0 if r in act else -inf, inf)
    h.run(); nlp[0] += 1
    sol = h.getSolution()
    return sol.col_value[tcol], np.array(sol.col_value[:N])


def stabiliser(pids):
    s = np.sort(np.array(pids, dtype=np.int32))
    img = np.sort(ptab[:, s], axis=1)
    return np.nonzero((img == s[None, :]).all(axis=1))[0]


def probe():
    assign = {(0, 1, 2): 3}
    w_plain = 1.0; w_orb = 1.0
    est_plain = 0.0; est_orb = 0.0
    depth = 0; stab_sizes = []; orbit_sizes = []
    while True:
        est_plain += w_plain; est_orb += w_orb
        t, x = solve(assign)
        if t < 0.5 - 1e-7:
            return dict(depth=depth, est_plain=est_plain, est_orb=est_orb, stab=stab_sizes, orb=orbit_sizes, leaf="pruned")
        best = None
        for W in committees:
            if W in assign:
                continue
            val = max(float(A[pidx[(W, c)]] @ x) for c in cands if c not in W)
            if best is None or val < best[0]:
                best = (val, W)
        if best is None or best[0] >= 0.5 - 1e-9:
            return dict(depth=depth, est_plain=est_plain, est_orb=est_orb, stab=stab_sizes, orb=orbit_sizes, leaf="CANDIDATE")
        W = best[1]
        st = stabiliser([pidx[p] for p in assign.items()])
        Wset = np.array(W)
        keepW = st[(np.sort(perms[st][:, Wset], axis=1) == np.sort(Wset)[None, :]).all(axis=1)]
        chal = [c for c in cands if c not in W]
        c = rnd.choice(chal)
        orbit = set(int(v) for v in perms[keepW, c])
        stab_sizes.append(len(st)); orbit_sizes.append(len(orbit))
        w_plain *= len(chal)
        w_orb *= len(chal) / len(orbit)
        assign = dict(assign); assign[W] = c
        depth += 1


t0 = time.time(); res = []
while time.time() - t0 < TL:
    r = probe(); res.append(r)
    if len(res) % 25 == 0:
        ep = np.array([q["est_plain"] for q in res]); eo = np.array([q["est_orb"] for q in res])
        print(f"probes={len(res)} lp={nlp[0]} t={time.time()-t0:.0f}s  plain mean={ep.mean():.3g} (se {ep.std()/len(ep)**.5:.2g})"
              f"  orbit mean={eo.mean():.3g} (se {eo.std()/len(eo)**.5:.2g})  maxdepth={max(q['depth'] for q in res)}", flush=True)
        json.dump({"m": m, "seed": seed, "probes": res, "lp": nlp[0], "seconds": time.time() - t0}, open(out, "w"))
json.dump({"m": m, "seed": seed, "probes": res, "lp": nlp[0], "seconds": time.time() - t0}, open(out, "w"))
print("DONE", len(res), "probes", f"{time.time()-t0:.0f}s", flush=True)
