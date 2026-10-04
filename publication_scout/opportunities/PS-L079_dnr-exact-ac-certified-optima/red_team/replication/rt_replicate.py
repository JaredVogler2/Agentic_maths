#!/usr/bin/env python3
"""Red-team independent replication for PS-L079 (written WITHOUT reading discovery code).

Steps
 1. Parse case33bw.m (fetched independently from raw.githubusercontent.com, sha256 checked by caller).
    Exact rational per-unit conversion: Zbase = (12.66 kV)^2 / 10 MVA, loads kW / 10,000.
 2. Enumerate all 5-subsets of the 37 branches whose complement is a spanning tree (union-find).
    Cross-check count with Kirchhoff matrix-tree theorem (exact Fraction determinant).
 3. Float backward/forward sweep on every tree (own implementation) -> loss, Vmin.
 4. Rigorous lower bound on total loss over ALL AC solutions of each tree (arb ball arithmetic):
      receiving-end flows P_j, Q_j of branch (i->j):  P_j = Pd_j + sum_{k child of j} (P_k + r_k l_k)
      l_j = (P_j^2 + Q_j^2)/v_j ;  v_i = v_j + 2(r_j P_j + x_j Q_j) + |z_j|^2 l_j  (exact for every AC solution)
    Hence with loads >= 0: P_j >= PL_j, Q_j >= QL_j (lower bounds built from l lower bounds),
    v_j <= vU_j := vU_i - 2(r PL + x QL) - |z|^2 lL  (vU_root = 1), l_j >= (PL^2+QL^2)/vU_j.
    Iterate from lL = 0; every iterate valid. vU_j <= 0 at any bus => no AC solution.
 5. Existence for the best tree: Krawczyk operator on rectangular voltage coordinates (64 real unknowns),
    arb arithmetic. K(X) strictly inside X => unique solution in X. Loss enclosure from X.
"""
import sys, json, itertools, time
from fractions import Fraction as Fr
import numpy as np
import flint
from flint import arb, arb_mat

flint.ctx.prec = 128

def parse(path):
    txt = open(path).read()
    def block(name):
        s = txt.index('mpc.%s = [' % name)
        s = txt.index('\n', s) + 1
        e = txt.index('];', s)
        rows = []
        for ln in txt[s:e].split('\n'):
            ln = ln.split('%')[0].strip().rstrip(';')
            if ln:
                rows.append(ln.split())
        return rows
    bus = block('bus'); br = block('branch')
    zbase = Fr('12.66')**2 / Fr(10)  # ohm
    Pd = {int(r[0]): Fr(r[2]) / 10000 for r in bus}  # kW -> p.u. on 10 MVA
    Qd = {int(r[0]): Fr(r[3]) / 10000 for r in bus}
    branches = [(int(r[0]), int(r[1]), Fr(r[2]) / zbase, Fr(r[3]) / zbase) for r in br]
    return Pd, Qd, branches

def find(p, a):
    while p[a] != a:
        p[a] = p[p[a]]; a = p[a]
    return a

def enumerate_trees(nb, branches):
    m = len(branches); out = []
    for opened in itertools.combinations(range(m), m - (nb - 1)):
        os_ = set(opened); p = list(range(nb + 1)); ok = True
        for k in range(m):
            if k in os_: continue
            a, b = find(p, branches[k][0]), find(p, branches[k][1])
            if a == b: ok = False; break
            p[a] = b
        if ok: out.append(tuple(k + 1 for k in opened))
    return out

def matrix_tree(nb, branches):
    L = [[Fr(0)] * nb for _ in range(nb)]
    for f, t, _, _ in branches:
        f -= 1; t -= 1
        L[f][f] += 1; L[t][t] += 1; L[f][t] -= 1; L[t][f] -= 1
    M = [row[1:] for row in L[1:]]; n = len(M); det = Fr(1)
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        if piv != c: M[c], M[piv] = M[piv], M[c]; det = -det
        det *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            if f: M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return det

def orient(nb, branches, opened):
    """Return list of (parent, child, r, x) in BFS order from bus 1."""
    adj = {i: [] for i in range(1, nb + 1)}
    for k, (f, t, r, x) in enumerate(branches):
        if (k + 1) in opened: continue
        adj[f].append((t, r, x)); adj[t].append((f, r, x))
    order = []; seen = {1}; q = [1]
    while q:
        u = q.pop(0)
        for v, r, x in adj[u]:
            if v not in seen:
                seen.add(v); order.append((u, v, r, x)); q.append(v)
    assert len(order) == nb - 1
    return order

def sweep_float(nb, order, Pd, Qd, tol=1e-13, itmax=200):
    S = np.array([0] + [complex(float(Pd[i]), float(Qd[i])) for i in range(1, nb + 1)])
    V = np.ones(nb + 1, dtype=complex)
    z = {c: complex(float(r), float(x)) for p, c, r, x in order}
    for it in range(itmax):
        I = np.zeros(nb + 1, dtype=complex)
        for p, c, r, x in reversed(order):
            I[c] += np.conj(S[c] / V[c]); I[p] += I[c]
        Vn = V.copy()
        for p, c, r, x in order:
            Vn[c] = Vn[p] - z[c] * I[c]
        if np.max(np.abs(Vn - V)) < tol:
            V = Vn
            loss = sum((z[c].real * abs(I[c]) ** 2) for p, c, r, x in order)
            return loss, np.min(np.abs(V[1:])), V
        if not np.all(np.isfinite(Vn)) or np.min(np.abs(Vn[1:])) < 1e-3:
            return None, None, None
        V = Vn
    return None, None, None

def A(fr):
    return arb(fr.numerator) / arb(fr.denominator)

def lo(a): return arb(a.lower())
def hi(a): return arb(a.upper())

def lower_bound(nb, order, PdA, QdA, target=None, itmax=400, vtarget=None):
    """Rigorous LB on loss (p.u.) valid for every AC solution; returns (LB, status, vU dict).
    status: 'infeasible' if some vU<=0; 'stop' if LB exceeded target; 'conv' otherwise."""
    rA = {c: A(r) for p, c, r, x in order}; xA = {c: A(x) for p, c, r, x in order}
    z2 = {c: rA[c] ** 2 + xA[c] ** 2 for c in rA}
    children = {i: [] for i in range(1, nb + 1)}
    for p, c, r, x in order: children[p].append(c)
    lL = {c: arb(0) for c in rA}
    prev = arb(-1)
    for it in range(itmax):
        PL = {}; QL = {}
        for p, c, r, x in reversed(order):
            P = PdA[c]; Q = QdA[c]
            for k in children[c]:
                P = P + PL[k] + rA[k] * lL[k]; Q = Q + QL[k] + xA[k] * lL[k]
            PL[c] = lo(P); QL[c] = lo(Q)
        vU = {1: arb(1)}
        for p, c, r, x in order:
            vU[c] = hi(vU[p] - 2 * (rA[c] * PL[c] + xA[c] * QL[c]) - z2[c] * lL[c])
            if not (vU[c] > 0):
                return None, 'infeasible', vU, it
        newl = {c: lo((PL[c] ** 2 + QL[c] ** 2) / vU[c]) for c in rA}
        # monotonicity guard: keep max (both valid)
        for c in rA:
            if newl[c] > lL[c]: lL[c] = newl[c]
        LB = arb(0)
        for c in rA: LB = LB + rA[c] * lL[c]
        LB = lo(LB)
        if target is not None and LB > target:
            return LB, 'stop', vU, it
        if vtarget is not None and min(float(vU[i].upper()) for i in vU if i != 1) < vtarget:
            return LB, 'vstop', vU, it
        if (LB - prev).upper() < arb('1e-30'):
            return LB, 'conv', vU, it
        prev = LB
    return LB, 'itmax', vU, it

def krawczyk(nb, order, Pd, Qd, V0, rad=1e-10):
    """Unknowns: e_i, f_i (i=2..nb). Equations: V_i * conj(sum_j Y_ij V_j) + S_load_i = 0 (complex),
    written with branch currents; we use bus injection with Ybus (exact rationals -> arb)."""
    n = nb - 1
    # Ybus in arb (complex as real pairs)
    G = [[arb(0)] * (nb + 1) for _ in range(nb + 1)]; B = [[arb(0)] * (nb + 1) for _ in range(nb + 1)]
    for p, c, r, x in order:
        d = r * r + x * x; g = A(r / d); b = A(-x / d)
        for (a, bb, s) in ((p, p, 1), (c, c, 1), (p, c, -1), (c, p, -1)):
            G[a][bb] += s * g; B[a][bb] += s * b
    PdA = {i: A(Pd[i]) for i in Pd}; QdA = {i: A(Qd[i]) for i in Qd}
    def F(e, f):
        # injection S_i = V_i conj(I_i), I_i = sum Y_ij V_j ; require S_i = -S_load_i
        out = []
        for i in range(2, nb + 1):
            Ir = arb(0); Ii = arb(0)
            for j in range(1, nb + 1):
                if G[i][j] != 0 or B[i][j] != 0:
                    Ir += G[i][j] * e[j] - B[i][j] * f[j]; Ii += G[i][j] * f[j] + B[i][j] * e[j]
            P = e[i] * Ir + f[i] * Ii; Q = f[i] * Ir - e[i] * Ii
            out.append(P + PdA[i]); out.append(Q + QdA[i])
        return out
    def J(e, f):
        Jm = [[arb(0)] * (2 * n) for _ in range(2 * n)]
        for i in range(2, nb + 1):
            Ir = arb(0); Ii = arb(0)
            for j in range(1, nb + 1):
                Ir += G[i][j] * e[j] - B[i][j] * f[j]; Ii += G[i][j] * f[j] + B[i][j] * e[j]
            ri = 2 * (i - 2)
            for j in range(2, nb + 1):
                cj = 2 * (j - 2)
                g, b = G[i][j], B[i][j]
                # dP/de_j = e_i g + f_i b (+Ir if j==i); dP/df_j = -e_i b + f_i g (+Ii)
                dPe = e[i] * g + f[i] * b; dPf = -e[i] * b + f[i] * g
                dQe = f[i] * g - e[i] * b; dQf = -f[i] * b - e[i] * g
                if j == i:
                    dPe += Ir; dPf += Ii; dQe += -Ii; dQf += Ir
                Jm[ri][cj] = dPe; Jm[ri][cj + 1] = dPf; Jm[ri + 1][cj] = dQe; Jm[ri + 1][cj + 1] = dQf
        return Jm
    em = {1: arb(1)}; fm = {1: arb(0)}
    for i in range(2, nb + 1):
        em[i] = arb(float(V0[i].real)); fm[i] = arb(float(V0[i].imag))
    Jmid = arb_mat(J(em, fm))
    Jf = np.array([[float(a.mid()) for a in row] for row in Jmid.tolist()])
    Cf = np.linalg.inv(Jf)
    C = arb_mat([[arb(float(v)) for v in row] for row in Cf])
    R = arb(rad)
    eX = {1: arb(1)}; fX = {1: arb(0)}
    for i in range(2, nb + 1):
        eX[i] = em[i] + arb(0, rad); fX[i] = fm[i] + arb(0, rad)
    Fm = arb_mat([[v] for v in F(em, fm)])
    JX = arb_mat(J(eX, fX))
    I2n = arb_mat([[arb(1) if a == b else arb(0) for b in range(2 * n)] for a in range(2 * n)])
    D = arb_mat([[arb(0, rad)] for _ in range(2 * n)])  # X - xmid
    K = -(C * Fm) + (I2n - C * JX) * D  # K - xmid
    ok = True; maxabs = 0.0
    for k in range(2 * n):
        kk = K[k, 0]
        m = max(abs(float(kk.lower())), abs(float(kk.upper())))
        maxabs = max(maxabs, m)
        if not (kk.upper() < rad and kk.lower() > -rad):
            ok = False
    # loss enclosure over X: sum r |I_branch|^2 with I = (V_p - V_c)/z
    loss = arb(0); vmin = None
    for p, c, r, x in order:
        d = r * r + x * x
        de = eX[p] - eX[c]; df = fX[p] - fX[c]
        loss += A(r / d) * (de * de + df * df)
    vm = [(eX[i] ** 2 + fX[i] ** 2) for i in range(2, nb + 1)]
    return ok, maxabs, loss, vm

def main():
    path = sys.argv[1]
    t0 = time.time()
    Pd, Qd, branches = parse(path)
    nb = max(Pd)
    print('buses', nb, 'branches', len(branches))
    print('total load P kW', float(sum(Pd.values()) * 10000), 'Q kvar', float(sum(Qd.values()) * 10000))
    trees = enumerate_trees(nb, branches)
    mt = matrix_tree(nb, branches)
    print('subsets tested', sum(1 for _ in itertools.combinations(range(37), 5)))
    print('spanning trees enumerated', len(trees), ' matrix-tree det', mt, ' equal:', len(trees) == mt)
    PdA = {i: A(Pd[i]) for i in Pd}; QdA = {i: A(Qd[i]) for i in Qd}
    res = {}
    nconv = 0
    for k, t in enumerate(trees):
        order = orient(nb, branches, set(t))
        loss, vmin, _ = sweep_float(nb, order, Pd, Qd)
        res[t] = (loss, vmin)
        if loss is not None: nconv += 1
    print('float sweep converged on', nconv, 'of', len(trees), ' time %.0fs' % (time.time() - t0))
    ranked = sorted([(v[0], t) for t, v in res.items() if v[0] is not None])
    for l, t in ranked[:10]:
        print('  top', t, '%.6f kW' % (l * 10000), 'Vmin %.6f' % res[t][1])
    base = (33, 34, 35, 36, 37)
    print('base case', base, '%.6f kW' % (res[base][0] * 10000))
    best = ranked[0][1]
    order = orient(nb, branches, set(best))
    _, _, V = sweep_float(nb, order, Pd, Qd)
    ok, maxabs, lossX, vm = krawczyk(nb, order, Pd, Qd, V, rad=1e-10)
    print('Krawczyk on best tree', best, 'contained:', ok, 'max|K-x| %.3e (rad 1e-10)' % maxabs)
    lossX_kW = lossX * 10000
    print('  loss enclosure kW:', lossX_kW.str(20, radius=True))
    vmin_lo = min(float(v.lower()) for v in vm)
    print('  min |V|^2 lower bound', vmin_lo, ' => Vmin >=', vmin_lo ** 0.5)
    U = hi(lossX)
    # rigorous LB for all other trees
    n_inf = 0; n_above = 0; n_fail = []; vmin_ub_max = (arb(-1), None)
    lbs = {}
    for k, t in enumerate(trees):
        order = orient(nb, branches, set(t))
        tgt = None if t == best else U
        LB, st, vU, it = lower_bound(nb, order, PdA, QdA, target=tgt)
        if st == 'infeasible':
            n_inf += 1; lbs[t] = ('inf', None); continue
        lbs[t] = (st, float(LB.lower()) * 10000)
        # min over buses of vU is an upper bound on min |V|^2 (only meaningful once the iteration ran)
        mvu = min((vU[i] for i in vU if i != 1), key=lambda a: float(a.upper()))
        if t != best and not (LB > U):
            n_fail.append(t)
        elif t != best:
            n_above += 1
        if k % 10000 == 0:
            print('  progress', k, 'time %.0fs' % (time.time() - t0), flush=True)
    print('LB stage: trees certified infeasible (vU<=0):', n_inf)
    print('          trees (excluding best) with rigorous LB > U:', n_above)
    print('          trees (excluding best) NOT separated:', len(n_fail), n_fail[:10])
    print('          objects checked:', len(trees))
    nfail_float_inf = sum(1 for t in trees if res[t][0] is None)
    both = sum(1 for t in trees if res[t][0] is None and lbs[t][0] == 'inf')
    print('float-sweep failures', nfail_float_inf, ' of which certified infeasible', both)
    print('best tree LB (kW, full iteration):', lbs[best])
    # F04 check: does any tree admit min|V| >= 0.95 ?  certify min_i vU_i < 0.9025 for every feasible-looking tree
    vt = 0.9025; nv = 0; notv = []; maxmin = (0.0, None)
    for t in trees:
        if lbs[t][0] == 'inf': continue
        order = orient(nb, branches, set(t))
        LB, st, vU, it = lower_bound(nb, order, PdA, QdA, vtarget=vt)
        if st == 'infeasible': continue
        m = min(float(vU[i].upper()) for i in vU if i != 1)
        if m < vt: nv += 1
        else: notv.append(t)
        if st != 'vstop' and m > maxmin[0]: maxmin = (m, t)
    print('F04: trees with certified min|V|^2 upper bound < 0.9025:', nv, ' not certified:', len(notv), notv[:5])
    print('F04: among fully-iterated trees, largest min|V| upper bound', maxmin[0] ** 0.5 if maxmin[1] else None, maxmin[1])
    json.dump({' '.join(map(str, t)): [res[t][0] * 10000 if res[t][0] is not None else None, res[t][1], lbs[t][0], lbs[t][1]] for t in trees},
              open('rt_results33.json', 'w'))
    print('done %.0fs' % (time.time() - t0))

if __name__ == '__main__':
    main()
