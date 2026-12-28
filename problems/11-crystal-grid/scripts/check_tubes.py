"""Floating comparison against a direct Ewald sum. Separate from the certificate."""
from itertools import combinations_with_replacement as cwr, product
from math import erfc, pi, sqrt

import numpy as np
from verify_tubes import arb, coulomb, pole

# Evaluate unfolded vectors. The verifier uses a different splitting and
# computes one axial Ewald value per line followed by a rational minorant.
beta = .71
scale = 14.399645351950543 / .975
direct = np.array([x for x in product(range(-10, 11), repeat=3) if any(x)])
distances = np.linalg.norm(direct, axis=1)
weights = np.array([erfc(beta*r)/r for r in distances])
waves = 2*pi*np.array(list(product(range(-4, 5), repeat=3)))
gaps, anchors = [], []
for i, j in cwr(range(5), 2):
    approx = coulomb(i, j)
    for k in range(33):
        if i == j == k == 0:
            continue
        q = np.array([i/4, j/4, k/32])*pi
        n2 = np.sum((waves+q)**2, axis=1)
        v = weights @ np.cos(direct @ q)
        v += 4*pi*np.sum(np.exp(-n2/(4*beta**2))/n2)
        v += (1.053-2*beta)/sqrt(pi)
        t = (arb.pi()*k/32).cos()
        lower = approx(t)
        if i == j == 0:
            lower += pole(i, j)*t/(1-t)
        gap = scale*v-float(lower)
        gaps.append(gap)
        if k in (0, 16, 32):
            anchors.append(abs(gap))
assert len(gaps) == 494 and min(gaps) > -1e-8 and max(gaps) < .001
assert len(anchors) == 44 and max(anchors) < 1e-9
print("PASS 494 direct Ewald comparisons within [-1e-8, 0.001] eV")
print("PASS 44 anchor differences below 1e-9 eV in absolute value")
