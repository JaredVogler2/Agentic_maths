"""Red-team valley hunt in regimes NOT covered by the discovery grid (float64 search, rt_eval model).
Any float valley with both legs > 1e-6 would be refined in mpmath; none expected.
Usage: python3 rt_hunt.py OUT.jsonl
"""
import sys, json, math, time, itertools
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammainc, gammaincc, gammaln
from multiprocessing import Pool
from rt_eval import F_float, is_dome

NMAX = 40
FACT = np.array([math.factorial(k) for k in range(NMAX + 3)], dtype=float)
BIN = np.array([[math.comb(k, m) for k in range(NMAX + 2)] for m in range(NMAX + 2)], dtype=float)

def F_fast(x, wW, wI, wO=0.0, T=None):
    n = len(x) + 1
    a = 1.0; p = np.zeros(0); sW = 0.0; sI = 0.0
    for i in range(n):
        q = np.empty(len(p) + 1); q[0] = a; q[1:] = p / np.arange(1, len(p) + 1)
        K = len(q)
        EU = q @ FACT[1:K + 1]
        if i == n - 1:
            break
        xi = x[i]
        ks = np.arange(K)
        a = (q * FACT[:K]) @ gammainc(ks + 1, xi) if xi > 0 else 0.0
        # pn[m] = e^{-x} sum_k q_k C(k,m) x^{k-m}
        powv = xi ** np.clip(ks[None, :] - ks[:, None], 0, None)
        M = BIN[:K, :K] * powv
        p = math.exp(-xi) * (M @ q)
        EW = p @ FACT[1:K + 1]
        sW += EW; sI += xi - EU + EW
    v = wW * sW + wI * sI
    if wO:
        tn = float(np.sum(x)); d = T - tn
        if d <= 0:
            ot = tn - T + EU
        else:
            ks = np.arange(K)
            ot = q @ (np.exp(gammaln(ks + 2)) * gammaincc(ks + 2, d) - d * np.exp(gammaln(ks + 1)) * gammaincc(ks + 1, d))
        v += wO * ot
    return v

def grad(x, args, h=1e-6):
    g = np.empty(len(x))
    for i in range(len(x)):
        e = np.zeros(len(x)); e[i] = h
        g[i] = (F_fast(x + e, *args) - F_fast(np.maximum(x - e, 0), *args)) / (h + min(h, x[i]))
    return g

def solve(inst):
    n, wW, wI, wO, T, tag = inst
    args = (wW, wI, wO, T)
    x0 = np.full(n - 1, 1.2)
    r = minimize(lambda z: F_fast(z, *args), x0, jac=lambda z: grad(z, args), method='L-BFGS-B',
                 bounds=[(0, None)] * (n - 1), options=dict(maxiter=5000, ftol=1e-15, gtol=1e-10))
    x = r.x; d = np.diff(x)
    # significant valley: some i<j with d_i < -thr and d_j > thr
    best = 0.0
    mn = np.inf
    for j in range(len(d)):
        if j: mn = min(mn, d[j - 1])
        if j and d[j] > 0 and mn < 0:
            best = max(best, min(-mn, d[j]))
    return dict(tag=tag, n=n, wW=wW, wI=wI, wO=wO, T=T, x=list(map(float, x)), F=float(r.fun),
                gnorm=float(np.max(np.abs(grad(x, args)))), valley_depth=float(best),
                dome_1e7=is_dome(d, 1e-7), success=bool(r.success))

def instances():
    L = []
    for n in range(3, 16):
        for om in (0.001, 0.003, 0.005, 0.995, 0.997, 0.999):
            L.append((n, 1 - om, om, 0.0, None, 'V1_extreme_omega'))
    for n in range(3, 13):
        for wI, wO, tau in itertools.product((2.0, 5.0), (0.05, 0.2), (0.3, 0.5, 1.5, 2.0)):
            L.append((n, 1.0, wI, wO, tau * n, 'V2_bigwI_smallwO'))
        for wW, wO, tau in itertools.product((0.05, 0.2), (1.0, 5.0), (0.6, 1.0)):
            L.append((n, wW, 1.0, wO, tau * n, 'V2_idle_dominant'))
    for n in range(11, 17):
        for wI, wO, tau in itertools.product((0.0, 1.0), (1.0, 5.0), (0.8, 1.0)):
            L.append((n, 1.0, wI, wO, tau * n, 'V2_large_n'))
    return L

if __name__ == '__main__':
    # self-test of the fast evaluator against rt_eval.F_float
    for x, a in [([0.7, 1.1, 1.3, 0.9, 0.5], (0.6, 0.4, 0, None)), ([1.5, 0.2, 2.0, 1.0], (1, 0.2, 5, 3.0)),
                 ([1.5, 0.2, 2.0, 1.0], (1, 0.2, 5, 6.5))]:
        assert abs(F_fast(np.array(x), *a) - F_float(x, *a)) < 1e-11
    L = instances()
    t = time.time()
    with Pool(2) as pool, open(sys.argv[1], 'w') as fo:
        k = 0
        for r in pool.imap_unordered(solve, L, chunksize=4):
            fo.write(json.dumps(r) + '\n'); k += 1
    print('instances', len(L), 'written', k, 'sec', round(time.time() - t))
