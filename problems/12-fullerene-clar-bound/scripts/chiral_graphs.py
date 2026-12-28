"""Read small cubic planar_code parents and verify actual chiral child covers."""
from collections import Counter, defaultdict
from itertools import combinations
import sys

import chiral


def parents():
    f = sys.stdin.buffer
    assert f.read(15) == b'>>planar_code<<'
    while size := f.read(1):
        n = size[0]
        assert 20 <= n <= 254 and n % 2 == 0
        adj = []
        for _ in range(n):
            a, b, c, z = f.read(4)
            assert 1 <= min(a,b,c) and max(a,b,c) <= n and z == 0
            adj.append([a-1, b-1, c-1])
        yield adj


def faces(adj):
    rings, owner = [], {}
    for a, neighbors in enumerate(adj):
        for b in neighbors:
            if (a,b) in owner:
                continue
            x, y = a, b
            path = []
            while True:
                assert (x,y) not in owner and x not in path
                owner[x,y] = len(rings)
                path.append(x)
                x, y = y, adj[y][(adj[y].index(x)+1) % 3]
                if (x,y) == (a,b):
                    break
            assert len(path) in (5,6)
            rings.append(path)
    assert len(rings) == len(adj)//2+2 and sum(len(p)==5 for p in rings) == 12
    return rings, owner


def matching(adj, rings, owner):
    n = len(adj)
    mate = [-1]*n
    trials = 0
    best, table = None, Counter()

    def search():
        nonlocal trials, best
        a = None
        for x in range(n):
            if mate[x] == -1:
                opts = [y for y in adj[x] if mate[y] == -1]
                if not opts:
                    return False
                if a is None or len(opts) < len(choices):
                    a, choices = x, opts
                    if len(opts) == 1:
                        break
        if a is None:
            trials += 1
            r = 0
            for x in range(n):
                for y in adj[x]:
                    if x < y and mate[x] != y:
                        r += owner[mate[x],x] == owner[y,mate[y]] or owner[x,mate[x]] == owner[mate[y],y]
            # Cross-check using boundary gaps, which do not require face orientations.
            u = h = b = o = 0
            for f in rings:
                z = [mate[x] == y for x,y in zip(f,f[1:]+f[:1])]
                if len(f) == 5:
                    u += not any(z)
                else:
                    h += sum(z) == 3
                    b += not any(z)
                    o += any(z[i] and z[i+3] for i in range(3))
            assert r-u == n//2-2+h+b-o
            table[h+b-o] += 1
            if best is None or h+b-o > best[0]:
                best = h+b-o, mate[:]
            return 5*(r-u) >= 3*n-20
        for y in choices:
            mate[a], mate[y] = y, a
            if search():
                return True
            mate[a] = mate[y] = -1
        return False

    ok = search()
    if not ok:
        print('criterion_miss', n, 'h+b-o:frequency', sorted(table.items()))
    return best[1], trials, ok


def prepare(adj, owner, mate):
    n = len(adj)
    sides, colors = [], {0: 0}
    for x in range(n):
        i = adj[x].index(mate[x])
        sides.append(adj[x][i:]+adj[x][:i])
    while len(colors) < n//2+2:
        before = len(colors)
        for (x,y), face in owner.items():
            if face in colors:
                new = colors[face] ^ (mate[x] != y)
                assert colors.setdefault(owner[y,x], new) == new
        assert len(colors) > before
    for x, row in enumerate(sides):
        a, b, c = [colors[owner[x,y]] for y in row]
        assert a == b != c
    return sides, colors


def changes(k, sides):
    n = len(sides)
    change = ['-']*n
    if k not in (2,3):
        return change
    a, b = (1,2) if k == 2 else (2,1)
    pool = {x for x in range(n) if sides[sides[x][a]][b] == x}
    if k == 2:
        # Drop one vertex if necessary, then greedily three-color.
        if len(pool) == n:
            pool.remove(0)
        stack = []
        while pool:
            x = min(x for x in pool if len(pool.intersection(sides[x])) <= 2)
            stack.append(x)
            pool.remove(x)
        col = {}
        for x in reversed(stack):
            col[x] = min({0,1,2}-{col[y] for y in sides[x] if y in col})
        biggest = max(range(3), key=lambda c: list(col.values()).count(c))
        for x in col:
            if col[x] == biggest:
                change[x] = 'C'
        for x, (y, _, _) in enumerate(sides):
            if x < y:
                where = x if change[x] == '-' else y
                assert change[where] == '-'
                change[where] = 'B'
    else:
        # Take a path endpoint whenever available and break cycles arbitrarily.
        conflict = {x: {y for j,y in enumerate(sides[x]) if j and
                        y in pool and sides[y][3-j] == x} for x in pool}
        while pool:
            x = min(pool, key=lambda x: (len(pool & conflict[x]), x))
            change[x] = 'C'
            pool.remove(x)
            pool -= conflict[x]
    return change


def verify(k, sides, colors, owner):
    n = len(sides)
    v = (k*k+k+1)*n
    change = changes(k, sides)
    value = colors.copy()
    strips, triangles = {}, []
    points, inner = chiral.array(k)

    for x, row in enumerate(sides):
        majority = colors[owner[x,row[0]]]
        ind = {}
        for pt in points:
            t = len(value)
            ind[pt] = t
            mark = chiral.marks(k, pt, change[x])
            value[t] = {'M': majority, 'D': 1-majority, '.': -1}[mark]
        triangles.extend(tuple(ind[p] for p in tri) for tri in inner)
        for s, y in enumerate(row):
            strips[x,y] = [ind[p] for p in chiral.row(k,s)]

    for (x,y), p in strips.items():
        if x < y:
            q = strips[y,x][::-1]
            triangles.extend([(owner[x,y],p[0],q[0]), (owner[y,x],p[-1],q[-1])])
            for i in range(k-1):
                triangles.extend([(p[i],p[i+1],q[i]), (p[i+1],q[i],q[i+1])])
    assert len(triangles) == v and len(value) == v//2+2
    assert len({tuple(sorted(t)) for t in triangles}) == v

    # Build primal adjacency from dual sides. Erase disjoint six-cycles, then
    # check that the residual equal-color edges meet each remaining vertex once.
    edges, around = defaultdict(list), defaultdict(set)
    for j, tri in enumerate(triangles):
        assert len(set(tri)) == 3
        for p in tri:
            around[p].add(j)
        for p,q in combinations(sorted(tri),2):
            edges[p,q].append(j)
    assert Counter(map(len,around.values())) == {5:12,6:v//2-10}
    adj = [set() for _ in triangles]
    for j, l in edges.values():
        adj[j].add(l)
        adj[l].add(j)
    assert all(len(nb) == 3 for nb in adj)
    used = set()
    for p, ring in around.items():
        if value[p] != -1:
            continue
        assert len(ring) == 6 and used.isdisjoint(ring)
        start = min(ring)
        cycle = [start]
        while len(cycle) < 6:
            options = (adj[cycle[-1]] & ring) - set(cycle)
            assert len(options) == (2 if len(cycle) == 1 else 1)
            cycle.append(min(options))
        assert cycle[-1] in adj[start]
        used.update(ring)
    count = len(used)//6
    assert 10*count >= (v-20 if k < 4 else v)
    for (p,q), (j,l) in edges.items():
        if value[p] == value[q]:
            assert j not in used and l not in used
            used.update([j,l])
    assert len(used) == v
    return count


def main():
    stats = {}
    for adj in parents():
        n = len(adj)
        rings, owner = faces(adj)
        mate, trials, ok = matching(adj, rings, owner)
        sides, colors = prepare(adj, owner, mate)
        data = stats.setdefault(n, [0,0,10**9,10**9,0])
        for k in [2,3]:
            data[k] = min(data[k], verify(k, sides, colors, owner))
        if data[0] == 0:
            for k in [5,6,8,9]:
                verify(k, sides, colors, owner)
        data[0] += 1
        data[4] += int(ok)
        data[1] = max(data[1], trials)
    print('N records max_matchings least_k2 least_k3 criterion_ok')
    for n, data in sorted(stats.items()):
        print(n, *data)


if __name__ == '__main__':
    main()
