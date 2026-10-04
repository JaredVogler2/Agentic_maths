"""Red-team LB: own real Shor SDP (cvxpy) + own Lagrangian certificate evaluated in mpmath interval arithmetic,
lambda_min bound by interval Cholesky (research code: exact Fraction LDL). Usage: rt_lb.py case.m [solver] [mutate]"""
import sys, json
import numpy as np, cvxpy as cp
from mpmath import iv, mp
from rt_model import parse, build

def realmat(n, i, k, a, part):
    """symmetric 2n matrix A with v^T A v = Re(a W_ik) (part='re') or Im(a W_ik), v=[e;f]"""
    R = np.zeros((2*n, 2*n), dtype=object); I = np.zeros((2*n, 2*n), dtype=object)
    R[:] = 0; I[:] = 0
    def add(M, p, q, val):
        M[p, q] = M[p, q] + val/2; M[q, p] = M[q, p] + val/2
    add(R, i, k, 1); add(R, n+i, n+k, 1)          # ReW = e_i e_k + f_i f_k
    add(I, n+i, k, 1); add(I, i, n+k, -1)         # ImW = f_i e_k - e_i f_k
    ar, ai = a
    return (R*ar - I*ai) if part == 're' else (I*ar + R*ai)

def Z0(n):
    z = np.empty((2*n, 2*n), dtype=object); z[:] = 0; return z

def model(d, num):
    """num: conversion of decimal strings -> number type (float or iv.mpf)."""
    B = num(d['base']); bus = d['bus']; n = len(bus)
    idx = {int(float(r[0])): j for j, r in enumerate(bus)}
    Y = {}
    def addY(i, k, y):
        g, b = Y.get((i, k), (num('0'), num('0'))); Y[(i, k)] = (g + y[0], b + y[1])
    brs = []
    for r in d['branch']:
        if int(float(r[10])) <= 0: continue
        R, X, bb = num(r[2]), num(r[3]), num(r[4]); tap = num(r[8]) if float(r[8]) != 0 else num('1')
        assert float(r[9]) == 0.0, 'phase shift not handled in red-team LB'
        den = R*R + X*X; gs, bs = R/den, -X/den
        Yff = (gs/(tap*tap), (bs + bb/2)/(tap*tap)); Ytt = (gs, bs + bb/2)
        Yft = (-gs/tap, -bs/tap); Ytf = Yft
        f, t = idx[int(float(r[0]))], idx[int(float(r[1]))]
        addY(f, f, Yff); addY(t, t, Ytt); addY(f, t, Yft); addY(t, f, Ytf)
        brs.append(dict(f=f, t=t, Yff=Yff, Yft=Yft, Ytf=Ytf, Ytt=Ytt, rate=num(r[5])/B, amin=r[11], amax=r[12]))
    for j, r in enumerate(bus): addY(j, j, (num(r[4])/B, num(r[5])/B))
    conj = lambda y: (y[0], -y[1])
    AP, AQ = [], []
    for i in range(n):
        P = sum((realmat(n, i, k, conj(y), 're') for (ii, k), y in Y.items() if ii == i), Z0(n))
        Q = sum((realmat(n, i, k, conj(y), 'im') for (ii, k), y in Y.items() if ii == i), Z0(n))
        AP.append(P); AQ.append(Q)
    E = [realmat(n, i, i, (num('1'), num('0')), 're') for i in range(n)]
    for br in brs:
        f, t = br['f'], br['t']
        br['APf'] = realmat(n, f, f, conj(br['Yff']), 're') + realmat(n, f, t, conj(br['Yft']), 're')
        br['AQf'] = realmat(n, f, f, conj(br['Yff']), 'im') + realmat(n, f, t, conj(br['Yft']), 'im')
        br['APt'] = realmat(n, t, t, conj(br['Ytt']), 're') + realmat(n, t, f, conj(br['Ytf']), 're')
        br['AQt'] = realmat(n, t, t, conj(br['Ytt']), 'im') + realmat(n, t, f, conj(br['Ytf']), 'im')
        br['ReW'] = realmat(n, f, t, (num('1'), num('0')), 're'); br['ImW'] = realmat(n, f, t, (num('1'), num('0')), 'im')
    gens = []
    for r, c in zip(d['gen'], d['gencost']):
        if int(float(r[7])) <= 0: continue
        nc = int(float(c[3])); co = [num(x) for x in c[4:4+nc]]; co = [num('0')]*(3-nc) + co
        gens.append(dict(bus=idx[int(float(r[0]))], Pmin=num(r[9])/B, Pmax=num(r[8])/B, Qmin=num(r[4])/B, Qmax=num(r[3])/B,
                         c2=co[0]*B*B, c1=co[1]*B, c0=co[2]))
    Pd = [num(r[2])/B for r in bus]; Qd = [num(r[3])/B for r in bus]
    Vmin = [num(r[12]) for r in bus]; Vmax = [num(r[11]) for r in bus]
    return dict(n=n, AP=AP, AQ=AQ, E=E, brs=brs, gens=gens, Pd=Pd, Qd=Qd, Vmin=Vmin, Vmax=Vmax)

def tanb(s, num):
    if num is float: return float(np.tan(np.radians(float(s))))
    return iv.tan(iv.mpf(s)*iv.pi/180)

def solve_sdp(d, solver):
    m = model(d, float); n = m['n']; N = 2*n
    X = cp.Variable((N, N), PSD=True); G = m['gens']
    Pg = cp.Variable(len(G)); Qg = cp.Variable(len(G))
    tr = lambda A: cp.trace(np.array(A, dtype=float) @ X)
    cons = {}
    cons['P'] = [sum([Pg[k] for k, g in enumerate(G) if g['bus'] == i], 0) - m['Pd'][i] - tr(m['AP'][i]) == 0 for i in range(n)]
    cons['Q'] = [sum([Qg[k] for k, g in enumerate(G) if g['bus'] == i], 0) - m['Qd'][i] - tr(m['AQ'][i]) == 0 for i in range(n)]
    cons['vlo'] = [m['Vmin'][i]**2 - tr(m['E'][i]) <= 0 for i in range(n)]
    cons['vhi'] = [tr(m['E'][i]) - m['Vmax'][i]**2 <= 0 for i in range(n)]
    cons['alo'] = [tr(tanb(b['amin'], float)*b['ReW'] - b['ImW']) <= 0 for b in m['brs']]
    cons['ahi'] = [tr(b['ImW'] - tanb(b['amax'], float)*b['ReW']) <= 0 for b in m['brs']]
    cons['sf'] = [cp.SOC(cp.Constant(b['rate']), cp.hstack([tr(b['APf']), tr(b['AQf'])])) for b in m['brs']]
    cons['st'] = [cp.SOC(cp.Constant(b['rate']), cp.hstack([tr(b['APt']), tr(b['AQt'])])) for b in m['brs']]
    box = [Pg >= np.array([g['Pmin'] for g in G]), Pg <= np.array([g['Pmax'] for g in G]),
           Qg >= np.array([g['Qmin'] for g in G]), Qg <= np.array([g['Qmax'] for g in G])]
    obj = sum(g['c2']*cp.square(Pg[k]) + g['c1']*Pg[k] + g['c0'] for k, g in enumerate(G))
    prob = cp.Problem(cp.Minimize(obj), [c for v in cons.values() for c in v] + box)
    kw = dict(eps_abs=1e-10, eps_rel=1e-10, max_iters=200000) if solver == 'SCS' else {}
    prob.solve(solver=solver, **kw)
    duals = {k: [c.dual_value for c in v] for k, v in cons.items()}
    return prob.status, prob.value, duals

def certify(d, duals, sgn=1, prec=113):
    iv.prec = prec; mp.prec = prec
    m = model(d, iv.mpf); n = m['n']; N = 2*n; G = m['gens']
    f = lambda x: iv.mpf(float(x))
    lP = [sgn*f(x) for x in duals['P']]; lQ = [sgn*f(x) for x in duals['Q']]
    mu = {k: [f(max(float(x), 0.0)) for x in duals[k]] for k in ('vlo', 'vhi', 'alo', 'ahi')}
    M = np.zeros((N, N), dtype=object); M[:] = iv.mpf(0)
    const = iv.mpf(0)
    for i in range(n):
        M = M - m['AP'][i]*lP[i] - m['AQ'][i]*lQ[i] - m['E'][i]*mu['vlo'][i] + m['E'][i]*mu['vhi'][i]
        const += -lP[i]*m['Pd'][i] - lQ[i]*m['Qd'][i] + mu['vlo'][i]*m['Vmin'][i]**2 - mu['vhi'][i]*m['Vmax'][i]**2
    for j, b in enumerate(m['brs']):
        M = M + (b['ReW']*tanb(b['amin'], iv) - b['ImW'])*mu['alo'][j] + (b['ImW'] - b['ReW']*tanb(b['amax'], iv))*mu['ahi'][j]
        for key, (AP, AQ) in (('sf', ('APf', 'AQf')), ('st', ('APt', 'AQt'))):
            z = np.concatenate([np.ravel(np.asarray(a, dtype=float)) for a in duals[key][j]]); z1, z2 = f(z[1]), f(z[2])
            z0 = iv.sqrt(z1*z1 + z2*z2).b   # upper end -> valid z0' >= ||z||
            M = M - b[AP]*z1 - b[AQ]*z2
            const += -iv.mpf(z0)*b['rate']
    # generator part: min over box of c2 p^2 + (c1 + lP) p + c0, and (lQ) q
    gen = iv.mpf(0)
    for g in G:
        bP = g['c1'] + lP[g['bus']]
        cands = [g['c2']*p*p + bP*p for p in (g['Pmin'], g['Pmax'])]
        lo = min(c.a for c in cands)
        if g['c2'].b > 0:  # vertex value lower bound: -bP^2/(4 c2) is the global min of the convex quadratic
            lo = min(lo, (-(bP*bP)/(4*g['c2'])).a)
        cq = [lQ[g['bus']]*q for q in (g['Qmin'], g['Qmax'])]
        gen += iv.mpf(lo) + iv.mpf(min(c.a for c in cq)) + g['c0']
    # lambda_min(M) >= sigma via interval Cholesky of M - sigma I
    Mf = np.array([[float(M[i, j].mid) for j in range(N)] for i in range(N)])
    ev = np.linalg.eigvalsh(Mf).min()
    sigma = None
    for shift in [ev - 1e-9*max(1, abs(ev)) - 1e-10, ev - 1e-6, ev - 1e-4, ev - 1e-2]:
        if chol_ok(M, shift, N): sigma = shift; break
    if sigma is None: return None
    s2max = sum(v**2 for v in m['Vmax']).b; s2min = sum(v**2 for v in m['Vmin']).a
    quad = min(iv.mpf(sigma)*s2max, iv.mpf(sigma)*s2min).a if True else None
    quad = min((iv.mpf(sigma)*s2max).a, (iv.mpf(sigma)*s2min).a)
    LB = const + gen + iv.mpf(quad)
    return dict(LB_lo=float(LB.a), LB_hi=float(LB.b), sigma=sigma, LB_str=mp.nstr(LB.a, 20))

def chol_ok(M, shift, N):
    A = [[M[i, j] - (iv.mpf(shift) if i == j else 0) for j in range(N)] for i in range(N)]
    L = [[iv.mpf(0)]*N for _ in range(N)]
    for j in range(N):
        s = A[j][j] - sum((L[j][k]*L[j][k] for k in range(j)), iv.mpf(0))
        if not s.a > 0: return False
        L[j][j] = iv.sqrt(s)
        for i in range(j+1, N):
            L[i][j] = (A[i][j] - sum((L[i][k]*L[j][k] for k in range(j)), iv.mpf(0))) / L[j][j]
    return True

if __name__ == '__main__':
    path = sys.argv[1]; solver = sys.argv[2] if len(sys.argv) > 2 else 'SCS'
    d = parse(path)
    st, val, duals = solve_sdp(d, solver)
    out = dict(case=path.split('/')[-1], solver=solver, status=st, sdp_value=val)
    best = None
    for sgn in (1, -1):
        c = certify(d, duals, sgn)
        if c and (best is None or c['LB_lo'] > best['LB_lo']): best = dict(c, sgn=sgn)
    out.update(best or {'LB_lo': None})
    print(json.dumps(out))
    json.dump(out, open('lb_' + solver + '_' + out['case'].replace('.m', '') + '.json', 'w'), indent=1)
