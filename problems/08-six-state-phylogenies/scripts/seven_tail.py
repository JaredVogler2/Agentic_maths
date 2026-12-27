"""Check the seven-state induction's finite lemmas. Python 3.10+."""
from collections import Counter
from itertools import combinations, permutations, product

# Use the encoding in SIX.md. h=3 swaps a repeated stub off the center.
# The two final rows are the order-seven clusters.
DATA = [
    (3, '01 12', '0124534', [2, 3, 6, 0]),
    (4, '01 12 23', '401533425', [2, 4, 3, 6, 8, 1]),
    (4, '01 02 03', '023134542', [4, 2, 6, 1, 8, 1]),
    (5, '01 12 23 34', '32024553141', [2, 5, 3, 7, 9, 8, 10, 2]),
    (5, '01 02 03 34', '02341345250', [5, 2, 7, 1, 4, 1, 10, 9]),
    (6, '01 02 03 34 45', '0351024143425', [6, 2, 8, 1, 4, 1, 11, 10, 12, 3]),
    (6, '01 02 03 34 25', '0234413325051', [6, 2, 5, 1, 4, 1, 10, 9, 12, 8]),
    (6, '01 02 03 34 35', '0523512344501', [6, 2, 8, 1, 4, 1, 10, 0, 12, 4]),
    (7, '01 12 03 04 15 26', '401552423031430', [2, 3, 6, 5, 8, 4, 10, 3, 12, 2, 14, 7]),
    (7, '01 12 03 04 25 26', '340515523132404', [2, 3, 5, 0, 8, 4, 10, 3, 12, 6, 14, 5]),
]


def eligible(h):
    # Degree = 1 + frequency in the Pruefer code. At most three vertices
    # have degree >= 2, and all degrees are <= 3.
    for size in range(1, min(h - 2, 3) + 1):
        for support in combinations(range(h), size):
            for code in product(support, repeat=h - 2):
                counts = Counter(code)
                if len(counts) != size or max(counts.values()) > 2:
                    continue
                live = set(range(h))
                edges = []
                for x in code:
                    y = min(i for i in live if counts[i] == 0)
                    live.remove(y)
                    counts[x] -= 1
                    edges.append(tuple(sorted((x, y))))
                edges.append(tuple(sorted(live)))
                yield tuple(sorted(edges))


def verify(h, spec, digits, forward):
    edges = [tuple(map(int, e)) for e in spec.split()]
    core = edges[:]
    directed = [(u, v) for a, b in core for u, v in ((a, b), (b, a))]
    follow = dict(zip(directed, forward, strict=True))
    stub = h
    for v in range(h):
        for _ in range(3 - sum(v in e for e in edges)):
            edges.append((v, stub))
            stub += 1
    assert len(edges) == 2*h+1
    palette = list(map(int, digits))
    loads = Counter(palette)
    assert set(loads) == set(range(6)) and max(loads.values()) - min(loads.values()) <= 1
    adj = [dict() for _ in range(stub)]
    for (u, v), c in zip(edges, palette, strict=True):
        adj[u][v] = adj[v][u] = c
    exceptions = []
    for v in range(h):
        assert len(set(adj[v].values())) == len(adj[v]) == 3
        paths = {}
        for x in adj[v]:
            a, b = v, x
            ray, seen = set(), {v}
            while True:
                assert b not in seen
                ray.add(adj[a][b])
                seen.add(b)
                if b >= h:
                    break
                a, b = b, follow[a, b]
            assert all(c not in ray for y, c in adj[v].items() if y != x)
            paths[x] = ray
        outward = [x for x in adj[v] if x >= h]
        if h == 3:
            # Any specified incoming stub can be put in a singly used slot.
            assert any(loads[adj[v][x]] == 1 for x in outward)
        for x in outward:
            left, right = (paths[y] for y in adj[v] if y != x)
            if left & right:
                exceptions.append((v, x, adj[v][x], left & right))
    if spec == '01 12 03 04 25 26':
        assert exceptions == [(1, 7, 5, {2})]
        assert sorted(loads[i] for i in range(6)) == [2, 2, 2, 3, 3, 3]
        assert [loads[i] for i in range(3)] == [2, 2, 2]
    else:
        assert not exceptions
    return {tuple(sorted(tuple(sorted((p[a], p[b]))) for a, b in core))
            for p in permutations(range(h))}


def orders(remaining=8, largest=7):
    yield ()
    for h in range(1, min(largest, remaining) + 1):
        for rest in orders(remaining - h, largest if remaining < 8 else h):
            yield (h,) + rest


def exchange(loads, extra):
    # Check m=6. For m>=7 there are at least 5*2 candidates versus <=9 blocked.
    marked = loads.copy()
    if extra:
        loads[0] += 1
    assert max(loads) <= 4
    margins = []
    for a in range(6):
        for full in combinations((i for i in range(6) if i != a), 4):
            available = sum(6 - loads[i] for i in full)
            blocked = 9 - marked[a]
            margins.append(available - blocked)
    assert min(margins) > 0
    return min(margins)


def main():
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    for h in range(3, 8):
        covered = set()
        for row in DATA:
            if row[0] == h:
                orbit = verify(*row)
                assert not (orbit & covered)
                covered.update(orbit)
        assert covered == set(eligible(h))
        print(f'h={h} labelled clusters checked {len(covered)}')
    eight = list(eligible(8))
    assert eight and all(set(Counter(i for e in tree for i in e).values()) == {1, 3}
                         for tree in eight)
    print(f'h=8 all {len(eight)} labelled clusters have three trivalent centers')
    ordinary = []
    for order in orders():
        loads = [0]*6
        for j, h in enumerate(order):
            low, raised = divmod(2*h + 1, 6)
            if j:
                # At a boundary, at least two equal-multiplicity slots can
                # carry the incoming color, allowing a single clash to be avoided.
                if h in (1, 2):
                    assert raised >= 2
                elif h == 3:
                    assert low == 1 and 6 - raised >= 2
                else:
                    assert h == 4 and raised == 6 - raised == 3
            loads.sort()
            loads = [c + low + (i < raised) for i, c in enumerate(loads)]
            assert max(loads) - min(loads) <= 1
        ordinary.append(exchange(loads, False))
    print(f'{len(ordinary)} ordinary cluster orders, minimum exchange margin {min(ordinary)}')
    for lone in (0, 1):
        loads = [2 + lone]*3 + [3]*3
        margin = exchange(loads, True)
        print(f'exceptional cluster, b={7+lone}, minimum exchange margin {margin}')
    print('PASS. Checked cluster shapes, local paths, load arithmetic and exchange margins.')


if __name__ == '__main__':
    main()
