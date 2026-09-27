#!/usr/bin/env python3
"""Would a double-precision computation have seen the (2.34) violations in the range that Chang et al. (2002)
reportedly computed (3 <= k <= 8, n = 60, 70, ..., 200; as reported by Yao 2011, p.35)?
Exact reference: integer closed form (cross-validated in rt_run_checks.py).
Float model: the textbook recursion R(m) = R(m-1) - p q^k R(m-k-1) (m > k), R(k) = 1 - q^k, R(m) = 1 (m < k),
and Lemma-0 style BI I(i) = (R(i-1) R(n-i) - R(n)) / q, all in IEEE double.  This is only ONE plausible float
implementation; the point is whether 1e-14-size relative gaps are resolvable at all in double precision."""
from rt_bi import N_table, violations_234

def R_float(k, M, p=0.5):
    q = 1 - p
    R = [1.0] * (M + 1)
    for m in range(k, M + 1):
        R[m] = 1 - q ** k if m == k else R[m - 1] - p * q ** k * R[m - k - 1]
    return R

tot_exact = tot_seen = false_pos = 0
for k in range(3, 9):
    Rf = R_float(k, 400)
    for n in range(60, 201, 10):
        N = N_table(k, n)
        exact = {(t, j, i) for (t, j, i, _, _) in violations_234(n, k, N)}
        h = n // 2
        I = [None] + [(Rf[i - 1] * Rf[n - i] - Rf[n]) / 0.5 for i in range(1, h + 1)]
        flt = set()
        t = 2
        while t * k + 1 < h:
            j = t * k + 1
            for i in range(j + 1, h + 1):
                if not (I[i] > I[j]):
                    flt.add((t, j, i))
            t += 1
        tot_exact += len(exact); tot_seen += len(exact & flt); false_pos += len(flt - exact)
        if exact or flt:
            print(f"k={k} n={n}: exact violations {len(exact)}, double-precision flags {len(flt)}, "
                  f"agreeing {len(exact & flt)}, float-only (spurious) {len(flt - exact)}")
print(f"TOTAL in Chang et al.'s reported range: exact violations {tot_exact}; seen in double {tot_seen}; "
      f"spurious float flags {false_pos}")
