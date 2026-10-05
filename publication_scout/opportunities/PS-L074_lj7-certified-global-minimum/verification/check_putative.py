#!/usr/bin/env python3
"""Recompute, in exact rationals, the energies of the committed putative configurations (upper bounds V*_N <= E)."""
import json, os
from flint import fmpq
P = json.load(open(os.path.join(os.path.dirname(__file__), "..", "work", "A0_local_opt", "putative.json")))
n = 0
for N, rec in sorted(P.items(), key=lambda t: int(t[0])):
    X = [[fmpq(*map(int, c.split("/"))) for c in r] for r in rec["coords_rational"]]
    E = fmpq(0)
    for i in range(len(X)):
        for j in range(i + 1, len(X)):
            s = sum((X[i][k] - X[j][k]) ** 2 for k in range(3))
            t = 1 / (s ** 3)
            E += t * t - 2 * t
    p, q = map(int, rec["exact_upper_bound"].split("/"))
    assert E == fmpq(p, q), N
    ccd = fmpq(int(round(float(rec["ccd_value"]) * 10**6)), 10**6)
    if int(N) >= 5:
        assert E <= ccd, N  # the CCD 6-decimal value is a valid upper bound on V*_N
    else:
        assert abs(E - ccd) < fmpq(1, 10**15), N  # N = 3, 4: V* = -3, -6 attained exactly by the regular simplex; rounding error only
    n += 1
    print(f"N={N}: exact E = {float(int(E.p))/float(int(E.q)) if len(str(E.q))<300 else rec['exact_upper_bound_dec']} <= CCD {rec['ccd_value']}")
assert n == 6
print(f"checked {n} configurations: PASS")
