#!/usr/bin/env python3
"""A3 (search code): as A2, but each fundamental cycle is separated with the best FLIP set F (arcs reversed:
l'=-u, u'=-l, slack cap-s), found by a DP over residues mod T; F empty gives the A2 simple cycle cut.
Original A2 doc follows.
A2: cutting-plane LP with simple cycle (Odijk-type) inequalities in slack space.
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
RHO = np.arange(1, T, dtype=float)
def best_flip(c, s):
    r0 = (-sum(sg * L[j] for j, sg in c)) % T
    dp = np.full((T - 1, T), np.inf); dp[:, 0] = 0.0; choices = []
    for j, sg in c:
        cu = ((T - RHO) if sg > 0 else RHO) * s[j]
        cf = (RHO if sg > 0 else (T - RHO)) * (cap[j] - s[j])
        sh = (-sg * cap[j]) % T
        a = dp + cu[:, None]; b = np.roll(dp, sh, axis=1) + cf[:, None]
        ch = b < a; choices.append((ch, sh)); dp = np.where(ch, b, a)
    q = (np.arange(1, T) - r0) % T
    cost = dp[np.arange(T - 1), q]; viol = RHO * (T - RHO) - cost
    k = int(np.argmax(viol))
    if viol[k] <= 1e-6 * max(1.0, RHO[k] * (T - RHO[k])): return None
    rho = k + 1; qq = q[k]; flips = []
    for (j, sg), (ch, sh) in zip(reversed(c), reversed(choices)):
        f = bool(ch[k, qq]); flips.append(f)
        if f: qq = (qq - sh) % T
    flips.reverse()
    return rho, flips
def add_cuts(cycles, s):
    new = 0
    for c in cycles:
        res = best_flip(c, s)
        if res is None: continue
        rho, flips = res
        key = tuple(sorted((j, sg, f) for (j, sg), f in zip(c, flips)))
        if key in seen: continue
        seen.add(key)
        coef = {}; const = 0.0
        for (j, sg), f in zip(c, flips):
            if not f: coef[j] = (T - rho) if sg > 0 else rho
            else:
                cc = rho if sg > 0 else (T - rho); coef[j] = -cc; const += cc * cap[j]
        cuts.append([(j, sg, int(f)) for (j, sg), f in zip(c, flips)])
        idx = np.array(list(coef), dtype=np.int32); val = np.array([coef[j] for j in coef], dtype=float)
        h.addRow(rho * (T - rho) - const, inf, len(idx), idx, val); new += 1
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
    {'cycle': [[ids[j], sg, f] for j, sg, f in c], 'y': duals[k]} for k, c in enumerate(cuts) if duals[k] > 1e-12]}
json.dump(cert, open(out, 'w')); json.dump(log, open(out + '.log.json', 'w'))
print('wrote', out, 'cuts with positive dual', len(cert['cuts']), 'LP', obj)
