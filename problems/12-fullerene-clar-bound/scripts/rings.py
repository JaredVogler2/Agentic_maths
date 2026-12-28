"""Build the parent rings and verify the selected faces and edges in the child."""

from collections import Counter, defaultdict

if not __debug__:
    raise RuntimeError("Enable assertions")


def edge(a, b):
    assert a != b
    return tuple(sorted((a, b)))


def boundary(cycle):
    return [edge(a, b) for a, b in zip(cycle, cycle[1:] + cycle[:1])]


def parent(r):
    # 10*j+i labels ring j. The two poles use the next ten labels.
    faces, pairs, assigned = [], set(), {}

    def ring(j, i):
        return 10*j + i % 10

    def add(face, vertex=None):
        if vertex is not None:
            assigned[len(faces)] = vertex
        faces.append(face)

    if r == 1:
        for i in range(10):
            add([i, (i+1) % 10, (i+2) % 10, 10+(i+2) % 10, 10+i], i)
        for start in (10, 11):
            pole = list(range(start, 20, 2))
            add(pole, start)
            pairs.update((edge(*pole[1:3]), edge(*pole[3:5])))
        return faces, pairs, assigned

    for j in range(r-1):
        for i in range(j % 2, 10, 2):
            add([ring(j, i+t) for t in (0, 1, 2)] +
                [ring(j+1, i+t) for t in (2, 1, 0)])
        i = 0 if j % 2 == 0 else 9
        pairs.add(edge(ring(j, i), ring(j+1, i)))
    for j in range(1, r-1):
        for i in (1, 3, 5, 7):
            pairs.add(edge(ring(j, i), ring(j, i+1)))
    for end in (0, 1):
        def a(u):
            i = 9-u if end and r % 2 else u
            return ring(end*(r-1), i)

        def b(u):
            return 10*r + 5*end + (u % 10)//2

        add([b(i) for i in range(1, 10, 2)], b(9))
        for i, u in zip((1, 3, 5, 7, 9), (3, 4, 7, 8, 9)):
            add([a(i), a(i+1), a(i+2), b(i+2), b(i)], a(u))
        for i in (1, 5):
            pairs.update((edge(a(i), a(i+1)), edge(b(i), b(i+2))))
    return faces, pairs, assigned


def verify(r):
    n = 10*r + 10
    faces, pairs, assigned = parent(r)
    assert len(faces) == n//2 + 2
    assert len(pairs) == n//2 - 6
    assert len(assigned) == 12
    assert sorted([u for e in pairs for u in e] + list(assigned.values())) == list(range(n))
    sides = defaultdict(list)
    child_edges = set()
    for x, f in enumerate(faces):
        assert len(f) == len(set(f)) == (5 if x in assigned else 6)
        assert all(0 <= u < n for u in f)
        for e in boundary(f):
            sides[e].append(x)
        child_edges.update(boundary([(u, x) for u in f]))
        child_edges.update(edge((u, -1), (u, x)) for u in f)
    assert all(len(xs) == 2 for xs in sides.values())
    assert len({edge(*xs) for xs in sides.values()}) == len(sides) == 3*n//2
    assert Counter(u for e in sides for u in e) == {u: 3 for u in range(n)}
    degrees = Counter(v for e in child_edges for v in e)
    assert len(degrees) == 4*n and set(degrees.values()) == {3}

    # Use (-1) as the face index of a center. Check all consumed child
    # vertices directly, without using the alternating-phase test on the parent.
    used = set()

    def take(piece):
        assert len(piece) in (2, 6) and len(set(piece)) == len(piece)
        assert all(e in child_edges for e in boundary(piece))
        assert used.isdisjoint(piece)
        used.update(piece)

    for u, v in pairs:
        x, y = sides[u, v]
        take([(u, -1), (u, x), (v, x), (v, -1), (v, y), (u, y)])
    for x, u in assigned.items():
        take([(u, -1), (u, x)])
    untouched = 0
    for x, f in enumerate(faces):
        corners = [(u, x) for u in f]
        if used.isdisjoint(corners):
            take(corners)
            untouched += 1
            continue
        start = next(i for i, v in enumerate(corners) if v in used)
        corners = corners[start:] + corners[:start]
        for i, v in enumerate(corners):
            if v not in used:
                take(corners[i:i+2])
    assert used == degrees.keys()
    count = len(pairs) + untouched
    target = (4*n - 20 + 9)//10
    assert untouched == (2 if r == 2 else 0)
    assert (count >= target) == (r >= 2)
    print(r, n, 4*n, len(pairs), untouched, count, target)


print("rings parent child midpoint old total target")
for r in range(1, 101):
    verify(r)
