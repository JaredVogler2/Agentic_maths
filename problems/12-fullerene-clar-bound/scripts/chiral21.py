"""Verify the local strip table and the Clar-cover lift for (2,1)."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")

new = dict(r='100', b='1.0', c='10.', h='1.0')
old = dict(r='001', b='001', c='001', h='.01')


def complement(s):
    return s.translate(str.maketrans('01', '10'))


def orientations(s):
    for i in range(3):
        yield s[i:]+s[:i]


def table():
    rows = []
    for tag, flip in product(new, (False, True)):
        x, y = old[tag], new[tag]
        if flip:
            x, y = complement(x), complement(y)
        assert set('01') <= set(y)
        for j, (a, b) in enumerate(zip(orientations(x), orientations(y))):
            rows.append((tag, j, a[:2], b[:2]))
    stats = Counter()
    for (s, i, x, p), (t, j, y, q) in product(rows, repeat=2):
        if x != y[::-1]:
            continue
        if s == t == 'b' and i == j == 0:
            continue
        if s == 'c' and i == 1 and (t in 'ch' or j != 2):
            continue
        if t == 'c' and j == 1 and (s in 'ch' or i != 2):
            continue
        strip = x[0]+p[0]+q[1]+p[1]+q[0]+x[1]
        for k in range(4):
            assert set('01') <= set(strip[k:k+3]), (s, t, i, j, strip)
        stats[(s == 'h') + (t == 'h')] += 1
    print('ordered strips by number of H sides', *(stats[i] for i in range(3)))


def walk(r):
    return zip(r, r[1:]+r[:1])


def select(rings):
    # A first successful packing, with no optimality claim.
    n = 2*len(rings)-4
    options = [[] for _ in range(n)]
    for i, ring in enumerate(rings):
        if len(ring) == 6:
            for a in ring:
                options[a].append((i, set(ring)))
    for ring in rings:
        for a, b in walk(ring):
            options[a].append((-1, {a, b}))

    def find(left):
        if not left:
            return []
        a = min(left, key=lambda x: (sum(s <= left for _, s in options[x]), x))
        for i, s in options[a]:
            if s <= left:
                result = find(left-s)
                if result is not None:
                    return [(i, s)]+result
        return None

    pieces = find(set(range(n)))
    mate = {}
    dots = []
    for i, s in pieces:
        if i < 0:
            a, b = s
            mate[a], mate[b] = b, a
        else:
            dots.append(i)
            f = rings[i]
            for a, b in zip(f[::2], f[1::2]):
                mate[a], mate[b] = b, a
    return dots, mate


def test(rings, dots, mate):
    n = len(mate)
    face = {(a, b): i for i, f in enumerate(rings) for a, b in walk(f)}
    neighbors = defaultdict(dict)
    # For each directed parent edge a->b, its two faces are an ordered
    # side of a's triangle. Record the next corner and its neighbor.
    for (a, b), i in face.items():
        neighbors[a][i] = face[b, a], b
    color = {0: 0}
    while len(color) != len(rings):
        before = len(color)
        for (a, b), i in face.items():
            if i in color:
                bit = color[i] ^ (mate[a] != b)
                assert color.setdefault(face[b, a], bit) == bit
        assert len(color) > before
    labels = {i: '.' if i in dots else str(bit) for i, bit in color.items()}
    rows, tags = {}, {}
    free = defaultdict(set)
    for a in range(n):
        i = face[a, mate[a]]
        j = neighbors[a][i][0]
        k = neighbors[a][j][0]
        assert neighbors[a][k][0] == i
        z = (i, j, k)
        if any(t in dots for t in z):
            z = next(t for t in orientations(z) if t[0] in dots)
            tags[a] = 'h'
        else:
            tags[a] = 'r'
            free[k].add(a)
        rows[a] = z
    chosen = []
    opposite = 0
    for i, f in enumerate(rings):
        if i in dots:
            continue
        blocked = [mate[a] == b or face[b, a] in dots for a, b in walk(f)]
        if len(f) == 6:
            opposite += any(blocked[j] and blocked[j+3] for j in range(3))
        assert free[i] == {a for j, a in enumerate(f) if not blocked[j-1] and not blocked[j]}
        start = next((j for j, a in enumerate(f) if a not in free[i]), 0)
        pending = None
        for a in f[start:]+f[:start]:
            if a not in free[i]:
                pending = None
            elif pending is None:
                pending = a
            else:
                b = pending
                if neighbors[a][rows[a][1]][1] != b:
                    a, b = b, a
                assert neighbors[a][rows[a][1]] == (i, b)
                assert neighbors[b][i][1] == a
                chosen.append(a)
                pending = None
    c = len(dots)
    d = (n-6*c)//2-6-opposite
    assert d == len(chosen) == len(set(chosen))
    for a in sorted(chosen):
        if tags[mate[a]] != 'c':
            tags[a] = 'c'
    for a in range(n):
        b = mate[a]
        if a < b and tags[a] != 'h':
            assert tags[b] != 'h'
            tags[b if tags[a] == 'c' else a] = 'b'
    gain = sum(t == 'c' for t in tags.values())
    assert gain >= (d+1)//2
    triangles = []
    for a, row in rows.items():
        t = tags[a]
        x, y = old[t], new[t]
        if labels[row[1]] == '1':
            x, y = complement(x), complement(y)
        assert ''.join(labels[i] for i in row) == x
        corners = [(a, i) for i in row]
        labels.update(zip(corners, y))
        triangles.append(corners)
    for (a, b), i in face.items():
        if a < b:
            j = face[b, a]
            strip = [i, (a, i), (b, i), (a, j), (b, j), j]
            triangles.extend(strip[k:k+3] for k in range(4))
    expected = n//2+4*c+gain
    verify(triangles, labels, n, expected)
    return c, d, gain, opposite, expected


def verify(triangles, labels, n, expected):
    # Build child adjacency by common sides. Check the hexagons as actual
    # six-cycles and recover the entire residual perfect matching.
    assert len(triangles) == 7*n and len(labels) == 7*n//2+2
    near, sides = defaultdict(set), defaultdict(list)
    for j, t in enumerate(triangles):
        assert set('01') <= {labels[v] for v in t}
        for v in t:
            near[v].add(j)
        for e in combinations(t, 2):
            sides[frozenset(e)].append(j)
    graph = defaultdict(set)
    for a, b in sides.values():
        graph[a].add(b)
        graph[b].add(a)
    assert all(len(g) == 3 for g in graph.values())
    assert Counter(map(len, near.values())) == {5:12, 6:7*n//2-10}
    used = set()
    for v, x in labels.items():
        if x == '.':
            ring = near[v]
            assert len(ring) == 6 and not used & ring
            start = min(ring)
            cycle = [start]
            while len(cycle) < 6:
                cycle.append(min((graph[cycle[-1]] & ring)-set(cycle)))
            assert cycle[0] in graph[cycle[-1]]
            used.update(ring)
    assert len(used) == 6*expected
    for (u, v), (a, b) in sides.items():
        if labels[u] == labels[v]:
            assert a not in used and b not in used
            used.update((a, b))
    assert len(used) == 7*n


def run(maps):
    stats = Counter()
    for rings in maps:
        n = 2*len(rings)-4
        dots, mate = select(rings)
        stats['parents'] += 1
        for j in sorted({0, len(dots)//2, len(dots)}):
            c, d, gain, o, value = test(rings, dots[:j], mate)
            stats['tests'] += 1
            stats['child_vertices'] += n*7
            stats['with_dots'] += c > 0
            stats['with_dots_and_gain'] += c > 0 and gain > 0
            stats['with_opposites'] += o > 0
            stats['beats_rounded_half_gain'] += gain > (d+1)//2
            stats['strong_target'] += 10*value >= 7*n
    for k, v in stats.items():
        print(k, v)


def small(maps):
    counts = {}
    for rings in maps:
        n = 2*len(rings)-4
        stats = counts.setdefault(n, [0, 0, 0, 0])
        stats[0] += 1
        dots, mate = select(rings)
        count = 1
        if 10*test(rings, dots, mate)[-1] < 7*n:
            stats[1] += 1
            neighbors = defaultdict(set)
            for f in rings:
                for a, b in walk(f):
                    neighbors[a].add(b)

            def matchings(left, m):
                if not left:
                    yield m
                    return
                a = min(left, key=lambda x: (len(left & neighbors[x]), x))
                for b in sorted(neighbors[a] & left):
                    yield from matchings(left - {a, b}, {**m, a:b, b:a})

            for m in matchings(set(range(n)), {}):
                count += 1
                if 10*test(rings, [], m)[-1] >= 7*n:
                    break
            else:
                stats[3] += 1
        stats[2] = max(stats[2], count)
    print('order records tried_alternatives max_trials missed')
    for n, row in sorted(counts.items()):
        print(n, *row)
    assert all(row[3] == 0 for row in counts.values())


if __name__ == '__main__':
    table()
    if sys.argv[1:] in (['--stream'], ['--small']):
        from chiral_graphs import parents, faces
        process = run if sys.argv[1] == "--stream" else small
        process(faces(adj)[0] for adj in parents())
    else:
        assert len(sys.argv) == 1
        run(t['faces'] for t in json.loads(Path('results/flip_inputs.json').read_text()))
