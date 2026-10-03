import random, sys
from sched import *
random.seed(1)
stats = {"match": 0, "mismatch": 0}; ex = []
for trial in range(300):
    n = random.choice([4,5,6,7])
    S = []
    for _ in range(200):
        a, b = random.sample(range(n), 2)
        if trajectory(n, S + [(a, b)]) is not None: S.append((a, b))
    MP, WP = realise(n, S)
    R, p, m = rp_count(MP, WP)
    ab = ideals(n, S)
    k = "match" if (R == len(S) and p == ab) else "mismatch"
    stats[k] += 1
    if k == "mismatch" and len(ex) < 5: ex.append((n, len(S), ab, R, p))
print(stats, ex)
