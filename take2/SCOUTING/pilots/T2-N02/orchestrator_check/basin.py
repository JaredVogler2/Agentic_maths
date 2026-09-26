"""Orchestrator's independent Bulgarian-solitaire basin counter (written from the definition).
B(lam) = sorted parts {l-1 : l in lam, l > 1} + [len(lam)].
Preimages of mu: for each distinct part value c of mu with c >= len(mu)-1, remove one copy of c,
add 1 to every remaining part, and append (c - (len(mu)-1)) parts equal to 1."""
import sys
from math import comb
def B(lam):
    return tuple(sorted([l - 1 for l in lam if l > 1] + [len(lam)], reverse=True))
def preimages(mu):
    out = []; t = len(mu) - 1
    for c in set(mu):
        if c >= t:
            rest = list(mu); rest.remove(c)
            lam = tuple(sorted([x + 1 for x in rest] + [1] * (c - t), reverse=True))
            out.append(lam)
    return out
def cycle_element(word):
    """word: string over {B,W}, B = extra 1 on top of the staircase (m-1, ..., 0)."""
    m = len(word)
    parts = [m - 1 - i + (1 if ch == 'B' else 0) for i, ch in enumerate(word)]
    return tuple(sorted([p for p in parts if p > 0], reverse=True))
def basin_size(word):
    start = cycle_element(word)
    cyc = [start]; x = B(start)
    while x != start:
        cyc.append(x); x = B(x)
        if len(cyc) > 10**6: raise RuntimeError('not a cycle element')
    cycset = set(cyc)
    count = len(cyc); stack = []
    for c in cyc:
        for p in preimages(c):
            if p not in cycset: stack.append(p)
    while stack:
        x = stack.pop(); count += 1
        stack.extend(preimages(x))   # trees hanging off the cycle: no repeats possible (B is a function)
    return count, len(cyc), sum(start)
for w in sys.argv[1:]:
    for k in (1, 2, 3):
        size, clen, n = basin_size(w * k)
        print(f'P={w} k={k} n={n} cycle_len={clen} |O|={size}')
