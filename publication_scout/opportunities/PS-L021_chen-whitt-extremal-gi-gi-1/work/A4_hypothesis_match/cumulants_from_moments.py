#!/usr/bin/env python3
"""Float sanity check (not a certificate): convert the steady-state raw moments in
verification/ss_spitzer_values.json to cumulants and compare each instance law with F_0 and F_u.
Question: do the steady-state k>=2 MOMENT violations (F02) coexist with the k>=2 CUMULANT ordering of the
Chen-Whitt 2022 cumulants working paper, Theorem 1(a)? Mean (k=1) failures are known (Chen-Whitt 2021b)."""
import json, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../verification/ss_spitzer_values.json")
D = json.load(open(p))
def cum(m):
    m1, m2, m3, m4 = (m[str(k)] for k in (1, 2, 3, 4))
    k1 = m1; k2 = m2 - m1**2; k3 = m3 - 3*m2*m1 + 2*m1**3
    k4 = m4 - 4*m3*m1 - 3*m2**2 + 12*m2*m1**2 - 6*m1**4
    return [k1, k2, k3, k4]
C = {k: cum(v) for k, v in D.items()}
n = 0
for inst, laws in (("C1C2", ["F_A", "F_B"]), ("C3", ["F_C"])):
    lo, hi = C[f"{inst}/Fu"], C[f"{inst}/F0"]
    print(inst, "Fu cumulants", [round(x, 9) for x in lo]); print(inst, "F0 cumulants", [round(x, 9) for x in hi])
    for L in laws:
        c = C[f"{inst}/{L}"]; n += 1
        print(inst, L, "cumulants", [round(x, 9) for x in c])
        for j in range(4):
            print(f"   k={j+1}: Fu<=F? {lo[j] <= c[j]}  F<=F0? {c[j] <= hi[j]}")
print("laws checked:", n)
