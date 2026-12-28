"""Independent finite checks of the three family arguments. Standard library."""
from itertools import combinations, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")


def distance(a, b):
    s, t = a[0]-b[0], a[1]-b[1]
    return s*s + s*t + t*t


def charts(sites):
    # Dotted, ordinary, flagged. Each triple separately rotates with the side.
    for kind, base in enumerate((".0101..01", "001.10001", "001.1.001")):
        for word in (base, base.translate(str.maketrans("01", "10"))):
            for i in range(3):
                labels = {point: word[j//3*3 + (j+i)%3] for j, point in enumerate(sites)}
                yield (kind, i), labels


top = [(0,0), (3,1), (-1,4), (0,1), (2,1), (0,3), (1,1), (1,2), (0,2)]
bottom = [(3-x, 1-y) for x,y in top]
triples = [t for t in combinations(sorted(set(top+bottom)), 3)
           if all(distance(x,y) == 1 for x,y in combinations(t,2))]
assert len(triples) == 14
count = 0
for (i, a), (j, b) in product(charts(top), charts(bottom)):
    if any(a[k] != b[k] for k in a.keys() & b.keys()):
        continue
    if (i == (2,2) and j != (1,1)) or (j == (2,2) and i != (1,1)):
        continue
    merged = a | b
    for tri in triples:
        assert {"0", "1"} <= {merged[k] for k in tri}
    count += 1
assert count == 48
print("31 chart pairs and unit triangles", count, count * len(triples))


def odd(vertices, edges):
    remaining = set(vertices)
    total = 0
    while remaining:
        todo = {remaining.pop()}
        size = 0
        while todo:
            u = todo.pop()
            size += 1
            for e in edges:
                if u in e:
                    todo.update(e & remaining)
                    remaining.difference_update(e)
        total += size % 2
    return total


def subsets(items):
    for bits in product((0,1), repeat=len(items)):
        yield [e for e, keep in zip(items, bits) if keep]


def unmatched(vertices, edges):
    # Brute force. Do not use the path/cycle formula being tested.
    return min(len(vertices)-2*len(chosen) for chosen in subsets(edges)
               if len(set().union(*chosen)) == 2*len(chosen))


for n in (5,6):
    ring = set(range(n))
    sides = [{i, (i+1)%n} for i in range(n)]
    count = valid = 0
    for marked in subsets(sides):
        left = [e for e in sides if e not in marked]
        q = odd(ring, left)
        assert q == unmatched(ring, left)
        count += 1
        touched = set().union(*marked)
        if len(touched) != 2*len(marked):
            continue
        valid += 1
        free = ring - touched
        opposite = n == 6 and len(marked) == 2 and {(v+3)%6 for v in marked[0]} == marked[1]
        assert q == (1 if n == 5 else 2*opposite)
        assert q == unmatched(free, [e for e in sides if e <= free])
    print("face size, all masks, admissible marks", n, count, valid)

data = Path("results")
records = (data/"clar_polynomial.txt").read_text().splitlines()
assert len(records) == 8
for line in records:
    label, value, _ = line.split(maxsplit=2)
    n, c = int(label.split(":")[0]), int(value)
    assert 10*c < n-20
    assert 10*(n//2 + 4*c) >= 7*n-20
    assert 10*(n + 7*c) >= 13*n-20
print("exception rows passing both weak child thresholds", len(records))
rows = [[int(x) for x in row.split()] for row in
        (data/"frequency2_parents.txt").read_text().splitlines()[1:]]
assert [n for n, *_ in rows] == [20, *range(24,115,2)]
assert all(2*m == n-12 for n, _, _, m in rows)
print("parent records, orders >=40, orders >100",
      *(sum(r for n, r, _, _ in rows if n >= low) for low in (20,40,102)))
