#!/usr/bin/env python3
"""Check the min-modulus->=4 side result of P05 for every n in [LO, HI].

For 17 <= n <= 216 the certificate is certs/n####.json when the two-lane construction below
does not apply; otherwise the cover is
    Q4(n) = lift_{2,r}(M3(l_r)) ∪ lift_{2,r'}(N3(l_r')),   {r, r'} = {1, 2},
with M3/N3 from src/p05/construct.py (the frozen P05 recursions). Each cover is checked here by
an independent routine (no code shared with src/p05/families.py): exact partition of [1, n],
pairwise distinct moduli, every modulus >= 4, every class with >= 2 points, 1 <= a <= m.

Usage: python3 results/P05/minmod4/check_q4.py LO HI
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from src.p05.construct import Construction, lift, lane_length

C = Construction()

def q4_construct(n):
    l1, l2 = lane_length(n, 2, 1), lane_length(n, 2, 2)
    for (rM, lM), (rN, lN) in (((1, l1), (2, l2)), ((2, l2), (1, l1))):
        if C.in_M3(lM) and C.in_N3(lN):
            return list(lift(C.M3(lM), 2, rM)) + list(lift(C.N3(lN), 2, rN))
    return None

def independent_check(n, classes):
    mods = [m for _, m in classes]
    if len(set(mods)) != len(mods) or min(mods) < 4:
        return False
    hit = bytearray(n + 1)
    for a, m in classes:
        if not (1 <= a <= m) or a + m > n:      # a + m <= n  <=>  >= 2 points in [1, n]
            return False
        for x in range(a, n + 1, m):
            if hit[x]:
                return False
            hit[x] = 1
    return all(hit[1:])

lo, hi = int(sys.argv[1]), int(sys.argv[2])
src = {"construction": 0, "certificate": 0}
for n in range(lo, hi + 1):
    cov = q4_construct(n)
    if cov is not None:
        src["construction"] += 1
    else:
        cov = json.loads((HERE / "certs" / f"n{n:04d}.json").read_text())["classes"]
        src["certificate"] += 1
    assert independent_check(n, [tuple(c) for c in cov]), n
print(f"OK: every n in [{lo}, {hi}] has an IRDCS with minimum modulus >= 4 ({src})")
