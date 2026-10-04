#!/usr/bin/env python3
"""A2 (search code): cutting-plane LP with simple cycle (Odijk-type) inequalities in slack space.
For a simple cycle C with forward arcs C+, backward arcs C-, r = (-sum_C+ l + sum_C- l) mod T, r != 0, every integer
feasible slack vector satisfies  (T-r) sum_{C+} s_a + r sum_{C-} s_a >= r (T-r)   (proof in verification/SPEC.md).
LP: min w.s, 0<=s<=cap, plus separated cuts. Separation: fundamental cycles of a minimum spanning tree w.r.t. the
current LP slack (plus randomly perturbed trees). Output: certificate = list of (cycle, multiplier y_C) from the LP
duals, for the exact verifier. Usage: cut_lp.py INSTANCE SECONDS OUTCERT"""
import sys, time, json, random
import numpy as np, highspy
T = 60
inst, budget, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
random.seed(1)
acts = [list(map(int, l.split(';'))) for l in open(inst) if l.strip() and not l.startswith('#')]
ids = [a[0] for a in acts]; O = [a[1] for a in acts]; H = [a[2] for a in acts]
L = [a[3] for a in acts]; cap = [a[4] - a[3] for a in acts]; W = [a[5] for a in acts]; m = len(acts)
h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 2)
inf = highspy.kHighsInf
for i in range(m):
    h.addVar(0, cap[i]); 
h.changeColsCost(m, np.arange(m, dtype=np.int32), np.array(W, dtype=float))
def fundamental_cycles(keyvals):
    par = list(range(max(max(O), max(H)) + 1))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    tree = []
    for i in sorted(range(m), key=lambda i: keyvals[i]):
        a, b = find(O[i]), find(H[i])
        if a != b: par[a] = b; tree.append(i)
    adj = {}
    for i in tree:
        adj.setdefault(O[i], []).append((H[i], i, +1)); adj.setdefault(H[i], []).append((O[i], i, -1))
    parent = {}; depth = {}
    for r0 in adj:
        if r0 in parent: continue
        parent[r0] = None; depth[r0] = 0; st = [r0]
        while st:
            v = st.pop()
            for nb, i, sg in adj[v]:
                if nb not in parent: parent[nb] = (v, i, sg); depth[nb] = depth[v] + 1; st.append(nb)
    ts = set(tree); cyc = []
    for i in range(m):
        if i in ts: continue
        u, v = H[i], O[i]
        a, b = u, v; pa = []; pb = []
        while depth[a] > depth[b]: p, j, sg = parent[a]; pa.append((j, -sg)); a = p
        while depth[b] > depth[a]: p, j, sg = parent[b]; pb.append((j, -sg)); b = p
        while a != b:
            p, j, sg = parent[a]; pa.append((j, -sg)); a = p
            p, j, sg = parent[b]; pb.append((j, -sg)); b = p
        cyc.append([(i, +1)] + pa + [(j, -s) for (j, s) in reversed(pb)])
    return cyc
cuts = []; seen = set()
def add_cuts(cycles, s):
    new = 0
    for c in cycles:
        r = (-sum(sg * L[j] for j, sg in c)) % T
        if r == 0: continue
        coef = {j: (T - r) if sg > 0 else r for j, sg in c}
        lhs = sum(coef[j] * s[j] for j in coef)
        if lhs < r * (T - r) - 1e-6:
            k = tuple(sorted((j, sg) for j, sg in c))
            if k in seen: continue
            seen.add(k); cuts.append(c)
            idx = np.array(list(coef), dtype=np.int32); val = np.array([coef[j] for j in coef], dtype=float)
            h.addRow(r * (T - r), inf, len(idx), idx, val); new += 1
    return new
t0 = time.time(); s = np.zeros(m); rnd = 0; log = []
while time.time() - t0 < budget:
    keys = [(s[i] + (random.random() * 0.5 if rnd % 3 else 0), -W[i]) for i in range(m)]
    new = add_cuts(fundamental_cycles(keys), s)
    if new == 0 and rnd % 3 == 0 and rnd > 0:
        new = sum(add_cuts(fundamental_cycles([(s[i] + random.random() * 3, -W[i]) for i in range(m)]), s) for _ in range(3))
        if new == 0: print('no violated cuts found'); break
    h.run(); sol = h.getSolution(); s = np.array(sol.col_value); obj = h.getInfo().objective_function_value
    rnd += 1; log.append((rnd, round(time.time() - t0, 1), len(cuts), obj))
    print('round', rnd, 't', round(time.time() - t0, 1), 'cuts', len(cuts), 'new', new, 'LP', round(obj), flush=True)
duals = list(h.getSolution().row_dual)
cert = {'instance': inst.split('/')[-1], 'period': T, 'lp_obj_float': obj, 'cuts': [
    {'cycle': [[ids[j], sg] for j, sg in c], 'y': duals[k]} for k, c in enumerate(cuts) if duals[k] > 1e-12]}
json.dump(cert, open(out, 'w')); json.dump(log, open(out + '.log.json', 'w'))
print('wrote', out, 'cuts with positive dual', len(cert['cuts']), 'LP', obj)
