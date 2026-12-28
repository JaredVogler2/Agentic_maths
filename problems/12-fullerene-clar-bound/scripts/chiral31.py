"""Local and full-graph checks for CHIRAL31.md. Run in the study directory."""
from collections import Counter, defaultdict
from itertools import combinations, islice, product
import json
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

DOT = 2
# Indices of array corners a,b,c followed by side midpoints d,e,f.
ROWS = ((0, 3, 1), (1, 4, 2), (2, 5, 0))
INNER = ((3, 4, 5), (0, 3, 5), (1, 4, 3), (2, 5, 4))


def fill(t, extra):
    a, b, c = t
    if a == DOT:
        assert sorted(t) == [0, 1, DOT] and not extra
        return b, c, DOT, DOT, b, c
    assert a == b != c and c != DOT
    return DOT, c, DOT if extra else a, a, a, c


def local():
    types = [(t, False) for t in [(DOT, 0, 1), (DOT, 1, 0)]]
    types += [((i, i, 1-i), extra) for i, extra in product(range(2), (False, True))]
    for t, extra in types:
        a = fill(t, extra)
        for f in INNER:
            assert {0, 1} <= {a[i] for i in f}
    strips = 0
    for (u, x), (v, y), i, j in product(types, types, range(3), range(3)):
        if (u[i], u[(i+1) % 3]) != (v[(j+1) % 3], v[j]):
            continue
        # An extra at this CA side requires a residual BC partner
        # without its own extra. Include all other compatible labels.
        if x and i == 2 and (v[0] == DOT or j != 1 or y):
            continue
        if y and j == 2 and (u[0] == DOT or i != 1 or x):
            continue
        a, b = fill(u, x), fill(v, y)
        line = [u[i]]
        for r, s in zip(ROWS[i], reversed(ROWS[j])):
            line.extend((a[r], b[s]))
        line.append(v[j])
        for k in range(6):
            assert {0, 1} <= set(line[k:k+3]), (u, x, v, y, i, j)
        strips += 1
    print("array types", len(types), "ordered strips", strips,
          "triangle checks", 4*len(types)+6*strips)


def cycle(t):
    return zip(t, t[1:]+t[:1])


def dual(faces, n):
    face = {(a, b): i for i, f in enumerate(faces) for a, b in cycle(f)}
    ring = {i: [face[b, a] for a, b in cycle(f)] for i, f in enumerate(faces)}
    out = []
    for x in range(n):
        succ = {face[x, y]: face[y, x] for a, y in face if a == x}
        u = min(succ)
        v = succ[u]
        assert len(succ) == 3 and succ[succ[v]] == u
        out.append((u, v, succ[v]))
    return out, ring


def covers(tri, q, order):
    # Independently search ternary labels of the parent. Fix one color at 0.
    init = {0: 0}

    def rec(d):
        if len(d) == q:
            yield tuple(d[i] for i in range(q))
            return
        def rank(i):
            return sum(1 for t in tri if i in t for j in t if j in d)
        x = max((i for i in range(q) if i not in d), key=rank)
        for c in order:
            d[x] = c
            if all(len({0, 1} - {d[i] for i in t if i in d})
                   <= sum(i not in d for i in t) for t in tri if x in t):
                yield from rec(d)
            del d[x]
    yield from rec(init)


def arrange(tri, old, ring):
    normalized, types = [], []
    for t in tri:
        for k in range(3):
            row = t[k:]+t[:k]
            labels = tuple(old[i] for i in row)
            if labels[0] == DOT or (DOT not in labels and labels[0] == labels[1]):
                normalized.append(row)
                types.append(labels)
                break
        else:
            raise AssertionError(t)
    sides = {pair: (x, i) for x, t in enumerate(normalized)
             for i, pair in enumerate(cycle(t))}
    arcs = set()
    for x, (a, b, c) in enumerate(normalized):
        if old[a] == DOT:
            continue
        y, j = sides[a, c]
        if types[y][0] != DOT and j == 1:
            arcs.add((x, y))
    chosen = set()
    while arcs:
        deg = Counter(t for e in arcs for t in e)
        x, y = min(arcs, key=lambda e: (min(deg[e[0]], deg[e[1]]), e))
        chosen.add(x)
        arcs = {e for e in arcs if x not in e and y not in e}
    opp = 0
    for z, f in ring.items():
        if old[z] == DOT or len(f) == 5:
            continue
        marks = [old[v] in (DOT, old[z]) for v in f]
        opp += any(marks[i] and marks[i+3] for i in range(3))
    c = old.count(DOT)
    assert len(chosen) == (len(tri)-6*c)//2-6-opp
    return normalized, types, chosen, opp


def geometric(tri):
    # Rebuild using unit triangles in the lattice rather than interleaved rows.
    # Every edge gets its own chart with endpoints (0,0),(3,1).
    arcs = {(a, b): (x, i) for x, t in enumerate(tri)
            for i, (a, b) in enumerate(cycle(t))}
    grid = ((0, 1), (2, 1), (0, 3), (1, 1), (1, 2), (0, 2))
    small = set()
    for (a, b), (x, i) in arcs.items():
        if a > b:
            continue
        y, j = arcs[b, a]
        sites = {(0, 0): (-1, a), (3, 1): (-1, b)}
        for k, (s, t) in enumerate(grid):
            sites[s, t] = (x, 3*(k//3)+(k+i) % 3)
            sites[3-s, 1-t] = (y, 3*(k//3)+(k+j) % 3)
        assert len(sites) == 14
        for s, t in sites:
            for sign in (-1, 1):
                if (s+sign, t) in sites and (s, t+sign) in sites:
                    small.add(tuple(sorted((sites[s, t], sites[s+sign, t], sites[s, t+sign]))))
    return sorted(small)


def verify(tri, old, ring):
    norm, types, chosen, opp = arrange(tri, old, ring)
    colors = {(-1, i): v for i, v in enumerate(old)}
    for x, t in enumerate(types):
        colors.update({(x, i): v for i, v in enumerate(fill(t, x in chosen))})
    h = geometric(norm)
    assert len(h) == 13*len(tri)
    edge, star = defaultdict(list), defaultdict(list)
    for i, f in enumerate(h):
        assert {0, 1} <= {colors[p] for p in f}
        for p in f:
            star[p].append(i)
        for e in combinations(f, 2):
            edge[e].append(i)
    used = []
    assert set(star) == set(colors)
    assert Counter(map(len, star.values())) == {5: 12, 6: len(h)//2-10}
    for (p, q), pair in edge.items():
        assert len(pair) == 2
        if colors[p] == colors[q]:
            assert colors[p] != DOT
            used.extend(pair)
    for p, f in star.items():
        if colors[p] == DOT:
            assert len(f) == 6
            used.extend(f)
    assert sorted(used) == list(range(len(h)))
    dots = sum(t == DOT for t in colors.values())
    assert dots == len(tri)+7*old.count(DOT)+len(chosen)
    return dots, len(chosen), opp


if __name__ == "__main__":
    local()
    print("N tests vertices parent_cover_range child_cover_range total_extra total_opposites")
    for record in json.loads(Path("results/flip_inputs.json").read_text()):
        n = record["N"]
        tri, ring = dual(record["faces"], n)
        samples = set()
        for order in [(0, 1, DOT), (DOT, 1, 0), (1, 0, DOT)]:
            samples.update(islice(covers(tri, len(ring), order), 48))
        results = [verify(t, old, ring) for t in (tri, [f[::-1] for f in tri])
                   for old in sorted(samples)]
        assert results
        def span(v):
            return str(min(v))+"-"+str(max(v))
        print(n, len(results), len(results)*13*n, span([u.count(DOT) for u in samples]),
              span([t[0] for t in results]), sum(t[1] for t in results), sum(t[2] for t in results))
