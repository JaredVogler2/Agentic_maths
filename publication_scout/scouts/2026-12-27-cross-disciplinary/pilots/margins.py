"""Necessary integer ranges from rounded ratio pairs in PS-L068.

From an unadjusted positive 2x2 table, P = R - (R-1)a/D with R=ROR,
P=PRR and D=a+b. On R>P>1, D=a(R-1)/(R-P) decreases with R and
increases with P. Intersect the outer integer ranges across five rows.
The endpoint check substitutes D directly, without division by R-P.
"""
import csv
from fractions import Fraction as F
from math import ceil, floor
import sys

with open(sys.argv[1], newline="") as f:
    data = list(csv.DictReader(f))
for pmid in ("40773444", "40008128"):
    rows = [r for r in data if r["pmid"] == pmid]
    assert len(rows) == 5
    for h in (F("0.005"), F("0.01")):
        bounds = []
        for row in rows:
            a, r, p = int(row["a_paper"]), F(row["ror_paper"]), F(row["prr_paper"])
            assert r-h > p+h and p-h > 1
            lo = ceil(a * (r+h-1)/(r-p+2*h))
            hi = floor(a * (r-h-1)/(r-p-2*h))

            def fits(d):
                return (r-h)*(d-a)+a <= (p+h)*d and (r+h)*(d-a)+a >= (p-h)*d

            assert fits(lo) and fits(hi) and not fits(lo-1) and not fits(hi+1)
            bounds.append((lo, hi))
        print(pmid, "half-width", float(h), "row bounds", bounds,
              "intersection", max(x for x,y in bounds), min(y for x,y in bounds))
