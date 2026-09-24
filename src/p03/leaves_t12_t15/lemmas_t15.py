"""Brute-force verification of the finite facts about R = DG(7)_m used in the hand proof of the t=15 leaf.

Everything here is recomputed from scratch by plain backtracking enumeration of colourings (no SAT solver, no use of
the perfect-matching description that the hand proof uses), so it is an independent check of that description.

Labels: X = 0..4 (K5), Y = 5..10 (K6), Y1 = first m vertices of Y, Y2 = the rest, p = 11 (~ X u Y1), q = 12 (~ X u Y2).
"""
import itertools, sys

N = 13


def dg7(m):
    X = list(range(5)); Y = list(range(5, 11)); Y1 = Y[:m]; Y2 = Y[m:]; p, q = 11, 12
    E = set()
    for a, b in itertools.combinations(X, 2): E.add((a, b))
    for a, b in itertools.combinations(Y, 2): E.add((a, b))
    for v in X + Y1: E.add((min(v, p), max(v, p)))
    for v in X + Y2: E.add((min(v, q), max(v, q)))
    return E, dict(X=X, Y=Y, Y1=Y1, Y2=Y2, p=p, q=q)


def adjacency(vs, E):
    A = {v: set() for v in vs}
    for a, b in E:
        if a in A and b in A: A[a].add(b); A[b].add(a)
    return A


def partitions(vs, A, k):
    """all partitions of vs into at most k independent sets (each partition once, classes as frozensets)."""
    vs = list(vs); col = {}; classes = []
    def rec(j):
        if j == len(vs):
            yield tuple(frozenset(c) for c in classes); return
        v = vs[j]
        for c in classes:
            if not (A[v] & c):
                c.add(v); yield from rec(j + 1); c.discard(v)
        if len(classes) < k:
            classes.append({v}); yield from rec(j + 1); classes.pop()
    yield from rec(0)


def cliques(vs, A, r):
    return [set(C) for C in itertools.combinations(vs, r) if all(b in A[a] for a, b in itertools.combinations(C, 2))]


def colourable(vs, A, k):
    for _ in partitions(vs, A, k): return True
    return False


def main(m):
    E, P = dg7(m); X, Y, Y1, Y2, p, q = P['X'], P['Y'], P['Y1'], P['Y2'], P['p'], P['q']
    V = list(range(N)); A = adjacency(V, E)
    out = []
    assert len(E) == 41
    assert not cliques(V, A, 7)
    K6 = cliques(V, A, 6); K5 = cliques(V, A, 5)
    K6_expected = [set(Y), set(X) | {p}, set(X) | {q}] + ([set(Y2) | {q}] if m == 1 else [])
    assert sorted(map(sorted, K6)) == sorted(map(sorted, K6_expected)), K6
    # alpha(R) = 2
    assert not any(all(b not in A[a] for a, b in itertools.combinations(T, 2)) for T in itertools.combinations(V, 3))
    # 7-critical: chi = 7 and every edge deletion is 6-colourable
    assert not colourable(V, A, 6)
    for e in E:
        A2 = adjacency(V, E - {e}); assert colourable(V, A2, 6)
    # all 7-colourings of R (partitions); each has exactly one singleton class
    cols7 = list(partitions(V, A, 7))
    assert all(sorted(len(c) for c in P7) == [1, 2, 2, 2, 2, 2, 2] for P7 in cols7)
    out.append(f'm={m}: R has 41 edges, omega 6 (6-cliques {[sorted(c) for c in K6]}), alpha 2, is 7-critical; '
               f'{len(cols7)} 7-colourings (partitions), each with exactly one singleton')
    # per s: 6-colourings of R - s
    AR6, AR5, forced = {}, {}, {}
    for s in V:
        Vs = [v for v in V if v != s]; As = adjacency(Vs, E)
        Ps = list(partitions(Vs, As, 6))
        assert Ps and all(len(c) == 2 for P6 in Ps for c in P6)  # perfect matchings of the complement
        pairs_all = [set(tuple(sorted(c)) for c in P6) for P6 in Ps]
        allowed = set().union(*pairs_all); forced[s] = set.intersection(*pairs_all)
        AR6[s] = [set(C) for C in itertools.combinations(Vs, 6)
                  if not any(tuple(sorted(pr)) in allowed for pr in itertools.combinations(C, 2))]
        AR5[s] = [set(C) for C in itertools.combinations(Vs, 5)
                  if not any(tuple(sorted(pr)) in allowed for pr in itertools.combinations(C, 2))]
    # (F) forced pairs
    for s in V:
        if s in Y: exp = {(p, q)}
        elif (s in X or s == p) and m == 1: exp = {(Y1[0], q)}
        else: exp = set()
        assert forced[s] == exp, (s, forced[s], exp)
    out.append(f'm={m}: (F) forced pairs of 6-colourings of R-s: s in Y -> {{p,q}}; s in X u {{p}} -> '
               + ('{q,y1}' if m == 1 else 'none') + '; s = q -> none   [OK]')
    # (K) for every s and every always-rainbow 6-set C of R - s, {s} u C contains a 6-clique of R
    badK = [(s, sorted(C)) for s in V for C in AR6[s] if not any(K <= C | {s} for K in K6)]
    assert not badK, badK
    nAR6 = sum(len(AR6[s]) for s in V)
    out.append(f'm={m}: (K) all {nAR6} pairs (s, C) with C an always-rainbow 6-set of R-s have a 6-clique in C+s  [OK]')
    # (K') 6-sets that are always-rainbow in R - s for at least two distinct s are exactly the 6-cliques
    cnt = {}
    for s in V:
        for C in AR6[s]: cnt[frozenset(C)] = cnt.get(frozenset(C), 0) + 1
    multi = sorted(sorted(C) for C, k in cnt.items() if k >= 2)
    assert multi == sorted(map(sorted, K6)), multi
    out.append(f'm={m}: (K\') 6-sets always-rainbow for >= 2 values of s = the 6-cliques {multi}  [OK]')
    # (D5) 5-sets that are always-rainbow in R - s for every s outside them are exactly the 5-cliques
    D5 = sorted(sorted(D) for D in itertools.combinations(V, 5)
                if all(set(D) in AR5[s] for s in V if s not in D))
    assert D5 == sorted(map(sorted, K5)), (D5, K5)
    out.append(f'm={m}: (D5) 5-sets always-rainbow in R-s for all 8 outside s = the {len(K5)} 5-cliques  [OK]')
    # (E) every K7-free R + e has all R + e - s 6-colourable
    nonedges = [(a, b) for a, b in itertools.combinations(V, 2) if (a, b) not in E]
    k7, good = [], 0
    for e in nonedges:
        Ae = adjacency(V, E | {e})
        if cliques(V, Ae, 7): k7.append(e); continue
        for s in V:
            Vs = [v for v in V if v != s]
            assert colourable(Vs, adjacency(Vs, E | {e}), 6), (e, s)
        good += 1
    exp_k7 = sorted([(p, q)] + ([(Y1[0], q)] if m == 1 else []))
    assert sorted(k7) == exp_k7, k7
    out.append(f'm={m}: (E) of the {len(nonedges)} non-edges e, exactly {k7} give K7; for the other {good}, '
               f'R+e-s is 6-colourable for every s  [OK]')
    return out, cols7, E, P, K5


if __name__ == '__main__':
    for m in (1, 2, 3):
        out, *_ = main(m)
        print('\n'.join(out), flush=True)
