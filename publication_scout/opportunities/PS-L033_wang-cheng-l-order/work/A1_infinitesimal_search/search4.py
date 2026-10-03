"""A1 adversarial search over the infinitesimal form, using the exact worst basic l-vector.
For sorted lam (lam_1 = 1, gaps in [1e-3, e^5]) and t>0 let a_i(t) = d/dt dlog f_lam(t)/dlam_i.
Conjecture <=> W(lam,t) = max_{basic v} sum v_i a_i(t) <= 0 for all lam, t.
Objective Omega = max_v (v.a) / D_v, D_v = sum_{v_i!=0}|a_i-a_1| + |sum v|.|a_1|  (scale-free; Omega>0 iff W>0).
Usage: python3 search4.py n seed seconds all|balanced min_gap log_max_gap  (2026-10-03 continuation: wider box)"""
import sys, json, time, numpy as np
from scipy.optimize import minimize
from lib import dg_terms, worst_basic, basic_l_vectors
n, seed, budget = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
BAL = sys.argv[4] == "balanced"   # restrict to basic l-vectors with sum(v) = 0
rng = np.random.default_rng(seed)
ZMIN, ZMAX = np.log(float(sys.argv[5])), float(sys.argv[6])
def lam_of(z): return np.concatenate([[1.0], 1.0 + np.cumsum(np.exp(np.clip(z, ZMIN, ZMAX)))])
V = np.array([v for v in basic_l_vectors(n) if (not BAL) or sum(v) == 0], float); AV = np.abs(V); SV = np.abs(V.sum(1))
def omega_grid(lam, t):
    A = dg_terms(lam, t)                                   # n x T
    num = V @ A                                            # |V| x T
    den = AV @ np.abs(A - A[0:1, :]) + SV[:, None] * np.abs(A[0:1, :])
    with np.errstate(all='ignore'):
        r = num / np.maximum(den, 1e-300)
    r = np.where(t[None, :] * lam[0] > 300.0, -1.0, r)   # lam_1 t > 300 (S^2 underflows near 354): float64 underflow regime, not scored
    return np.nan_to_num(r, nan=-1.0).max(0)   # overflow (S=0) points scored -1, not candidates
def omega_pt(p):
    lam = lam_of(p[:-1]); t = np.array([np.exp(np.clip(p[-1], -12, 8))])
    return omega_grid(lam, t)[0]
best = (-9, None); t0 = time.time(); starts = 0; evals = 0; pos = 0
tg = np.geomspace(1e-5, 300, 160)
while time.time() - t0 < budget:
    z = rng.normal(rng.choice([-3.0, -1.0, 0.0, 1.0]), rng.choice([0.5, 1.5, 3.0]), n - 1)
    lam = lam_of(z); og = omega_grid(lam, tg / 1.0); k = int(np.argmax(og)); starts += 1
    if og.max() > 0: pos += 1
    res = minimize(lambda p: -omega_pt(p), np.concatenate([z, [np.log(tg[k])]]), method="Nelder-Mead",
                   options={"maxiter": 250 * n, "xatol": 1e-7, "fatol": 1e-12})
    evals += res.nfev
    val = -res.fun
    if val > best[0]:
        lam2 = lam_of(res.x[:-1]); t2 = float(np.exp(np.clip(res.x[-1], -12, 8)))
        w, v = worst_basic(dg_terms(lam2, np.array([t2]))[:, 0])
        best = (val, {"lam": lam2.tolist(), "t": t2, "v": list(v), "W": float(w),
                      "min_gap": float(np.diff(lam2).min())})
out = {"n": n, "seed": seed, "mode": "balanced" if BAL else "all", "zmin": float(sys.argv[5]), "zmax": ZMAX, "starts": starts, "evals": evals, "grid_positive_hits": pos,
       "secs": round(time.time() - t0), "best_Omega": best[0], **best[1]}
open(f"results_wide_n{n}{'_bal' if BAL else ''}.jsonl", "a").write(json.dumps(out) + "\n"); print(json.dumps(out))
