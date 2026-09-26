"""Exhaustive enumeration of all IRDCS of length n (distinct moduli >= 2, exact partition of [1,n],
every class >= 2 hits). Independent code. Cover the smallest uncovered point x by a class x (mod m)."""
import sys
def all_irdcs(n):
    out = []
    cov = [False] * (n + 2)
    def rec(used, cls):
        x = next((y for y in range(1, n + 1) if not cov[y]), None)
        if x is None:
            out.append(sorted(cls, key=lambda c: c[1])); return
        for m in range(2, n):                       # a class with >= 2 hits in [1,n] has m <= n-1
            if m in used: continue
            pts = list(range(x, n + 1, m))
            # the class x (mod m) also contains x - m, x - 2m, ... ; all those are < x and already covered -> must be empty
            if x - m >= 1: continue                  # x is the smallest uncovered point, so it must be the first point of its class
            if len(pts) < 2 or any(cov[p] for p in pts): continue
            for p in pts: cov[p] = True
            used.add(m); cls.append((x, m))
            rec(used, cls)
            cls.pop(); used.discard(m)
            for p in pts: cov[p] = False
    rec(set(), [])
    return out
for n in range(1, int(sys.argv[1]) + 1):
    covers = all_irdcs(n)
    mins = sorted(min(m for _, m in c) for c in covers)
    print(n, 'count', len(covers), 'min moduli', mins[:12], '...' if len(mins) > 12 else '')
