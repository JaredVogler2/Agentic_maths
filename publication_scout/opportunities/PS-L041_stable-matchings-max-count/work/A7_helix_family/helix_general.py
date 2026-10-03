#!/usr/bin/env python3
"""Generalised swap schedule: order n, lags a < b with a + b = n (so exactly n initial couples are consumed),
R rotations; rotation t takes the couple created by t-a (slot 0) and by t-b (slot 1). Finds, for each (n, a, b),
the largest R <= n(n-1)/2 for which a schedule exists (DFS with a node limit), builds the instance and records
the abstract helix count H(R; a, b). Counting of the instances is done separately (rp.c + smp.py).
Usage: helix_general.py nmin nmax nodelimit"""
import os, sys
sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "A6_structure"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
from helix import count_helix
import smp

def schedule(n, a, b, R, limit):
    """DFS; returns the deepest prefix (list of rotations) found within the node limit (len = max R reached)."""
    init = [(i, i) for i in range(n)]
    ptr = [0]; out = {}; seen = set(init); rots = [None] * R; nodes = [0]; deepest = [[]]
    def rec(t):
        if t > len(deepest[0]): deepest[0] = list(rots[:t])
        if t == R: return True
        nodes[0] += 1
        if nodes[0] > limit: raise TimeoutError
        used = 0
        if t - a >= 0: X = out[(t - a, 0)]
        else: X = init[ptr[0] + used]; used += 1
        if t - b >= 0: Y = out[(t - b, 1)]
        else: Y = init[ptr[0] + used]; used += 1
        (m1, w1), (m2, w2) = X, Y
        if m1 == m2 or w1 == w2: return False
        n1, n2 = (m1, w2), (m2, w1)
        if n1 in seen or n2 in seen: return False
        seen.add(n1); seen.add(n2); ptr[0] += used
        for c in ((n1, n2), (n2, n1)):
            out[(t, 0)], out[(t, 1)] = c; rots[t] = c
            if rec(t + 1): return True
        seen.discard(n1); seen.discard(n2); ptr[0] -= used
        del out[(t, 0)], out[(t, 1)]
        return False
    try:
        rec(0)
    except TimeoutError:
        pass
    return deepest[0]

def build(n, rots):
    mseq = [[i] for i in range(n)]; wseq = [[i] for i in range(n)]
    for c in rots:
        for (m, w) in c:
            mseq[m].append(w); wseq[w].append(m)
    MP = [s + [w for w in range(n) if w not in s] for s in mseq]
    WP = [s[::-1] + [m for m in range(n) if m not in s] for s in wseq]
    smp.validate(MP, WP)
    return MP, WP

if __name__ == "__main__":
    nmin, nmax, limit = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(os.path.join(HERE, "general"), exist_ok=True)
    for n in range(nmin, nmax + 1):
        for a in range(1, (n + 1) // 2):
            b = n - a
            if a >= b: continue
            rots = schedule(n, a, b, n * (n - 1) // 2, limit)
            R = len(rots)
            if R == 0:
                print(f"n={n} a={a} b={b}: no schedule"); continue
            MP, WP = build(n, rots)
            fn = os.path.join(HERE, "general", f"sched_n{n}_a{a}_b{b}_R{R}.txt")
            smp.write_instance(fn, MP, WP, f"PS-L041 A7 generalised swap schedule n={n} lags ({a},{b}) R={R}; abstract H(R;a,b)={count_helix(R, a, b)}")
            print(f"n={n} a={a} b={b}: max R found {R} (limit {limit} nodes), H(R;a,b)={count_helix(R, a, b)}", flush=True)
