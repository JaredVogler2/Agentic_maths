"""(1+1)-ES over (beta, pi) for K5 near uniform: b = 1 + eps*beta, P = eps*pi*pscale (pscale=0 -> P=0).
Screening only.  usage: k5_climb.py SEED EPS PSCALE SECONDS OUT.jsonl"""
import numpy as np, sys, json, time
from k5 import solve_real
seed, eps, pscale, secs, out = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
rng = np.random.default_rng(seed)
def ev(v, ns=3000):
    b = 1 + eps * v[:10]; P = eps * pscale * v[10:]
    return len(solve_real(b, P, nstart=ns, rng=rng)), b, P
v = rng.normal(size=14); best, b, P = ev(v); t0 = time.time(); nev = 1; sig = 0.5
f = open(out, 'w')
while time.time() - t0 < secs:
    w = v + sig * rng.normal(size=14)
    c, b2, P2 = ev(w); nev += 1
    if c >= best:
        if c > best:
            f.write(json.dumps(dict(t=round(time.time()-t0,1), nev=nev, nreal=c, b=b2.tolist(), P=P2.tolist(), eps=eps)) + '\n'); f.flush()
        v, best = w, c
    if rng.random() < 0.02: v = v + 0.5 * rng.normal(size=14)  # occasional kick (do not reset best)
print(json.dumps(dict(seed=seed, eps=eps, pscale=pscale, evals=nev, best=best)))
