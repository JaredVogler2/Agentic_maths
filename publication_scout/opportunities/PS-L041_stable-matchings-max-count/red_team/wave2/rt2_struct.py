"""PS-L041 red team wave 2. Independent of discovery code (helix_explicit.py, smp.py, rp.c not read).
(1) Rebuild S_k from the prose description in F06 FINDING.md; compare with instance files.
(2) Second counter: Gale-Shapley man-optimal + rotation elimination, BFS of the lattice (hash set),
    each reached matching re-tested by the O(n^2) definition.
(3) Rotation poset from definitions: rotations are the distinct (pairs-before, pairs-after) moves seen along
    lattice covers; a rotation is 'eliminated' in M iff every man in it is matched at or below his new partner;
    precedence rho<=sigma iff every stable matching eliminating sigma eliminates rho. Compare to H(2k^2;k,k+1)
    (t covers t-k, t-k-1) via the explicit label 'order of formation' and via ideal-set equality.
(4) Ideal count of H by transfer over 0/1 strings with x_t <= x_{t-k}, x_t <= x_{t-k-1}.
"""
import sys, os
from collections import deque
F = os.path.join(os.path.dirname(__file__), '../../findings/F06_helix-family-odd-orders')

def read_inst(path):
    rows = [list(map(int, l.split())) for l in open(path) if l.strip() and not l.startswith('#')]
    n = rows[0][0]; A = [[x-1 for x in r] for r in rows[1:n+1]]; B = [[x-1 for x in r] for r in rows[n+1:2*n+1]]
    assert len(rows) == 2*n+1
    for r in A+B: assert sorted(r) == list(range(n))
    return n, A, B

def build(k):
    n = 2*k+1; R = 2*k*k
    nxt = 0
    def initial():
        nonlocal nxt; c = (nxt, nxt); nxt += 1; return c
    out0 = {}; out1 = {}
    partners_m = [[i] for i in range(n)]; partners_w = [[i] for i in range(n)]
    formed = {(i, i) for i in range(n)}
    for t in range(R):
        X = out0[t-k] if t-k >= 0 else initial()
        Y = out1[t-k-1] if t-k-1 >= 0 else initial()
        (a, w), (b, w2) = X, Y
        assert a != b and w != w2
        n0, n1 = (a, w2), (b, w)
        for c in (n0, n1):
            assert c not in formed, ('repeat', k, t, c); formed.add(c)
        out0[t] = n0; out1[t] = n1
        partners_m[a].append(w2); partners_m[b].append(w)
        partners_w[w2].append(a); partners_w[w].append(b)
    assert nxt == n, (k, nxt)
    A = [p + [w for w in range(n) if w not in p] for p in partners_m]
    B = [list(reversed(p)) + [m for m in range(n) if m not in p] for p in partners_w]
    for r in A+B: assert sorted(r) == list(range(n))
    return n, A, B

def ranks(P):
    n = len(P); r = [[0]*n for _ in range(n)]
    for i, p in enumerate(P):
        for q, x in enumerate(p): r[i][x] = q
    return r

def stable(M, ar, br):  # M[m] = w
    n = len(M); W = [0]*n
    for m, w in enumerate(M): W[w] = m
    for m in range(n):
        for w in range(n):
            if w != M[m] and ar[m][w] < ar[m][M[m]] and br[w][m] < br[w][W[w]]: return False
    return True

def gale_shapley(A, br):
    n = len(A); nxtp = [0]*n; W = [-1]*n; free = list(range(n))
    while free:
        m = free.pop(); w = A[m][nxtp[m]]; nxtp[m] += 1
        if W[w] < 0: W[w] = m
        elif br[w][m] < br[w][W[w]]: free.append(W[w]); W[w] = m
        else: free.append(m)
    M = [0]*n
    for w, m in enumerate(W): M[m] = w
    return tuple(M)

def exposed_rotations(M, A, ar, br):
    n = len(M); W = [0]*n
    for m, w in enumerate(M): W[w] = m
    s = [None]*n
    for m in range(n):
        for q in range(ar[m][M[m]]+1, n):
            w = A[m][q]
            if br[w][m] < br[w][W[w]]: s[m] = w; break
    nx = [W[s[m]] if s[m] is not None else None for m in range(n)]
    rots = []; seen = set()
    for m0 in range(n):
        # follow chain; detect cycles
        path = []; pos = {}; m = m0; ok = True
        while m is not None and m not in pos:
            if m in seen: ok = False; break
            pos[m] = len(path); path.append(m); m = nx[m]
        for x in path: seen.add(x)
        if m is not None and ok and m in pos:
            cyc = path[pos[m]:]
            rots.append(tuple((x, M[x], s[x]) for x in cyc))
    return rots

def eliminate(M, rot):
    M = list(M)
    for (m, w, w2) in rot: M[m] = w2
    return tuple(M)

def lattice(n, A, B):
    ar, br = ranks(A), ranks(B)
    M0 = gale_shapley(A, br)
    seen = {M0}; dq = deque([M0]); rotset = set()
    while dq:
        M = dq.popleft()
        assert stable(M, ar, br)
        for rot in exposed_rotations(M, A, ar, br):
            rotset.add(frozenset(rot))
            M2 = eliminate(M, rot)
            if M2 not in seen: seen.add(M2); dq.append(M2)
    return seen, [tuple(sorted(r)) for r in rotset], ar, br

def ideal_count_H(R, k):
    # count 0/1 strings x_0..x_{R-1} with x_t <= x_{t-k} and x_t <= x_{t-k-1} (when indices >= 0)
    from collections import Counter
    st = Counter({(): 1})
    for t in range(R):
        new = Counter()
        for hist, c in st.items():
            for x in (0, 1):
                if x == 1:
                    if t-k >= 0 and hist[-k] == 0: continue
                    if t-k-1 >= 0 and hist[-k-1] == 0: continue
                h = (hist + (x,))[-(k+1):]
                new[h] += c
        st = new
    return sum(st.values())

if __name__ == '__main__':
    kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for k in range(1, 10):
        n, A, B = build(k)
        n2, A2, B2 = read_inst(os.path.join(F, f'instance_helix_n{n}.txt'))
        same = (A == A2 and B == B2); sameswap = (A == B2 and B == A2)
        print(f'k={k} n={n}: rebuilt-from-prose == file: {same} (role-swapped: {sameswap}); H ideals = {ideal_count_H(2*k*k, k)}', flush=True)
    for k in range(10, 41): build(k)
    print('no repeated couple and exactly n initial couples used for k=1..40 (own builder)')
    for k in range(int(sys.argv[2]) if len(sys.argv)>2 else 1, kmax+1):
        n, A, B = read_inst(os.path.join(F, f'instance_helix_n{2*k+1}.txt'))
        S, rots, ar, br = lattice(n, A, B)
        R = 2*k*k
        # eliminated set per matching
        def elim(M, rot):
            return all(ar[m][M[m]] >= ar[m][w2] for (m, w, w2) in rot)
        ideals = set()
        for M in S:
            ideals.add(frozenset(i for i, r in enumerate(rots) if elim(M, r)))
        # precedence from ideals
        nr = len(rots)
        below = [set(range(nr)) for _ in range(nr)]
        for I in ideals:
            for s in I: below[s] &= I
        # sizes
        sizes = sorted(set(len(r) for r in rots))
        # find a linear extension labelling and compare with H: try to match via topological "level" structure
        # Explicit iso test: H's ideal family must equal ours under some bijection; we test the canonical labelling
        # obtained by sorting rotations by (|strict down-set|, min man) is unnecessary: instead test structural
        # invariants + exhaustive iso by backtracking on covers.
        strict = [below[s] - {s} for s in range(nr)]
        covers = [set(x for x in strict[s] if not any(x in strict[y] for y in strict[s])) for s in range(nr)]
        Hcov = [set(x for x in (t-k, t-k-1) if x >= 0) for t in range(R)]
        # backtracking isomorphism: map H element t (in order) to rotation; H covers of t already mapped
        order = list(range(R)); mp = {}; used = set()
        Hup = [set() for _ in range(R)]
        for t in range(R):
            for x in Hcov[t]: Hup[x].add(t)
        rcov_up = [set() for _ in range(nr)]
        for s in range(nr):
            for x in covers[s]: rcov_up[x].add(s)
        def bt(t):
            if t == R: return True
            for s in range(nr):
                if s in used: continue
                if len(covers[s]) != len(Hcov[t]): continue
                if {mp[x] for x in Hcov[t]} != covers[s]: continue
                mp[t] = s; used.add(s)
                if bt(t+1): return True
                del mp[t]; used.discard(s)
            return False
        iso = (nr == R) and bt(0)
        # verify: mapped up-covers consistent too
        if iso:
            iso = all({mp[y] for y in Hup[t]} == rcov_up[mp[t]] for t in range(R))
        print(f'n={n}: lattice BFS count={len(S)} (all re-tested stable), distinct ideals={len(ideals)}, '
              f'rotations={nr} (2k^2={R}), rotation sizes={sizes}, poset == H(2k^2;k,k+1): {iso}', flush=True)
