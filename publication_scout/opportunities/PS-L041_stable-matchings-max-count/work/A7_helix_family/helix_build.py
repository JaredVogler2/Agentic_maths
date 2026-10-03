#!/usr/bin/env python3
"""Construct an order-n = 2k+1 stable marriage instance whose rotation poset is meant to be the helix
H(2k^2; k, k+1) (rotation t covers t-k and t-k-1), by a 'swap schedule':
  * M0 = identity (man i - woman i), the n initial couples are queued in index order;
  * rotation t (t = 0..R-1) takes couple X (created by rotation t-k, or the next initial couple if t-k < 0) and
    couple Y (created by rotation t-k-1, or initial), swaps partners: (a,w),(b,w') -> (a,w'),(b,w);
  * of the two new couples, one is consumed by rotation t+k and the other by t+k+1 (binary choice c_t);
  * constraint: no couple (man, woman) is ever formed twice.
Preference lists: man = his partners in order of formation, then the remaining women (index order); woman = her
partners in reverse order, then the remaining men (index order).  The resulting instance is then COUNTED (rp.c poset
counter and the definition-level verification/smp.py lattice counter) -- the construction itself proves nothing.
Usage: helix_build.py k [outfile]"""
import os, sys
sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "verification"))
import smp

def schedule(k, R=None):
    n = 2 * k + 1
    if R is None: R = 2 * k * k
    init = [(i, i) for i in range(n)]
    nexti = [0]
    out = {}      # (t, slot) -> couple, slot 0 consumed by t+k, slot 1 by t+k+1
    seen = set(init)
    rots = [None] * R
    def take(s, which):  # couple created by rotation s for the consumer which = 0 (t = s+k) or 1 (t = s+k+1)
        return out[(s, which)]
    def rec(t):
        if t == R: return True
        # X from t-k (its slot 0), Y from t-k-1 (its slot 1)
        used_init = 0
        if t - k >= 0: X = out[(t - k, 0)]
        else: X = init[nexti[0] + used_init]; used_init += 1
        if t - k - 1 >= 0: Y = out[(t - k - 1, 1)]
        else: Y = init[nexti[0] + used_init]; used_init += 1
        (a, w), (b, w2) = X, Y
        if a == b or w == w2: return False
        n1, n2 = (a, w2), (b, w)
        if n1 in seen or n2 in seen: return False
        seen.add(n1); seen.add(n2); nexti[0] += used_init
        for c in ((n1, n2), (n2, n1)):
            out[(t, 0)], out[(t, 1)] = c
            rots[t] = (X, Y, c)
            if rec(t + 1): return True
        seen.discard(n1); seen.discard(n2); nexti[0] -= used_init
        del out[(t, 0)], out[(t, 1)]
        return False
    if not rec(0): return None
    return rots

def build_instance(k, rots):
    n = 2 * k + 1
    mseq = [[i] for i in range(n)]; wseq = [[i] for i in range(n)]
    for (X, Y, c) in rots:
        for (m, w) in c:
            mseq[m].append(w); wseq[w].append(m)
    for s in mseq + wseq: assert len(set(s)) == len(s)
    MP = [s + [w for w in range(n) if w not in s] for s in mseq]
    WP = [s[::-1] + [m for m in range(n) if m not in s] for s in wseq]
    smp.validate(MP, WP)
    return MP, WP

if __name__ == "__main__":
    k = int(sys.argv[1])
    rots = schedule(k)
    if rots is None:
        print(f"k={k}: no swap schedule found"); sys.exit(1)
    MP, WP = build_instance(k, rots)
    fn = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f"helix_n{2*k+1}.txt")
    smp.write_instance(fn, MP, WP, f"PS-L041 A7 helix swap-schedule construction, k={k}, n={2*k+1}, target poset H({2*k*k};{k},{k+1})")
    print(f"k={k} n={2*k+1}: wrote {fn}")
