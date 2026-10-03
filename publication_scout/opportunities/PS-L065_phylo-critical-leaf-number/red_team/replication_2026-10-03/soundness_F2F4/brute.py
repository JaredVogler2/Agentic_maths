#!/usr/bin/env python3
"""Independent red-team brute force for PS-L065 SPEC.md F1-F4 (no code shared with work/ or verification/).

Algorithm (different from the discovery agent's quartet closure / SAT / leaf insertion):
  * every phylogenetic X-tree (binary AND non-binary) on n <= 8 leaves is enumerated as a set of compatible
    nontrivial splits (all subsets of split sets of binary trees, deduplicated);
  * convexity of a character chi on a tree T' is decided by the split criterion: the minimal subtrees T'(A), T'(B)
    are vertex-disjoint iff some edge of T' (trivial splits included) has A on one side and B on the other.
    (Cross-checked against explicit-graph Steiner spans in selftest().)
  * every partition of X with <= r blocks is tested for convexity on T directly (no edge-cut parametrisation);
  * "C defines T" is decided by the DEFINITION: the set of ALL phylogenetic X-trees on which C is convex is {T}.
Then F2, F3, F4 and the matching-partition reduction are tested exhaustively.
"""
import itertools, sys, time
import numpy as np


# ---------------------------------------------------------------- trees as split systems
def binary_trees(n):
    """All binary phylogenetic trees on {0..n-1} as frozensets of nontrivial splits (mask of side w/o leaf 0).
    Built by explicit edge lists with stepwise leaf insertion."""
    full = (1 << n) - 1
    res = []
    # edges stored as list of (u,v); leaves are 0..n-1, internal vertices numbered from n
    def splits_of(edges, nv):
        adj = {}
        for u, v in edges:
            adj.setdefault(u, []).append(v); adj.setdefault(v, []).append(u)
        S = set()
        for u, v in edges:
            # leaves on v side when edge removed
            seen = {u, v}; st = [v]; m = 0
            while st:
                x = st.pop()
                if x < n: m |= 1 << x
                for y in adj[x]:
                    if y not in seen: seen.add(y); st.append(y)
            if m & 1: m = full ^ m
            if 2 <= bin(m).count('1') <= n - 2: S.add(m)
        return frozenset(S)
    def rec(edges, k, nxt):
        if k == n:
            res.append(splits_of(edges, nxt)); return
        for i in range(len(edges)):
            u, v = edges[i]
            w = nxt
            ne = edges[:i] + edges[i+1:] + [(u, w), (w, v), (w, k)]
            rec(ne, k + 1, nxt + 1)
    rec([(0, n), (1, n), (2, n)], 3, n + 1)
    return res


def all_trees(n, btrees):
    seen = set()
    for t in btrees:
        s = sorted(t)
        for k in range(len(s) + 1):
            for sub in itertools.combinations(s, k):
                seen.add(frozenset(sub))
    return sorted(seen, key=lambda t: (len(t), sorted(t)))


# ---------------------------------------------------------------- characters
def set_partitions(elems, maxb):
    if not elems:
        yield []; return
    first, rest = elems[0], elems[1:]
    for p in set_partitions(rest, maxb):
        for i in range(len(p)):
            yield p[:i] + [p[i] | (1 << first)] + p[i+1:]
        if len(p) < maxb:
            yield p + [1 << first]


def convex_on_splits(chi, splits, n):
    full = (1 << n) - 1
    sides = []
    for s in list(splits) + [1 << i for i in range(n)]:
        sides.append(s); sides.append(full ^ s)
    for A, B in itertools.combinations(chi, 2):
        if not any((S & A) == A and (S & B) == 0 for S in sides):
            return False
    return True


class Forest:
    """numpy-vectorised convexity over all trees."""
    def __init__(self, n, trees):
        self.n = n; full = (1 << n) - 1
        L = max(len(t) for t in trees)
        rows = []
        for t in trees:
            s = list(t) + [1 << i for i in range(n)]
            s = s + [full ^ x for x in s]
            s += [0] * (2 * (L + n) - len(s))  # 0 never contains a nonempty A
            rows.append(s)
        self.S = np.array(rows, dtype=np.int64)
        self.cache = {}

    def pair_ok(self, A, B):
        key = (A, B) if A < B else (B, A)
        r = self.cache.get(key)
        if r is None:
            S = self.S
            r = np.any(((S & A) == A) & ((S & B) == 0), axis=1)
            self.cache[key] = r
        return r

    def convex_mask(self, chi):
        m = np.ones(self.S.shape[0], dtype=bool)
        for A, B in itertools.combinations(chi, 2):
            m &= self.pair_ok(A, B)
        return m


# ---------------------------------------------------------------- explicit-graph cross-check
def graph_from_splits(splits, n):
    """Build explicit tree (adjacency) from compatible split system; vertices = leaves 0..n-1 + internal."""
    full = (1 << n) - 1
    # clusters rooted at leaf 0: each split mask s (not containing 0) is a cluster; plus singletons
    clusters = sorted(set(splits) | {1 << i for i in range(1, n)}, key=lambda c: bin(c).count('1'))
    # parent of cluster = smallest strictly larger cluster containing it, else root vertex
    vid = {}; nxt = n
    for c in clusters:
        if bin(c).count('1') == 1:
            vid[c] = c.bit_length() - 1
        else:
            vid[c] = nxt; nxt += 1
    root = nxt; nxt += 1
    adj = {}
    def link(a, b):
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    link(0, root)
    for c in clusters:
        par = None
        for d in clusters:
            if d != c and (c & d) == c and (par is None or bin(d).count('1') < bin(par).count('1')):
                par = d
        link(vid[c], vid[par] if par is not None else root)
    return adj


def span(adj, A, n):
    """Minimal subtree containing leaf set A: prune repeatedly degree<=1 vertices not in A."""
    leaves = {i for i in range(n) if A >> i & 1}
    alive = set(adj)
    deg = {v: len(adj[v]) for v in adj}
    stack = [v for v in alive if deg[v] <= 1 and v not in leaves]
    while stack:
        v = stack.pop()
        if v not in alive: continue
        alive.discard(v)
        for w in adj[v]:
            if w in alive:
                deg[w] -= 1
                if deg[w] <= 1 and w not in leaves: stack.append(w)
    if len(leaves) == 1:
        return leaves
    return alive


def convex_graph(chi, adj, n):
    sp = [span(adj, A, n) for A in chi]
    for i in range(len(sp)):
        for j in range(i + 1, len(sp)):
            if sp[i] & sp[j]: return False
    return True


# ---------------------------------------------------------------- shapes
def canon(splits, n):
    """canonical string of the unlabelled tree (AHU encoding rooted at the centre(s))."""
    adj = graph_from_splits(splits, n)
    # suppress the degree-2 root vertex introduced by graph_from_splits
    adj = {v: set(w) for v, w in adj.items()}
    for v in list(adj):
        if len(adj[v]) == 2 and v >= n:
            a, b = adj[v]
            adj[a].discard(v); adj[b].discard(v); adj[a].add(b); adj[b].add(a); del adj[v]
    # centres
    deg = {v: len(adj[v]) for v in adj}; layer = [v for v in adj if deg[v] <= 1]; rem = len(adj)
    alive = set(adj)
    while rem > 2:
        nl = []
        for v in layer:
            alive.discard(v); rem -= 1
            for w in adj[v]:
                if w in alive:
                    deg[w] -= 1
                    if deg[w] == 1: nl.append(w)
        layer = nl
    def enc(v, p):
        return '(' + ''.join(sorted(enc(w, v) for w in adj[v] if w != p)) + ')'
    return min(enc(c, None) for c in alive)


def shape_reps(btrees, n):
    reps = {}
    for t in btrees:
        c = canon(t, n)
        if c not in reps: reps[c] = t
    return list(reps.values())


# ---------------------------------------------------------------- tests
def selftest(n, trees):
    bad = 0; cnt = 0
    for t in trees:
        adj = graph_from_splits(t, n)
        for chi in set_partitions(list(range(n)), 3):
            cnt += 1
            if convex_graph(chi, adj, n) != convex_on_splits(chi, t, n): bad += 1
    return cnt, bad


def run(n, r, m, forest, trees, tidx, shapes, log, max_combos=3_000_000):
    """For each shape T: enumerate all convex <=r-state characters; all m-subsets (with repetition irrelevant:
    sets); decide definability by definition; test F4 (binary-uniqueness equiv), F3, F2, matching reduction."""
    full = (1 << n) - 1
    nb = np.array([len(t) == n - 3 for t in trees])
    stats = dict(shapes=0, combos=0, defining=0, f4_mismatch=0, f3_viol=0, f2_viol=0, f2_checked=0,
                 red_mismatch=0, distmax_viol=0, chars=0)
    out = []
    for T in shapes:
        ti = tidx[T]
        E0 = sorted(T)
        chars = [chi for chi in set_partitions(list(range(n)), r) if convex_on_splits(chi, T, n)]
        stats['chars'] += len(chars)
        masks = [forest.convex_mask(chi) for chi in chars]
        assert all(mk[ti] for mk in masks)
        # distinguished internal edges of chi: chi not convex on T/e
        dist = []
        for chi in chars:
            d = frozenset(e for e in E0 if not convex_on_splits(chi, T - {e}, n))
            dist.append(d)
            if len(d) > len(chi) - 1: stats['distmax_viol'] += 1
        packed = [np.packbits(mk) for mk in masks]
        packed_nb = [np.packbits(mk & nb) for mk in masks]
        target = np.packbits(np.arange(len(trees)) == ti)
        idx = list(range(len(chars)))
        ncomb = 1
        for k in range(m): ncomb = ncomb * (len(chars) - k) // (k + 1)
        if ncomb > max_combos:
            log(f"  n={n} r={r} m={m}: shape skipped ({ncomb} combos)"); continue
        stats['shapes'] += 1
        any_def = False; any_def_matching = False
        tight = (m * (r - 1) == n - 3)
        for C in itertools.combinations(idx, m):
            stats['combos'] += 1
            acc = packed[C[0]].copy()
            accb = packed_nb[C[0]].copy()
            for c in C[1:]:
                acc &= packed[c]; accb &= packed_nb[c]
            defines = np.array_equal(acc, target)
            bin_unique = np.array_equal(accb, target)
            if defines != bin_unique: stats['f4_mismatch'] += 1
            # matching-partition form (internal-edge matchings of size r-1 partitioning E0) - via F1 chi_B
            if defines:
                stats['defining'] += 1; any_def = True
                cover = frozenset().union(*[dist[c] for c in C])
                if cover != frozenset(E0): stats['f3_viol'] += 1
                if tight:
                    ds = [dist[c] for c in C]
                    ok = sum(len(d) for d in ds) == n - 3 and all(len(d) == r - 1 for d in ds)
                    for d in ds:
                        for e, f in itertools.combinations(d, 2):
                            if share_vertex(e, f, T, n): ok = False
                    if not ok: stats['f3_viol'] += 1
                # F2: merging a singleton class into another class, if convex, keeps definability
                for pos, c in enumerate(C):
                    chi = chars[c]
                    for x in chi:
                        if bin(x).count('1') != 1: continue
                        merged_any = False
                        for y in chi:
                            if y == x: continue
                            chi2 = [z for z in chi if z not in (x, y)] + [x | y]
                            if not convex_on_splits(chi2, T, n): continue
                            merged_any = True
                            stats['f2_checked'] += 1
                            mk = forest.convex_mask(chi2)
                            for c2 in C:
                                if c2 != c: mk = mk & masks[c2]
                            if not (mk.sum() == 1 and mk[ti]): stats['f2_viol'] += 1
                        if not merged_any and len(chi) > 1: stats['f2_viol'] += 1
        # matching-reduction search: does a set of chi_B (B internal matchings partitioning E0) define T?
        if tight:
            any_def_matching = matching_search(T, n, r, m, forest, ti)
            if any_def_matching != any_def: stats['red_mismatch'] += 1
        out.append((T, any_def))
    return stats, out


def share_vertex(e, f, T, n):
    """splits e,f (internal) are adjacent edges iff no third split lies strictly 'between' them."""
    full = (1 << n) - 1
    # orient: choose sides X1 of e and Y1 of f with X1 & Y1 == 0 (compatible); adjacent iff no split g separates
    # them, i.e. no g with a side containing e's side and contained in complement of f's side, properly.
    for a in (e, full ^ e):
        for b in (f, full ^ f):
            if a & b == 0:
                # path from edge e to edge f: g strictly between iff a < gside < full^b (proper containment)
                for g in T:
                    if g in (e, f): continue
                    for gs in (g, full ^ g):
                        if (gs & a) == a and gs != a and (gs & b) == 0 and gs != (full ^ b):
                            return False
                return True
    raise AssertionError


def chi_B(T, B, n):
    """leaf sets of components of T - B, computed from splits: leaves x,y same component iff no split in B
    separates them."""
    cls = []
    for x in range(n):
        for c in cls:
            y = (c & -c).bit_length() - 1
            if not any(((s >> x) & 1) != ((s >> y) & 1) for s in B):
                c2 = c | (1 << x); cls[cls.index(c)] = c2; break
        else:
            cls.append(1 << x)
    return cls


def matching_search(T, n, r, m, forest, ti):
    E0 = sorted(T)
    k = r - 1
    match = [B for B in itertools.combinations(E0, k)
             if all(not share_vertex(e, f, T, n) for e, f in itertools.combinations(B, 2))]
    def parts(rem, start):
        if not rem: yield []; return
        first = min(rem)
        for B in match:
            if first in B and set(B) <= rem:
                for p in parts(rem - set(B), 0):
                    yield [B] + p
    for P in parts(set(E0), 0):
        mk = np.ones(len(forest.S), dtype=bool)
        for B in P:
            mk &= forest.convex_mask(chi_B(T, B, n))
        if mk.sum() == 1 and mk[ti]: return True
    return False


def main():
    t0 = time.time()
    lines = []
    def log(s):
        print(s, flush=True); lines.append(s)
    cases = [(5, 2, 2), (6, 2, 3), (7, 2, 4), (5, 3, 1), (6, 4, 1), (7, 3, 2), (6, 3, 2), (6, 3, 1), (7, 4, 2),
             (7, 3, 1), (8, 2, 5), (8, 3, 2), (8, 4, 2), (8, 6, 1), (8, 3, 3)]
    by_n = {}
    for n in sorted({c[0] for c in cases}):
        bt = binary_trees(n); at = all_trees(n, bt)
        tidx = {t: i for i, t in enumerate(at)}
        shapes = shape_reps(bt, n)
        log(f"n={n}: binary trees {len(bt)}, all phylogenetic trees {len(at)}, binary shapes {len(shapes)}")
        by_n[n] = (bt, at, tidx, shapes, Forest(n, at))
    # selftest of split-convexity vs explicit graph spans (all trees n=6, <=3-state partitions)
    for n in (5, 6):
        cnt, bad = selftest(n, by_n[n][1])
        log(f"selftest n={n}: split-criterion vs graph-span convexity on {cnt} (tree,chi) pairs, mismatches={bad}")
    for (n, r, m) in cases:
        bt, at, tidx, shapes, forest = by_n[n]
        st, out = run(n, r, m, forest, at, tidx, shapes, log)
        defin = sum(1 for _, d in out if d)
        log(f"(n={n}, r={r}, m={m}, tight={m*(r-1)==n-3}): {st}; shapes definable {defin}/{len(out)}  [{time.time()-t0:.0f}s]")
    with open(__file__.replace('brute.py', 'brute_output.txt'), 'w') as f:
        f.write("\n".join(lines) + "\n")


if __name__ == '__main__':
    main()
