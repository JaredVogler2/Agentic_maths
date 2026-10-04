"""Red-team blind re-implementation (2026-10-04) of the coded platelet MDP of S1/S2.
Written from S2 source (src/m = 3/Value Iteration.py, src/ m = 5/ADP.py) only; does NOT import research code.
Algorithm: post-arrival-stock decomposition W(s) + value iteration warm start, then POLICY ITERATION with exact
policy evaluation by a Krylov solve (scipy GMRES on the matrix-free policy operator), and a final full Bellman
residual certificate ||Tv - v||_inf / (1 - 0.95)  (one-step operator on the 7-tuple is a 0.95-contraction).
Usage: python3 rt_solver.py m kappa theta "c0..,c1.." [mutation]
"""
import sys, json, itertools, time
import numpy as np
from scipy.stats import nbinom
from scipy.sparse.linalg import LinearOperator, gmres

ALPHA = 0.95
NVI = 25
SIZE = [3.497361, 10.985837, 7.183407, 11.064622, 5.930222, 5.473242, 2.193797]
MEANS = [5.660569, 6.922555, 6.504332, 6.165049, 5.816060, 3.326408, 3.426814]
CAP = 20


def comps(total_max, k):
    """all k-vectors of nonneg ints with sum <= total_max"""
    out = []
    def rec(prefix, left, k):
        if k == 0:
            out.append(tuple(prefix)); return
        for v in range(left + 1):
            rec(prefix + [v], left - v, k - 1)
    rec([], total_max, k)
    return out


def enum_arr(total_max, k):
    return np.array(comps(total_max, k), dtype=np.int64).reshape(-1, k)


_STRUCT = {}
def structure(m):
    """parameter-free structure: states, post-arrival stocks, OUFO transitions, (x,z)->s transitions with Y"""
    if m in _STRUCT:
        return _STRUCT[m]
    B = CAP + 1
    xs = enum_arr(CAP, m - 1); ss = enum_arr(CAP, m)
    nX, nS = len(xs), len(ss)
    xlook = np.full(B ** (m - 1), -1, dtype=np.int64); xlook[xs @ (B ** np.arange(m - 1))] = np.arange(nX)
    slook = np.full(B ** m, -1, dtype=np.int64); slook[ss @ (B ** np.arange(m))] = np.arange(nS)
    nxt = np.zeros((nS, B), dtype=np.int64); tot = ss.sum(1)
    for D in range(B):
        rem = ss.copy(); need = np.full(nS, D)
        for k in range(m):                     # OUFO: life 1 first
            take = np.minimum(rem[:, k], need); rem[:, k] -= take; need -= take
        xn = rem[:, :0:-1]                     # [life m, ..., life 2]
        nxt[:, D] = xlook[xn @ (B ** np.arange(m - 1))]
    assert (nxt >= 0).all()
    tp, ts, tz, tY = [], [], [], []
    px, pz = [], []
    for z in range(B):
        Y = enum_arr(z, m); Y = Y[Y.sum(1) == z]
        ok = np.where(xs.sum(1) + z <= CAP)[0]
        base = len(px); px.extend(ok.tolist()); pz.extend([z] * len(ok))
        xl = np.concatenate([xs[ok][:, ::-1], np.zeros((len(ok), 1), dtype=np.int64)], 1)  # life1..life m-1, 0
        S = xl[:, None, :] + Y[None, :, :]
        sid = slook[S.reshape(-1, m) @ (B ** np.arange(m))]
        assert (sid >= 0).all()
        tp.append(np.repeat(base + np.arange(len(ok)), len(Y))); ts.append(sid)
        tz.append(np.full(len(sid), z, dtype=np.int8)); tY.append(np.tile(Y.astype(np.int8), (len(ok), 1)))
    st = dict(xs=xs, ss=ss, nX=nX, nS=nS, nxt=nxt, tot=tot, px=np.array(px), pz=np.array(pz),
              tp=np.concatenate(tp), ts=np.concatenate(ts), tz=np.concatenate(tz), tY=np.concatenate(tY))
    from scipy.special import gammaln
    Yf = st['tY'].astype(float)
    st['logcoef'] = gammaln(st['tz'].astype(float) + 1) - gammaln(Yf + 1).sum(1)
    _STRUCT[m] = st
    return st


def build(m, kappa, theta, plogit, h=1.0, l=20.0, mutation=None):
    st = structure(m)
    c0 = np.array(plogit[:m - 1], float); c1 = np.array(plogit[m - 1:], float)
    pmf = np.zeros((7, CAP + 1))
    for d in range(7):
        p = SIZE[d] / (SIZE[d] + MEANS[d])
        pmf[d, :CAP] = nbinom.pmf(np.arange(CAP), SIZE[d], p)
        pmf[d, CAP] = 1.0 - pmf[d, :CAP].sum()
    if mutation == 'demand_shift':
        pmf = np.roll(pmf, 1, axis=0)
    D = np.arange(CAP + 1)[None, :]; tot = st['tot'][:, None]; s1 = st['ss'][:, [0]]
    hold = np.maximum(tot - D, 0)
    if mutation == 'no_hold_expiring':
        hold = hold - np.maximum(s1 - D, 0)
    cst = h * hold + l * np.maximum(D - tot, 0) + theta * np.maximum(s1 - D, 0)
    z = np.arange(CAP + 1)[:, None]
    e = np.exp(c0[None, :] + c1[None, :] * z)
    P = np.concatenate([np.ones((CAP + 1, 1)), e], 1) / (1 + e.sum(1, keepdims=True))   # life1..life m
    if mutation == 'shelf_reversed':
        P = P[:, ::-1]
    logP = np.log(P)
    tpr = np.exp(st['logcoef'] + (st['tY'].astype(float) * logP[st['tz'].astype(int)]).sum(1))
    xidx = {tuple(x): i for i, x in enumerate(st['xs'].tolist())}
    return dict(m=m, kappa=kappa, nX=st['nX'], nS=st['nS'], xs=st['xs'], xidx=xidx, pmf=pmf, nxt=st['nxt'],
                cst=cst, px=st['px'], pz=st['pz'], tp=st['tp'], ts=st['ts'], tpr=tpr)


def W_of(M, V, d):
    """W_d(s) = sum_D pmf_d(D)[cost(s,D) + alpha V_{d+1}(next(s,D))]"""
    return (M['pmf'][d][None, :] * (M['cst'] + ALPHA * V[(d + 1) % 7][M['nxt']])).sum(1)


def Q_all(M, W):
    q = np.bincount(M['tp'], weights=M['tpr'] * W[M['ts']], minlength=len(M['px']))
    return q + M['kappa'] * (M['pz'] > 0)


def greedy(M, q):
    # min over z per x, ties -> smallest z. Pairs are generated z-major; order by (x, q, z)
    order = np.lexsort((M['pz'], q, M['px']))
    px_sorted = M['px'][order]
    first = np.r_[True, px_sorted[1:] != px_sorted[:-1]]
    sel = order[first]
    v = np.empty(M['nX']); pol = np.empty(M['nX'], dtype=np.int64); pid = np.empty(M['nX'], dtype=np.int64)
    v[M['px'][sel]] = q[sel]; pol[M['px'][sel]] = M['pz'][sel]; pid[M['px'][sel]] = sel
    return v, pol, pid


def bellman(M, V):
    newV = np.empty_like(V); pols = []; pids = []
    for d in range(7):
        q = Q_all(M, W_of(M, V, d))
        v, pol, pid = greedy(M, q); newV[d] = v; pols.append(pol); pids.append(pid)
    return newV, pols, pids


def policy_eval(M, pids, V0):
    nX = M['nX']
    # restrict transitions to chosen pairs
    subs = []
    for d in range(7):
        mask = np.zeros(len(M['px']), bool); mask[pids[d]] = True
        keep = mask[M['tp']]
        rowmap = np.full(len(M['px']), -1); rowmap[pids[d]] = M['px'][pids[d]]
        subs.append((rowmap[M['tp'][keep]], M['ts'][keep], M['tpr'][keep], M['pz'][pids[d]][np.argsort(M['px'][pids[d]])]))

    def apply_PV(V):  # returns c_pi + alpha P_pi V  (affine) ; we split
        out = np.empty_like(V)
        for d in range(7):
            r, s, p, zsel = subs[d]
            W = (M['pmf'][d][None, :] * (ALPHA * V[(d + 1) % 7][M['nxt']])).sum(1)
            out[d] = np.bincount(r, weights=p * W[s], minlength=nX)
        return out
    c = np.empty((7, nX))
    for d in range(7):
        r, s, p, zsel = subs[d]
        Wc = (M['pmf'][d][None, :] * M['cst']).sum(1)
        c[d] = np.bincount(r, weights=p * Wc[s], minlength=nX) + M['kappa'] * (zsel > 0)
    n = 7 * nX
    A = LinearOperator((n, n), matvec=lambda v: v - apply_PV(v.reshape(7, nX)).ravel(), dtype=float)
    sol, info = gmres(A, c.ravel(), x0=V0.ravel(), rtol=1e-15, atol=1e-11, restart=60, maxiter=200)
    return sol.reshape(7, nX), info


def solve(m, kappa, theta, plogit, mutation=None, verbose=False):
    t0 = time.time()
    M = build(m, kappa, theta, plogit, mutation=mutation)
    V = np.zeros((7, M['nX']))
    for it in range(NVI):            # VI warm start (NOT run to convergence)
        V, pols, pids = bellman(M, V)
    hist = []
    for k in range(20):              # policy iteration
        Vp, info = policy_eval(M, pids, V)
        TV, pols2, pids2 = bellman(M, Vp)
        res = np.abs(TV - Vp).max()
        changed = sum(int((pols2[d] != pols[d]).sum()) for d in range(7))
        hist.append((k, info, res, changed))
        V, pols, pids = Vp, pols2, pids2
        if changed == 0:
            break
    x0 = M['xidx'][tuple([0] * (m - 1))]
    return dict(m=m, kappa=kappa, theta=theta, plogit=plogit, mutation=mutation, V00=float(V[0, x0]),
                residual=float(res), cert_halfwidth=float(res / (1 - ALPHA)), pi_hist=hist,
                nstates=7 * M['nX'], secs=time.time() - t0), M, V, pols


if __name__ == '__main__':
    m = int(sys.argv[1]); kappa = float(sys.argv[2]); theta = float(sys.argv[3])
    plogit = json.loads(sys.argv[4]); mut = sys.argv[5] if len(sys.argv) > 5 else None
    r, *_ = solve(m, kappa, theta, plogit, mut)
    print(json.dumps(r, default=str))
