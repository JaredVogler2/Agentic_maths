"""Boundary probe outside Theorem A: tie case v=(2,1,1,1). Exact orbits; report eventual behaviour."""
import random
from fractions import Fraction as Fr
from rt_sim import one_reset, orbit
rng = random.Random(11); v = [2, 1, 1, 1]
def glue(p):
    xs = list(p) + [Fr(1)]; return tuple(k for k in range(1, 5) if xs[k] == xs[k-1])
res = {}
for _ in range(40):
    p = [Fr(0)] + sorted(Fr(rng.randint(0, 97), 97) for _ in range(3))
    o = orbit(p, v, 600)
    tail = o[500:]
    per = next((k for k in range(1, 50) if tail[k] == tail[0]), None)
    g = glue(tail[0])
    key = (per, len(g)); res[key] = res.get(key, 0) + 1
    if len(g) < 3 and per is not None and res[key] == 1:
        print("example: period", per, "glue", g, "points", [[str(c) for c in q[1:]] for q in tail[:per]])
print("v=(2,1,1,1): (eventual period, glue count) -> count:", res)
# exact check of the family (0,a,a) -> (1-a,1-a,1) -> (0,1-a,1-a) -> (a,a,1) at v=(2,1,1,1)
ok = []; bad = []
for k in range(1, 100):
    a = Fr(k, 100); p = [Fr(0), Fr(0), a, a]
    o = orbit(p, v, 4)
    expect = [p, [0, 1-a, 1-a, 1], [0, 0, 1-a, 1-a], [0, a, a, 1]]
    (ok if o[4] == p and all(list(o[i]) == [Fr(x) for x in expect[i]] for i in range(4)) else bad).append(k)
print(f"family check: {len(ok)} of 99 values a=k/100 give the exact 4-cycle; range of good k: {min(ok) if ok else None}..{max(ok) if ok else None}; bad: {bad[:10]}...")
# negative control: strict speeds (2,1.1,1.05,1) -> same start must not be periodic
vv = [2, Fr(11,10), Fr(21,20), 1]; a = Fr(1, 2); p = [Fr(0), Fr(0), a, a]
print("control strict speeds periodic?", orbit(p, vv, 4)[4] == p)
