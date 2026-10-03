#!/usr/bin/env python3
"""Ideal counts of 'helix' posets H(R; a, b): elements 0..R-1, t covers t-a and t-b (when >= 0), a < b.
Ideals counted by a transfer DP over t with state = membership of the last b elements (an ideal restricted to the
window), which is exact because every relation spans at most b steps."""
import sys
from functools import lru_cache

def count_helix(R, a, b):
    # state: tuple of membership bits for t-b..t-1 (as int, bit i = element t-b+i)
    cur = {0: 1}  # before start: pretend the elements t<0 are 'present' handled by mask
    # implement directly: process t = 0..R-1, state bits for last b elements; elements <0 treated present
    full = (1 << b) - 1
    cur = {full: 1}
    for t in range(R):
        nxt = {}
        for s, c in cur.items():
            # bit (b - a) is element t-a, bit 0 is element t-b
            ok = ((s >> (b - a)) & 1) and (s & 1)
            # exclude t
            s0 = (s >> 1)
            nxt[s0] = nxt.get(s0, 0) + c
            if ok:
                s1 = s0 | (1 << (b - 1))
                nxt[s1] = nxt.get(s1, 0) + c
        cur = nxt
    return sum(cur.values())

def brute(R, a, b):
    def rec(t, I):
        if t == R: return 1
        c = rec(t + 1, I)
        if (t - a < 0 or (t - a) in I) and (t - b < 0 or (t - b) in I): c += rec(t + 1, I | {t})
        return c
    return rec(0, frozenset())

if __name__ == "__main__":
    nchk = 0
    for R in range(1, 13):
        for a in range(1, 4):
            for b in range(a + 1, 6):
                assert count_helix(R, a, b) == brute(R, a, b); nchk += 1
    print(f"helix DP vs brute: {nchk} cases agree")
    targets = {7: (18, 81), 9: (32, 365), 11: (50, 1690), 13: (71, 7123)}
    for k in range(2, 8):
        n = 2 * k + 1
        for R in (2 * k * k, 2 * k * k - 1, 2 * k * k + 1, k * (2 * k + 1) - 1):
            row = []
            for a in range(1, 2 * k + 2):
                for b in range(a + 1, 2 * k + 3):
                    row.append((count_helix(R, a, b), a, b))
            row.sort(reverse=True)
            print(f"n={n} R={R}: best helix counts", row[:4])
