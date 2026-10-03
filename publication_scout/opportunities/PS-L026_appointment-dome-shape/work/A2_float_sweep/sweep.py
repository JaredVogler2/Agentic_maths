"""Float64 sweep: optimal gaps for many (n, weights) and a dome test.  Exploratory only (not a result).
Gradient by complex step through the generic chain objective (exact to machine precision).
Output: one JSON line per instance in sweep_<variant>.jsonl (resumable: done keys are skipped)."""
import sys, os, json, math, cmath, itertools
import numpy as np
from scipy.optimize import minimize
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A1_poisson_chain'))
from chain import objective

def solve(n, wW, wI, wO, T):
    def f(x):
        return objective(list(x), n, wW, wI, wO, T, exp=math.exp, one=1.0)
    def g(x):
        out = np.zeros(len(x)); h = 1e-30
        for i in range(len(x)):
            z = [complex(v) for v in x]; z[i] += 1j * h
            out[i] = objective(z, n, wW, wI, wO, T, exp=cmath.exp, one=1.0 + 0j).imag / h
        return out
    best = None
    starts = (np.full(n - 1, 1.0),) if wO else (np.full(n - 1, 1.0), np.full(n - 1, 0.3), np.full(n - 1, 2.5))
    for x0 in starts:  # V2: one start (convex problem)
        r = minimize(f, x0, jac=g, method='L-BFGS-B', bounds=[(0, None)] * (n - 1),
                     options=dict(ftol=1e-16, gtol=1e-12, maxiter=20000, maxcor=30))
        if best is None or r.fun < best.fun:
            best = r
    x = best.x
    gr = g(x)
    kkt = max([abs(gr[i]) if x[i] > 1e-9 else max(0.0, -gr[i]) for i in range(n - 1)] + [0.0])
    return x.tolist(), float(best.fun), kkt

def dome_violation(x, tol=0.0):
    d = np.diff(x)
    worst = 0.0; where = None
    for i in range(len(d)):
        for j in range(i + 1, len(d)):
            v = min(-d[i], d[j])
            if v > worst:
                worst, where = v, (i, j)
    return worst, where

def job(key):
    n, wW, wI, wO, T = key
    x, fval, kkt = solve(n, wW, wI, wO, T)
    viol, where = dome_violation(x)
    return dict(n=n, wW=wW, wI=wI, wO=wO, T=T, x=x, F=fval, kkt=kkt, viol=viol, where=where)

if __name__ == '__main__':
    variant = sys.argv[1]
    keys = []
    if variant == 'V1':
        oms = [0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99]
        for n in range(3, 16):
            for om in oms:
                keys.append((n, 1 - om, om, 0.0, None))
    else:  # V2: waiting + idle + overtime, session length T = tau * n (mean service 1)
        for n in range(3, 11):
            for wW, wI, wO in itertools.product([1.0], [0.0, 0.2, 1.0], [0.2, 1.0, 5.0, 25.0]):
                for tau in (0.6, 0.8, 1.0, 1.2):
                    keys.append((n, wW, wI, wO, tau * n))
    out = 'sweep_%s.jsonl' % variant
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line); done.add((r['n'], r['wW'], r['wI'], r['wO'], r['T']))
    keys = [k for k in keys if k not in done]
    with Pool(2) as pool, open(out, 'a') as fh:
        for r in pool.imap_unordered(job, keys):
            fh.write(json.dumps(r) + '\n'); fh.flush()
    print('done', variant, len(keys))
