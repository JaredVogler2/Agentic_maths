#!/usr/bin/env python3
"""R3: candidate explicit involutions for the channel contact symmetry (weakly increasing rows).
Channel: lo <= v <= hi, lo, hi weakly increasing, v weakly increasing.  Candidates generalise Krattenthaler's
kappa (channel [1, i+m]): repeatedly delete the leftmost entry of minimal upper slack, where the current l
entries use the right-aligned bounds hi[N-l..N-1]; output value = lo[j] + slack for the j-th deletion (variant
'lo-left'), or other alignments of lo.  Test: image in the channel, involution, (lower, upper) contacts swapped.
EXPERIMENTAL.
"""
import random
import sys
from collections import Counter


def seqs_weak(lo, hi):
    out = []

    def rec(i, prev, cur):
        if i == len(lo):
            out.append(tuple(cur))
            return
        for v in range(max(lo[i], prev), hi[i] + 1):
            cur.append(v)
            rec(i + 1, v, cur)
            cur.pop()
    rec(0, -10 ** 9, [])
    return out


def ckappa(v, lo, hi, variant):
    N = len(v)
    cur = list(v)
    idx = list(range(N))            # original positions of the remaining entries
    out = []
    while cur:
        l = len(cur)
        if variant.startswith('R'):
            bnd = [hi[N - l + j] for j in range(l)]
            low = [lo[N - l + j] for j in range(l)]
        else:
            bnd = [hi[idx[j]] for j in range(l)]
            low = [lo[idx[j]] for j in range(l)]
        sl = [bnd[j] - cur[j] for j in range(l)]
        m = min(sl)
        j = sl.index(m)
        out.append(m)
        del cur[j]
        del idx[j]
    k = len(out)
    return tuple(lo[i] + out[i] for i in range(k))


def contacts(v, lo, hi):
    return (sum(1 for i, x in enumerate(v) if x == lo[i]), sum(1 for i, x in enumerate(v) if x == hi[i]))


if __name__ == "__main__":
    random.seed(7)
    for variant in ('R', 'S'):
        stats = Counter()
        for trial in range(1500):
            n = random.randint(1, 7)
            lo = sorted(random.randint(1, 5) for _ in range(n))
            hi = sorted(random.randint(1, 9) for _ in range(n))
            hi = [max(a, b) for a, b in zip(lo, hi)]
            hi = [max(hi[:i + 1]) for i in range(n)]
            S = seqs_weak(lo, hi)
            Sset = set(S)
            ok_in = ok_inv = ok_sw = True
            for v in S:
                w = ckappa(v, lo, hi, variant)
                if w not in Sset:
                    ok_in = False
                    break
                if ckappa(w, lo, hi, variant) != v:
                    ok_inv = False
                c1, c2 = contacts(v, lo, hi), contacts(w, lo, hi)
                if (c2[0], c2[1]) != (c1[1], c1[0]):
                    ok_sw = False
            stats[(ok_in, ok_inv, ok_sw)] += 1
        print(variant, sorted(stats.items()))
    # sanity: channel [1, i] reproduces kappa's defining properties
