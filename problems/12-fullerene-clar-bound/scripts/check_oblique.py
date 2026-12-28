"""Independent barycentric gluing and direct child checks for OBLIQUE.md."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
import json
from pathlib import Path

from check_runs import find_matching, opposite
from oblique import deep, template, small_pairs

if not __debug__:
    raise RuntimeError("Enable assertions")


def parent(faces, n):
    # Input faces are consistently oriented. Recover a matching and a coloring.
    arcs = {(x, y): i for i, f in enumerate(faces)
            for x, y in zip(f, f[1:] + f[:1])}
    adj = [sorted(y for u, y in arcs if u == x) for x in range(n)]
    mate = find_matching(adj, faces, False)
    old = {0: 0}
    while len(old) < len(faces):
        before = len(old)
        for (x, y), i in arcs.items():
            if i in old:
                c = old[i] ^ (mate[x] != y)
                assert old.setdefault(arcs[y, x], c) == c
        assert len(old) > before
    corners = []
    for x in range(n):
        i, j = arcs[x, mate[x]], arcs[mate[x], x]
        k, = {arcs[x, y] for y in adj[x]} - {i, j}
        # Order the old vertices around each triangle consistently.
        z = next(y for y in adj[x] if arcs[x, y] == k)
        corners.append((i, j, k) if arcs[z, x] == j else (j, i, k))
        assert old[i] == old[j] != old[k]
    across = {(u, v): x for x, row in enumerate(corners)
              for u, v in zip(row, row[1:]+row[:1])}
    assert len(across) == 3*n and all((v, u) in across for u, v in across)
    return old, corners, across, sum(opposite(f, mate) for f in faces)


@cache
def sites(a, b):
    # Project the six unit steps to barycentric coordinates scaled by area.
    r = a*a + a*b + b*b
    dx, dy = (-a, a+b, -b), (-a-b, b, a)
    steps = [dx, dy, tuple(y-x for x, y in zip(dx, dy))]
    steps += [tuple(-x for x in t) for t in steps]
    pts = {}
    for i in range(1, r):
        for j in range(1, r-i):
            k = r-i-j
            x, y = j*a-k*b, j*b+k*(a+b)
            if x % r == y % r == 0:
                pts[i, j, k] = (x//r, y//r)
    assert 2*len(pts) == r-1
    if (a, b) in set(small_pairs()):
        chosen = template(a, b)[0]
    else:
        chosen = deep(a, b)
    assert chosen <= set(pts.values())
    return r, steps, pts, chosen


def check(a, b, old, corners, across, o):
    r, steps, pts, chosen = sites(a, b)
    colors = dict(old)
    ids = {}
    erased = set()
    for x, (A, B, C) in enumerate(corners):
        for point, (i, j) in pts.items():
            u = len(colors)
            ids[x, point] = u
            colors[u] = old[(A, B, C)[((i-j)*(a-b)) % 3]]
            if (i, j) in chosen:
                erased.add(u)
    links = defaultdict(list)
    triangles = set()
    for (x, point), u in ids.items():
        row = corners[x]
        ring = links[u]
        for step in steps:
            t = tuple(i+j for i, j in zip(point, step))
            if max(t) == r:
                v = row[t.index(r)]
                links[v].append(u)
            elif min(t) > 0:
                v = ids[x, t]
            else:
                # A negative coordinate crosses the side opposite that corner.
                h = t.index(min(t))
                s, z = row[(h+1) % 3], row[(h+2) % 3]
                y = across[z, s]
                w, = set(corners[y]) - {s, z}
                p = {w: -t[h], s: t[(h+1) % 3]+t[h], z: t[(h+2) % 3]+t[h]}
                v = ids[y, tuple(p[m] for m in corners[y])]
            ring.append(v)
        for v, w in zip(ring, ring[1:]+ring[:1]):
            triangles.add(tuple(sorted([u, v, w])))
    n = r*len(corners)
    assert len(triangles) == n and len(links) == n//2+2
    assert Counter(map(len, links.values())) == {5: 12, 6: n//2-10}
    edge_to_tri = defaultdict(list)
    star = defaultdict(list)
    faces = sorted(triangles)
    for i, t in enumerate(faces):
        assert {colors[p] for p in t if p not in erased} == {0, 1}
        for p in t:
            star[p].append(i)
        for p, q in combinations(t, 2):
            assert q in links[p] and p in links[q]
            edge_to_tri[p, q].append(i)
    # Every child vertex occurs once in a selected face or residual edge.
    used = []
    for (p, q), pair in edge_to_tri.items():
        assert len(pair) == 2
        if p not in erased and q not in erased and colors[p] == colors[q]:
            used.extend(pair)
    for p in erased:
        assert len(star[p]) == 6
        used.extend(star[p])
    assert sorted(used) == list(range(n))
    if r > 13:
        assert 10*len(erased) >= n
    # Reconstruct each cyclic order from the faces, independently of step order.
    def bad():
        total = 0
        for p, neighbors in links.items():
            q = neighbors[0]
            ring = [q]
            while len(ring) < len(neighbors):
                nxt = [w for z in edge_to_tri[tuple(sorted((p, ring[-1])))]
                       for w in faces[z] if w != p and w not in ring]
                assert len(nxt) == (2 if len(ring) == 1 else 1)
                ring.append(nxt[0])
            assert set(ring) == set(neighbors)
            if len(ring) == 6 and any(colors[ring[i]] == colors[p] == colors[ring[i+3]]
                                      for i in range(3)):
                total += 1
        return total
    assert bad() == o
    if r >= 13:
        for p in old:
            for q in links[p]:
                colors[q] = 1-old[p]
        assert all(len({colors[p] for p in t}) == 2 for t in triangles)
        assert bad() == 0
    return n, len(erased)


if __name__ == '__main__':
    cases = list(small_pairs()) + [(15, 2), (16, 15)]
    print("parent opposites cases child_vertices cover_faces")
    for data in json.loads(Path("results/flip_inputs.json").read_text()):
        base = parent(data["faces"], data["N"])
        counts = [check(a, b, *base) for a, b in cases]
        print(data['N'], base[-1], len(cases), *map(sum, zip(*counts)))
