"""Red-team UB: own local AC-OPF (scipy trust-constr, flat start) + own Krawczyk verification in mpmath.iv
(different library than research code's python-flint arb). Usage: rt_ub.py case.m [margin] [mutation]"""
import sys, json, math
import numpy as np
from scipy.optimize import minimize, NonlinearConstraint, Bounds
import mpmath
from mpmath import iv, mp
from rt_model import parse, build

def flows(m, Vm, Va):
    V = Vm * np.exp(1j * Va)
    S = V * np.conj(m['Y'] @ V)
    Sf = np.array([V[b['f']] * np.conj(b['Yff'] * V[b['f']] + b['Yft'] * V[b['t']]) for b in m['brs']])
    St = np.array([V[b['t']] * np.conj(b['Ytf'] * V[b['f']] + b['Ytt'] * V[b['t']]) for b in m['brs']])
    return S, Sf, St

def solve(m, eps):
    n, G = m['n'], m['gens']; ng = len(G)
    def unpack(x): return x[:n], x[n:2*n], x[2*n:2*n+ng], x[2*n+ng:]
    def cost(x):
        Pg = unpack(x)[2]; return sum(g['c2']*p*p + g['c1']*p + g['c0'] for g, p in zip(G, Pg))
    Cg = np.zeros((n, ng))
    for k, g in enumerate(G): Cg[g['bus'], k] = 1
    def eq(x):
        Va, Vm, Pg, Qg = unpack(x); S, _, _ = flows(m, Vm, Va)
        return np.concatenate([Cg @ Pg - m['Pd'] - S.real, Cg @ Qg - m['Qd'] - S.imag, [Va[m['ref']]]])
    def ineq(x):
        Va, Vm, Pg, Qg = unpack(x); _, Sf, St = flows(m, Vm, Va)
        r2 = np.array([b['rate']**2 for b in m['brs']])
        ad = np.array([Va[b['f']] - Va[b['t']] for b in m['brs']])
        return np.concatenate([np.abs(Sf)**2 - r2*(1-eps), np.abs(St)**2 - r2*(1-eps),
                               ad - (np.array([b['amax'] for b in m['brs']]) - eps),
                               (np.array([b['amin'] for b in m['brs']]) + eps) - ad])
    lo = np.concatenate([-np.pi*np.ones(n), m['Vmin']+eps, [g['Pmin']+eps*(g['Pmax']>g['Pmin']) for g in G], [g['Qmin']+eps for g in G]])
    hi = np.concatenate([np.pi*np.ones(n), m['Vmax']-eps, [g['Pmax']-eps*(g['Pmax']>g['Pmin']) for g in G], [g['Qmax']-eps for g in G]])
    x0 = np.concatenate([np.zeros(n), np.ones(n), [(g['Pmin']+g['Pmax'])/2 for g in G], [(g['Qmin']+g['Qmax'])/2 for g in G]])
    best = None
    for meth in ['trust-constr']:
        r = minimize(cost, x0, method=meth, bounds=Bounds(lo, hi),
                     constraints=[NonlinearConstraint(eq, 0, 0), NonlinearConstraint(ineq, -np.inf, 0)],
                     options=dict(maxiter=3000, gtol=1e-9, xtol=1e-12))
        # polish with SLSQP from trust-constr point (both scipy; verification is what matters)
        r2 = minimize(cost, r.x, method='SLSQP', bounds=Bounds(lo, hi),
                      constraints=[dict(type='eq', fun=eq), dict(type='ineq', fun=lambda x: -ineq(x))],
                      options=dict(maxiter=2000, ftol=1e-13))
        best = r2 if r2.success else r
    return unpack(best.x), best

def verify(m, Va, Vm, Pg, Qg, prec=120, rad='1e-25'):
    """Fix controls: Vm at gen buses, Pg of non-ref gens, Qg of all-but-one gen per bus.
    Unknowns: Va (non-ref), Vm (non-gen buses), Pg of first gen at ref, Qg of first gen at each gen bus."""
    mp.prec = prec; iv.prec = prec
    n, G = m['n'], m['gens']
    genbus = sorted(set(g['bus'] for g in G)); first = {}
    for k, g in enumerate(G): first.setdefault(g['bus'], k)
    pq = [i for i in range(n) if i not in genbus]; nonref = [i for i in range(n) if i != m['ref']]
    unk = [('va', i) for i in nonref] + [('vm', i) for i in pq] + [('pg', first[m['ref']])] + [('qg', first[b]) for b in genbus]
    assert len(unk) == 2*n
    # exact-ish data as mp intervals from decimal strings
    def S2iv(s): return iv.mpf(s)
    def Yiv(b, key):
        r = b['raw']; R, X, bb = iv.mpf(r[2]), iv.mpf(r[3]), iv.mpf(r[4])
        tap = iv.mpf(r[8]) if float(r[8]) != 0 else iv.mpf(1); sh = iv.mpf(r[9]) * iv.pi / 180
        den = R*R + X*X; gs, bs = R/den, -X/den
        tr, ti = tap*iv.cos(sh), tap*iv.sin(sh)
        if key == 'ff': return (gs/(tap*tap), (bs + bb/2)/(tap*tap))
        if key == 'tt': return (gs, bs + bb/2)
        # Yft = -ys/conj(t) = -ys*t/|t|^2 ; Ytf = -ys/t = -ys*conj(t)/|t|^2
        t2 = tap*tap
        if key == 'ft': return (-(gs*tr - bs*ti)/t2, -(gs*ti + bs*tr)/t2)
        if key == 'tf': return (-(gs*tr + bs*ti)/t2, -(bs*tr - gs*ti)/t2)
    B = iv.mpf(m['B']) if False else iv.mpf(100)
    bus = m['raw']['bus']
    Pd = [iv.mpf(r[2])/B for r in bus]; Qd = [iv.mpf(r[3])/B for r in bus]
    Gs = [iv.mpf(r[4])/B for r in bus]; Bs = [iv.mpf(r[5])/B for r in bus]
    Yc = [{k: Yiv(b, k) for k in ('ff', 'ft', 'tf', 'tt')} for b in m['brs']]
    def mpify(a): return [mpmath.mpf(float(v)) for v in a]
    va0, vm0, pg0, qg0 = mpify(Va), mpify(Vm), mpify(Pg), mpify(Qg)
    rg = [r for r in m['raw']['gen'] if int(float(r[7])) > 0]
    pg0 = [mpmath.mpf(r[9])/100 if float(r[8]) == float(r[9]) else p for r, p in zip(rg, pg0)]  # snap fixed-output units to exact value
    va0 = [v - va0[m['ref']] for v in va0]
    def assemble(z, ar):
        va, vm, pg, qg = [ar(v) for v in va0], [ar(v) for v in vm0], [ar(v) for v in pg0], [ar(v) for v in qg0]
        for (kind, i), zz in zip(unk, z):
            {'va': va, 'vm': vm, 'pg': pg, 'qg': qg}[kind][i] = zz
        return va, vm, pg, qg
    def bflow(Yp, vmf, vmt, d, cos, sin):
        # S_from = Vf conj(Yff Vf + Yft Vt); d = va_f - va_t
        (gff, bff), (gft, bft) = Yp
        P = vmf*vmf*gff + vmf*vmt*(cos(d)*gft + sin(d)*bft)
        Q = vmf*vmf*(-bff) + vmf*vmt*(sin(d)*gft - cos(d)*bft)
        return P, Q
    def F(z, ar, cos, sin):
        va, vm, pg, qg = assemble(z, ar)
        P = [ar(0) - Pd[i] - vm[i]*vm[i]*Gs[i] for i in range(n)]
        Q = [ar(0) - Qd[i] + vm[i]*vm[i]*Bs[i] for i in range(n)]
        for k, g in enumerate(G): P[g['bus']] += pg[k]; Q[g['bus']] += qg[k]
        fl = []
        for b, Yp in zip(m['brs'], Yc):
            f, t = b['f'], b['t']
            pf, qf = bflow((Yp['ff'], Yp['ft']), vm[f], vm[t], va[f]-va[t], cos, sin)
            pt, qt = bflow((Yp['tt'], Yp['tf']), vm[t], vm[f], va[t]-va[f], cos, sin)
            P[f] -= pf; Q[f] -= qf; P[t] -= pt; Q[t] -= qt; fl.append((pf, qf, pt, qt))
        return P + Q, (va, vm, pg, qg, fl)
    # Newton in mp (point) with numerical Jacobian via iv-free finite differences replaced by mp diff
    z = [assemble_v for assemble_v in []]
    z = []
    for kind, i in unk: z.append({'va': va0, 'vm': vm0, 'pg': pg0, 'qg': qg0}[kind][i])
    mid = lambda v: mpmath.mpf(v.mid.a) if hasattr(v, "mid") else mpmath.mpf(v)
    def Fp(zz): return [mid(v) for v in F([iv.mpf(x) for x in zz], iv.mpf, iv.cos, iv.sin)[0]]
    def Jac(zz, h=mpmath.mpf(2)**-60):
        f0 = Fp(zz); J = mpmath.matrix(2*n, 2*n)
        for j in range(2*n):
            z2 = list(zz); z2[j] += h; f1 = Fp(z2)
            for i in range(2*n): J[i, j] = (f1[i]-f0[i])/h
        return J
    for it in range(8):
        f0 = Fp(z); J = Jac(z)
        dz = mpmath.lu_solve(J, mpmath.matrix(f0))
        z = [z[i] - dz[i] for i in range(2*n)]
    res = max(abs(v) for v in Fp(z))
    # Krawczyk: K = z - C F(z) + (I - C J(X)) (X - z); J(X) by interval derivative via iv finite? use analytic slopes:
    C = mpmath.inverse(Jac(z))
    r = mpmath.mpf(rad)
    X = [iv.mpf([zi - r, zi + r]) for zi in z]
    # interval Jacobian by automatic differentiation-free mean-value: J(X) enclosed with interval forward-mode duals
    Dar = lambda v: D(iv.mpf(v), {})
    FD = F([D(X[j], {j: iv.mpf(1)}) for j in range(2*n)], Dar, dcos, dsin)[0]
    JX = [[fd.g.get(k, iv.mpf(0)) for k in range(2*n)] for fd in FD]
    Fz = F([iv.mpf(x) for x in z], iv.mpf, iv.cos, iv.sin)[0]
    N = 2*n; ok = True; K = []
    C = [[iv.mpf(C[i, j]) for j in range(N)] for i in range(N)]
    for i in range(N):
        s = iv.mpf(z[i])
        for j in range(N): s -= C[i][j] * Fz[j]
        for k in range(N):
            a = iv.mpf(1 if i == k else 0)
            for j in range(N): a -= C[i][j] * JX[j][k]
            s += a * (X[k] - iv.mpf(z[k]))
        K.append(s)
        if not (s.a > X[i].a and s.b < X[i].b): ok = False
    # limit checks over box X (K subset X so solution lies in K)
    _, (va, vm, pg, qg, fl) = F(K, iv.mpf, iv.cos, iv.sin)
    fails = []; checks = 0
    def chk(cond, name):
        nonlocal checks; checks += 1
        if not cond: fails.append(name)
    for i in range(n):
        chk(vm[i].a >= iv.mpf(bus[i][12]).b and vm[i].b <= iv.mpf(bus[i][11]).a, f'vm{i}')
    rawg = m['raw']['gen']; gi = [k for k, r in enumerate(rawg) if int(float(r[7])) > 0]
    for k, g in enumerate(G):
        r = rawg[gi[k]]
        chk(pg[k].a >= (iv.mpf(r[9])/B).b and pg[k].b <= (iv.mpf(r[8])/B).a, f'pg{k}')
        chk(qg[k].a >= (iv.mpf(r[4])/B).b and qg[k].b <= (iv.mpf(r[3])/B).a, f'qg{k}')
    for b, (pf, qf, pt, qt) in zip(m['brs'], fl):
        rate2 = (iv.mpf(b['raw'][5])/B)**2
        chk((pf*pf + qf*qf).b <= rate2.a, 'Sf'); chk((pt*pt + qt*qt).b <= rate2.a, 'St')
        d = va[b['f']] - va[b['t']]
        amin = iv.mpf(b['raw'][11])*iv.pi/180; amax = iv.mpf(b['raw'][12])*iv.pi/180
        chk(d.a >= amin.b and d.b <= amax.a, 'ang')
    cost = iv.mpf(0); rawc = m['raw']['gencost']
    for k, g in enumerate(G):
        c = rawc[gi[k]]; nc = int(float(c[3])); co = [iv.mpf(x) for x in c[4:4+nc]]
        co = [iv.mpf(0)]*(3-nc) + co
        p = pg[k]*B; cost += co[0]*p*p + co[1]*p + co[2]
    return dict(krawczyk=ok, residual=float(res), checks=checks, fails=fails, cost=[float(cost.a), float(cost.b)])

class D:
    """forward-mode dual numbers over iv for interval Jacobian"""
    def __init__(s, v, g): s.v, s.g = v, g
    def _c(s, o): return o if isinstance(o, D) else D(o if isinstance(o, iv.mpf) else iv.mpf(o), {})
    def __add__(s, o):
        o = s._c(o); g = dict(s.g)
        for k, v in o.g.items(): g[k] = g.get(k, 0) + v
        return D(s.v + o.v, g)
    __radd__ = __add__
    def __neg__(s): return D(-s.v, {k: -v for k, v in s.g.items()})
    def __sub__(s, o): return s + (-s._c(o))
    def __rsub__(s, o): return s._c(o) + (-s)
    def __mul__(s, o):
        o = s._c(o); g = {k: v*o.v for k, v in s.g.items()}
        for k, v in o.g.items(): g[k] = g.get(k, 0) + v*s.v
        return D(s.v*o.v, g)
    __rmul__ = __mul__
    def __truediv__(s, o):
        o = s._c(o); return s * D(1/o.v, {k: -v/(o.v*o.v) for k, v in o.g.items()})

def dcos(x): return D(iv.cos(x.v), {k: -iv.sin(x.v)*v for k, v in x.g.items()}) if isinstance(x, D) else iv.cos(x)
def dsin(x): return D(iv.sin(x.v), {k: iv.cos(x.v)*v for k, v in x.g.items()}) if isinstance(x, D) else iv.sin(x)


if __name__ == '__main__':
    path = sys.argv[1]; eps = float(sys.argv[2]) if len(sys.argv) > 2 else 1e-7
    d = parse(path); m = build(d); m['raw'] = d
    (Va, Vm, Pg, Qg), res = solve(m, eps)
    print(path.split('/')[-1], 'local obj', res.fun, res.message)
    np.save(path.split('/')[-1] + '.x.npy', np.concatenate([Va, Vm, Pg, Qg]))
    v = verify(m, Va, Vm, Pg, Qg)
    print(json.dumps(v))
    json.dump(dict(case=path.split('/')[-1], local_obj=float(res.fun), eps=eps, **v),
              open('ub_' + path.split('/')[-1].replace('.m', '') + '.json', 'w'), indent=1)
