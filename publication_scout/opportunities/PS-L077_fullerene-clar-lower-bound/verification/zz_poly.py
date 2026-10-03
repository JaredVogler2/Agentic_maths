"""ZZ (Clar covering) polynomial by brute force: c_k = sum over k-sets of pairwise disjoint hexagons H of
#perfect matchings of G - V(H). Perfect matchings counted by simple recursion (lowest vertex first)."""
import itertools, functools, sys
from clar_bruteforce import parse_planar_code, faces_nx
import networkx as nx

def count_pm(adj, verts):
    verts = frozenset(verts)
    @functools.lru_cache(maxsize=None)
    def rec(S):
        if not S: return 1
        u = min(S)
        tot = 0
        for w in adj[u]:
            if w in S:
                tot += rec(S - {u, w})
        return tot
    return rec(verts)

def zz(rot):
    E, faces = faces_nx(rot)
    adj = {u: list(nb) for u, nb in rot.items()}
    n = len(adj)
    hexes = [frozenset(f) for f in faces if len(f) == 6]
    coeffs = []
    for k in range(0, n // 6 + 1):
        ck = 0
        for S in itertools.combinations(range(len(hexes)), k):
            U = frozenset()
            ok = True
            for i in S:
                if U & hexes[i]: ok = False; break
                U |= hexes[i]
            if ok:
                ck += count_pm(adj, frozenset(range(n)) - U)
        if ck == 0 and k > 0: break
        coeffs.append(ck)
    return coeffs
