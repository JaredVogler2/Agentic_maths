#!/usr/bin/env python3
"""Maximal extension of a cover (Lemma 1.4): for congruences exact on [1,n], find the maximal interval [u,v]
containing [1,n] on which every integer satisfies exactly one congruence, and report the hit counts there.
Also prints h(x) (number of congruences satisfied) for x in [1-W, 0] and [n+1, n+W]."""
import json, sys

def h(x, cls):
    return sum(1 for a, m in cls if (x - a) % m == 0)

def extension(n, cls, W=60):
    u = 1
    while h(u - 1, cls) == 1:
        u -= 1
    v = n
    while h(v + 1, cls) == 1:
        v += 1
    hits = [sum(1 for x in range(u, v + 1) if (x - a) % m == 0) for a, m in cls]
    left = [h(x, cls) for x in range(1 - W, 1)]
    right = [h(x, cls) for x in range(n + 1, n + W + 1)]
    return u, v, hits, left, right

if __name__ == "__main__":
    for fn in sys.argv[1:]:
        d = json.load(open(fn))
        n, cls = d["n"], d["classes"]
        u, v, hits, left, right = extension(n, cls)
        print(f"{fn}: n={n} maximal interval [{u},{v}] length {v-u+1}; min hits there {min(hits)}; #2-hit {sum(1 for k in hits if k==2)}")
        print("  h on [n+1, n+60]:", "".join(str(min(c,9)) for c in right))
        print("  h on [-59, 0]   :", "".join(str(min(c,9)) for c in left))
