"""Search a small integer lattice (mean coupling 1000, integer b, P in (1/100)Z) around the A3 20-real candidate
for screened 20-real points (screening only; winners are certified with exact_count.py)."""
import json, numpy as np, kt, itertools
rng = np.random.default_rng(0)
p = np.array([4.059618537291907, 4.090950925383048, 4.076752690217459, 4.1034826595636815, 4.066346849776982,
              4.097555212630723, -0.0001408661933466405, -0.0019634527026894514, 0.0021293560178430654])
p = p * 1000 / p[:6].mean()
Z = kt.solve_all(p, rng); print('float', kt.score(Z)[0])
base_b = np.round(p[:6]); found = []; n = 0
for trial in range(4000):
    q = np.r_[base_b + rng.integers(-2, 3, 6), np.round(p[6:] * 100 + rng.integers(-8, 9, 3)) / 100]
    Zq = kt.retrack(Z, p, q, rng); n += 1
    if Zq is None:
        Zq = kt.solve_all(q, rng)
        if Zq is None: continue
    nr, nn = kt.score(Zq)
    if nr == 20:
        found.append((float(nn.sum()), q.tolist()))
print('lattice points screened', n, 'with 20 real:', len(found))
# prefer small P denominators / small |b-1000|
found.sort(key=lambda t: (np.abs(np.array(t[1][:6]) - 1000).sum() + 100 * np.abs(t[1][6:]).sum()))
json.dump(found[:20], open('runs/nice_lattice_20.json', 'w'))
for f in found[:5]: print(f)
