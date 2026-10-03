#!/usr/bin/env python3
"""Independent regression for PS-L065 F07.

Generate unlabelled unrooted binary tree shapes by edge insertion (no import from work/phylo.py), strip taxon leaves,
suppress degree-2 internal vertices, and verify the reduced-skeleton parameterization.
"""
from collections import deque, defaultdict


def edges(a):
    return [(u, v) for u in range(len(a)) for v in a[u] if u < v]


def centers(a):
    deg = [len(x) for x in a]
    q = deque(i for i, d in enumerate(deg) if d <= 1)
    rem = len(a)
    while rem > 2:
        layer = list(q); q.clear(); rem -= len(layer)
        for v in layer:
            for w in a[v]:
                deg[w] -= 1
                if deg[w] == 1:
                    q.append(w)
    return list(q)


def rooted_code(a, v, p=-1):
    return "(" + "".join(sorted(rooted_code(a, w, v) for w in a[v] if w != p)) + ")"


def canonical(a):
    c = centers(a)
    if len(c) == 1:
        return rooted_code(a, c[0])
    u, v = c
    return "|".join(sorted((rooted_code(a, u, v), rooted_code(a, v, u))))


def attach(a, e):
    u, v = e
    b = [x[:] for x in a] + [[], []]
    leaf, mid = len(a), len(a) + 1
    b[u].remove(v); b[v].remove(u)
    for x, y in ((u, mid), (v, mid), (leaf, mid)):
        b[x].append(y); b[y].append(x)
    return b


def reduced_skeleton(t):
    taxon = {v for v, nbr in enumerate(t) if len(nbr) == 1}
    interior = [v for v in range(len(t)) if v not in taxon]
    S = {v: [w for w in t[v] if w in interior] for v in interior}
    cherries = [v for v in interior if len(S[v]) == 1]
    c = len(cherries)

    nodes = [v for v in interior if len(S[v]) != 2]
    idx = {v: i for i, v in enumerate(nodes)}
    R = [[] for _ in nodes]
    lengths = []
    seen = set()
    for u in nodes:
        for w in S[u]:
            key = tuple(sorted((u, w)))
            if key in seen:
                continue
            prev, cur, L = u, w, 1
            seen.add(key)
            while cur not in idx:
                nxt = next(x for x in S[cur] if x != prev)
                prev, cur = cur, nxt
                L += 1
                seen.add(tuple(sorted((prev, cur))))
            R[idx[u]].append(idx[cur]); R[idx[cur]].append(idx[u])
            lengths.append(L)
    return c, R, lengths


def main():
    star = [[3], [3], [3], [0, 1, 2]]
    shapes = {3: [star]}
    for n in range(4, 19):
        seen = {}
        for t in shapes[n - 1]:
            for e in edges(t):
                z = attach(t, e)
                seen.setdefault(canonical(z), z)
        shapes[n] = list(seen.values())

    topo = defaultdict(set)
    checked = 0
    for n in range(4, 19):
        for t in shapes[n]:
            checked += 1
            c, R, L = reduced_skeleton(t)
            degs = sorted(map(len, R))
            assert degs.count(1) == c
            assert degs.count(3) == c - 2
            assert len(R) == 2 * c - 2
            assert sum(len(x) for x in R) // 2 == 2 * c - 3
            assert all(x >= 1 for x in L)
            assert n == 2 * c + sum(x - 1 for x in L)
            topo[c].add(canonical(R))

    print("n shape_count")
    for n in range(4, 19):
        print(n, len(shapes[n]))
    print("checked", checked)
    print("c reduced_topology_count max_parameters")
    for c in range(2, 9):
        print(c, len(topo[c]), 2 * c - 3)
    print("total_reduced_topologies_c2_to_c8", sum(len(topo[c]) for c in range(2, 9)))
    print("PASS: reduced-skeleton formulas hold for every shape n=4..18")


if __name__ == "__main__":
    main()
