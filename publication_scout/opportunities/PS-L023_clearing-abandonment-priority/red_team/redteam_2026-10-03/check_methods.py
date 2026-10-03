#!/usr/bin/env python3
"""Cross-check the two transition-law methods of rt_dp.py and sanity-check the model on known values."""
import random
from fractions import Fraction as F
from rt_dp import law, race, solve

random.seed(20261003)
def rq():
    return F(random.randint(1, 40), random.randint(1, 20))

n_law = 0
for _ in range(40):
    mu, g1, g2 = rq(), rq(), rq()
    m = (random.randint(0, 5), random.randint(0, 5))
    A, B = law(m, mu, g1, g2), race(m, mu, g1, g2)
    assert sum(A.values()) == 1 and all(A.get(k, 0) == B.get(k, 0) for k in set(A) | set(B))
    n_law += 1
n_box = 0
for _ in range(12):
    p = tuple(rq() for _ in range(6))
    R1, D1, _ = solve(p, 6, 6, "race")
    R2, D2, _ = solve(p, 6, 6, "law")
    assert R1 == R2 and D1 == D2
    # Lemma 0 of F04 / C2 closed form at (1,1)
    mu1, mu2, g1, g2, w1, w2 = p
    assert D1[(1, 1)] == w1 * g1 / (mu2 + g1) - w2 * g2 / (mu1 + g2)
    n_box += len(D1)
print("transition laws compared (law vs race): %d; box Delta values compared (law vs race DP): %d; "
      "Delta(1,1)=C2-margin checked at 12 points" % (n_law, n_box))
assert n_law == 40 and n_box == 12 * 36
