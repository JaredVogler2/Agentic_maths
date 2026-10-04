"""Shor SDP relaxation of AC-OPF (real 2n lifting X ~ x x^T, x = (e, f)) solved in floating point with
Clarabel, followed by an EXACT RATIONAL Lagrangian lower-bound certificate:

  for any free y (equalities), mu >= 0 (inequalities), any u in R^2 per thermal limit,
  every AC-feasible (x, pg, qg) satisfies
     cost(pg) >= cost(pg) + sum y_k h_k + sum mu_m g_m + sum_s (u_s . S_s(x) - ||u_s|| rate_s)
               = x^T M x + sum_g [c2 pg^2 + (c1 + a_g) pg] + sum_g b_g qg + const.
  With sigma <= lambda_min(M) (verified by an exact LDL^T of M - sigma I in Fractions) and
  sum Vmin^2 <= |x|^2 <= sum Vmax^2, the minimum of the right-hand side over the boxes is a valid lower bound.
  All arithmetic in the certificate is exact (fractions.Fraction); ||u|| and tan(angle limits) are replaced by
  rational upper/lower bounds checked exactly (u) or with mpmath interval arithmetic (tan).
The floating-point solver only proposes multipliers; validity never depends on its accuracy.
Usage: python3 sdp_lb.py <case.m> [out.json]
"""
import sys, json, time
from fractions import Fraction as Fr
import numpy as np
import cvxpy as cp
import mpmath
from mpmath import iv
from mpc import load, branch_admittances

iv.dps = 40


def rat_tan_bounds(deg):
    """rational (lo, hi) with lo <= tan(deg*pi/180) <= hi, via mpmath interval arithmetic"""
    deg = Fr(deg)
    x = iv.mpf(deg.numerator) / deg.denominator * iv.pi / 180
    t = iv.tan(x)
    def tofr(z):
        with mpmath.workdps(50):
            return Fr(mpmath.nstr(mpmath.mpf(z), 40, min_fixed=-1, max_fixed=1))
    lo = tofr(t.a).limit_denominator(10**15)
    hi = tofr(t.b).limit_denominator(10**15)
    # limit_denominator may move the value; push outward by 1e-14 and re-check against the interval
    lo -= Fr(1, 10**14); hi += Fr(1, 10**14)
    assert iv.mpf(lo.numerator) / lo.denominator < t and iv.mpf(hi.numerator) / hi.denominator > t
    return lo, hi


def build(d):
    n = d['n']
    # a W-linear expression: dict key -> Fraction ; keys ('W',i) ('R',i,j) ('I',i,j) with i<j or as given
    def add(e, k, c):
        if c != 0:
            e[k] = e.get(k, Fr(0)) + c
    flows = []  # per branch: (Pf, Qf, Pt, Qt) expressions
    for l in d['branch']:
        f, t = l['f'], l['t']
        (aff, bff), (aft, bft), (atf, btf), (att, btt) = branch_admittances(l)
        Pf, Qf, Pt, Qt = {}, {}, {}, {}
        # S_f = conj(Yff) W_ff + conj(Yft) W_ft ; conj(a+jb)(R+jI) = aR+bI + j(aI-bR)
        add(Pf, ('W', f), aff); add(Qf, ('W', f), -bff)
        add(Pf, ('R', f, t), aft); add(Pf, ('I', f, t), bft)
        add(Qf, ('I', f, t), aft); add(Qf, ('R', f, t), -bft)
        # S_t = conj(Ytf) W_tf + conj(Ytt) W_tt ; W_tf = R_ft - j I_ft
        add(Pt, ('W', t), att); add(Qt, ('W', t), -btt)
        add(Pt, ('R', f, t), atf); add(Pt, ('I', f, t), -btf)
        add(Qt, ('I', f, t), -atf); add(Qt, ('R', f, t), -btf)
        flows.append((Pf, Qf, Pt, Qt))
    eqs = []   # (expr, pg_coef{g:c}, qg_coef{g:c}, const) == 0
    for i, b in enumerate(d['bus']):
        P, Q = {}, {}
        add(P, ('W', i), -b['Gs']); add(Q, ('W', i), b['Bs'])
        for l, (Pf, Qf, Pt, Qt) in zip(d['branch'], flows):
            if l['f'] == i:
                for k, v in Pf.items(): add(P, k, -v)
                for k, v in Qf.items(): add(Q, k, -v)
            if l['t'] == i:
                for k, v in Pt.items(): add(P, k, -v)
                for k, v in Qt.items(): add(Q, k, -v)
        gs = [g for g, G in enumerate(d['gen']) if G['bus'] == i]
        eqs.append((P, {g: Fr(1) for g in gs}, {}, -b['Pd']))
        eqs.append((Q, {}, {g: Fr(1) for g in gs}, -b['Qd']))
    ineqs = []  # (expr, const) <= 0
    for i, b in enumerate(d['bus']):
        ineqs.append(({('W', i): Fr(1)}, -b['Vmax'] ** 2))
        ineqs.append(({('W', i): Fr(-1)}, b['Vmin'] ** 2))
    tanb = []
    for l in d['branch']:
        f, t = l['f'], l['t']
        assert -90 < l['angmin'] < 0 < l['angmax'] < 90
        _, tU = rat_tan_bounds(l['angmax'])
        tL, _ = rat_tan_bounds(l['angmin'])
        tanb.append((tL, tU))
        ineqs.append(({('I', f, t): Fr(1), ('R', f, t): -tU}, Fr(0)))   # I - tU R <= 0
        ineqs.append(({('I', f, t): Fr(-1), ('R', f, t): tL}, Fr(0)))   # tL R - I <= 0
        ineqs.append(({('R', f, t): Fr(-1)}, Fr(0)))                     # R >= 0 (valid: |angle| < 90 deg)
    socs = []  # (Pexpr, Qexpr, rate)
    for l, (Pf, Qf, Pt, Qt) in zip(d['branch'], flows):
        if l['rate'] is not None:
            socs.append((Pf, Qf, l['rate'])); socs.append((Pt, Qt, l['rate']))
    return dict(eqs=eqs, ineqs=ineqs, socs=socs, flows=flows, tanb=tanb)


def expr_to_mat(e, n, num=Fr):
    A = {}
    def put(i, j, c):
        A[(i, j)] = A.get((i, j), num(0)) + c
    for k, c in e.items():
        if k[0] == 'W':
            i = k[1]; put(i, i, c); put(n + i, n + i, c)
        elif k[0] == 'R':
            i, j = k[1], k[2]; h = c / 2
            put(i, j, h); put(j, i, h); put(n + i, n + j, h); put(n + j, n + i, h)
        else:  # I_ij = f_i e_j - e_i f_j
            i, j = k[1], k[2]; h = c / 2
            put(n + i, j, h); put(j, n + i, h); put(i, n + j, -h); put(n + j, i, -h)
    return A


def dense(A, N):
    M = np.zeros((N, N))
    for (i, j), c in A.items():
        M[i, j] += float(c)
    return M


def solve_sdp(d, m):
    n = d['n']; N = 2 * n; ng = len(d['gen'])
    X = cp.Variable((N, N), symmetric=True)
    pg = cp.Variable(ng); qg = cp.Variable(ng)
    def lin(e):
        A = dense(expr_to_mat(e, n), N)
        return cp.trace(A @ X)
    cons_eq, cons_in, cons_soc = [], [], []
    for (e, pc, qc, c0) in m['eqs']:
        ex = lin(e) + float(c0)
        for g, c in pc.items(): ex = ex + float(c) * pg[g]
        for g, c in qc.items(): ex = ex + float(c) * qg[g]
        cons_eq.append(ex == 0)
    for (e, c0) in m['ineqs']:
        cons_in.append(lin(e) + float(c0) <= 0)
    for (Pe, Qe, rate) in m['socs']:
        cons_soc.append(cp.SOC(cp.Constant(float(rate)), cp.hstack([lin(Pe), lin(Qe)])))
    G = d['gen']
    box = [pg >= np.array([float(g['Pmin']) for g in G]), pg <= np.array([float(g['Pmax']) for g in G]),
           qg >= np.array([float(g['Qmin']) for g in G]), qg <= np.array([float(g['Qmax']) for g in G])]
    obj = sum(float(g['c2']) * cp.square(pg[k]) + float(g['c1']) * pg[k] + float(g['c0']) for k, g in enumerate(G))
    prob = cp.Problem(cp.Minimize(obj), cons_eq + cons_in + cons_soc + box + [X >> 0])
    t0 = time.time()
    prob.solve(solver=cp.CLARABEL, tol_gap_abs=1e-10, tol_gap_rel=1e-10, tol_feas=1e-10, max_iter=500)
    return prob, X, pg, qg, cons_eq, cons_in, cons_soc, time.time() - t0


def rat(v, den=10**12):
    return Fr(float(v)).limit_denominator(den)


def sqrt_up(q):
    """rational s >= sqrt(q), checked exactly"""
    s = Fr(float(np.sqrt(float(q))) * (1 + 1e-12) + 1e-300).limit_denominator(10**15)
    while s * s < q:
        s = s * (1 + Fr(1, 10**12)) + Fr(1, 10**15)
    return s


def ldl_psd(Mq):
    """exact check that the symmetric Fraction matrix Mq is positive definite (all LDL pivots > 0)"""
    A = [row[:] for row in Mq]; N = len(A)
    for k in range(N):
        p = A[k][k]
        if p <= 0:
            return False, k
        for i in range(k + 1, N):
            if A[i][k] != 0:
                f = A[i][k] / p
                Ai, Ak = A[i], A[k]
                for j in range(k + 1, N):
                    if Ak[j] != 0:
                        Ai[j] -= f * Ak[j]
    return True, N


def certify(d, m, y, mu, us):
    """exact Lagrangian lower bound. y: list Fraction (len eqs), mu: list Fraction >=0, us: list of (u1,u2)"""
    n = d['n']; N = 2 * n; G = d['gen']
    Mq = [[Fr(0)] * N for _ in range(N)]
    a = [Fr(0)] * len(G); bq = [Fr(0)] * len(G); const = Fr(0)
    def acc(e, w):
        for (i, j), c in expr_to_mat(e, n).items():
            Mq[i][j] += w * c
    for yk, (e, pc, qc, c0) in zip(y, m['eqs']):
        if yk == 0: continue
        acc(e, yk); const += yk * c0
        for g, c in pc.items(): a[g] += yk * c
        for g, c in qc.items(): bq[g] += yk * c
    for mk, (e, c0) in zip(mu, m['ineqs']):
        assert mk >= 0
        if mk == 0: continue
        acc(e, mk); const += mk * c0
    for (u1, u2), (Pe, Qe, rate) in zip(us, m['socs']):
        if u1 == 0 and u2 == 0: continue
        acc(Pe, u1); acc(Qe, u2)
        const -= sqrt_up(u1 * u1 + u2 * u2) * rate
    # generator part: exact minimisation over boxes
    gpart = Fr(0)
    for k, g in enumerate(G):
        c2, c1 = g['c2'], g['c1'] + a[k]
        lo, hi = g['Pmin'], g['Pmax']
        cand = [lo, hi]
        if c2 > 0:
            p = -c1 / (2 * c2)
            if lo < p < hi: cand.append(p)
        gpart += min(c2 * p * p + c1 * p for p in cand) + g['c0']
        gpart += min(bq[k] * g['Qmin'], bq[k] * g['Qmax'])
    # lambda_min lower bound
    Mf = np.array([[float(v) for v in row] for row in Mq])
    lam = np.linalg.eigvalsh(Mf)[0]
    sigma = rat(lam - 1e-9 * max(1.0, abs(lam)) - 1e-10, 10**15)
    ok, piv = ldl_psd([[Mq[i][j] - (sigma if i == j else 0) for j in range(N)] for i in range(N)])
    tries = 0
    while not ok and tries < 20:
        sigma -= Fr(1, 10**8) * 10**tries; tries += 1
        ok, piv = ldl_psd([[Mq[i][j] - (sigma if i == j else 0) for j in range(N)] for i in range(N)])
    assert ok
    Tmax = sum(b['Vmax'] ** 2 for b in d['bus']); Tmin = sum(b['Vmin'] ** 2 for b in d['bus'])
    xpart = sigma * (Tmax if sigma < 0 else Tmin)
    LB = const + gpart + xpart
    return LB, dict(sigma=sigma, lam_float=lam, const=const, gpart=gpart, xpart=xpart)


def main(path, out=None):
    d = load(path); m = build(d)
    prob, X, pg, qg, ce, ci, cs, dt = solve_sdp(d, m)
    print(d['name'], 'SDP status', prob.status, 'value %.8f' % prob.value, 'time %.2fs' % dt)
    print('objects: %d equality, %d inequality, %d SOC thermal constraints, X is %dx%d' %
          (len(ce), len(ci), len(cs), 2 * d['n'], 2 * d['n']))
    best = None
    for sy in (1, -1):
        for su in (1, -1):
            y = [rat(sy * c.dual_value) for c in ce]
            mu = [max(Fr(0), rat(c.dual_value)) for c in ci]
            us = []
            for c in cs:
                dv = c.dual_value
                xv = np.asarray(dv[1]).ravel() if isinstance(dv, (list, tuple)) else np.asarray(dv).ravel()[1:]
                us.append((rat(su * xv[0]), rat(su * xv[1])))
            LB, info = certify(d, m, y, mu, us)
            print('  sign(y)=%+d sign(u)=%+d  exact LB = %.10f  (sigma=%.3e, lam_float=%.3e)' %
                  (sy, su, float(LB), float(info['sigma']), info['lam_float']))
            if best is None or LB > best[0]:
                best = (LB, sy, su, info)
    LB = best[0]
    # rank / eigen info of X for incumbent extraction
    Xv = X.value; w, V = np.linalg.eigh(Xv)
    v = V[:, -1] * np.sqrt(w[-1]); n = d['n']
    Vc = v[:n] + 1j * v[n:]; Vc = Vc * np.exp(-1j * np.angle(Vc[0]))
    res = dict(case=d['name'], sdp_status=prob.status, sdp_value_float=prob.value, sdp_time_s=dt,
               exact_LB=str(LB), exact_LB_float=float(LB), eig_ratio=float(w[-2] / w[-1]),
               V_sdp_re=list(Vc.real), V_sdp_im=list(Vc.imag), pg_sdp=list(pg.value), qg_sdp=list(qg.value))
    print('certified (exact rational) lower bound: %.10f ; SDP float value %.10f ; X eig2/eig1 = %.2e'
          % (float(LB), prob.value, w[-2] / w[-1]))
    if out:
        json.dump(res, open(out, 'w'), indent=1)
    return res


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
