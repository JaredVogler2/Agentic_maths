#!/usr/bin/env python3
"""T2-N01 (session 2): exhaustive search over small "lane-lifting systems" (theory, §7 of RESEARCH_LOG.md).

Model.  A system has K families F_0..F_{K-1}.  Family i has a single-class lifting rule with factor q_i >= 2 and a
list of q_i - 1 DISTINCT lane families L_i (indices; F_i itself allowed): an F_i cover of length n is
{(r0, q_i)} + the lifts by q_i of one F_j cover per lane, j in L_i.  Disjointness of the lifted moduli is guaranteed a
priori by requiring the admissible modulus sets A_j (j in L_i) to be pairwise disjoint, where A is the least fixed point
    A_i = {q_i}  U  union_{j in L_i} q_i * A_j .
(The moduli of the finitely many base covers only ENLARGE the A's, so every conflict found without them is a real
conflict.)  A_i is enumerated up to a bound B; a common element <= B of two lane sets is a genuine conflict; "no conflict
up to B" is only evidence.
Goal families: DIV4 (every element of A_i divisible by 4), ODD (every element odd), DIV3 (every element divisible by 3).

Output: for each K, the number of systems examined, the number that are conflict-free up to B, and every conflict-free
system that contains a goal family.
"""
from __future__ import annotations

import itertools
import json
import sys


def lfp(K, q, lanes, B):
    A = [set([q[i]]) if q[i] <= B else set() for i in range(K)]
    changed = True
    while changed:
        changed = False
        for i in range(K):
            for j in lanes[i]:
                for a in list(A[j]):
                    v = q[i] * a
                    if v <= B and v not in A[i]:
                        A[i].add(v)
                        changed = True
    return A


def conflict_free(K, q, lanes, B):
    A = lfp(K, q, lanes, B)
    for i in range(K):
        for j1, j2 in itertools.combinations(lanes[i], 2):
            if A[j1] & A[j2]:
                return None
    return A


def search(K, qmax, B, goals=("DIV4", "ODD", "DIV3")):
    opts = []
    for qq in range(2, qmax + 1):
        for L in itertools.combinations(range(K), qq - 1):
            opts.append((qq, L))
    n_sys = n_ok = 0
    hits = []
    for choice in itertools.product(opts, repeat=K):
        q = [c[0] for c in choice]
        lanes = [c[1] for c in choice]
        # canonical form up to relabelling is not enforced (cheap enough for K <= 4)
        n_sys += 1
        A = conflict_free(K, q, lanes, B)
        if A is None:
            continue
        n_ok += 1
        for i in range(K):
            tags = []
            if all(a % 4 == 0 for a in A[i]):
                tags.append("DIV4")
            if all(a % 2 == 1 for a in A[i]):
                tags.append("ODD")
            if all(a % 3 == 0 for a in A[i]):
                tags.append("DIV3")
            tags = [t for t in tags if t in goals]
            if tags:
                hits.append({"family": i, "tags": tags, "q": q, "lanes": [list(l) for l in lanes],
                             "A_family_head": sorted(A[i])[:12]})
    return n_sys, n_ok, hits


if __name__ == "__main__":
    B = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    for K in range(1, 5):
        qmax = K + 1
        n_sys, n_ok, hits = search(K, qmax, B)
        kinds = {}
        for h in hits:
            for t in h["tags"]:
                kinds[t] = kinds.get(t, 0) + 1
        print(json.dumps({"K": K, "qmax": qmax, "B": B, "systems": n_sys, "conflict_free": n_ok,
                          "goal_hits_by_tag": kinds}))
        for h in hits:
            if "DIV4" in h["tags"] or "ODD" in h["tags"]:
                print("   ", json.dumps(h))
        ex = [h for h in hits if "DIV3" in h["tags"]][:2]
        for h in ex:
            print("    example DIV3:", json.dumps(h))
