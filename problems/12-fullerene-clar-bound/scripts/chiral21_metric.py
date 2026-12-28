"""Rebuild a pair of old lattice triangles, without using strip indexing."""
from itertools import combinations, product

if not __debug__:
    raise RuntimeError("Enable assertions")


def near(a, b):
    x, y = a[0]-b[0], a[1]-b[1]
    return x*x+x*y+y*y == 1


def states(chart):
    # Independent transcription in pairs of complementary labelings.
    patterns = ['.011.0', '.100.1', '001100', '110011',
                '0011.0', '1100.1', '00110.', '11001.']
    for name, pattern in enumerate(patterns):
        for idx in (0, 1, 2):
            lab = {chart[j]: pattern[3*(j//3)+(j+idx)%3] for j in range(6)}
            yield name, idx, lab


upper = [(0, 0), (2, 1), (-1, 3), (0, 1), (1, 1), (0, 2)]
lower = [(2-x, 1-y) for x, y in upper]
triangles = [t for t in combinations(sorted(set(upper+lower)), 3)
             if all(near(i, j) for i, j in combinations(t, 2))]
print('unit triangles', triangles)
assert len(triangles) == 6
accepted = 0
for (a, i, x), (b, j, y) in product(states(upper), states(lower)):
    if any(x[k] != y[k] for k in x.keys() & y.keys()):
        continue
    if a in (4, 5) and b in (4, 5) and i == j == 0:
        continue
    if a >= 6 and i == 1 and not (2 <= b <= 5 and j == 2):
        continue
    if b >= 6 and j == 1 and not (2 <= a <= 5 and i == 2):
        continue
    labels = {**x, **y}
    for t in triangles:
        assert {'0', '1'} <= {labels[k] for k in t}
    accepted += 1
assert accepted == 100
print('accepted, verified triangles', accepted, len(triangles)*accepted)
