#!/usr/bin/env python3
"""Self-test of the exact evaluator: (i) the two implementations agree exactly
on random designs; (ii) published values are reproduced; (iii) negative
controls (mutated designs) are rejected or change EN."""
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_eval import eval_dp, eval_enum, feasible, parse
from fractions import Fraction as F

random.seed(20261003)
n_checked = 0
# (i) agreement on random designs, K = 2..4
for trial in range(300):
    K = random.choice([2, 3, 4])
    Ns = sorted(random.sample(range(1, 19), K))
    Rs, prev = [], 0
    for N in Ns:
        prev = random.randint(prev, max(prev, N - 1))
        Rs.append(prev)
    d = list(zip(Rs, Ns))
    p = random.choice(["0.05", "0.1", "0.25", "0.3", "0.55", "0.8"])
    a, b = eval_dp(d, p), eval_enum(d, p)
    assert a["rej"] == b["rej"] and a["EN"] == b["EN"] and a["PET"] == b["PET"], d
    assert sum(a["PET"]) + a["rej"] == 1
    n_checked += 1
print("agreement checks passed:", n_checked)

# (ii) published values (source: NCSS PASS ch.130 quoting Chen 1997, read 2026-10-03;
#      Chen et al. 2026 JCGS supplement p.15 PSO example output)
pub = [
    # design, p0, p1, alpha, beta, EN0 (rounded), alpha_actual, power_actual (rounded), ndp
    ("0/8,1/13,2/19", "0.05", "0.25", "0.05", "0.2", 10.41, 0.049, 0.805, 2),
    ("0/12,1/15,2/16", "0.05", "0.25", "0.05", "0.2", 13.55, 0.043, 0.801, 2),
    ("1/10,6/26,11/43", "0.2", "0.4", "0.1", "0.1", 23.8604, 0.0998, 1 - 0.0993, 4),
]
# Simon (1989) two-stage designs as reproduced in Qin et al. 2020, BMC Med Res Methodol 20:126, Table 1
# (PMC7240995, read 2026-10-03): design, p0, p1, alpha, beta, EN0 (1 dp), PET0 (3 dp)
simon = [("0/9,3/30", "0.05", "0.25", "0.05", "0.1", 16.8, 0.630),
         ("0/15,3/25", "0.05", "0.25", "0.05", "0.1", 20.4, 0.463),
         ("2/18,6/35", "0.1", "0.3", "0.05", "0.1", 22.5, 0.734),
         ("2/22,6/33", "0.1", "0.3", "0.05", "0.1", 26.2, 0.620)]
for s_, p0, p1, al, be, en, pet in simon:
    ok, A, B = feasible(parse(s_), p0, p1, al, be)
    assert ok and round(float(A["EN"]), 1) == en and round(float(A["PET"][0]), 3) == pet, (s_, float(A["EN"]))
    n_checked += 1
    print("Simon design reproduced:", s_, float(A["EN"]), float(A["PET"][0]))
for s, p0, p1, al, be, en, aa, pw, nd in pub:
    d = parse(s)
    ok, A, B = feasible(d, p0, p1, al, be)
    ok2, A2, B2 = feasible(d, p0, p1, al, be, ev=eval_enum)
    assert ok and ok2 and A["EN"] == A2["EN"]
    assert round(float(A["EN"]), nd) == en, (s, float(A["EN"]))
    assert abs(float(A["rej"]) - aa) < 6 * 10 ** -(nd + 1) + 5e-4
    assert abs(float(B["rej"]) - pw) < 6e-4
    n_checked += 1
    print("published design reproduced:", s, float(A["EN"]))

# (iii) negative controls: the optimum 0/8,1/13,2/19 mutated
base = parse("0/8,1/13,2/19")
muts = ["0/8,1/13,1/19", "0/8,1/13,3/19", "1/8,1/13,2/19", "0/8,2/13,2/19", "0/8,1/13,2/18"]
rejected = 0
for m in muts:
    ok, A, B = feasible(parse(m), "0.05", "0.25", "0.05", "0.2")
    if not ok:
        rejected += 1
    print("mutant", m, "feasible" if ok else "INFEASIBLE", float(A["rej"]), float(B["rej"]))
assert rejected >= 4
n_checked += len(muts)
print("ALL OK; objects checked:", n_checked)
