"""Sanity: Monte Carlo of the Lindley recursion vs rt_eval; float vs mp backend; BBM equidistant values."""
import numpy as np, mpmath as mp
from rt_eval import F_float, F_mp
rng = np.random.default_rng(12345)
def mc(x, wW, wI, wO, T, R=400000):
    n = len(x)+1; t = np.concatenate([[0], np.cumsum(x)])
    S = rng.exponential(1.0, size=(R, n))
    W = np.zeros(R); sW = np.zeros(R); sI = np.zeros(R)
    for i in range(n-1):
        U = W + S[:, i]
        I = np.maximum(x[i]-U, 0); W = np.maximum(U-x[i], 0)
        sW += W; sI += I
    C = t[-1] + W + S[:, -1]
    tot = wW*sW + wI*sI + (wO*np.maximum(C-T, 0) if wO else 0)
    return tot.mean(), tot.std()/np.sqrt(R)
cases = [([0.7,1.1,1.3,0.9,0.5], 0.6, 0.4, 0, None),
         ([1.5,0.2,2.0,1.0], 1.0, 0.2, 5.0, 3.0),
         ([1.5,0.2,2.0,1.0], 1.0, 0.2, 5.0, 6.5),
         ([0.3]*8, 1.0, 1.0, 1.0, 1.0)]
for x, wW, wI, wO, T in cases:
    f = F_float(x, wW, wI, wO, T); g = F_mp(x, wW, wI, wO, T)
    m, s = mc(np.array(x), wW, wI, wO, T)
    print(f"x={x} F_float={f:.10f} F_mp={mp.nstr(g,15)} MC={m:.5f}+-{s:.5f} z={(f-m)/s:+.2f} |float-mp|={abs(f-float(g)):.1e}")
mp.mp.dps = 30
for n in (40, 41):
    for y in (1.2, 1.5, 1.8):
        print(n, y, mp.nstr(F_mp([y]*(n-1), 0.5, 0.5), 8))
