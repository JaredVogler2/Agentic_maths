#!/usr/bin/env python3
"""R2 probe: equidistribution of 'conflict position' scan statistics between Magog(n,k) and
Gog(n,k) in the frame F1.  A Bettinelli-type program that preserves its conflict position
(as Bettinelli's map does for k = 2: Magog first bug <-> Gog max-scan index) forces such an
equidistribution, so the absence of matches is a (weak) negative signal for that sub-family.

Statistic family (0-based positions t; rows R[0] (len n), R[1] (len n-1), R[2] (len n-2)):
  pred(t) := R[j][t+al] OP R[i][t] + de ,  OP in {>, <=}
  stat     := first t with pred / last t with pred / #t with pred   (none: 'first' -> scan length T, 'last' -> -1)
over ordered position pairs (i,j), al in {0,1,2}, de in {-2..3}.
A (Magog stat, Gog stat) pair 'matches' if the distributions agree for every n tested, up
to one additive shift of the values (the shift must be the same for all n).
Usage: python3 scanstats.py K NMIN NMAX [--joint]
"""
import itertools
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402


def stat_specs(k):
    pos = range(k)
    for i, j in itertools.permutations(pos, 2):
        for al in (0, 1, 2):
            for de in range(-2, 4):
                for op in ('gt', 'le'):
                    for mode in ('first', 'last', 'count'):
                        yield (i, j, al, de, op, mode)


def eval_stat(R, spec):
    i, j, al, de, op, mode = spec
    P, Q = R[i], R[j]
    T = min(len(P), len(Q) - al)
    hits = []
    for t in range(T):
        v = Q[t + al] > P[t] + de
        if op == 'le':
            v = not v
        if v:
            hits.append(t)
    if mode == 'count':
        return len(hits)
    if not hits:
        return T if mode == 'first' else -1      # virtual conflict just past the scan range
    return hits[0] if mode == 'first' else hits[-1]


def dists(k, n, fam, specs):
    objs = list(f1.gen_f1(n, k, fam))
    out = []
    for sp in specs:
        out.append(Counter(eval_stat(R, sp) for R in objs))
    return out


def shift_match(d1, d2):
    """shifts c such that d2(v + c) = d1(v) for all values v (sentinels are ordinary values)"""
    res = set()
    if len(d1) != len(d2):
        return res
    c = min(d2) - min(d1)
    if all(d2.get(v + c) == cnt for v, cnt in d1.items()):
        res.add(c)
    return res


def main():
    k, nmin, nmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    specs = list(stat_specs(k))
    DM = {n: dists(k, n, 'M', specs) for n in range(nmin, nmax + 1)}
    DG = {n: dists(k, n, 'G', specs) for n in range(nmin, nmax + 1)}
    # discard statistics that are constant on both families at all n
    matches = []
    for a, sa in enumerate(specs):
        if all(len(DM[n][a]) <= 1 for n in DM):
            continue
        for b, sb in enumerate(specs):
            shifts = None
            for n in DM:
                s = shift_match(DM[n][a], DG[n][b])
                shifts = s if shifts is None else shifts & s
                if not shifts:
                    break
            if shifts:
                matches.append((sa, sb, sorted(shifts)))
    print(f"k={k} n={nmin}..{nmax}: {len(specs)} stats per family, {len(matches)} matching pairs")
    for sa, sb, sh in matches:
        print("  M", sa, " <->  G", sb, " shift", sh)


if __name__ == "__main__":
    main()
