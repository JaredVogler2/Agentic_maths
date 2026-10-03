#!/usr/bin/env python3
"""Negative-control helper (PS-L042): dump the FULL reachable state set (no early stop) for (w,k) in the
check_invariant.c format.  For an ACCEPT instance (e.g. w=3,k=7) the closure contains accepting states, so
check_invariant must FAIL (III); with the accepting states removed it must FAIL (II) or (I).
usage: closure_dump.py w k OUT_FULL OUT_WITHOUT_ACCEPTING"""
import sys, itertools
w, k = int(sys.argv[1]), int(sys.argv[2])
alph = [T for r in range(1, w + 1) for T in itertools.combinations(range(1, k + 1), r)]
full = lambda c: (1 << (c - 1)) - 1
low = lambda T, c: sum(1 << (j - 1) for j in T if j < c)
def succ(s, T):
    flag, d = s[0], dict(s[1])
    if any(c not in T and m != full(c) for c, m in d.items()): return None
    return (flag or k in T, tuple((c, d.get(c, 0) | low(T, c)) for c in T))
seen = set(); st = []
for T in alph:
    s = (k in T, tuple((c, low(T, c)) for c in T))
    if s not in seen: seen.add(s); st.append(s)
while st:
    s = st.pop()
    for T in alph:
        t = succ(s, T)
        if t is not None and t not in seen: seen.add(t); st.append(t)
acc = lambda s: s[0] and all(m == full(c) for c, m in s[1])
line = lambda s: str(int(s[0])) + ''.join(f' {c}:{m}' for c, m in s[1])
open(sys.argv[3], 'w').write('\n'.join(line(s) for s in seen) + '\n')
open(sys.argv[4], 'w').write('\n'.join(line(s) for s in seen if not acc(s)) + '\n')
print(f"w={w} k={k} closure states={len(seen)} accepting={sum(map(acc, seen))}")
