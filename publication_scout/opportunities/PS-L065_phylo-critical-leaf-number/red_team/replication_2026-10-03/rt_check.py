"""Red-team replication of PS-L065 F02 (independent code; does not import work/ or verification/).

Algorithm (different from the discovery agent's closure / SAT / leaf-insertion):
 * Tree T rebuilt from the certificate alone: the union of the 4 blocks must be a spanning tree on the n-2
   internal vertices; each internal vertex gets 3 - deg leaves. Leaf labels are ours.
 * Character chi_B: leaves labelled by the component (of internal tree minus B) of their attachment vertex.
 * Lemma (proved in report): a binary tree T' carries every character convexly iff every nontrivial split
   A|B of T' has, for every character, at most one state meeting both A and B.
   We enumerate ALL such 'admissible' splits of X by backtracking, then count binary trees whose splits are
   all admissible by a clade DP (root at leaf 0). count == 1 and T's splits admissible => unique binary tree.
 * Non-binary trees: for each internal edge e, contract it and test convexity directly from spans
   (must fail), as required by the definition 'T is the only X-tree on which C is convex'.
 * Shapes: own canonical form (centre + AHU); compared with an independent enumeration of all shapes.
"""
import sys, gzip, json, itertools
from collections import defaultdict

def build(rec):
    n = rec['n']; blocks = [[tuple(e) for e in b] for b in rec['blocks']]
    edges = [frozenset(e) for b in blocks for e in b]
    assert len(set(edges)) == len(edges), 'edge repeated across/within blocks'
    verts = sorted(set(v for e in edges for v in e))
    assert len(verts) == n - 2 and len(edges) == n - 3, (len(verts), len(edges))
    adj = defaultdict(set)
    for e in edges:
        a, b = tuple(e); adj[a].add(b); adj[b].add(a)
    # connectivity
    seen = {verts[0]}; st = [verts[0]]
    while st:
        u = st.pop()
        for w in adj[u]:
            if w not in seen: seen.add(w); st.append(w)
    assert len(seen) == n - 2, 'internal edges not connected'
    leafof = []  # leaf -> internal vertex
    for v in verts:
        d = len(adj[v]); assert 1 <= d <= 3
        leafof += [v] * (3 - d)
    assert len(leafof) == n, 'leaf count mismatch'
    # full adjacency with leaves as ('L',i)
    full = {v: set(adj[v]) for v in verts}
    for i, v in enumerate(leafof):
        full[('L', i)] = {v}; full[v].add(('L', i))
    return n, verts, adj, leafof, blocks, full

def characters(n, verts, adj, leafof, blocks):
    chars = []
    for b in blocks:
        cut = set(frozenset(e) for e in b)
        comp = {}; c = 0
        for v in verts:
            if v in comp: continue
            comp[v] = c; st = [v]
            while st:
                u = st.pop()
                for w in adj[u]:
                    if w not in comp and frozenset((u, w)) not in cut:
                        comp[w] = c; st.append(w)
            c += 1
        lab = [comp[leafof[i]] for i in range(n)]
        # relabel to 0..k-1 over leaves present
        m = {}; lab = [m.setdefault(x, len(m)) for x in lab]
        chars.append(lab)
    return chars

def admissible_splits(n, chars):
    """All bipartitions (S side not containing leaf 0, 2<=|S|<=n-2) with <=1 split state per character."""
    k = len(chars)
    nst = [max(c) + 1 for c in chars]
    seen = [[0] * s for s in nst]  # bit0: color0 seen, bit1: color1 seen
    nsplit = [0] * k
    out = []
    order = list(range(n))
    def rec(idx, mask, cnt1):
        if idx == n:
            if 2 <= cnt1 <= n - 2: out.append(mask)
            return
        leaf = order[idx]
        for col in ((0, 1) if idx else (0,)):
            bit = 1 << col
            changed = []
            ok = True
            for j in range(k):
                s = chars[j][leaf]; old = seen[j][s]
                if not old & bit:
                    new = old | bit; seen[j][s] = new
                    inc = (new == 3)
                    if inc: nsplit[j] += 1
                    changed.append((j, s, old, inc))
                    if nsplit[j] >= 2: ok = False
            if ok:
                rec(idx + 1, mask | (col << leaf), cnt1 + col)
            for j, s, old, inc in changed:
                seen[j][s] = old
                if inc: nsplit[j] -= 1
    rec(0, 0, 0)
    return out

def count_trees(n, splits):
    full = ((1 << n) - 1) & ~1
    fam = set(splits) | {1 << i for i in range(1, n)} | {full}
    famlist = sorted(fam, key=lambda x: bin(x).count('1'))
    g = {}
    for C in famlist:
        if C & (C - 1) == 0: g[C] = 1; continue
        tot = 0
        for A in famlist:
            if A & C == A and A != C:
                B = C ^ A
                if B in g and A in g: tot += g[A] * g[B]
        g[C] = tot // 2
    return g[full]

def tree_splits(n, full, leafof):
    """Nontrivial splits of T as masks of the side not containing leaf 0."""
    res = set()
    internal = [v for v in full if not isinstance(v, tuple)]
    for a in internal:
        for b in full[a]:
            if isinstance(b, tuple): continue
            # leaves on b's side when edge a-b removed
            seen = {a, b}; st = [b]; m = 0
            while st:
                u = st.pop()
                if isinstance(u, tuple): m |= 1 << u[1]
                for w in full[u]:
                    if w not in seen: seen.add(w); st.append(w)
            if m & 1: m = ((1 << n) - 1) ^ m
            res.add(m)
    return res

def convex(full, chars, n):
    """Direct definition: spans of states pairwise vertex-disjoint (works for non-binary trees)."""
    for lab in chars:
        used = {}
        for s in set(lab):
            leaves = {('L', i) for i in range(n) if lab[i] == s}
            # span = vertices on paths between members: prune non-member degree-1 vertices repeatedly
            deg = {v: len(full[v]) for v in full}
            alive = set(full)
            st = [v for v in full if deg[v] <= 1 and v not in leaves]
            while st:
                u = st.pop()
                if u not in alive: continue
                alive.discard(u)
                for w in full[u]:
                    if w in alive:
                        deg[w] -= 1
                        if deg[w] <= 1 and w not in leaves: st.append(w)
            if len(leaves) == 1: alive = leaves
            for v in alive:
                if v in used: return False
                used[v] = s
    return True

def contract(full, a, b):
    g = {v: set(full[v]) for v in full}
    for w in g[b]:
        if w != a: g[w].discard(b); g[w].add(a); g[a].add(w)
    g[a].discard(b); del g[b]
    return g

# ---------- shapes ----------
def canon(full):
    vs = list(full)
    # centre of the tree (all vertices incl leaves)
    deg = {v: len(full[v]) for v in vs}; layer = [v for v in vs if deg[v] == 1]; rem = len(vs); alive = set(vs)
    while rem > 2:
        rem -= len(layer); nxt = []
        for u in layer:
            alive.discard(u)
            for w in full[u]:
                if w in alive:
                    deg[w] -= 1
                    if deg[w] == 1: nxt.append(w)
        layer = nxt
    centre = list(alive)
    def enc(v, p):
        return '(' + ''.join(sorted(enc(w, v) for w in full[v] if w != p)) + ')'
    if len(centre) == 1: return enc(centre[0], None)
    a, b = centre
    return '|'.join(sorted([enc(a, b), enc(b, a)]))

def all_shapes(nmax):
    # independent enumeration: insert a leaf on every edge of every shape
    t = {0: {1, 2, 3}, 1: {0}, 2: {0}, 3: {0}}
    cur = {canon(t): t}; out = {3: 1}
    for n in range(4, nmax + 1):
        nxt = {}
        for tr in cur.values():
            for a in tr:
                for b in tr[a]:
                    if a < b:
                        g = {v: set(tr[v]) for v in tr}
                        x = max(g) + 1; y = x + 1
                        g[a].discard(b); g[b].discard(a)
                        g[x] = {a, b, y}; g[a].add(x); g[b].add(x); g[y] = {x}
                        c = canon(g)
                        if c not in nxt: nxt[c] = g
        cur = nxt; out[n] = (len(cur), set(cur))
    return out
