#!/usr/bin/env python3
"""Ideal counts of abstract 'cylinder' posets C(k, L, shift): elements (i, j), level i = 0..L-1, j in Z_k;
(i, j) covers (i-1, j) and (i-1, j + s_i) with s_i = +1 (shift='same') or alternating +1/-1 ('alt').
Counted by DP over levels (an ideal = a down-closed set; per level, the set present must be contained in the set
allowed by the previous level). Brute recursion for cross-check on small cases."""
import itertools, sys, functools

def count_dp(k, L, mode):
    # state: subset of level i present (bitmask). Level i element j allowed iff (i-1,j) and (i-1,j+s) present.
    # Down-closure also requires: if (i,j) present then its covers are present -- that's exactly 'allowed'.
    full = (1 << k) - 1
    cur = {m: 1 for m in range(1 << k)}  # level 0: any subset
    for i in range(1, L):
        s = 1 if (mode == 'same' or i % 2 == 1) else -1
        nxt = {}
        for m, c in cur.items():
            allowed = 0
            for j in range(k):
                if (m >> j) & 1 and (m >> ((j + s) % k)) & 1:
                    allowed |= 1 << j
            # all subsets of allowed
            sub = allowed
            while True:
                nxt[sub] = nxt.get(sub, 0) + c
                if sub == 0: break
                sub = (sub - 1) & allowed
        cur = nxt
    return sum(cur.values())

def count_brute(k, L, mode):
    els = [(i, j) for i in range(L) for j in range(k)]
    cov = {}
    for i, j in els:
        if i == 0: cov[(i, j)] = []
        else:
            s = 1 if (mode == 'same' or i % 2 == 1) else -1
            cov[(i, j)] = [(i - 1, j), (i - 1, (j + s) % k)]
    def rec(idx, I):
        if idx == len(els): return 1
        e = els[idx]
        c = rec(idx + 1, I)
        if all(x in I for x in cov[e]): c += rec(idx + 1, I | {e})
        return c
    return rec(0, frozenset())

if __name__ == "__main__":
    nchk = 0
    for k in range(2, 5):
        for L in range(1, 5):
            for mode in ('same', 'alt'):
                assert count_dp(k, L, mode) == count_brute(k, L, mode); nchk += 1
    print(f"DP vs brute agree on {nchk} small cylinders")
    for k in range(2, 8):
        print("k", k, "same:", [count_dp(k, L, 'same') for L in range(1, 2 * k + 3)])
        print("k", k, "alt: ", [count_dp(k, L, 'alt') for L in range(1, 2 * k + 3)])
