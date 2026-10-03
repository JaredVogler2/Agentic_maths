"""A2: global (finite-step) pairs. lam sorted random; mu = lam + sum_k c_k v_k (random basic l-vectors, random c_k>0),
kept only if mu sorted and positive. Screen log f_lam - log f_mu for any decrease on a fine t grid (float64, mpmath
re-check of the worst case). Usage: python3 global_scan.py n seed seconds"""
import sys, json, time, itertools, numpy as np
sys.path.insert(0, '../A1_infinitesimal_search')
from lib import basic_l_vectors
n, seed, budget = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
rng = np.random.default_rng(seed); V = np.array(basic_l_vectors(n), float)
def logf(rates, t):
    x = np.outer(rates, t)
    return np.log(-np.expm1(-x)).sum(0) + np.log((rates[:, None] / np.expm1(x)).sum(0))
t = np.geomspace(1e-3, 60, 3000)
worst = (-np.inf, None); tested = 0; t0 = time.time()
while time.time() - t0 < budget:
    lam = np.sort(np.exp(rng.normal(0, rng.choice([0.3, 1.0, 2.0]), n))); lam /= lam[0]
    k = rng.integers(1, 4); idx = rng.integers(0, len(V), k); c = rng.exponential(1.0, k) * rng.choice([0.01, 0.1, 0.5])
    mu = lam + (c[:, None] * V[idx]).sum(0)
    if np.any(np.diff(mu) < 0) or mu.min() <= 0: continue
    tt = t / lam[-1] * 10 if rng.random() < 0.3 else t
    d = logf(lam, tt) - logf(mu, tt)            # must be nondecreasing
    drop = (np.maximum.accumulate(d) - d).max() / max(np.ptp(d), 1e-300)
    tested += 1
    if drop > worst[0]:
        worst = (float(drop), {"lam": lam.tolist(), "mu": mu.tolist(), "vs": V[idx].astype(int).tolist(), "c": c.tolist()})
out = {"n": n, "seed": seed, "pairs_tested": tested, "secs": round(time.time() - t0), "worst_relative_drop": worst[0], **worst[1]}
open(f"results_n{n}.jsonl", "a").write(json.dumps(out) + "\n"); print(json.dumps(out))
