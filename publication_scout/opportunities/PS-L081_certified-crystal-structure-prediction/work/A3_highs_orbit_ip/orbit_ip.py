"""Open-source (HiGHS) solve of the orbit-constrained periodic lattice allocation IP (Gusev et al. 2023 model,
own re-implementation): cubic cell L, g^3 grid, orbits given by a partition file, Coulomb (Ewald) + truncated
Buckingham, ipcsp closeness rule turned into hard constraints, objective = TRUE energy (self-image terms counted
with the 1/2 factor). Exact linearisation of products (McCormick, sign-aware).
usage: python3 orbit_ip.py <g> <L> <orbit_json> <mult> <timelimit> <tag> [fix_first_orbit]"""
import sys, json, time, itertools
import numpy as np
sys.path.insert(0, '../A1_exhaustive_P1_g4')
from model import *
import highspy

g = int(sys.argv[1]); L = float(sys.argv[2]); orbf = sys.argv[3]; mult = int(sys.argv[4])
TL = float(sys.argv[5]); tag = sys.argv[6]
P = SRTIO; q = P['charge']
counts = {'O': 3 * mult ** 3, 'Sr': mult ** 3, 'Ti': mult ** 3}
sp = ['O', 'Sr', 'Ti']
t0 = time.time()
F = grid_frac(g); N = len(F); I = np.round(F * g).astype(int)
orb = json.load(open(orbf))
blocks = [sorted([int(k)] + list(v)) for k, v in orb.items()]
assert sorted(x for b in blocks for x in b) == list(range(N))
B = len(blocks); ob = np.empty(N, int)
for bi, b in enumerate(blocks): ob[b] = bi
size = np.array([len(b) for b in blocks])
phi = ewald_phi(F, L)
kern, forb = {}, {}
for s in sp:
    for t in sp:
        pair = tuple(sorted((s, t)))
        e = KE * q[s] * q[t] * phi; f = np.zeros(N, bool)
        if pair in P['buck']:
            A, rho, C, rc = P['buck'][pair]
            be, md = buck_pair(F, L, A, rho, C, rc, None)
            e = e + be; f = md < 0.75 * (P['radius'][s] + P['radius'][t]) - 1e-12
        kern[s, t] = e; forb[s, t] = f
selfE = {s: 0.5 * kern[s, s][0] for s in sp}  # 1/2 * (Coulomb self-image incl. -2a/sqrt(pi) + Buck self-image)
ar = np.arange(N)
Dm = ((I[None, :, :] - I[:, None, :]) % g); Dm = Dm[..., 0] * g * g + Dm[..., 1] * g + Dm[..., 2]
offd = ~np.eye(N, dtype=bool)
# aggregate W_st[o,p] = sum_{i in o, j in p, i != j} V_st(d_ij);   F_st[o,p] = any forbidden
M = np.zeros((B, N)); M[ob, ar] = 1.0
W, FB = {}, {}
for s in sp:
    for t in sp:
        K = np.where(offd, kern[s, t][Dm], 0.0)
        W[s, t] = M @ K @ M.T
        Fk = (forb[s, t][Dm] & offd).astype(float)
        FB[s, t] = (M @ Fk @ M.T) > 0
h = highspy.Highs(); h.setOptionValue('output_flag', False)
h.setOptionValue('time_limit', TL); h.setOptionValue('threads', 1)
h.setOptionValue('mip_rel_gap', 0.0); h.setOptionValue('mip_abs_gap', 1e-6)
inf = highspy.kHighsInf
x = {}; nv = 0
def addvar(lo, hi, c, integer):
    global nv
    h.addVar(lo, hi); h.changeColCost(nv, c)
    if integer: h.changeColIntegrality(nv, highspy.HighsVarType.kInteger)
    nv += 1; return nv - 1
for o in range(B):
    for s in sp:
        lin = size[o] * selfE[s] + 0.5 * W[s, s][o, o]
        ub = 0 if FB[s, s][o, o] else 1
        x[o, s] = addvar(0, ub, lin, True)
def addrow(lo, hi, idx, val):
    h.addRow(lo, hi, len(idx), np.array(idx, np.int32), np.array(val, float))
for o in range(B): addrow(-inf, 1, [x[o, s] for s in sp], [1, 1, 1])
for s in sp: addrow(counts[s], counts[s], [x[o, s] for o in range(B)], [float(size[o]) for o in range(B)])
nz = 0; nf = 0
for o in range(B):
    for p in range(o + 1, B):
        for s in sp:
            for t in sp:
                c = 0.5 * (W[s, t][o, p] + W[t, s][p, o])  # coefficient of x_os x_pt (both orders)
                if FB[s, t][o, p]:
                    addrow(-inf, 1, [x[o, s], x[p, t]], [1, 1]); nf += 1; continue
                if abs(c) < 1e-12: continue
                z = addvar(0, 1, c, False); nz += 1
                if c > 0: addrow(-1, inf, [z, x[o, s], x[p, t]], [1, -1, -1])
                else:
                    addrow(-inf, 0, [z, x[o, s]], [1, -1]); addrow(-inf, 0, [z, x[p, t]], [1, -1])
build = time.time() - t0
h.run()
st = h.getModelStatus(); info = h.getInfo()
sol = np.array(h.getSolution().col_value)
alloc = {s: [int(o) for o in range(B) if sol[x[o, s]] > 0.5] for s in sp}
atoms = {s: sorted(i for o in alloc[s] for i in blocks[o]) for s in sp}
res = dict(tag=tag, g=g, L=L, orbit_file=orbf, blocks=B, counts=counts, products=nz, forbidden_pair_rows=nf,
           status=h.modelStatusToString(st), objective=info.objective_function_value,
           dual_bound=info.mip_dual_bound, mip_gap=info.mip_gap, nodes=int(info.mip_node_count),
           build_s=build, solve_s=time.time() - t0 - build, alloc_orbits=alloc, atoms=atoms,
           frac={s: [F[i].tolist() for i in atoms[s]] for s in sp})
print(json.dumps({k: v for k, v in res.items() if k not in ('atoms', 'frac')}, indent=1))
json.dump(res, open(f'result_{tag}.json', 'w'), indent=1)
