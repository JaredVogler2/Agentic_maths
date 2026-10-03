import random
from sched import *
random.seed(3)
st = {"match": 0, "mismatch": 0}; ex = []
for trial in range(300):
    n = random.choice([4, 5, 6, 7])
    S = []
    for _ in range(300):
        r = tuple(random.sample(range(n), random.choice([2, 3])))
        if trajectory(n, S + [r]) is not None: S.append(r)
    MP, WP = realise(n, S); R, p, m = rp_count(MP, WP); ab = ideals(n, S)
    k = "match" if (R == len(S) and p == ab == m) else "mismatch"; st[k] += 1
    if k == "mismatch" and len(ex) < 5: ex.append((n, S, ab, R, p))
print(st, ex[:2])
