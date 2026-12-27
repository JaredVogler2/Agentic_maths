"""Integer verification of the Ti neighborhood inequality. Run with Python 3."""
from itertools import combinations, product

if not __debug__:
    raise SystemExit("Enable assertions")


def sq(v):
    return sum(i * i for i in v)


def distance(v, w):
    return sum((i - j) ** 2 for i, j in zip(v, w))


def subsets(points, minimum):
    """Enumerate each separated subset once by choosing its first element."""
    yield ()
    for i, first in enumerate(points):
        allowed = [p for p in points[i + 1:] if distance(p, first) >= minimum]
        for rest in subsets(allowed, minimum):
            yield (first,) + rest


def common(offset):
    return [p for p in shell if 3 <= distance(p, offset) <= 5]


shell = [v for v in product(range(-2, 3), repeat=3) if 3 <= sq(v) <= 5]
assert len(shell) == 38
count, equality, positive = 0, 0, 0
for oxygen in subsets(shell, 5):
    count += 1
    four_weight = sum(6 if sq(p) == 3 else 4 for p in oxygen)
    conflicts = sum(distance(p, q) in (5, 6) for p, q in combinations(oxygen, 2))
    assert four_weight <= 24 + conflicts
    if four_weight == 24 + conflicts:
        equality += 1
        positive += int(conflicts > 0)
assert positive
print("O subsets", count, "equality", equality, "equality with conflict", positive)

# All offsets in each of these three shells are equivalent by a signed permutation.
representatives = {2: (0, 1, 1), 5: (0, 1, 2), 6: (1, 1, 2)}
for p in product(range(-2, 3), repeat=3):
    if sq(p) in representatives:
        assert tuple(sorted(map(abs, p))) == representatives[sq(p)]

for s, expected in [(5, 2), (6, 8)]:
    centers = common(representatives[s])
    assert len(centers) == expected
    print("OO distance squared", s, "possible centers", len(centers))
    if s == 6:
        maximum = 0
        for ti in subsets(centers, 0):
            conflicts = sum(distance(p, q) in (2, 6) for p, q in combinations(ti, 2))
            maximum = max(maximum, len(ti) - conflicts)
        assert maximum == 2
        print("Max Ti count minus Ti conflicts", maximum)

for s, expected in [(2, 5), (6, 4)]:
    possible = common(representatives[s])
    maximum = max(sum(distance(p, q) == 6 for p, q in combinations(oxygen, 2))
                  for oxygen in subsets(possible, 5))
    assert maximum == expected
    print("TiTi distance squared", s, "max common OO pairs at 6", maximum)
print("PASS")
