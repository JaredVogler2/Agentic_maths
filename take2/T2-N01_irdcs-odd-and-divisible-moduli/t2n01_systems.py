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


def dfs_goal(K, qmax, B, goal="DIV4", nosingle=False, bases=True):
    """Depth-first search with pruning for systems containing a goal family F_0 (DIV4: q_0 in {4, 8, ...};
    ODD: q_0 odd).  Families 1..K-1 are assigned one by one; the least fixed point over the assigned rules (unassigned
    families contribute nothing) is a LOWER bound for the final A's, so a conflict found there is final."""
    opts = []
    for qq in range(2, qmax + 1):
        for L in itertools.combinations(range(K), qq - 1):
            opts.append((qq, L, True))
        if nosingle:                       # rule without a single class: q lifted lanes
            for L in itertools.combinations(range(K), qq):
                opts.append((qq, L, False))
    if goal == "DIV4":
        first = [o for o in opts if o[0] % 4 == 0]
    else:
        first = [o for o in opts if o[0] % 2 == 1]
    found = []
    nodes = [0]

    def partial_ok(q, lanes, single, k):
        # families 0..k-1 assigned.  Elements are pairs (integer factor, base label): (q_i, -1) is the single class
        # of family i; (1, i) stands for the (unknown, generic) moduli of family i's finitely many base covers,
        # which must exist whenever a family is used at small lengths.  Lifting by q maps (a, l) -> (q a, l).
        A = [set() for _ in range(K)]
        for i in range(k):
            if bases:
                A[i].add((1, i))
            if q[i] <= B and single[i]:
                A[i].add((q[i], -1))
        changed = True
        while changed:
            changed = False
            for i in range(k):
                for j in lanes[i]:
                    for (a, lbl) in list(A[j]):
                        v = (q[i] * a, lbl)
                        if v[0] <= B and v not in A[i]:
                            A[i].add(v)
                            changed = True
        for i in range(k):
            for j1, j2 in itertools.combinations(lanes[i], 2):
                if A[j1] & A[j2]:
                    return None
        return A

    def rec(q, lanes, single, k):
        nodes[0] += 1
        A = partial_ok(q, lanes, single, k)
        if A is None:
            return
        if k == K:
            ints = [a for (a, lbl) in A[0] if lbl != 0]      # F_0's own base moduli are assumed of the goal type
            ok0 = all(a % 4 == 0 for a in ints) if goal == "DIV4" else all(a % 2 == 1 for a in ints)
            if ok0:
                found.append({"q": list(q), "lanes": [list(l) for l in lanes], "single": list(single)})
            return
        for o in opts:
            rec(q + [o[0]], lanes + [o[1]], single + [o[2]], k + 1)

    for o in first:
        rec([o[0]], [o[1]], [o[2]], 1)
    return nodes[0], found


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "dfs":
    Kmax = int(sys.argv[3])
    ns = "nosingle" in sys.argv[4:]
    nb = "nobase" in sys.argv[4:]
    for K in range(2, Kmax + 1):
        for goal in ("DIV4", "ODD"):
            t0 = __import__("time").time()
            nodes, found = dfs_goal(K, K + 1 if not ns else K, B, goal, nosingle=ns, bases=not nb)
            print(json.dumps({"K": K, "qmax": K + 1 if not ns else K, "B": B, "goal": goal, "nosingle_rules": ns,
                              "base_symbols": not nb,
                              "dfs_nodes": nodes,
                              "conflict_free_systems_with_goal_family": len(found), "examples": found[:3],
                              "secs": round(__import__("time").time() - t0, 1)}), flush=True)
