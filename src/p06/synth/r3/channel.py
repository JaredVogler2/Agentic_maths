#!/usr/bin/env python3
"""R3: random tests of the channel contact-symmetry lemma (sec. 3 of research/P06_SYNTH_R3.md). EXPERIMENTAL."""
import random, itertools
from collections import Counter
def seqs_weak(lo, hi):
    out = []
    def rec(i, prev, cur):
        if i == len(lo): out.append(tuple(cur)); return
        for v in range(max(lo[i], prev), hi[i] + 1):
            cur.append(v); rec(i + 1, v, cur); cur.pop()
    rec(0, -10**9, []); return out
def seqs_mo(lo, hi):
    out = []
    def rec(i, prev, cur):
        if i == len(lo): out.append(tuple(cur)); return
        top = hi[i] if prev is None else min(hi[i], prev + 1)
        for v in range(lo[i], top + 1):
            cur.append(v); rec(i + 1, v, cur); cur.pop()
    rec(0, None, []); return out
def sym(vs, lo, hi):
    c = Counter((sum(1 for i, v in enumerate(s) if v == lo[i]), sum(1 for i, v in enumerate(s) if v == hi[i])) for s in vs)
    return c == Counter({(b, a): x for (a, b), x in c.items()}), len(vs)
random.seed(1)
bad = Counter(); tot = Counter()
for trial in range(3000):
    n = random.randint(2, 7)
    # random weakly increasing lo <= hi
    lo = sorted(random.randint(1, 6) for _ in range(n))
    hi = sorted(random.randint(1, 9) for _ in range(n))
    hi = [max(a, b) for a, b in zip(lo, hi)]
    hi = [max(hi[:i + 1]) for i in range(n)]
    ok, cnt = sym(seqs_weak(lo, hi), lo, hi)
    tot['weak-general'] += 1; bad['weak-general'] += (not ok)
    # special: lo = 1 (floor), general hi
    lo1 = [1] * n
    ok, cnt = sym(seqs_weak(lo1, hi), lo1, hi); tot['weak lo=1'] += 1; bad['weak lo=1'] += (not ok)
    hid = [i + 1 for i in range(n)]
    lo2 = [min(a, i + 1) for i, a in enumerate(lo)]
    ok, cnt = sym(seqs_weak(lo2, hid), lo2, hid); tot['weak hi=i'] += 1; bad['weak hi=i'] += (not ok)
print({k: (bad[k], tot[k]) for k in tot})
bad = Counter(); tot = Counter()
def rand_mo(n, start):
    s = [start]
    for i in range(n - 1): s.append(random.randint(1, s[-1] + 1))
    return s
for trial in range(3000):
    n = random.randint(2, 7)
    a = rand_mo(n, random.randint(1, 3)); b = rand_mo(n, random.randint(1, 3))
    lo = [min(x, y) for x, y in zip(a, b)]; hi = [max(x, y) for x, y in zip(a, b)]
    ok, cnt = sym(seqs_mo(lo, hi), lo, hi); tot['mo channel (lo,hi Mo-type)'] += 1; bad['mo channel (lo,hi Mo-type)'] += (not ok)
    lo1 = [1] * n
    ok, cnt = sym(seqs_mo(lo1, hi), lo1, hi); tot['mo lo=1'] += 1; bad['mo lo=1'] += (not ok)
    lo = sorted(random.randint(1, 6) for _ in range(n)); hi = sorted(random.randint(1, 9) for _ in range(n))
    hi = [max(x, y) for x, y in zip(lo, hi)]; hi = [max(hi[:i + 1]) for i in range(n)]
    ok, cnt = sym(seqs_mo(lo, hi), lo, hi); tot['mo general weak lo,hi'] += 1; bad['mo general weak lo,hi'] += (not ok)
print({k: (bad[k], tot[k]) for k in tot})
