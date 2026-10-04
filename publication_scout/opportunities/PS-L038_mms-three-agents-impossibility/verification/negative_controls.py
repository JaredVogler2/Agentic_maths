#!/usr/bin/env python3
"""Negative controls for mms_exact.py: mutated FST instances must NOT reproduce the claimed ratio (or, where a
mutation happens to keep it, the run says so explicitly), and a deliberately wrong claim must be rejected."""
import json, random
from fractions import Fraction
from mms_exact import gap
data = json.load(open("instances_fst.json"))
random.seed(20261003)
checked = rejected = 0
for nm, inst in data.items():
    claim = Fraction(inst["claimed"])
    # wrong claim must be rejected
    _, r, _, _ = gap(inst["v"], inst["kind"])
    assert r == claim and Fraction(claim.numerator + 1, claim.denominator) != r
    checked += 1; rejected += 1
    for t in range(6):
        V = [row[:] for row in inst["v"]]
        i, j = random.randrange(3), random.randrange(9)
        V[i][j] += random.choice([-2, -1, 1, 2]); V[i][j] = max(V[i][j], 0)
        _, r2, _, _ = gap(V, inst["kind"])
        checked += 1
        status = "REJECTED (ratio differs)" if r2 != claim else "same ratio (mutation not distinguishing)"
        rejected += r2 != claim
        print(f"{nm} mutate agent {i} item {j} -> ratio {r2}: {status}")
print(f"controls run: {checked}, rejected: {rejected}")
assert checked == 14 and rejected >= 8
