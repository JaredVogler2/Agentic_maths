"""Outer search over class phases (and masses) of the inner SDP value. Seeded, time-capped, logs JSON lines."""
import numpy as np, json, sys, time, warnings
from scipy.optimize import minimize
from inner_sdp import solve_inner
warnings.filterwarnings("ignore")

def unpack(x, m, free_mass):
    phi = np.concatenate([[0.0], x[:m-1]])
    if free_mass:
        z = np.concatenate([[0.0], x[m-1:]])
        p = np.exp(z - z.max()); p /= p.sum()
    else:
        p = np.ones(m)/m
    return p, phi

def run(m, free_mass, seed, budget_s, out, gamma=1e-4, tgap=1e-3, start=None, kappa=20.0):
    rng = np.random.default_rng(seed)
    t0 = time.time(); best = (-1, None); k = 0
    while time.time() - t0 < budget_s:
        k += 1
        if start is not None and k == 1:
            x0 = start
        else:
            x0 = np.concatenate([rng.uniform(0, 2*np.pi, m-1), rng.normal(0, 0.5, m-1) if free_mass else []])
        f = lambda x: -solve_inner(*unpack(x, m, free_mass), gamma=gamma, tgap=tgap, kappa=kappa)
        r = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=600 if m <= 8 else 1000, xatol=1e-7, fatol=1e-9))
        r = minimize(f, r.x, method="Nelder-Mead", options=dict(maxfev=600, xatol=1e-8, fatol=1e-10))
        p, phi = unpack(r.x, m, free_mass)
        val = solve_inner(p, phi, gamma=1e-7, tgap=tgap)  # hard-constrained value at the found phases
        rec = dict(m=m, free_mass=free_mass, seed=seed, restart=k, val=val, phi=phi.tolist(), p=p.tolist(), t=time.time()-t0)
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        if val > best[0]:
            best = (val, rec)
            print(f"m={m} fm={free_mass} restart {k}: new best {val:.9f}", flush=True)
    return best

if __name__ == "__main__":
    m = int(sys.argv[1]); fm = sys.argv[2] == "1"; seed = int(sys.argv[3]); budget = float(sys.argv[4])
    run(m, fm, seed, budget, f"runs_m{m}_fm{int(fm)}_s{seed}.jsonl")
