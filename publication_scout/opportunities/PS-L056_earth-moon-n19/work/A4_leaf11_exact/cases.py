"""Leaf 11: enumerate the possible G[O], O = W u I, up to S5 x S3.

Labels: W = 11..15 (indices 0..4 in O), I = 16..18 (indices 5..7 in O).
G[O] = K8 minus the I-triangle minus a set M of at most 5 further pairs (M among the 10 W-W and 15 W-I pairs).
Output: cases.txt, one line per orbit: |M| orbit_size  pairs-of-M (O-indices).
"""
from itertools import combinations, permutations
import json, hashlib

W = list(range(5)); I = list(range(5, 8))
PAIRS = [p for p in combinations(range(8), 2) if not (p[0] in I and p[1] in I)]
assert len(PAIRS) == 25
idx = {p: k for k, p in enumerate(PAIRS)}
perms = []
for pw in permutations(W):
    for pi in permutations(I):
        pm = list(pw) + list(pi)
        perms.append([idx[tuple(sorted((pm[a], pm[b])))] for a, b in PAIRS])
assert len(perms) == 720

def canon(mask):
    best = None
    for pm in perms:
        m = 0
        for k in range(25):
            if mask >> k & 1:
                m |= 1 << pm[k]
        if best is None or m < best:
            best = m
    return best

orbits = {}
total = 0
for r in range(6):
    for S in combinations(range(25), r):
        mask = sum(1 << k for k in S)
        c = canon(mask)
        orbits[c] = orbits.get(c, 0) + 1
        total += 1
print("labelled M:", total, "orbits:", len(orbits))
with open("cases.txt", "w") as f:
    for c in sorted(orbits, key=lambda m: (bin(m).count("1"), m)):
        M = [PAIRS[k] for k in range(25) if c >> k & 1]
        f.write(json.dumps({"r": len(M), "orbit": orbits[c], "M": M}) + "\n")
assert sum(orbits.values()) == total
print("sha256", hashlib.sha256(open("cases.txt", "rb").read()).hexdigest())
