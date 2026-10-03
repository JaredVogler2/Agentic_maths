import sys, os, time, json, numpy as np, sympy as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'verification'))
import homotopy as h, exact_count as ec
rng = np.random.default_rng(7)
start = h.load_start()
res = []
for trial in range(12):
    q = [sp.Rational(int(v), 8) for v in rng.integers(-80, 80, size=6)]
    P = [sp.Rational(int(v), 8) for v in rng.integers(-8, 8, size=3)] if trial % 2 else [0, 0, 0]
    p = np.array([float(v) for v in q] + [float(v) for v in P])
    t = time.time(); Z = h.solve_all(p, rng, start=start); dt = time.time() - t
    nnum = None if Z is None else h.count_real(Z)[0]
    b = {pq: q[i] for i, pq in enumerate(h.PAIRS)}
    ex = ec.certify(b, P, verbose=False)
    res.append((nnum, ex['n_real'], ex['D'], ex['squarefree'], round(dt, 3)))
    print(res[-1], flush=True)
print('objects checked', len(res), 'agree', sum(r[0] == r[1] for r in res))
