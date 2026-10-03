#!/usr/bin/env python3
"""Level-by-level Hasse description of a rotation poset (from rp poset): for each height level, the elements and
which lower elements each covers, with the men of each rotation. Used to compare the 85 with H(18;3,4)."""
import sys
from parse_poset import poset, hasse
for p in sys.argv[1:]:
    n, R, I, rots, pred = poset(p); H = hasse(R, pred)
    h = {}
    for r in range(R): h[r] = 1 + max([h[q] for q in H[r]] or [0])
    L = max(h.values())
    lab = {}
    for j in range(1, L + 1):
        for i, r in enumerate(sorted(x for x in range(R) if h[x] == j)): lab[r] = f"{j}{'abcdefgh'[i]}"
    print(f"== {p}: n={n} R={R} ideals={I} height={L}")
    for j in range(1, L + 1):
        els = sorted(x for x in range(R) if h[x] == j)
        print(f" level {j} ({len(els)}): " + "; ".join(
            f"{lab[r]}[m{'-m'.join(str(x[0]+1) for x in rots[r])}] covers {','.join(lab[q] for q in H[r]) or '-'}" for r in els))
