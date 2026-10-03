"""Core library for PS-L065: unrooted binary tree shapes, convex characters, quartet closure, SAT uniqueness check.

Conventions: a tree on n leaves has leaves 0..n-1 and internal vertices n..2n-3; adj is a list of neighbour lists.
A character is given by a label array lab[0..n-1] (state of each leaf).
"""
import itertools, random
import numpy as np

# ---------------------------------------------------------------- tree shapes
def canon(adj, n):
    """Canonical string of an unrooted tree (leaves unlabeled) via centre(s) of a longest path + AHU encoding."""
    def bfs(s):
        par = {s: -1}; q = [s]
        for x in q:
            for y in adj[x]:
                if y not in par:
                    par[y] = x; q.append(y)
        return q[-1], par
    u, _ = bfs(0)
    v, par = bfs(u)
    path = [v]
    while par[path[-1]] != -1:
        path.append(par[path[-1]])
    L = len(path)
    centres = [path[L // 2]] if L % 2 == 1 else [path[L // 2 - 1], path[L // 2]]

    def enc(x, p):
        ch = sorted(enc(w, x) for w in adj[x] if w != p)
        return "(" + "".join(ch) + ")"
    if len(centres) == 1:
        return enc(centres[0], -1)
    a, b = centres
    return "|".join(sorted([enc(a, b), enc(b, a)]))


def attach(adj, n, e):
    """Return new tree with n+1 leaves: subdivide edge e=(u,v) and hang a new leaf. Relabel so leaves are 0..n."""
    u, v = e
    N = len(adj)
    # old vertices: leaves 0..n-1, internals n..N-1 ; new: leaf n, internals n+1..N+1 (shift by 1), new internal N+1
    def m(x):
        return x if x < n else x + 1
    new = [[] for _ in range(N + 2)]
    for x in range(N):
        for y in adj[x]:
            if (x, y) in ((u, v), (v, u)):
                continue
            new[m(x)].append(m(y))
    s = N + 1
    new[m(u)].append(s); new[s].append(m(u))
    new[m(v)].append(s); new[s].append(m(v))
    new[n].append(s); new[s].append(n)
    return new


def edges(adj):
    return [(x, y) for x in range(len(adj)) for y in adj[x] if x < y]


def all_shapes(nmax, nmin=4):
    """Dict n -> list of adjacency lists, one per unrooted binary shape with n leaves."""
    star = [[3], [3], [3], [0, 1, 2]]
    shapes = {3: [star]}
    for n in range(4, nmax + 1):
        seen = {}
        for t in shapes[n - 1]:
            for e in edges(t):
                t2 = attach(t, n - 1, e)
                c = canon(t2, n)
                if c not in seen:
                    seen[c] = t2
        shapes[n] = list(seen.values())
    return {k: v for k, v in shapes.items() if k >= nmin}


def internal_edges(adj, n):
    return [(x, y) for (x, y) in edges(adj) if x >= n and y >= n]


def leaf_dist(adj, n):
    N = len(adj)
    D = np.zeros((n, n), dtype=np.int32)
    for s in range(n):
        dist = [-1] * N; dist[s] = 0; q = [s]
        for x in q:
            for y in adj[x]:
                if dist[y] < 0:
                    dist[y] = dist[x] + 1; q.append(y)
        D[s] = dist[:n]
    return D

# ---------------------------------------------------------------- quartet machinery
PAIRINGS = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]

# the 15 labelled binary trees on 5 leaves: caterpillars ab|c|de
def five_trees():
    trees = []
    for c in range(5):
        rest = [x for x in range(5) if x != c]
        for (a, b) in itertools.combinations(rest, 2):
            d, e = [x for x in rest if x not in (a, b)]
            if (a, b) < (d, e):
                trees.append(((a, b), c, (d, e)))
    assert len(trees) == 15
    return trees


def five_tree_quartets(t):
    """For 5-leaf caterpillar ab|c|de return list over the 5 4-subsets (in itertools.combinations(range(5),4) order)
    of pairing index 0..2."""
    (a, b), c, (d, e) = t
    out = []
    for sub in itertools.combinations(range(5), 4):
        # side of each leaf: a,b -> 0 ; c -> 1 ; d,e -> 2 (positions along caterpillar)
        pos = {a: 0, b: 0, c: 1, d: 2, e: 2}
        s = sorted(sub, key=lambda x: (pos[x], x))
        pair = {s[0], s[1]}
        loc = list(sub)
        for k, ((i, j), _) in enumerate(PAIRINGS):
            if {loc[i], loc[j]} == pair or {loc[i], loc[j]} == set(sub) - pair:
                out.append(k); break
    return out

FIVE = five_trees()
FIVEQ = np.array([five_tree_quartets(t) for t in FIVE], dtype=np.int8)  # 15 x 5


def forced_table():
    """F[t][mask] = bitmask of 4-subsets whose resolution is forced given true tree t and known set mask."""
    F = np.zeros((15, 32), dtype=np.int8)
    for t in range(15):
        for mask in range(32):
            cons = [s for s in range(15) if all(FIVEQ[s][k] == FIVEQ[t][k] for k in range(5) if mask >> k & 1)]
            f = 0
            for k in range(5):
                if all(FIVEQ[s][k] == FIVEQ[t][k] for s in cons):
                    f |= 1 << k
            F[t][mask] = f
    return F

FORCED = forced_table()


class TreeData:
    """Precomputed quartet / 5-set data for a fixed tree T."""
    def __init__(self, adj, n):
        self.adj, self.n = adj, n
        D = leaf_dist(adj, n)
        self.D = D
        q4 = np.array(list(itertools.combinations(range(n), 4)), dtype=np.int32)
        self.q4 = q4
        idx = {tuple(x): i for i, x in enumerate(q4.tolist())}
        self.idx4 = idx
        a, b, c, d = q4.T
        s0 = D[a, b] + D[c, d]; s1 = D[a, c] + D[b, d]; s2 = D[a, d] + D[b, c]
        S = np.stack([s0, s1, s2], 1)
        self.res = np.argmin(S, 1).astype(np.int8)  # T's resolution of each 4-set
        assert np.all((S == S.min(1, keepdims=True)).sum(1) == 1)  # binary: unique minimum
        q5 = list(itertools.combinations(range(n), 5))
        self.q5 = np.array(q5, dtype=np.int32)
        I5 = np.zeros((len(q5), 5), dtype=np.int32)
        for i, f in enumerate(q5):
            for k, sub in enumerate(itertools.combinations(f, 4)):
                I5[i, k] = idx[sub]
        self.I5 = I5
        # type of 5-set: which of the 15 five-leaf trees
        R = self.res[I5]  # (#5sets, 5)
        typ = np.full(len(q5), -1, dtype=np.int16)
        for t in range(15):
            typ[np.all(R == FIVEQ[t], 1)] = t
        assert np.all(typ >= 0)
        self.typ = typ
        self.ie = internal_edges(adj, n)

    def char_from_edges(self, B):
        """Leaf labels of the character displayed by edge set B (components of T - B)."""
        adj, n = self.adj, self.n
        Bs = set(B) | {(y, x) for (x, y) in B}
        comp = [-1] * len(adj); c = 0
        for s in range(len(adj)):
            if comp[s] >= 0: continue
            comp[s] = c; q = [s]
            for x in q:
                for y in adj[x]:
                    if comp[y] < 0 and (x, y) not in Bs:
                        comp[y] = c; q.append(y)
            c += 1
        lab = np.array(comp[:n], dtype=np.int32)
        return lab

    def quartets_of_chars(self, labs):
        """Boolean array over 4-sets: in Q(C) (pattern AABB w.r.t. T's resolution, A != B)."""
        known = np.zeros(len(self.q4), dtype=bool)
        a, b, c, d = self.q4.T
        for lab in labs:
            L = np.stack([lab[a], lab[b], lab[c], lab[d]], 1)
            for k, ((i, j), (p, q)) in enumerate(PAIRINGS):
                ok = (L[:, i] == L[:, j]) & (L[:, p] == L[:, q]) & (L[:, i] != L[:, p])
                # a 2+2 pattern must agree with T's resolution when C is convex on T
                known |= ok
        return known

    def is_convex(self, lab):
        """Convexity from the definition: minimal subtrees of the classes pairwise vertex-disjoint."""
        adj, n = self.adj, self.n
        used = {}
        for st in set(lab.tolist()):
            leaves = [x for x in range(n) if lab[x] == st]
            for v in steiner(adj, leaves):
                if v in used: return False
                used[v] = st
        return True

    def closure(self, known):
        known = known.copy()
        I5, typ = self.I5, self.typ
        while True:
            K = known[I5]
            mask = (K * (1 << np.arange(5))).sum(1)
            f = FORCED[typ, mask].astype(np.int64)
            newf = f & ~mask
            if not newf.any():
                return known
            for k in range(5):
                sel = (newf >> k) & 1
                known[I5[sel.astype(bool), k]] = True


def steiner(adj, leaves):
    """Vertex set of the minimal subtree containing the given vertices."""
    if len(leaves) == 1:
        return {leaves[0]}
    L = set(leaves)
    # prune leaves of the whole tree that are not in L repeatedly
    alive = set(range(len(adj)))
    deg = {v: len(adj[v]) for v in alive}
    stack = [v for v in alive if deg[v] <= 1 and v not in L]
    while stack:
        v = stack.pop()
        if v not in alive: continue
        alive.discard(v)
        for w in adj[v]:
            if w in alive:
                deg[w] -= 1
                if deg[w] <= 1 and w not in L:
                    stack.append(w)
    return alive

# ---------------------------------------------------------------- exact SAT check of uniqueness
def sat_alternative(td, known, time_limit=None):
    """Exact: is there a binary phylogenetic X-tree != T displaying all quartets in `known` (which are T's)?
    Encoding: one var per (4-set, pairing), exactly one per 4-set; per 5-set, one of the 15 five-leaf trees
    (necessary condition for tree-likeness, so UNSAT is a sound proof of uniqueness). A SAT model is decoded and
    rebuilt into an explicit tree, which is checked independently. Returns None (unique) or an adjacency list."""
    from pysat.solvers import Cadical153
    nq = len(td.q4)
    var = lambda i, k: 3 * i + k + 1
    top = 3 * nq
    cl = []
    for i in range(nq):
        cl.append([var(i, 0), var(i, 1), var(i, 2)])
        for k1 in range(3):
            for k2 in range(k1 + 1, 3):
                cl.append([-var(i, k1), -var(i, k2)])
    for j in range(len(td.q5)):
        auxs = []
        for t in range(15):
            top += 1; auxs.append(top)
            for k in range(5):
                cl.append([-top, var(int(td.I5[j, k]), int(FIVEQ[t][k]))])
        cl.append(auxs)
    for i in np.nonzero(known)[0]:
        cl.append([var(int(i), int(td.res[i]))])
    cl.append([-var(i, int(td.res[i])) for i in range(nq)])
    with Cadical153(bootstrap_with=cl) as s:
        if not s.solve():
            return None
        model = set(x for x in s.get_model() if x > 0)
    resol = np.array([[k for k in range(3) if var(i, k) in model][0] for i in range(nq)], dtype=np.int8)
    adj = tree_from_quartets(td.n, td.q4, td.idx4, resol)
    return adj


def tree_from_quartets(n, q4, idx4, resol):
    """Rebuild a binary tree from a complete quartet system by stepwise leaf insertion; raises if impossible."""
    def res_of(a, b, c, d):
        key = tuple(sorted((a, b, c, d)))
        r = resol[idx4[key]]
        (i, j), _ = PAIRINGS[r]
        return frozenset((key[i], key[j]))  # one cherry pair
    adj = [[3], [3], [3], [0, 1, 2]]  # leaves 0,1,2 ; we keep leaves as their own ids in a dict-based tree
    # use general graph with labelled leaf vertices: vertex ids for leaves = leaf id, internals from 1000
    G = {0: [1000], 1: [1000], 2: [1000], 1000: [0, 1, 2]}
    nxt = 1001
    for x in range(3, n):
        placed = False
        for (u, v) in [(a, b) for a in G for b in G[a] if a < b]:
            H = {k: list(w) for k, w in G.items()}
            H[u].remove(v); H[v].remove(u)
            H[u].append(nxt); H[v].append(nxt); H[nxt] = [u, v, x]; H[x] = [nxt]
            if all(quartet_in(H, a, b, c, x) == res_of(a, b, c, x) for a, b, c in itertools.combinations(range(x), 3)):
                G = H; nxt += 1; placed = True; break
        if not placed:
            raise ValueError("quartet system not tree-like")
    # verify full system
    for key in itertools.combinations(range(n), 4):
        assert quartet_in(G, *key) == res_of(*key)
    # convert to standard adjacency
    ids = list(range(n)) + sorted(k for k in G if k >= 1000)
    m = {k: i for i, k in enumerate(ids)}
    return [[m[w] for w in G[k]] for k in ids]


def _dist(G, s):
    d = {s: 0}; q = [s]
    for x in q:
        for y in G[x]:
            if y not in d:
                d[y] = d[x] + 1; q.append(y)
    return d


def quartet_in(G, a, b, c, d):
    da, db, dc = _dist(G, a), _dist(G, b), _dist(G, c)
    s = {frozenset((a, b)): da[b] + dc[d], frozenset((a, c)): da[c] + db[d], frozenset((a, d)): da[d] + db[c]}
    best = min(s.values())
    pairs = [p for p, v in s.items() if v == best]
    assert len(pairs) == 1
    return pairs[0]
