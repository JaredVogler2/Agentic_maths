"""Outer search (multi-start Nelder-Mead, soft gap) over phases+masses of the inner SDP value.
usage: python3 outer2.py <m> <free_mass 0/1> <seed> <budget_s> [seed_from_s7 0/1]
Writes runs2_m{m}_fm{fm}_s{seed}_{tag}.jsonl, one line per restart (hard-gap value gamma=1e-7 recorded)."""
import numpy as np, json, sys, time, warnings
from scipy.optimize import minimize
from inner_fast import solve
warnings.filterwarnings("ignore")

def unpack(x, m, fm):
    phi = np.concatenate([[0.0], x[:m-1]])
    if fm:
        z = np.concatenate([[0.0], x[m-1:]]); p = np.exp(z - z.max()); p /= p.sum()
    else:
        p = np.ones(m)/m
    return p, phi

def pack(p, phi, fm):
    phi = phi - phi[0]
    x = list(phi[1:])
    if fm:
        z = np.log(p); x += list(z[1:] - z[0])
    return np.array(x)

def s7_seed(m, rng):
    d = np.load("s7_template.npy", allow_pickle=True).item()
    p, phi = d["p"].copy(), d["phi"].copy()
    while len(p) < m:  # split a random class into two with tiny phase perturbation
        j = rng.integers(len(p)); p = np.append(p, p[j]/2); p[j] /= 2
        phi = np.append(phi, phi[j] + rng.normal(0, 0.05))
    return p, phi

def run(m, fm, seed, budget, s7):
    rng = np.random.default_rng(seed); out = f"runs2_m{m}_fm{int(fm)}_s{seed}_{'s7' if s7 else 'rand'}.jsonl"
    t0 = time.time(); best = -1; k = 0
    while time.time() - t0 < budget:
        k += 1
        if s7:
            p, phi = s7_seed(m, rng); x0 = pack(p, phi, fm) + rng.normal(0, 0.02 if k > 1 else 0.0, size=(2*m-2 if fm else m-1))
        else:
            x0 = np.concatenate([rng.uniform(0, 2*np.pi, m-1), rng.normal(0, 0.3, m-1) if fm else []])
        f = lambda x: -solve(*unpack(x, m, fm), gamma=1e-4, soft=True)
        r = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=4000, xatol=1e-9, fatol=1e-11, adaptive=True))
        for _ in range(3):
            r = minimize(f, r.x, method="Nelder-Mead", options=dict(maxfev=3000, xatol=1e-10, fatol=1e-12, adaptive=True))
        p, phi = unpack(r.x, m, fm)
        hard = solve(p, phi, gamma=1e-7)
        rec = dict(m=m, fm=fm, seed=seed, s7=s7, restart=k, soft=-r.fun, hard=hard, phi=phi.tolist(), p=p.tolist(), t=time.time()-t0)
        open(out, "a").write(json.dumps(rec) + "\n")
        if hard > best:
            best = hard; print(f"m={m} fm={fm} s7={s7} restart {k}: best hard {hard:.10f} (t={time.time()-t0:.0f}s)", flush=True)

if __name__ == "__main__":
    a = sys.argv
    run(int(a[1]), a[2] == "1", int(a[3]), float(a[4]), len(a) > 5 and a[5] == "1")
