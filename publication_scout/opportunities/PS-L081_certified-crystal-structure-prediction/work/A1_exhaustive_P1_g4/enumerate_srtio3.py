"""Exhaustive enumeration of the periodic lattice allocation problem for SrTiO3, 1 formula unit,
cubic cell a = 3.9 A, uniform g x g x g grid (g=4 -> 64 sites), space group P1 (no symmetry constraint).
Translation symmetry of the periodic grid is used: Sr is fixed at site 0 (every allocation is a grid
translate of one with Sr at the origin, and the energy is translation invariant).
Constraint (ipcsp rule): species pair (a,b) having a Buckingham entry may not be closer (any image)
than 0.75*(R_a+R_b). Reports the full energy landscape minimum, the second-lowest distinct level,
and the count of optimal allocations."""
import sys, time, itertools, json
import numpy as np
from model import *

g = int(sys.argv[1]) if len(sys.argv) > 1 else 4
L = 3.9
P = SRTIO
t0 = time.time()
F = grid_frac(g)
N = len(F)
I = np.round(F * g).astype(int)
# kernel over difference vectors (translation invariance on the periodic grid)
def didx(a, b):  # index of difference vector b-a mod g
    d = (I[b] - I[a]) % g
    return d[..., 0] * g * g + d[..., 1] * g + d[..., 2]
phi = ewald_phi(F, L)
bk, mind = {}, {}
for pair, (A, rho, C, rc) in P['buck'].items():
    bk[pair], mind[pair] = buck_pair(F, L, A, rho, C, rc, None)
q = P['charge']
def V(a, b):  # kernel over difference index for species a,b (pair energy, excluding self)
    pair = tuple(sorted((a, b)))
    e = KE * q[a] * q[b] * phi
    forb = np.zeros(N, bool)
    if pair in bk:
        e = e + bk[pair]
        forb = mind[pair] < 0.75 * (P['radius'][a] + P['radius'][b]) - 1e-12
    return e, forb
self_e = {s: 0.5 * KE * q[s] ** 2 * phi[0] + (0.5 * bk[(s, s)][0] if (s, s) in bk else 0.0) for s in q}
print("self-energy per ion (eV):", self_e)
ar = np.arange(N)
D = didx(ar[:, None], ar[None, :])
VSrTi, fSrTi = V('Sr', 'Ti'); VSrO, fSrO = V('Sr', 'O'); VTiO, fTiO = V('Ti', 'O'); VOO, fOO = V('O', 'O')
const = self_e['Sr'] + self_e['Ti'] + 3 * self_e['O']
# all O triples
tri = np.array(list(itertools.combinations(range(N), 3)))
a, b, c = tri.T
EOO = VOO[D[a, b]] + VOO[D[a, c]] + VOO[D[b, c]]
FOO = fOO[D[a, b]] | fOO[D[a, c]] | fOO[D[b, c]]
energies = []; best = (np.inf, None); count = 0
allE = []
for t in range(1, N):
    m = (a != 0) & (b != 0) & (c != 0) & (a != t) & (b != t) & (c != t)
    u = VSrO[D[0, ar]] + VTiO[D[t, ar]]
    fu = fSrO[D[0, ar]] | fTiO[D[t, ar]]
    E = const + VSrTi[D[0, t]] + EOO + u[a] + u[b] + u[c]
    feas = m & ~FOO & ~fu[a] & ~fu[b] & ~fu[c] & (not fSrTi[D[0, t]])
    count += m.sum()
    allE.append(E[feas])
    j = np.argmin(np.where(feas, E, np.inf))
    if feas[j] and E[j] < best[0]:
        best = (E[j], (0, t, tuple(tri[j])))
allE = np.concatenate(allE)
nfeas = len(allE)
Emin = allE.min()
s = np.sort(np.unique(np.round(allE, 9)))
nopt = int((allE < Emin + 1e-7).sum())
res = dict(g=g, L=L, configurations_checked=int(count), feasible=int(nfeas), Emin=float(Emin),
           second_level=float(s[1]), gap=float(s[1] - Emin), n_optimal_with_Sr_at_origin=nopt,
           best_allocation={'Sr': int(best[1][0]), 'Ti': int(best[1][1]), 'O': [int(x) for x in best[1][2]]},
           best_frac={'Sr': F[best[1][0]].tolist(), 'Ti': F[best[1][1]].tolist(),
                      'O': [F[x].tolist() for x in best[1][2]]},
           self_image_constant=float(const), seconds=time.time() - t0)
print(json.dumps(res, indent=1))
json.dump(res, open(f'result_g{g}.json', 'w'), indent=1)
