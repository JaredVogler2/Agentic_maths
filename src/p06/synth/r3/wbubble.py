#!/usr/bin/env python3
"""R3 exploration in the W-frame (see wframe.py): row-wise bubbling (Krattenthaler's kappa read
in the W-frame) applied independently to each row of a Gog object.  Measures how often the
result is a Mo object and whether the map is injective there.  EXPERIMENTAL."""
import sys
from collections import Counter
import wframe as W


def bubble_row(R):
    R = list(R)
    changed = True
    while changed:
        changed = False
        for i in range(len(R) - 1):
            if R[i + 1] >= R[i] + 2:
                R[i], R[i + 1] = R[i + 1] - 1, R[i]
                changed = True
    return tuple(R)


def unbubble_row(R):
    """inverse direction: descents (u, v), u > v  ->  (v, u + 1)"""
    R = list(R)
    changed = True
    while changed:
        changed = False
        for i in range(len(R) - 1):
            if R[i] > R[i + 1]:
                R[i], R[i + 1] = R[i + 1], R[i] + 1
                changed = True
    return tuple(R)


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for n in range(K, N + 1):
        G = list(W.gen_gog_w(n, K))
        Mset = set(W.gen_mo_w(n, K))
        img = Counter()
        good = 0
        for R in G:
            S = tuple(bubble_row(r) for r in R)
            assert all(unbubble_row(r) == r0 for r, r0 in zip(S, R))
            if S in Mset:
                good += 1
                img[S] += 1
        inj = all(v == 1 for v in img.values())
        print(f"k={K} n={n} |Gog|={len(G)} rowwise-bubble lands in Mo: {good} injective: {inj}")
