"""Independent definition-level checker (shares no code with work/A1_*/model.py or work/A3_*).
Energy of a periodic ionic crystal, cubic cell L, point charges + Buckingham (hard cutoff, no taper):
  E = 1/2 sum_{a,b} sum'_n [ KE q_a q_b / |r_ab+nL| + A e^{-r/rho} - C/r^6 (r<=rc) ]
Coulomb via a classical Ewald split written out per pair of ATOMS with a different alpha than the search code,
scalar Python loops (math module). Checks:
 V1 energy of the A1 exhaustive optimum (g=4) = A1 reported Emin
 V2 energy of the ipcsp/GULP published lattice allocations (typical_results/SrTiO_{1,2,3}/solution1_lattice.vasp)
    vs the GULP single-point energies printed in energies.txt; infers the Coulomb constant GULP must use
 V3 ipcsp IP-objective convention (same-species Buckingham self-image counted with weight 1 instead of 1/2)
    vs the published IP objective -158.758 (ipcsp summary.txt, quantum_SrTiO3 target) and -158.76 (arXiv:2604.23921 Table 2)
 V4 second, independently coded exhaustive enumeration of the g=4 P1 problem (O-triples outer loop)
 N1-N3 negative controls."""
import math, json, itertools, re, sys
import numpy as np
KE = 14.399645351950543
Q = {'O': -2.0, 'Sr': 2.0, 'Ti': 4.0}
BK = {frozenset(['O', 'Sr']): (1952.39, 0.33685, 19.22), frozenset(['O', 'Ti']): (4590.7279, 0.261, 0.0),
      frozenset(['O']): (1388.77, 0.36262, 175.0)}
RC = 10.0
R = {'O': 1.35, 'Sr': 1.18, 'Ti': 0.42}

def ewald_pair(d, L, alpha):
    """sum_n' 1/|d+nL| (Ewald), d cartesian, d==0 -> self-image sum incl. self term; returns 1/A"""
    zero = all(abs(c) < 1e-12 for c in d)
    nr = int(math.ceil(6.0 / alpha / L)) + 1
    s = 0.0
    for i in range(-nr, nr + 1):
        for j in range(-nr, nr + 1):
            for k in range(-nr, nr + 1):
                x, y, z = d[0] + i * L, d[1] + j * L, d[2] + k * L
                r = math.sqrt(x * x + y * y + z * z)
                if r > 1e-12: s += math.erfc(alpha * r) / r
    nk = int(math.ceil(2 * alpha * 6.2 * L / (2 * math.pi))) + 1
    V = L ** 3; rec = 0.0
    for i in range(-nk, nk + 1):
        for j in range(-nk, nk + 1):
            for k in range(-nk, nk + 1):
                if i == j == k == 0: continue
                kx, ky, kz = 2 * math.pi * i / L, 2 * math.pi * j / L, 2 * math.pi * k / L
                k2 = kx * kx + ky * ky + kz * kz
                rec += math.exp(-k2 / (4 * alpha * alpha)) / k2 * math.cos(kx * d[0] + ky * d[1] + kz * d[2])
    s += 4 * math.pi / V * rec
    if zero: s -= 2 * alpha / math.sqrt(math.pi)
    return s

def buck_pair(sa, sb, d, L):
    key = frozenset([sa, sb])
    if key not in BK: return 0.0, math.inf
    A, rho, C = BK[key]
    nr = int(math.ceil(RC / L)) + 1; e = 0.0; mind = math.inf
    for i in range(-nr, nr + 1):
        for j in range(-nr, nr + 1):
            for k in range(-nr, nr + 1):
                x, y, z = d[0] + i * L, d[1] + j * L, d[2] + k * L
                r = math.sqrt(x * x + y * y + z * z)
                if r < 1e-12: continue
                mind = min(mind, r)
                if r <= RC: e += A * math.exp(-r / rho) - C / r ** 6
    return e, mind

def energy(atoms, L, alpha=None, ip_convention=False, ke=KE):
    """atoms: list of (species, cartesian xyz). Returns (E, Ecoul, Ebuck, violations)"""
    alpha = alpha or 2.1 / L
    cache = {}
    Ec = Eb = 0.0; viol = 0
    for a, (sa, ra) in enumerate(atoms):
        for b, (sb, rb) in enumerate(atoms):
            d = tuple(round((rb[c] - ra[c]) % L, 10) % L for c in range(3))
            if (sa, sb, d) not in cache:
                cache[(sa, sb, d)] = (ewald_pair(d, L, alpha), buck_pair(sa, sb, d, L))
            ph, (eb, md) = cache[(sa, sb, d)]
            Ec += 0.5 * ke * Q[sa] * Q[sb] * ph
            w = 1.0 if (ip_convention and a == b) else 0.5
            Eb += w * eb
            if a != b and frozenset([sa, sb]) in BK and md < 0.75 * (R[sa] + R[sb]) - 1e-12: viol += 1
    return Ec + Eb, Ec, Eb, viol

def read_vasp(fn):
    L = open(fn).read().split('\n')
    cell = float(L[2].split()[0]); sp = L[5].split(); n = list(map(int, L[6].split()))
    assert L[7].strip().lower().startswith('c')
    atoms = []; k = 8
    for s, m in zip(sp, n):
        for _ in range(m):
            atoms.append((s, tuple(float(v) for v in L[k].split()[:3]))); k += 1
    return cell, atoms

if __name__ == '__main__':
    base = '..'
    nchk = 0; ok = True
    res = json.load(open(f'{base}/work/A1_exhaustive_P1_g4/result_g4.json'))
    L = 3.9
    at = [(s, tuple(c * L for c in p)) for s in ('Sr', 'Ti') for p in [res['best_frac'][s]]] + \
         [('O', tuple(c * L for c in p)) for p in res['best_frac']['O']]
    E, Ec, Eb, v = energy(at, L); nchk += 1
    print(f"V1 A1 optimum: checker E={E:.10f} (Coul {Ec:.6f}, Buck {Eb:.6f}, violations {v}); A1 Emin={res['Emin']:.10f}; diff={E-res['Emin']:.2e}")
    ok &= abs(E - res['Emin']) < 1e-7 and v == 0
    E2, *_ = energy(at, L, alpha=3.5 / L); nchk += 1
    print(f"    alpha-independence: E(alpha=3.5/L) - E(alpha=2.1/L) = {E2-E:.2e}"); ok &= abs(E2 - E) < 1e-8
    gulp = {}
    for t in (1, 2, 3):
        txt = open(f'{base}/work/ipcsp_src/typical_results/SrTiO_{t}/energies.txt').read()
        gulp[t] = float(re.search(r'initial:\s+(-?[\d.]+)', txt).group(1))
        cell, atoms = read_vasp(f'{base}/work/ipcsp_src/typical_results/SrTiO_{t}/solution1_lattice.vasp')
        if len(atoms) > 40:
            # 135-atom cell: scalar checker is slow; use translational equivalence to the 1x1x1 cell is NOT assumed:
            pass
        E, Ec, Eb, v = energy(atoms, cell); nchk += 1
        c_inf = KE * (1 + (gulp[t] - E) / Ec)
        print(f"V2 SrTiO_{t}: {len(atoms)} atoms, cell {cell}: checker E={E:.8f}, GULP single-point {gulp[t]:.8f}, diff {gulp[t]-E:+.6f} eV; "
              f"Coulomb constant that reconciles: {c_inf:.8f}")
    E_ip, *_ = energy(at, L, ip_convention=True); nchk += 1
    print(f"V3 IP-convention energy of the optimum: {E_ip:.6f} (published IP objective -158.758 [ipcsp summary], -158.76 [arXiv:2604.23921]); "
          f"true-energy minus IP-convention = {E - E_ip if False else res['Emin'] - E_ip:.6f}")
    ok &= abs(E_ip - (-158.758)) < 5e-4
    # V4 second enumeration, O-triples outer loop, different code path
    g = 4; pts = [(i * L / g, j * L / g, k * L / g) for i in range(g) for j in range(g) for k in range(g)]
    def kern(sa, sb, j):  # energy of pair Sr0? no: generic pair at displacement pts[j]
        ph = ewald_pair(pts[j], L, 2.1 / L); eb, md = buck_pair(sa, sb, pts[j], L)
        bad = frozenset([sa, sb]) in BK and md < 0.75 * (R[sa] + R[sb]) - 1e-12
        return KE * Q[sa] * Q[sb] * ph + eb, bad
    T = {}
    for sa, sb in [('Sr', 'Ti'), ('Sr', 'O'), ('Ti', 'O'), ('O', 'O')]:
        T[sa, sb] = [kern(sa, sb, j) for j in range(g ** 3)]
    selfc = sum(0.5 * KE * Q[s] ** 2 * ewald_pair((0, 0, 0), L, 2.1 / L) + 0.5 * buck_pair(s, s, (0, 0, 0), L)[0]
                for s in ['Sr', 'Ti', 'O', 'O', 'O'])
    def dif(a, b):
        ia = (a // 16, (a // 4) % 4, a % 4); ib = (b // 16, (b // 4) % 4, b % 4)
        return ((ib[0] - ia[0]) % 4) * 16 + ((ib[1] - ia[1]) % 4) * 4 + (ib[2] - ia[2]) % 4
    D = np.array([[dif(a, b) for b in range(64)] for a in range(64)])
    VO = np.array([e for e, _ in T['O', 'O']]); FO = np.array([f for _, f in T['O', 'O']])
    VSO = np.array([e for e, _ in T['Sr', 'O']]); FSO = np.array([f for _, f in T['Sr', 'O']])
    VTO = np.array([e for e, _ in T['Ti', 'O']]); FTO = np.array([f for _, f in T['Ti', 'O']])
    VST = np.array([e for e, _ in T['Sr', 'Ti']])
    best = math.inf; second = math.inf; cnt = 0; nbest = 0
    tis = np.arange(1, 64)
    for o in itertools.combinations(range(1, 64), 3):
        if FO[D[o[0], o[1]]] or FO[D[o[0], o[2]]] or FO[D[o[1], o[2]]] or FSO[D[0, o[0]]] or FSO[D[0, o[1]]] or FSO[D[0, o[2]]]:
            cnt += 60; continue
        base_e = selfc + VO[D[o[0], o[1]]] + VO[D[o[0], o[2]]] + VO[D[o[1], o[2]]] + VSO[D[0, o[0]]] + VSO[D[0, o[1]]] + VSO[D[0, o[2]]]
        m = ~np.isin(tis, o); t = tis[m]; cnt += len(t)
        bad = FTO[D[t, o[0]]] | FTO[D[t, o[1]]] | FTO[D[t, o[2]]]
        e = base_e + VST[D[0, t]] + VTO[D[t, o[0]]] + VTO[D[t, o[1]]] + VTO[D[t, o[2]]]
        e = e[~bad]
        for x in np.sort(e)[:2]:
            if x < best - 1e-7: second, best, nbest = best, x, 1
            elif abs(x - best) <= 1e-7: nbest += 1
            elif x < second: second = x
    print(f"V4 second enumeration: configurations checked {cnt}, min {best:.10f}, second level {second:.6f}, #optimal {nbest}; "
          f"A1: min {res['Emin']:.10f}, second {res['second_level']:.6f}")
    ok &= cnt == 2382660 and abs(best - res['Emin']) < 1e-7 and abs(second - res['second_level']) < 1e-5 and nbest == 1
    nchk += 1
    # negative controls
    E0 = res['Emin']; nneg = 0; rej = 0
    for mv in range(64):  # move first O to every other site
        f = [tuple(c * L for c in p) for p in res['best_frac']['O']]
        occ = {tuple(round(c, 6) for c in x) for x in [at[0][1], at[1][1]] + f}
        newp = pts[mv]
        if tuple(round(c, 6) for c in newp) in occ: continue
        atoms = at[:2] + [('O', newp)] + at[3:]
        Em, _, _, vv = energy(atoms, L); nneg += 1
        if Em > E0 + 1e-6 or vv > 0: rej += 1
    print(f"N1 single-O moves from the optimum: {nneg} mutated allocations, {rej} have higher energy or violate the closeness rule")
    ok &= rej == nneg and nneg > 0
    sw = [('Ti', at[0][1]), ('Sr', at[1][1])] + at[2:]
    Es, _, _, vv = energy(sw, L)
    print(f"N2 Sr<->Ti swap: E={Es:.6f} (> optimum: {Es > E0})"); ok &= Es > E0
    Ebad, *_ = energy(at, L, ke=KE * 1.001)
    print(f"N3 wrong Coulomb constant (x1.001) changes E of the optimum by {Ebad-E0:+.4f} eV -> detectable: {abs(Ebad-E0) > 1e-3}")
    ok &= abs(Ebad - E0) > 1e-3
    print(f"objects checked: {nchk} energy checks + {nneg+1} negative-control allocations; ALL_PASS={ok}")
