"""Boundary test with no edge-cut assumption: for r=3, n=6,7 (m = ceil((n-3)/2) = 2), search ALL pairs of leaf
partitions with <=3 blocks that are convex on T and test definability with the split-DP checker."""
import itertools
from rt_check import all_shapes, convex, admissible_splits, count_trees, contract

def partitions(n, k):
    def rec(i, lab, mx):
        if i == n: yield tuple(lab); return
        for s in range(min(mx + 2, k)):
            yield from rec(i + 1, lab + [s], max(mx, s))
    yield from rec(1, [0], 0)

for n in (6, 7):
    S = all_shapes(n)[n][1]
    from rt_check import all_shapes as _a
    shapes = _a(n)
for n in (6, 7):
    res = []
    # rebuild graphs from enumeration
    import rt_check
    t = {0: {1, 2, 3}, 1: {0}, 2: {0}, 3: {0}}
    cur = {rt_check.canon(t): t}
    for k in range(4, n + 1):
        nxt = {}
        for tr in cur.values():
            for a in tr:
                for b in tr[a]:
                    if a < b:
                        g = {v: set(tr[v]) for v in tr}; x = max(g) + 1; y = x + 1
                        g[a].discard(b); g[b].discard(a); g[x] = {a, b, y}; g[a].add(x); g[b].add(x); g[y] = {x}
                        c = rt_check.canon(g); nxt.setdefault(c, g)
        cur = nxt
    for c, g in cur.items():
        leaves = sorted(v for v in g if len(g[v]) == 1)
        idx = {v: i for i, v in enumerate(leaves)}
        full = {}
        for v in g:
            key = ('L', idx[v]) if v in idx else v
            full[key] = {('L', idx[w]) if w in idx else w for w in g[v]}
        conv = [p for p in partitions(n, 3) if convex(full, [list(p)], n)]
        found = None
        for p, q in itertools.combinations_with_replacement(conv, 2):
            ch = [list(p), list(q)]
            if count_trees(n, admissible_splits(n, ch)) == 1:
                inner = [(a, b) for a in full if not isinstance(a, tuple) for b in full[a] if not isinstance(b, tuple) and a < b]
                if all(not convex(contract(full, a, b), ch, n) for a, b in inner):
                    found = ch; break
        print('r=3 n=%d shape %s convex 3-state chars %d definable-by-2: %s' % (n, c, len(conv), bool(found)))
