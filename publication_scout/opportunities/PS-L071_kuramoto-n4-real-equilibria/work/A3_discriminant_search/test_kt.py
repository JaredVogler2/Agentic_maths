import sys, time, numpy as np
sys.path.insert(0, '..')
import kt, homotopy as h
rng = np.random.default_rng(5)
agree = 0; n = 0; fail = 0
t0 = time.time()
ps = []
for i in range(300):
    p = rng.normal(size=9) * np.r_[np.ones(6) * 8, np.ones(3) * 2]
    Z = kt.solve_all(p, rng)
    if Z is None: fail += 1; continue
    ps.append((p, kt.score(Z)[0]))
t1 = time.time()
print('kt: %d solves in %.2fs (%.0f/s), fails %d' % (300, t1 - t0, 300 / (t1 - t0), fail))
for p, nr in ps[:40]:
    Z = h.solve_all(p, rng)
    if Z is None: continue
    n += 1; agree += (h.count_real(Z)[0] == nr)
print('agreement with work/homotopy.py on', n, 'instances:', agree)
