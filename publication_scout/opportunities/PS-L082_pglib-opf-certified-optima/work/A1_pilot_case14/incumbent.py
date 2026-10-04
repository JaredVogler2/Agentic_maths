"""AC-OPF incumbent: (1) local solve in polar coordinates with scipy SLSQP, all inequality limits tightened by a
small margin; (2) rigorous verification with interval arithmetic (python-flint arb balls):
  controls fixed exactly (as rationals): Pg at non-slack generator buses, |V| at generator buses, theta_slack = 0;
  a Krawczyk test proves a unique power-flow solution (theta at non-slack buses, |V| at load buses) exists inside
  a small box; every limit (|V|, Pg/Qg incl. slack, thermal |S| at both ends, angle differences) is then checked
  on the enclosure; the cost is enclosed and its upper end is a rigorous upper bound on the global optimum.
Usage: python3 incumbent.py <case.m> <lb.json> [out.json]
"""
import sys, json, time
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import minimize
from flint import arb, ctx
from mpc import load, branch_admittances

ctx.prec = 200
MARGIN = 1e-6


def ybus(d):
    n = d['n']; Y = np.zeros((n, n), complex)
    for l in d['branch']:
        f, t = l['f'], l['t']
        (a1, b1), (a2, b2), (a3, b3), (a4, b4) = [(float(a), float(b)) for a, b in branch_admittances(l)]
        Y[f, f] += a1 + 1j * b1; Y[f, t] += a2 + 1j * b2; Y[t, f] += a3 + 1j * b3; Y[t, t] += a4 + 1j * b4
    for i, b in enumerate(d['bus']):
        Y[i, i] += float(b['Gs']) + 1j * float(b['Bs'])
    return Y


def local_solve(d, V0, pg0, qg0):
    n = d['n']; G = d['gen']; ng = len(G); Y = ybus(d)
    slack = [i for i, b in enumerate(d['bus']) if b['type'] == 3][0]
    Pd = np.array([float(b['Pd']) for b in d['bus']]); Qd = np.array([float(b['Qd']) for b in d['bus']])
    Cg = np.zeros((n, ng))
    for k, g in enumerate(G): Cg[g['bus'], k] = 1
    def unpack(z):
        th = z[:n]; vm = z[n:2 * n]; pg = z[2 * n:2 * n + ng]; qg = z[2 * n + ng:]
        return th, vm, pg, qg
    def obj(z):
        _, _, pg, _ = unpack(z)
        return sum(float(g['c2']) * pg[k] ** 2 + float(g['c1']) * pg[k] + float(g['c0']) for k, g in enumerate(G))
    def eq(z):
        th, vm, pg, qg = unpack(z); V = vm * np.exp(1j * th)
        S = V * np.conj(Y @ V)
        mis = Cg @ (pg + 1j * qg) - (Pd + 1j * Qd) - S
        return np.concatenate([mis.real, mis.imag, [th[slack]]])
    br = d['branch']
    A = [branch_admittances(l) for l in br]
    def ineq(z):  # >= 0
        th, vm, pg, qg = unpack(z); V = vm * np.exp(1j * th); out = []
        for l, Ys in zip(br, A):
            f, t = l['f'], l['t']
            Yff, Yft, Ytf, Ytt = [float(a) + 1j * float(b) for a, b in Ys]
            Sf = V[f] * np.conj(Yff * V[f] + Yft * V[t]); St = V[t] * np.conj(Ytf * V[f] + Ytt * V[t])
            if l['rate'] is not None:
                r2 = (float(l['rate']) * (1 - MARGIN)) ** 2
                out += [r2 - abs(Sf) ** 2, r2 - abs(St) ** 2]
            dth = th[f] - th[t]
            out += [np.deg2rad(float(l['angmax'])) - MARGIN - dth, dth - np.deg2rad(float(l['angmin'])) - MARGIN]
        return np.array(out)
    bounds = [(-np.pi / 2, np.pi / 2)] * n + [(float(b['Vmin']) + MARGIN, float(b['Vmax']) - MARGIN) for b in d['bus']] \
        + [(float(g['Pmin']) + (MARGIN if g['Pmax'] > g['Pmin'] else 0), float(g['Pmax']) - (MARGIN if g['Pmax'] > g['Pmin'] else 0)) for g in G] \
        + [(float(g['Qmin']) + MARGIN, float(g['Qmax']) - MARGIN) for g in G]
    z0 = np.concatenate([np.angle(V0), np.abs(V0), pg0, qg0])
    z0 = np.clip(z0, [b[0] for b in bounds], [b[1] for b in bounds])
    best = None
    for it in range(3):
        r = minimize(obj, z0, method='SLSQP', bounds=bounds,
                     constraints=[dict(type='eq', fun=eq), dict(type='ineq', fun=ineq)],
                     options=dict(maxiter=2000, ftol=1e-12))
        z0 = r.x
        viol = max(np.abs(eq(r.x)).max(), max(0, -ineq(r.x).min()))
        if best is None or (viol < 1e-8 and r.fun < best[1]):
            best = (r.x, r.fun, viol, r.message)
    th, vm, pg, qg = unpack(best[0])
    return dict(th=th, vm=vm, pg=pg, qg=qg, obj=best[1], viol=best[2], msg=str(best[3]), slack=slack)


# ---------------- rigorous part ----------------
def A(q):
    q = Fr(q); return arb(q.numerator) / q.denominator


def verify(d, sol):
    n = d['n']; G = d['gen']; slack = sol['slack']
    genbus = sorted(set(g['bus'] for g in G))
    pv = [i for i in genbus if i != slack]; pq = [i for i in range(n) if i not in genbus]
    gens_at = {i: [k for k, g in enumerate(G) if g['bus'] == i] for i in genbus}
    absorber = ([k for k in gens_at[slack] if G[k]['Pmax'] > G[k]['Pmin']] or gens_at[slack])[0]
    # exact rational controls
    Vfix = {i: Fr(float(sol['vm'][i])).limit_denominator(10**12) for i in genbus}
    pgk = {}
    for k, g in enumerate(G):
        if k == absorber: continue
        v = Fr(float(sol['pg'][k])).limit_denominator(10**12)
        pgk[k] = min(max(v, g['Pmin']), g['Pmax'])  # exact clip; zero-width boxes become exact
    Pgfix = {i: sum((pgk[k] for k in gens_at[i]), Fr(0)) for i in pv}
    # exact Ybus in arb
    Gm = [[arb(0)] * n for _ in range(n)]; Bm = [[arb(0)] * n for _ in range(n)]
    for l in d['branch']:
        f, t = l['f'], l['t']
        for (i, j), (a, b) in zip([(f, f), (f, t), (t, f), (t, t)], branch_admittances(l)):
            Gm[i][j] += A(a); Bm[i][j] += A(b)
    for i, b in enumerate(d['bus']):
        Gm[i][i] += A(b['Gs']); Bm[i][i] += A(b['Bs'])
    unk_th = [i for i in range(n) if i != slack]; unk_v = pq
    nu = len(unk_th) + len(unk_v)
    def state(z):  # z list of arb -> (theta list, vm list)
        th = [arb(0)] * n; vm = [A(Vfix[i]) if i in Vfix else None for i in range(n)]
        for k, i in enumerate(unk_th): th[i] = z[k]
        for k, i in enumerate(unk_v): vm[i] = z[len(unk_th) + k]
        return th, vm
    def PQ(th, vm):
        P = []; Q = []
        for i in range(n):
            p = arb(0); q = arb(0)
            for j in range(n):
                if Gm[i][j] == 0 and Bm[i][j] == 0: continue
                c, s = (th[i] - th[j]).cos(), (th[i] - th[j]).sin()
                p += vm[i] * vm[j] * (Gm[i][j] * c + Bm[i][j] * s)
                q += vm[i] * vm[j] * (Gm[i][j] * s - Bm[i][j] * c)
            P.append(p); Q.append(q)
        return P, Q
    def F(z):
        th, vm = state(z); P, Q = PQ(th, vm); out = []
        for i in unk_th:
            out.append((A(Pgfix[i]) if i in pv else arb(0)) - A(d['bus'][i]['Pd']) - P[i])
        for i in unk_v:
            out.append(-A(d['bus'][i]['Qd']) - Q[i])
        return out
    def J(z):  # analytic Jacobian of F wrt z (arb entries; valid over boxes as interval extension)
        th, vm = state(z); Jm = [[arb(0)] * nu for _ in range(nu)]
        col = {('t', i): k for k, i in enumerate(unk_th)}; col.update({('v', i): len(unk_th) + k for k, i in enumerate(unk_v)})
        rows = [('P', i) for i in unk_th] + [('Q', i) for i in unk_v]
        for r, (kind, i) in enumerate(rows):
            for j in range(n):
                if Gm[i][j] == 0 and Bm[i][j] == 0: continue
                c, s = (th[i] - th[j]).cos(), (th[i] - th[j]).sin()
                if kind == 'P':
                    term = vm[i] * vm[j] * (Gm[i][j] * c + Bm[i][j] * s)
                    dti = vm[i] * vm[j] * (-Gm[i][j] * s + Bm[i][j] * c)  # d term / d th_i
                else:
                    term = vm[i] * vm[j] * (Gm[i][j] * s - Bm[i][j] * c)
                    dti = vm[i] * vm[j] * (Gm[i][j] * c + Bm[i][j] * s)
                # F = ... - sum_j term  => dF = -dterm
                if j != i:  # diagonal term has theta_i - theta_i = 0: no theta dependence
                    if ('t', i) in col: Jm[r][col[('t', i)]] -= dti
                    if ('t', j) in col: Jm[r][col[('t', j)]] += dti
                if ('v', i) in col:
                    Jm[r][col[('v', i)]] -= term / vm[i] * (2 if j == i else 1)
                if ('v', j) in col and j != i:
                    Jm[r][col[('v', j)]] -= term / vm[j]
        return Jm
    # midpoint from the local solution, refined by float Newton with the arb Jacobian midpoints
    z = [arb(float(sol['th'][i])) for i in unk_th] + [arb(float(sol['vm'][i])) for i in unk_v]
    for it in range(8):
        Fz = np.array([float(v.mid()) for v in F(z)]); Jz = np.array([[float(v.mid()) for v in row] for row in J(z)])
        dz = np.linalg.solve(Jz, -Fz)
        z = [arb(float(z[k].mid()) + dz[k]) for k in range(nu)]
    xt = [arb(float(v.mid())) for v in z]  # exact dyadic midpoints
    Jz = np.array([[float(v.mid()) for v in row] for row in J(xt)]); Yinv = np.linalg.inv(Jz)
    Ya = [[arb(float(Yinv[i, j])) for j in range(nu)] for i in range(nu)]
    Fx = F(xt)
    rad = 1e-9
    ok = False
    for attempt in range(6):
        X = [x + arb(0, rad) for x in xt]
        JX = J(X)
        # K = xt - Y F(xt) + (I - Y J(X)) (X - xt)
        K = []
        for i in range(nu):
            s = xt[i]
            for k in range(nu): s -= Ya[i][k] * Fx[k]
            for j in range(nu):
                m = arb(1 if i == j else 0)
                for k in range(nu): m -= Ya[i][k] * JX[k][j]
                s += m * arb(0, rad)
            K.append(s)
        inside = all((K[i].upper() < X[i].upper()) and (K[i].lower() > X[i].lower()) for i in range(nu))
        if inside:
            ok = True; break
        rad *= 10
    assert ok, 'Krawczyk test failed'
    Z = K  # enclosure of the unique solution in X
    th, vm = state(Z); P, Q = PQ(th, vm)
    checks = []  # (name, passed)
    pg = {}; qg = {}
    for k, g in enumerate(G):
        if k == absorber:
            i = g['bus']
            pg[k] = P[i] + A(d['bus'][i]['Pd']) - sum((A(pgk[j]) for j in gens_at[i] if j != k), arb(0))
            okp = bool(pg[k].lower() >= A(g['Pmin']).upper() and pg[k].upper() <= A(g['Pmax']).lower())
        else:
            pg[k] = A(pgk[k]); okp = (g['Pmin'] <= pgk[k] <= g['Pmax'])  # exact rational check
        checks.append(('Pg gen%d' % k, okp))
    for i in genbus:
        qg[i] = Q[i] + A(d['bus'][i]['Qd'])
        qlo = sum((G[k]['Qmin'] for k in gens_at[i]), Fr(0)); qhi = sum((G[k]['Qmax'] for k in gens_at[i]), Fr(0))
        checks.append(('Qg bus%d (aggregate)' % d['bus'][i]['id'], bool(qg[i].lower() >= A(qlo).upper() and qg[i].upper() <= A(qhi).lower())))
    for i, b in enumerate(d['bus']):
        checks.append(('V bus%d' % b['id'], bool(vm[i].lower() >= A(b['Vmin']).upper() and vm[i].upper() <= A(b['Vmax']).lower())))
    pi = arb.pi()
    for l in d['branch']:
        f, t = l['f'], l['t']
        dth = th[f] - th[t]
        checks.append(('angle %d-%d' % (d['bus'][f]['id'], d['bus'][t]['id']),
                       bool(dth.upper() < (A(l['angmax']) * pi / 180).lower() and dth.lower() > (A(l['angmin']) * pi / 180).upper())))
        if l['rate'] is not None:
            (a1, b1), (a2, b2), (a3, b3), (a4, b4) = [(A(a), A(b)) for a, b in branch_admittances(l)]
            ef, ff = vm[f] * th[f].cos(), vm[f] * th[f].sin(); et, ft = vm[t] * th[t].cos(), vm[t] * th[t].sin()
            def S(ai, bi, aj, bj, e1, f1, e2, f2):  # V1 conj(Yi V1 + Yj V2)
                Ir = ai * e1 - bi * f1 + aj * e2 - bj * f2; Ii = ai * f1 + bi * e1 + aj * f2 + bj * e2
                return e1 * Ir + f1 * Ii, f1 * Ir - e1 * Ii
            Pf, Qf = S(a1, b1, a2, b2, ef, ff, et, ft); Pt, Qt = S(a4, b4, a3, b3, et, ft, ef, ff)
            r2 = A(l['rate']) ** 2
            checks.append(('rate %d-%d' % (d['bus'][f]['id'], d['bus'][t]['id']),
                           bool((Pf * Pf + Qf * Qf).upper() <= r2.lower() and (Pt * Pt + Qt * Qt).upper() <= r2.lower())))
    cost = arb(0)
    for k, g in enumerate(G):
        p = pg[k]
        cost += A(g['c2']) * p * p + A(g['c1']) * p + A(g['c0'])
    return dict(krawczyk_radius=rad, n_unknowns=nu, n_checks=len(checks), failed=[c for c, okk in checks if not okk],
                cost_lo=float(cost.lower()), cost_hi=float(cost.upper()), cost_ball=str(cost),
                Vfix={d['bus'][i]['id']: str(v) for i, v in Vfix.items()}, Pg_fixed_per_gen={k: str(v) for k, v in pgk.items()}, absorber_gen=absorber)


def main(path, lbjson, out=None):
    d = load(path); lb = json.load(open(lbjson))
    V0 = np.array(lb['V_sdp_re']) + 1j * np.array(lb['V_sdp_im'])
    t0 = time.time()
    sol = local_solve(d, V0, np.array(lb['pg_sdp']), np.array(lb['qg_sdp']))
    print(d['name'], 'local SLSQP obj %.8f  max violation %.2e  (%s)  %.1fs' % (sol['obj'], sol['viol'], sol['msg'], time.time() - t0))
    ver = verify(d, sol)
    print('Krawczyk: unique PF solution enclosed, radius %.0e, %d unknowns; %d limit checks, failed: %s'
          % (ver['krawczyk_radius'], ver['n_unknowns'], ver['n_checks'], ver['failed']))
    print('rigorous cost enclosure', ver['cost_ball'])
    LB = Fr(lb['exact_LB'])
    UB = Fr(ver['cost_hi'])  # float of arb upper end, rounded up below
    UB = Fr(np.nextafter(ver['cost_hi'], np.inf))
    gap = (UB - LB) / UB
    print('certified LB %.6f  verified UB %.6f  certified relative gap %.4e (%.4f%%)' % (float(LB), float(UB), float(gap), 100 * float(gap)))
    res = dict(case=d['name'], local_obj=sol['obj'], local_viol=sol['viol'], verify=ver, LB=str(LB), UB=str(UB),
               LB_float=float(LB), UB_float=float(UB), gap_rel=float(gap), all_checks_pass=(len(ver['failed']) == 0))
    if out: json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:])
