"""(1+1)-ES in the reduced model: maximise (#real, -J); then among 20-points maximise robustness
rho = min over models of |e|, |c| normalised by scale (screening only)."""
import numpy as np, sys
from model_search import total, models
def norm(v):
    s = max(abs(v[0]-v[1]), abs(v[1]-v[2]), abs(v[0]-v[2]), *np.abs(v[3:6]))
    w = v.copy(); w[:6] /= s; w[6:] /= s**1.5; w[:3] -= w[:3].mean(); return w
def rho(v):
    w = norm(v); return min(min(abs(mm[0]), abs(mm[2])) for mm in models(w))
rng = np.random.default_rng(int(sys.argv[1])); found = []
for rs in range(int(sys.argv[2])):
    v = norm(rng.normal(size=9)); T, J, _ = total(v); sig = 0.3
    for it in range(4000):
        w = norm(v + sig*rng.normal(size=9)*(rng.random(9) < 0.5))
        T2, J2, _ = total(w)
        if T == 20:
            if T2 == 20 and rho(w) >= rho(v): v = w
        elif (T2, -J2) >= (T, -J): v, T, J = w, T2, J2
        sig = max(0.02, sig*0.999)
    print(rs, T, round(J, 4), 'rho=%.4f' % (rho(v) if T == 20 else 0), np.round(norm(v), 4).tolist(), flush=True)
