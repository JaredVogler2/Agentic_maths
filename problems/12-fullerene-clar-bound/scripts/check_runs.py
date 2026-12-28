"""Test three explicit covers on cubic planar_code parents. Python 3.10+."""

from collections import Counter, defaultdict
from itertools import combinations
from chiral_graphs import parents, faces, prepare


def adjacent(f):
    return zip(f, f[1:]+f[:1])


def opposite(f, mate):
    if len(f) == 5:
        return False
    return any(mate[f[i]] == f[i+1] and mate[f[i+3]] == f[(i+4)%6] for i in range(3))


def find_matching(adj, rings, avoid):
    # Unlike the C++ solver, branch at the first free vertex. Directly test
    # the hexagons at that vertex after updating the partner list.
    mate = [-1]*len(adj)
    local = [[f for f in rings if i in f and len(f) == 6] for i in range(len(adj))]

    def search():
        if -1 not in mate:
            return True
        i = mate.index(-1)
        for j in adj[i]:
            if mate[j] == -1:
                mate[i], mate[j] = j, i
                if (not avoid or not any(opposite(f, mate) for f in local[i])) and search():
                    return True
                mate[i] = mate[j] = -1
        return False

    assert search()
    assert all(j in adj[i] and mate[j] == i for i,j in enumerate(mate))
    return mate


def midpoint(adj, owner, rings, mate, bound, reverse):
    # Use the orientations of the complementary cycles, not the face orders.
    left = set(range(len(adj)))
    pairs, assigned = [], []
    while left:
        start = min(left)
        ring = [start]
        prev = -1
        while True:
            i = ring[-1]
            left.remove(i)
            nxt = [j for j in adj[i] if j not in (mate[i], prev)][0]
            if nxt == start:
                break
            prev = i
            ring.append(nxt)
        if reverse:
            ring.reverse()

        def face(i):
            a, b, c = ring[i-1], ring[i], ring[(i+1)%len(ring)]
            return owner[a,b] if owner[a,b] == owner[b,c] else owner[b,a]

        f = [face(i) for i in range(len(ring))]
        if len(set(f)) == 1:
            assert set(ring) == set(rings[f[0]])
            pairs.extend(zip(ring[::2], ring[1::2]))
            if len(ring)%2:
                assigned.append((ring[-1], f[0]))
        else:
            first = next(i for i in range(len(ring)) if f[i] != f[i-1])
            pos = 0
            for t in range(first, first+len(ring)):
                i, j = t%len(ring), (t+1)%len(ring)
                pos = (0 if f[i] != f[i-1] else pos)+1
                if pos%2 == 0:
                    pairs.append((ring[i],ring[j]))
                elif f[i] != f[j]:
                    assigned.append((ring[j],f[i]))
    assert len(pairs) == bound
    # Explicit 4N child with (-1) for the center of each old triangle.
    edges = set()
    for x,f in enumerate(rings):
        for a,b in adjacent(f):
            edges.add(frozenset(((a,x),(b,x))))
            edges.add(frozenset(((a,-1),(a,x))))
    assert len(edges) == 6*len(adj)
    used = set()

    def take(piece):
        assert len(piece) in (2,6) and used.isdisjoint(piece)
        assert len(piece) == len(set(piece))
        assert all(frozenset(e) in edges for e in adjacent(piece))
        used.update(piece)

    for a,b in pairs:
        x,y = owner[a,b], owner[b,a]
        take([(a,-1),(a,x),(b,x),(b,-1),(b,y),(a,y)])
    for a,x in assigned:
        take([(a,-1),(a,x)])
    full = 0
    for x,f in enumerate(rings):
        corners = [(a,x) for a in f]
        if used.isdisjoint(corners):
            take(corners)
            full += 1
        else:
            p = next(i for i,v in enumerate(corners) if v in used)
            corners = corners[p:]+corners[:p]
            for i,v in enumerate(corners):
                if v not in used:
                    take(corners[i:i+2])
    assert len(used) == 4*len(adj)
    return full


def run_edges(rings, mate):
    # Every free slot belongs to one face. Pair from the beginning in
    # oriented face order, a different choice of orientation for each run.
    chosen = []
    for f in rings:
        blocked = {v for a,b in adjacent(f) if mate[a] == b for v in [a,b]}
        if blocked:
            start = next(i for i,v in enumerate(f) if v in blocked)
            f = f[start:]+f[:start]
        pending = None
        for a in f:
            if a in blocked:
                pending = None
            elif pending is None:
                pending = a
            else:
                chosen.append((pending,a))
                pending = None
    return chosen


def chiral(k, chosen, adj, mate, owner):
    # Separate explicit small arrays and seam triangles; use no stripe
    # formulas or local compatibility tables from the general checker.
    n = len(adj)
    sides, labels = prepare(adj, owner, mate)
    selected = {b if k == 2 else a for a,b in chosen}  # targets at 2, sources at 3
    assert len(selected) == len(chosen)
    marked_b = set()
    if k == 2:
        for x,y in enumerate(mate):
            if x < y:
                if x in selected and y in selected:
                    selected.remove(y)
                marked_b.add(y if x in selected else x)
        assert 2*len(selected) >= len(chosen)
    rows, tri = {}, []
    for x, nbr in enumerate(sides):
        m = labels[owner[x,nbr[0]]]
        d = 1-m
        c = -1 if x in selected else m
        if k == 2:
            data, array, border = [d, -1 if x in marked_b else m, c], [(0,1,2)], [
                [0,1], [1,2], [2,0]]
        else:
            data, array, border = [-1,m,d,d,m,c], [(0,1,3),(1,2,4),(1,3,4),(3,4,5)], [
                [0,1,2], [2,4,5], [5,3,0]]
        base = len(labels)
        labels.update(enumerate(data, base))
        tri.extend(tuple(base+i for i in a) for a in array)
        for y, indices in zip(nbr,border):
            rows[x,y] = [base+i for i in indices]
    for x,nbr in enumerate(adj):
        for y in nbr:
            if x >= y:
                continue
            path = [owner[x,y]]
            for a,b in zip(rows[x,y], reversed(rows[y,x])):
                path.extend([a,b])
            path.append(owner[y,x])
            tri.extend(zip(path,path[1:],path[2:]))

    v = n*(k*k+k+1)
    assert len(tri) == v and len(labels) == v//2+2
    edges, stars = defaultdict(list), defaultdict(set)
    for i, face in enumerate(tri):
        assert {0,1} <= {labels[t] for t in face}
        for t in face:
            stars[t].add(i)
        for a,b in combinations(sorted(face), 2):
            edges[a,b].append(i)
    assert Counter(map(len,stars.values())) == {5:12, 6:v//2-10}
    covered = []
    for (a,b), pair in edges.items():
        assert len(pair) == 2
        if labels[a] == labels[b]:
            covered.extend(pair)
    count = 0
    for t, val in labels.items():
        if val == -1:
            assert len(stars[t]) == 6
            covered.extend(stars[t])
            count += 1
    assert sorted(covered) == list(range(v))
    assert count == (n if k == 3 else n//2)+len(selected)
    return count


def main():
    totals = {}
    for adj in parents():
        n = len(adj)
        rings, owner = faces(adj)
        stats = totals.setdefault(n, [0]*5)
        stats[0] += 1
        for avoid in [False,True]:
            mate = find_matching(adj, rings, avoid)
            bad = sum(opposite(f, mate) for f in rings)
            assert not avoid or not bad
            stats[1] += int(bad > 0)
            stats[2] = max(stats[2], bad)
            bound = n//2-6-bad
            best = max(midpoint(adj,owner,rings,mate,bound,r) for r in (False,True))
            chosen = run_edges(rings, mate)
            assert len(chosen) == bound
            for k in [2,3]:
                got = chiral(k,chosen,adj,mate,owner)
                if avoid:
                    assert 10*got >= (k*k+k+1)*n-20
            if avoid:
                stats[3] += int(10*(best+bound) >= 4*n-20)
                stats[4] += int(best > 0)
    print('N records first_with_opposites max_opposites straight_target straight_bonus')
    for n,stats in sorted(totals.items()):
        print(n, *stats)


if __name__ == '__main__':
    main()
