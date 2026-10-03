"""RED TEAM independent exact solve of the pre-registered K1 instance MgAl2O4_3 (ipcsp setting: group 196 = F23,
NOT F-43m; g=8, cubic a=8.2 A, Mg8 Al16 O32, LiMgAlPO force field, closeness 0.75*(Ra+Rb) for pairs with a Buckingham
entry). True F23 orbits from spglib ops (not ipcsp files). Exhaustive DFS over orbit->species assignments with
exact stoichiometry; energy from definition (Ewald + truncated Buckingham, E = 1/2 sum_ab sum'_n V).
No solver and no folder code is used."""
import numpy as np, spglib, itertools, time, sys, json
from scipy.special import erfc
import os
SYS = os.environ.get('RT_SYS', 'spinel')
KE = 14.399645351950543
if SYS == 'spinel':
    g, L = 8, 8.2
    SP = ['Mg', 'Al', 'O']; Q = np.array([2.0, 3.0, -2.0]); RAD = np.array([0.57, 0.39, 1.35])
    NEED = {0: 8, 1: 16, 2: 32}; VASP = '../ipcsp_src/typical_results/MgAl2O4_3/solution1_lattice.vasp'
    BK = {(0, 2): (1284.38, 0.2997, 0.0), (1, 2): (1725.0, 0.2897, 0.0), (2, 2): (9547.96, 0.2192, 32.0)}
elif SYS == 'srtio8':  # SrTiO3 Z=8, a=7.8, g=8 (ipcsp SrTiO3_2)
    g, L = 8, 7.8
    SP = ['Sr', 'Ti', 'O']; Q = np.array([2.0, 4.0, -2.0]); RAD = np.array([1.18, 0.42, 1.35])
    NEED = {0: 8, 1: 8, 2: 24}; VASP = '../ipcsp_src/typical_results/SrTiO_2/solution1_lattice.vasp'
    BK = {(0, 2): (1952.39, 0.33685, 19.22), (1, 2): (4590.7279, 0.261, 0.0), (2, 2): (1388.77, 0.36262, 175.0)}
else:  # SrTiO3 Z=27, a=11.7, g=6 (ipcsp SrTiO3_3..5)
    g, L = 6, 11.7
    SP = ['Sr', 'Ti', 'O']; Q = np.array([2.0, 4.0, -2.0]); RAD = np.array([1.18, 0.42, 1.35])
    NEED = {0: 27, 1: 27, 2: 81}; VASP = '../ipcsp_src/typical_results/SrTiO_5/solution1_lattice.vasp'
    BK = {(0, 2): (1952.39, 0.33685, 19.22), (1, 2): (4590.7279, 0.261, 0.0), (2, 2): (1388.77, 0.36262, 175.0)}
RC = 10.0
SG = int(sys.argv[1]) if len(sys.argv) > 1 else 196
hall = [h for h in range(1, 531) if spglib.get_spacegroup_type(h).number == SG][0]
sym = spglib.get_symmetry_from_database(hall)
N = g ** 3
pts = np.array([(i, j, k) for i in range(g) for j in range(g) for k in range(g)])
lab = -np.ones(N, int); norb = 0
for p0 in range(N):
    if lab[p0] >= 0: continue
    st = [p0]; lab[p0] = norb
    while st:
        p = st.pop()
        for r, t in zip(sym['rotations'], sym['translations']):
            y = r @ pts[p] + t * g
            assert np.allclose(y, np.round(y))
            y = np.round(y).astype(int) % g; q = (y[0] * g + y[1]) * g + y[2]
            if lab[q] < 0: lab[q] = norb; st.append(q)
    norb += 1
orbs = [np.where(lab == o)[0] for o in range(norb)]
print('group', SG, 'orbits', norb, 'sizes', sorted(len(o) for o in orbs))
# displacement-class kernels
alpha = 2.8 / L
cls = np.array([(i, j, k) for i in range(g) for j in range(g) for k in range(g)]) * (L / g)
def ewald(d):
    nr = int(np.ceil(6.5 / alpha / L)) + 1; r_ = np.arange(-nr, nr + 1)
    sh = np.array(np.meshgrid(r_, r_, r_, indexing='ij')).reshape(3, -1).T * L
    out = np.zeros(len(d))
    for s in sh:
        r = np.linalg.norm(d + s, axis=1); ok = r > 1e-12
        out[ok] += erfc(alpha * r[ok]) / r[ok]
    nk = int(np.ceil(2 * alpha * 6.5 * L / (2 * np.pi))) + 1; k_ = np.arange(-nk, nk + 1)
    ks = np.array(np.meshgrid(k_, k_, k_, indexing='ij')).reshape(3, -1).T * (2 * np.pi / L)
    k2 = (ks ** 2).sum(1); ks, k2 = ks[k2 > 0], k2[k2 > 0]
    out += 4 * np.pi / L ** 3 * (np.cos(d @ ks.T) * (np.exp(-k2 / (4 * alpha ** 2)) / k2)).sum(1)
    out[np.all(np.abs(d) < 1e-12, axis=1)] -= 2 * alpha / np.sqrt(np.pi)
    return out
phi = ewald(cls)
nr = int(np.ceil(RC / L)) + 1; r_ = np.arange(-nr, nr + 1)
sh = np.array(np.meshgrid(r_, r_, r_, indexing='ij')).reshape(3, -1).T * L
mind = np.full(N, np.inf); bsum = {k: np.zeros(N) for k in BK}
for s in sh:
    r = np.linalg.norm(cls + s, axis=1); ok = r > 1e-12
    mind = np.where(ok, np.minimum(mind, r), mind)
    for k, (A, rho, C) in BK.items():
        rr = np.where(ok, r, 1.0)
        bsum[k] += np.where(ok & (r <= RC), A * np.exp(-rr / rho) - C / rr ** 6, 0.0)
W = np.zeros((3, 3, N)); F = np.zeros((3, 3, N), bool)
for a in range(3):
    for b in range(3):
        W[a, b] = KE * Q[a] * Q[b] * phi
        k = (min(a, b), max(a, b))
        if k in BK:
            W[a, b] += bsum[k]; F[a, b] = mind < 0.75 * (RAD[a] + RAD[b]) - 1e-12
# displacement class index between sites
def dcls(I, J):
    d = (pts[J][None, :, :] - pts[I][:, None, :]) % g
    return (d[..., 0] * g + d[..., 1]) * g + d[..., 2]
# orbit-pair energies and forbidden flags
E2 = np.zeros((norb, 3, norb, 3)); FB = np.zeros((norb, 3, norb, 3), bool)
for o1 in range(norb):
    for o2 in range(norb):
        D = dcls(orbs[o1], orbs[o2])
        for a in range(3):
            for b in range(3):
                E2[o1, a, o2, b] = 0.5 * W[a, b][D].sum()
                f = F[a, b][D]
                if o1 == o2: f = f & (D != 0)  # same site: self images only (mind of class 0 is L)
                FB[o1, a, o2, b] = f.any()
size = np.array([len(o) for o in orbs])
# DFS over orbits (largest first) with options empty/Mg/Al/O
order = sorted(range(norb), key=lambda o: -size[o])
best = [np.inf, None]; levels = []; nleaf = [0]
def dfs(i, cnt, chosen, e):
    if any(cnt[s] > NEED[s] for s in range(3)): return
    rem = size[order[i:]].sum()
    if sum(NEED[s] - cnt[s] for s in range(3)) > rem: return
    if i == norb:
        if all(cnt[s] == NEED[s] for s in range(3)):
            nleaf[0] += 1; levels.append(e)
            if e < best[0] - 1e-9: best[0], best[1] = e, list(chosen)
        return
    o = order[i]
    dfs(i + 1, cnt, chosen, e)  # empty
    for s in range(3):
        if FB[o, s, o, s]: continue
        if any(FB[o, s, o2, s2] for (o2, s2) in chosen): continue
        de = E2[o, s, o, s] + sum(E2[o, s, o2, s2] + E2[o2, s2, o, s] for (o2, s2) in chosen)
        c2 = list(cnt); c2[s] += size[o]
        chosen.append((o, s)); dfs(i + 1, c2, chosen, e + de); chosen.pop()
if len(sys.argv) > 2 and sys.argv[2] == 'export':
    o = np.array(order)
    with open(f'export_{SYS}_G{SG}.bin', 'wb') as fh:
        np.array([norb], np.int32).tofile(fh); size[o].astype(np.int32).tofile(fh)
        E2[np.ix_(o, range(3), o, range(3))].astype(np.float64).tofile(fh)
        FB[np.ix_(o, range(3), o, range(3))].astype(np.uint8).tofile(fh)
    print('exported', norb, 'orbits in DFS order'); sys.exit(0)
t0 = time.time(); dfs(0, [0, 0, 0], [], 0.0); dt = time.time() - t0
lv = np.sort(np.array(levels)); u = np.unique(np.round(lv, 7))
print(f'feasible stoichiometric allocations checked: {nleaf[0]}  time {dt:.1f}s')
print(f'Emin = {best[0]:.8f} eV ; distinct levels: {len(u)} ; second level {u[1] if len(u)>1 else None} ; n at min {int((np.abs(lv-best[0])<1e-6).sum())}')
print('optimum (orbit size, species):', sorted((int(size[o]), SP[s]) for o, s in best[1]))
# energy of the published ipcsp lattice solution (typical_results/MgAl2O4_3/solution1_lattice.vasp) with the same kernels
Lines = open(VASP).read().split('\n')
names = Lines[5].split(); counts = list(map(int, Lines[6].split())); xyz = np.array([list(map(float, l.split()[:3])) for l in Lines[8:8 + sum(counts)]])
spec = sum([[SP.index(n)] * c for n, c in zip(names, counts)], [])
site = np.round(xyz / L * g).astype(int) % g; sidx = (site[:, 0] * g + site[:, 1]) * g + site[:, 2]
assert len(set(sidx)) == len(sidx) and np.allclose(xyz / L * g, np.round(xyz / L * g))
D = dcls(sidx, sidx); Epub = 0.0; viol = 0
for a in range(len(sidx)):
    for b in range(len(sidx)):
        Epub += 0.5 * W[spec[a], spec[b]][D[a, b]]
        if a != b and F[spec[a], spec[b]][D[a, b]]: viol += 1
print(f'published lattice solution energy (this code) = {Epub:.8f} eV, closeness violations {viol}; GULP initial -1562.6883536')
print(f'Emin - Epub = {best[0]-Epub:.3e}')
json.dump(dict(group=SG, orbits=int(norb), checked=nleaf[0], Emin=best[0], Epub=Epub, second=float(u[1]) if len(u) > 1 else None), open(f'k1_result_G{SG}.json', 'w'), indent=1)
