"""Independent verifier for PS-L065 (shares no code with work/).

From the definitions (S3 Sec. 2):
  * chi convex on T  <=>  minimal subtrees T(A), A in chi, pairwise vertex-disjoint;
  * C defines T      <=>  C convex on T and T is the only phylogenetic X-tree on which C is convex.
Method: enumerate ALL binary phylogenetic X-trees on which C is convex by stepwise leaf insertion, pruning with
convexity of C restricted to the inserted leaves (convexity is inherited by restrictions).  C defines a binary T iff
this enumeration returns exactly one tree, equal to T, AND no non-binary tree carries C convexly; the latter holds
iff every internal edge of T is distinguished by C (contracting an undistinguished edge keeps C convex; conversely
any non-binary T' with C convex refines to a binary tree with C convex, which must be T, so T' is a contraction of T
along some edge set, and contracting a distinguished edge destroys convexity). Distinguishedness is computed from the
definition (S3 Sec. 2: exist A != B in chi with u in T(A), v not in T(A), v in T(B), u not in T(B)).

Non-definability of a tree T by m r-state characters: every convex character on T with <= r states equals the
partition of leaves into components of T - F for some edge set F, |F| <= r-1 (enumerated here over ALL edges,
pendant included); a defining set needs every internal edge distinguished (necessary condition, S3 Theorem 5(i));
we enumerate all m-sets of such characters whose distinguished sets cover the internal edges and count the binary
trees each yields.

usage: python3 verify_independent.py <newick-free shape spec via canonical string> r m
       (the canonical-string tree is rebuilt here by an independent parser)
"""
import sys, itertools, json, time


# ---------- tree from canonical bracket string, e.g. "((()())())|(...)" or "(...)" -------------------
def parse(s):
    """'()' is a leaf; '(XY)' internal with children; 'A|B' joins two rooted halves by an edge."""
    adj = {}
    cnt = [0]
    leaves = []
    def new():
        v = cnt[0]; cnt[0] += 1; adj[v] = []; return v
    def rec(i):
        assert s[i] == '('
        v = new(); i += 1; kids = []
        while s[i] == '(':
            c, i = rec(i); kids.append(c)
        assert s[i] == ')'
        for c in kids:
            adj[v].append(c); adj[c].append(v)
        if not kids: leaves.append(v)
        return v, i + 1
    halves = s.split('|')
    roots = []
    off = 0
    for h in halves:
        v, j = rec(off)
        assert j == off + len(h)
        roots.append(v); off = j + 1
    if len(roots) == 2:
        adj[roots[0]].append(roots[1]); adj[roots[1]].append(roots[0])
    return adj, leaves


def relabel(adj, leaves):
    n = len(leaves)
    ids = {v: i for i, v in enumerate(leaves)}
    k = n
    for v in sorted(adj):
        if v not in ids: ids[v] = k; k += 1
    return {ids[v]: [ids[w] for w in adj[v]] for v in adj}, n


# ---------- basic tree functions ------------------------------------------------------------------
def path(adj, a, b):
    prev = {a: None}; q = [a]
    for x in q:
        if x == b: break
        for y in adj[x]:
            if y not in prev:
                prev[y] = x; q.append(y)
    p = [b]
    while p[-1] != a: p.append(prev[p[-1]])
    return p


def span(adj, S):
    S = list(S)
    out = {S[0]}
    for x in S[1:]:
        out |= set(path(adj, S[0], x))
    return out


def convex(adj, chi):
    seen = set()
    for A in chi:
        sp = span(adj, A)
        if seen & sp: return False
        seen |= sp
    return True


def distinguished(adj, chi, u, v):
    sps = [span(adj, A) for A in chi]
    for i, a in enumerate(sps):
        for j, b in enumerate(sps):
            if i != j and u in a and v not in a and v in b and u not in b:
                return True
    return False


def restrict(chi, Y):
    out = [frozenset(A & Y) for A in chi]
    return [A for A in out if A]


# ---------- enumerate all binary trees on X with C convex ---------------------------------------
def all_trees_convex(n, C, cap=10):
    """Return up to `cap` binary phylogenetic trees (as frozenset of splits) on leaves 0..n-1 with all C convex."""
    found = []
    order = list(range(n))
    def rec(adj, k, nxt):
        if len(found) >= cap: return
        if k == n:
            found.append(splits(adj, n)); return
        x = order[k]
        Y = frozenset(order[:k + 1])
        Cr = [restrict(chi, Y) for chi in C]
        for (u, v) in [(a, b) for a in adj for b in adj[a] if a < b]:
            H = {a: list(b) for a, b in adj.items()}
            H[u].remove(v); H[v].remove(u)
            H[nxt] = [u, v, x]; H[u].append(nxt); H[v].append(nxt); H[x] = [nxt]
            if all(convex(H, chi) for chi in Cr):
                rec(H, k + 1, nxt + 1)
    base = {0: [n], 1: [n], 2: [n], n: [0, 1, 2]}
    Y = frozenset(range(3))
    if all(convex(base, restrict(chi, Y)) for chi in C):
        rec(base, 3, n + 1)
    return found


def splits(adj, n):
    out = set()
    for a in adj:
        for b in adj[a]:
            if a < b and a >= n and b >= n:
                # leaves on a's side
                seen = {a, b}; q = [a]; L = []
                for x in q:
                    if x < n: L.append(x)
                    for y in adj[x]:
                        if y not in seen: seen.add(y); q.append(y)
                side = frozenset(L)
                if 0 not in side: side = frozenset(range(n)) - side
                out.add(side)
    return frozenset(out)


def defines(adj, n, C):
    if not all(convex(adj, chi) for chi in C): return False, 'not convex'
    ie = [(a, b) for a in adj for b in adj[a] if a < b and a >= n and b >= n]
    for (u, v) in ie:
        if not any(distinguished(adj, chi, u, v) for chi in C): return False, 'edge not distinguished'
    trees = all_trees_convex(n, C, cap=2)
    if len(trees) == 1 and trees[0] == splits(adj, n): return True, 'unique'
    return False, f'{len(trees)}+ binary trees'


def chars_on_tree(adj, n, r):
    E = [(a, b) for a in adj for b in adj[a] if a < b]
    out = {}
    for k in range(0, r):
        for F in itertools.combinations(E, k):
            Fs = set(F) | {(b, a) for a, b in F}
            comp = {}; c = 0
            for s in adj:
                if s in comp: continue
                comp[s] = c; q = [s]
                for x in q:
                    for y in adj[x]:
                        if y not in comp and (x, y) not in Fs: comp[y] = c; q.append(y)
                c += 1
            cls = {}
            for x in range(n): cls.setdefault(comp[x], set()).add(x)
            chi = frozenset(frozenset(A) for A in cls.values())
            if len(chi) <= r: out[chi] = 1
    return list(out)


def nondefinable(adj, n, r, m):
    """Exhaustive: True if no m r-state characters define T. Returns (bool, #char sets examined)."""
    ie = [(a, b) for a in adj for b in adj[a] if a < b and a >= n and b >= n]
    chars = chars_on_tree(adj, n, r)
    dist = []
    for chi in chars:
        L = [list(A) for A in chi]
        d = frozenset(i for i, (u, v) in enumerate(ie) if distinguished(adj, L, u, v))
        dist.append(d)
    full = frozenset(range(len(ie)))
    by_edge = {j: [i for i in range(len(chars)) if j in dist[i]] for j in full}
    examined = 0
    seen = set()
    def rec(chosen, covered):
        nonlocal examined
        if covered == full:
            key = tuple(sorted(chosen))
            if key in seen: return None
            seen.add(key); examined += 1
            C = [[set(A) for A in chars[i]] for i in key]
            ok, why = defines(adj, n, C)
            return key if ok else None
        if len(chosen) == m: return None
        j = min(full - covered)          # smallest uncovered internal edge must be distinguished by a new character
        for i in by_edge[j]:
            res = rec(chosen + [i], covered | dist[i])
            if res is not None: return res
        return None
    combo = rec([], frozenset())
    if combo is not None: return False, examined, combo
    return True, examined, None


def char_from_cut(adj, n, F):
    Fs = set(map(tuple, F)) | {(b, a) for a, b in map(tuple, F)}
    comp = {}; c = 0
    for s in adj:
        if s in comp: continue
        comp[s] = c; q = [s]
        for x in q:
            for y in adj[x]:
                if y not in comp and (x, y) not in Fs: comp[y] = c; q.append(y)
        c += 1
    cls = {}
    for x in range(n): cls.setdefault(comp[x], set()).add(x)
    return list(cls.values())


def check_certificates(jsonl, pkl, limit, every):
    import pickle, random
    recs = [json.loads(l) for l in open(jsonl)]
    shapes = pickle.load(open(pkl, 'rb'))
    ok_pos = 0; ok_neg = 0; checked = 0
    sel = [x for x in recs if x['status'] == 'DEFINABLE'][::every][:limit]
    for rec in sel:
        n, r, m = rec['n'], rec['r'], rec['m']
        A = shapes[n][rec['shape']]
        adj = {i: list(A[i]) for i in range(len(A))}
        C = [char_from_cut(adj, n, B) for B in rec['blocks']]
        assert len(C) <= m and all(len(chi) <= r for chi in C)
        good, why = defines(adj, n, C)
        checked += 1
        ok_pos += good
        # negative control: drop one character -> below the Semple-Steel bound, must NOT define
        bad, why2 = defines(adj, n, C[1:])
        ok_neg += (not bad)
        if not good: print('FAIL positive', rec['shape'], why)
        if bad: print('FAIL negative control', rec['shape'])
    print(json.dumps(dict(file=jsonl, certificates_checked=checked, defines_confirmed=ok_pos,
                          negative_controls_rejected=ok_neg)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'cert':
        check_certificates(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    if mode == 'nondef':
        canon_str, r, m = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        adj, leaves = parse(canon_str)
        adj, n = relabel(adj, leaves)
        t = time.time()
        res, ex, combo = nondefinable(adj, n, r, m)
        print(json.dumps(dict(canon=canon_str, n=n, r=r, m=m, not_definable=res, covering_char_sets_examined=ex,
                              seconds=round(time.time() - t, 1))))
