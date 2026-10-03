"""Monte Carlo (Lindley recursion, independent seed) vs rt_eval for overtime cases, 4e6 reps in chunks."""
import numpy as np
from rt_eval import F_float
rng = np.random.default_rng(20261003)
def mc(x, wW, wI, wO, T, R=4000000, chunk=500000):
    vals = []
    n = len(x) + 1; tn = sum(x)
    for _ in range(R // chunk):
        S = rng.exponential(1.0, size=(chunk, n)); W = np.zeros(chunk); tot = np.zeros(chunk)
        for i in range(n - 1):
            U = W + S[:, i]; tot += wI * np.maximum(x[i] - U, 0); W = np.maximum(U - x[i], 0); tot += wW * W
        tot += wO * np.maximum(tn + W + S[:, -1] - T, 0)
        vals.append(tot)
    v = np.concatenate(vals); return v.mean(), v.std() / np.sqrt(len(v))
for x, a in [([1.5, 0.2, 2.0, 1.0], (1, 0.2, 5, 3.0)), ([1.5, 0.2, 2.0, 1.0], (1, 0.2, 5, 6.5)), ([0.05, 0.3, 0.4, 0.4, 0.2], (0.01, 0.99, 25, 0.9))]:
    f = F_float(x, *a); m, s = mc(x, *a); print(x, a, f"exact={f:.6f} MC={m:.6f}+-{s:.6f} z={(f-m)/s:+.2f}")
