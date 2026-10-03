"""Outer search: maximise the always-feasible margin (inner_margin.margin) at a fixed target mu0 over phases
(and masses) by multi-start Nelder-Mead. Positive final margin with slack 0 => a template with mu >= mu0 and
positive class gap at those phases (then re-checked by template.report and, if ever positive above S7, by an
independent verifier).
usage: python3 outer3.py <m> <free_mass 0/1> <seed> <budget_s> <mu0> <start: rand|s7|cluster4>"""
import numpy as np, json, sys, time, warnings
from scipy.optimize import minimize
from inner_margin import margin
from template import report
warnings.filterwarnings("ignore")

def unpack(x, m, fm):
    phi = np.concatenate([[0.0], x[:m-1]])
    if fm:
        z = np.concatenate([[0.0], x[m-1:]]); p = np.exp(z - z.max()); p /= p.sum()
    else:
        p = np.ones(m)/m
    return p, phi

def pack(p, phi, fm):
    phi = phi - phi[0]; x = list(phi[1:])
    if fm: z = np.log(p); x += list(z[1:] - z[0])
    return np.array(x)

def start_point(kind, m, fm, rng, k):
    if kind == "s7":
        d = np.load("s7_template.npy", allow_pickle=True).item(); p, phi = d["p"].copy(), d["phi"].copy()
        while len(p) < m:
            j = rng.integers(len(p)); p = np.append(p, p[j]/2); p[j] /= 2; phi = np.append(phi, phi[j])
        x = pack(p, phi, fm); return x + (rng.normal(0, 0.03, size=x.shape) if k > 1 else 0)
    if kind == "cluster4":   # near the four-cluster configuration at k pi/2 (S1, S3)
        phi = np.pi/2*rng.integers(0, 4, m) + rng.normal(0, 0.4, m)
        p = rng.dirichlet(np.ones(m)); return pack(p, phi, fm)
    phi = rng.uniform(0, 2*np.pi, m); p = rng.dirichlet(np.ones(m)); return pack(p, phi, fm)

def run(m, fm, seed, budget, mu0, kind):
    rng = np.random.default_rng(seed); out = f"runs3_m{m}_fm{int(fm)}_mu{mu0}_s{seed}_{kind}.jsonl"
    t0 = time.time(); best = -1e9; k = 0
    while time.time() - t0 < budget:
        k += 1
        x0 = start_point(kind, m, fm, rng, k)
        f = lambda x: -margin(*unpack(x, m, fm), mu0)
        r = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=3000*(1 + (m > 7)), xatol=1e-10, fatol=1e-13, adaptive=True))
        for _ in range(2):
            r = minimize(f, r.x, method="Nelder-Mead", options=dict(maxfev=2000, xatol=1e-11, fatol=1e-14, adaptive=True))
        p, phi = unpack(r.x, m, fm)
        val, W = margin(p, phi, mu0, return_W=True)
        rep = {kk: float(v) for kk, v in report(p, W, phi).items()} if W is not None else {}
        rec = dict(m=m, fm=fm, seed=seed, kind=kind, mu0=mu0, restart=k, margin=val, report=rep, phi=phi.tolist(), p=p.tolist(),
                   W=None if W is None else W.tolist(), t=time.time()-t0)
        open(out, "a").write(json.dumps(rec) + "\n")
        if val > best:
            best = val; print(f"m={m} fm={fm} {kind} mu0={mu0} restart {k}: best margin {val:.3e} rep={rep} (t={time.time()-t0:.0f}s)", flush=True)

if __name__ == "__main__":
    a = sys.argv
    run(int(a[1]), a[2] == "1", int(a[3]), float(a[4]), float(a[5]), a[6])
