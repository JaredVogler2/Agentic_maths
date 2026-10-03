#!/usr/bin/env python3
"""Deterministic (search-free) description of the helix instances, order n = 2k+1, R = 2k^2 rotations.
Couples are queued on two tracks. Rotation t (0 <= t < R) takes
   X_t = couple put on track 0 by rotation t-k   (initial couple if t-k < 0),
   Y_t = couple put on track 1 by rotation t-k-1 (initial couple if t-k-1 < 0),
initial couples (i, i) being handed out in index order 0, 1, ..., n-1 as they are needed; it swaps the women:
   X_t = (a, w), Y_t = (b, w')  ->  (a, w') on track 0,  (b, w) on track 1.
So the man of X keeps the lag-k track (k such men) and the man of Y the lag-(k+1) track (k+1 men).
Lists: man = his partners in order then the other women by index; woman = her partners in reverse order then the
other men by index. Asserts that no couple is formed twice. Writes explicit_n{n}.txt and compares with the DFS
builder's helix_n{n}.txt when present."""
import os, sys, filecmp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
import smp

def build(k):
    n = 2 * k + 1; R = 2 * k * k
    nxt_init = iter([(i, i) for i in range(n)])
    track0, track1 = {}, {}
    mseq = [[i] for i in range(n)]; wseq = [[i] for i in range(n)]
    seen = {(i, i) for i in range(n)}
    for t in range(R):
        X = track0[t - k] if t - k >= 0 else next(nxt_init)
        Y = track1[t - k - 1] if t - k - 1 >= 0 else next(nxt_init)
        (a, w), (b, w2) = X, Y
        for c in ((a, w2), (b, w)):
            assert c not in seen, ("repeat", k, t, c); seen.add(c)
            mseq[c[0]].append(c[1]); wseq[c[1]].append(c[0])
        track0[t], track1[t] = (a, w2), (b, w)
    MP = [s + [w for w in range(n) if w not in s] for s in mseq]
    WP = [s[::-1] + [m for m in range(n) if m not in s] for s in wseq]
    smp.validate(MP, WP)
    return MP, WP

if __name__ == "__main__":
    kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    for k in range(1, kmax + 1):
        n = 2 * k + 1
        MP, WP = build(k)
        fn = os.path.join(HERE, "explicit", f"explicit_n{n}.txt"); os.makedirs(os.path.dirname(fn), exist_ok=True)
        smp.write_instance(fn, MP, WP, f"PS-L041 A7 helix swap-schedule construction, k={k}, n={n}, target poset H({2*k*k};{k},{k+1})")
        other = os.path.join(HERE, f"helix_n{n}.txt")
        same = filecmp.cmp(fn, other, shallow=False) if os.path.exists(other) else None
        print(f"k={k} n={n}: no repeated couple in {2*k*k} rotations; identical to DFS-built file: {same}")
