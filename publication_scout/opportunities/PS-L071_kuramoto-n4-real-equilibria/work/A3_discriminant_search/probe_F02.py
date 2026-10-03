"""Strategy (b) probe: from the certified F02 18-real point (P = 0), step into P != 0 (and b) along random
directions of size eps; record #real and the Im-gap of the remaining non-real pair. Elitist (1+1) descent on
(#real desc, J asc) restricted to keep >= 18 real, seeking J -> 0 (the remaining pair reaching the real torus)."""
import json, sys, time, numpy as np, kt
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 60
p0 = np.array(json.load(open('init_F02.json')))
Z0 = kt.solve_all(p0, rng); nr, nonreal = kt.score(Z0)
print('F02 float point: nreal', nr, 'nonreal im', np.round(nonreal, 3))
n = 0; t0 = time.time()
for eps in [1e-3, 1e-2, 3e-2, 1e-1]:
    c = {}
    for k in range(200):
        q = p0.copy(); q[6:] += eps * rng.normal(size=3)
        Zq = kt.retrack(Z0, p0, q, rng); n += 1
        if Zq is None: continue
        r, nn = kt.score(Zq); c[r] = c.get(r, 0) + 1
    print('P-only eps', eps, 'hist', c)
# elitist descent keeping >= 18
p, Z = p0.copy(), Z0; nr, nonreal = kt.score(Z); J = nonreal.sum() / 2; sig = 0.02; best = (nr, J)
while time.time() - t0 < secs:
    q = p + sig * rng.normal(size=9) * np.r_[np.ones(6), np.ones(3)]
    q = q * 10 / np.linalg.norm(q[:6])
    Zq = kt.retrack(Z, p, q, rng); n += 1
    if Zq is None: sig *= 0.8; continue
    r, nn = kt.score(Zq); Jq = nn.sum() / 2
    if (r, -Jq) > (nr, -J):
        p, Z, nr, J = q, Zq, r, Jq; sig = min(sig * 1.5, 0.5)
    else:
        sig = max(sig * 0.97, 1e-5)
print('elitist descent from F02: final nreal', nr, 'J', J, 'P', np.round(p[6:], 4), 'evals', n)
json.dump(dict(final_nreal=int(nr), J=float(J), p=list(map(float, p)), evaluations=n), open('runs/probe_F02_%s.json' % (sys.argv[1] if len(sys.argv) > 1 else '0'), 'w'))
