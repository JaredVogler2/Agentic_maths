"""Witnesses for the six-color bare-cluster lemma. Python 3.10+.
Run with assertions enabled. No input files or third-party packages.
"""
from collections import Counter
from itertools import combinations, product, permutations

# Each tuple is (number of bare vertices, core edges, colors, next vertices).
# Add fresh stubs in increasing order of their bare neighbor, starting at h.
# Next vertices are for directions (a,b), (b,a), for each listed edge ab.
DATA = [
    (3, '01 12', '0124435', [2, 3, 6, 0]),
    (4, '01 12 23', '401533425', [2, 4, 3, 6, 8, 1]),
    (4, '01 02 03', '023134542', [4, 2, 6, 1, 8, 1]),
    (5, '01 12 23 34', '32024553141', [2, 5, 3, 7, 9, 8, 10, 2]),
    (5, '01 02 03 34', '02341345250', [5, 2, 7, 1, 4, 1, 10, 9]),
    (6, '01 12 23 34 45', '3405352221140', [2, 6, 3, 0, 10, 9, 5, 2, 12, 11]),
    (6, '01 02 03 34 45', '0351024143425', [6, 2, 8, 1, 4, 1, 11, 10, 12, 3]),
    (6, '01 02 03 34 25', '0234413325051', [6, 2, 5, 1, 4, 1, 10, 9, 12, 8]),
    (6, '01 02 03 34 35', '0523512344501', [6, 2, 8, 1, 4, 1, 10, 0, 12, 4]),
]


def core_shapes(h):
    # Exhaust all labelled h-vertex subcubic trees by connected edge sets.
    trees = set()
    for edges in combinations(combinations(range(h), 2), h-1):
        if max(Counter(v for e in edges for v in e).values()) > 3:
            continue
        seen = {0}
        for _ in range(h):
            for a, b in edges:
                if a in seen or b in seen:
                    seen.update((a, b))
        if len(seen) == h:
            trees.add(edges)
    return trees


def check(h, edge_list, digits, onward):
    edges = [tuple(map(int, e)) for e in edge_list.split()]
    relabelled = set()
    for p in permutations(range(h)):
        relabelled.add(tuple(sorted(tuple(sorted((p[a], p[b]))) for a, b in edges)))
    choice = dict(zip([t for a, b in edges for t in ((a, b), (b, a))], onward, strict=True))
    stub = h
    degrees = Counter(v for e in edges for v in e)
    for v in range(h):
        for _ in range(3-degrees[v]):
            edges.append((v, stub))
            stub += 1
    colors = list(map(int, digits))
    assert len(colors) == 2*h+1 and set(colors) == set(range(6))
    loads = sorted(Counter(colors).values())
    assert max(loads) <= 3
    if h == 3:
        assert loads == [1, 1, 1, 1, 1, 2]
    links = {(u, v): c for (a, b), c in zip(edges, colors, strict=True)
             for u, v in ((a, b), (b, a))}
    for v in range(h):
        around = {b: col for (a, b), col in links.items() if a == v}
        assert len(set(around.values())) == len(around) == 3
        rays = {}
        for neighbor in around:
            a, b = v, neighbor
            visited, ray = {v}, set()
            while True:
                assert b not in visited
                visited.add(b)
                ray.add(links[a, b])
                if b >= h:
                    break
                a, b = b, choice[a, b]
            rays[neighbor] = ray
            assert all(c not in ray for z, c in around.items() if z != neighbor)
        for stub_neighbor in around:
            if stub_neighbor >= h:
                left, right = (rays[z] for z in around if z != stub_neighbor)
                assert left.isdisjoint(right)
    print(f'h={h}, core={edge_list}, colors={digits}, loads={loads}, labelled={len(relabelled)}')
    return relabelled, tuple(loads)


def check_loads(profiles):
    # All larger clusters go first. Clusters with h<=2 have size 3 or 5.
    # Reserve the same six colors for every marked edge, even if m > 6.
    tested = 0
    for length in range(7):
        for small in product((1, 2), repeat=length):
            for h, initial in profiles:
                if sum(small)+h > 6:
                    continue
                loads = list(initial)
                for k in small:
                    loads.sort()
                    for i in range(2*k+1):
                        loads[i] += 1
                assert max(loads) <= 3
                tested += 1
    print(f'Checked {tested} load profiles including the empty forest and two h=3 clusters.')


def main():
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    profiles = [(0, (0,)*6), (6, (2, 2, 2, 2, 3, 3))]
    for h in range(3, 7):
        covered = set()
        for row in DATA:
            if row[0] == h:
                orbit, loads = check(*row)
                assert not covered.intersection(orbit)
                covered.update(orbit)
                profiles.append((h, loads))
        assert covered == core_shapes(h)
        print(f'All {len(covered)} labelled subcubic trees of order {h} covered.')
    check_loads(profiles)
    print('PASS. Local ray conditions and marked-edge loads only.')


if __name__ == '__main__':
    main()
