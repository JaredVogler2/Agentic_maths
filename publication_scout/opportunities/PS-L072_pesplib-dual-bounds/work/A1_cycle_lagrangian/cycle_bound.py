#!/usr/bin/env python3
"""A1 (search code): Lagrangian cycle-decomposition lower bound for PESP weighted slack.
For a family of simple cycles C (fundamental cycles of a spanning tree) and a split of each arc weight
w_a = sum_C w^C_a (+ residual >= 0), LB = sum_C m_C(w^C), where m_C(v) = min v.s over s in [0,cap] on C with
sum_{C+} s - sum_{C-} s == r_C (mod T). Shares are optimised by projected supergradient ascent (floats), then
rounded DOWN to integers over a common denominator D and written as a certificate for the exact verifier.
Usage: cycle_bound.py INSTANCE TREEKEY ITERS OUTCERT"""
import sys, json, time, random
import numpy as np
T = 60
import os
ETA0 = float(os.environ.get("ETA0", "2")); DECAY = float(os.environ.get("DECAY", "0.97"))
inst, treekey, iters, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
acts = [list(map(int, l.split(';'))) for l in open(inst) if l.strip() and not l.startswith('#')]
# relaxation: drop arcs that are free (cap >= T-1) and weight 0 -- they never constrain anything relevant
keep = [a for a in acts if not (a[4] - a[3] >= T - 1 and a[5] == 0)]
print('arcs', len(acts), 'kept', len(keep))
ids = [a[0] for a in keep]; O = [a[1] for a in keep]; H = [a[2] for a in keep]
L = [a[3] for a in keep]; cap = [a[4] - a[3] for a in keep]; W = [a[5] for a in keep]
m = len(keep)
# spanning forest by Kruskal with key
def key(i):
    if treekey == 'cap': return (cap[i], W[i])
    if treekey == 'w': return (W[i], cap[i])
    if treekey == 'capw': return (cap[i] * (W[i] + 1), W[i])
    if treekey == 'negw': return (-W[i], cap[i])
    raise SystemExit('bad key')
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par.setdefault(par[x], par[x]); x = par[x]
    return x
order = sorted(range(m), key=key)
tree = set()
for i in order:
    a, b = find(O[i]), find(H[i])
    if a != b:
        par[a] = b; tree.add(i)
adj = {}
for i in tree:
    adj.setdefault(O[i], []).append((H[i], i, +1)); adj.setdefault(H[i], []).append((O[i], i, -1))
# root each component, parent pointers
parent = {}; depth = {}
for r in adj:
    if r in parent: continue
    parent[r] = None; depth[r] = 0; st = [r]
    while st:
        v = st.pop()
        for nb, i, sgn in adj[v]:
            if nb not in parent:
                parent[nb] = (v, i, sgn); depth[nb] = depth[v] + 1; st.append(nb)
def path_to_root_edges(v, stop):
    # returns list of (arc, sign) traversed going from v up to ancestor stop, sign relative to direction v->up
    res = []
    while v != stop:
        p, i, sgn = parent[v]
        # tree arc i oriented O->H; we move from v to p. If v==H[i] (sgn=+1 means child is head) moving against arc.
        res.append((i, -sgn)); v = p
    return res
def lca(u, v):
    while depth[u] > depth[v]: u = parent[u][0]
    while depth[v] > depth[u]: v = parent[v][0]
    while u != v: u = parent[u][0]; v = parent[v][0]
    return u
cycles = []
for i in range(m):
    if i in tree: continue
    # cycle: arc i forward O->H, then path H -> lca -> O
    u, v = H[i], O[i]
    if u not in parent or v not in parent:
        continue
    c = lca(u, v)
    up = path_to_root_edges(u, c)                 # H up to lca
    down = [(j, -s) for (j, s) in reversed(path_to_root_edges(v, c))]  # lca down to O
    cyc = [(i, +1)] + up + down
    cycles.append(cyc)
print('cycles', len(cycles), 'avg len', sum(map(len, cycles)) / len(cycles))
# per-cycle data
def rC(cyc):
    d = sum(sg * L[j] for j, sg in cyc)
    return (-d) % T
R = [rC(c) for c in cycles]
inc = {}
for ci, cyc in enumerate(cycles):
    for j, sg in cyc: inc.setdefault(j, []).append(ci)
share = [{j: W[j] / len(inc[j]) for j, sg in cyc} for cyc in cycles]
def cyc_min(ci, wv):
    cyc = cycles[ci]; r = R[ci]
    if r == 0: return 0.0, {}
    best = (float('inf'), None)
    for target, sgn in ((r, +1), (T - r, -1)):
        arcs = sorted((wv[j], j) for j, sg in cyc if sg == sgn)
        need = target; cost = 0.0; use = {}
        for wj, j in arcs:
            t = min(need, cap[j]);
            if t <= 0: continue
            cost += wj * t; use[j] = t; need -= t
            if need == 0: break
        if need == 0 and cost < best[0]: best = (cost, use)
    return best
t0 = time.time(); hist = []
bestval = -1; bestshare = None
for it in range(iters):
    val = 0.0; sol = []
    for ci in range(len(cycles)):
        c, use = cyc_min(ci, share[ci]); val += c; sol.append(use)
    hist.append(val)
    if val > bestval: bestval = val; bestshare = [dict(s) for s in share]
    if it % 10 == 0: print('it', it, 'LB(float)', round(val), 'time', round(time.time() - t0, 1), flush=True)
    eta = ETA0 * (DECAY ** it)
    # supergradient step on each arc's split, then project onto {share>=0, sum = W_j}
    for j, cl in inc.items():
        if len(cl) == 1 or W[j] == 0: continue
        g = [sol[ci].get(j, 0) for ci in cl]
        v = np.array([share[ci][j] + eta * gg for ci, gg in zip(cl, g)])
        # projection onto simplex scaled by W[j]
        u = np.sort(v)[::-1]; css = np.cumsum(u) - W[j]
        k = np.nonzero(u - css / np.arange(1, len(u) + 1) > 0)[0][-1]
        th = css[k] / (k + 1); v = np.maximum(v - th, 0)
        for ci, vv in zip(cl, v): share[ci][j] = float(vv)
print('best float LB', bestval)
# integer certificate: shares rounded down over denominator D (residual stays >= 0)
D = 1000
cert = {'instance': inst.split('/')[-1], 'period': T, 'denominator': D, 'treekey': treekey, 'iters': iters,
        'float_lb': bestval, 'cycles': []}
for ci, cyc in enumerate(cycles):
    sh = bestshare[ci]
    ent = [[ids[j], sg, int(np.floor(sh[j] * D))] for j, sg in cyc]
    cert['cycles'].append(ent)
json.dump(cert, open(out, 'w'))
json.dump(hist, open(out + '.hist.json', 'w'))
print('wrote', out, 'time', round(time.time() - t0, 1))
