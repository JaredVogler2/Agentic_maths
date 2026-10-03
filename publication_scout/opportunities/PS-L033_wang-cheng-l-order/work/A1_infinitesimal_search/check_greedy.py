"""Brute force vs greedy worst basic l-vector (F01 (c))."""
import numpy as np
from lib import worst_basic, basic_l_vectors
rng = np.random.default_rng(0); bad = 0; cnt = 0
for n in range(1, 9):
    V = np.array(basic_l_vectors(n), float); Vs = set(map(tuple, V.astype(int)))
    for _ in range(3000):
        a = rng.normal(size=n) * rng.choice([0.1, 1, 10])
        if rng.random() < 0.5: a = -np.abs(a)
        b = (V @ a).max(); w, v = worst_basic(a); cnt += 1
        if abs(b - w) > 1e-9 * (1 + abs(b)) or abs(np.dot(v, a) - w) > 1e-9 or tuple(v) not in Vs: bad += 1
print("checked", cnt, "mismatches", bad); assert cnt > 0 and bad == 0
