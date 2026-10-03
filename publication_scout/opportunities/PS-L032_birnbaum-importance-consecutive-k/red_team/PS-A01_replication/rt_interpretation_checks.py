#!/usr/bin/env python3
"""Interpretation-robustness checks (exact integers):
 (A) narrow reading of (2.34): i restricted to the SAME k-interval as j = tk+1, i.e. tk+1 < i <= min((t+1)k, floor(n/2)).
     Do the minimal witnesses satisfy it?  Does (2.34) still fail for every n in a long range under this reading?
 (B) Binet coefficient check: C_j = y_j^k / psi'(y_j) (explicit form; makes Lemma 3's Galois step unnecessary).
 (C) sign of e(3t) (k=3) at the t where the PROOF_DRAFT section-3 persistence remark has exceptions.
"""
import json, os
import mpmath as mp
from rt_bi import N_table

# (A)
cert = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "ACTIVE_PROJECTS",
                                   "PS-A01_birnbaum_234", "certificates", "first_counterexamples.json")))
print("(A) minimal witnesses with i in the same k-interval as j (i <= (t+1)k):",
      all(r["i"] <= (r["t"] + 1) * r["k"] for r in cert), "; max i-j:", max(r["i"] - r["j"] for r in cert))

def narrow_violation(n, k, N):
    h = n // 2
    P = [None] + [N[i - 1] * N[n - i] for i in range(1, h + 1)]
    t = 2
    while t * k + 1 < h:
        j = t * k + 1
        for i in range(j + 1, min((t + 1) * k, h) + 1):
            if P[i] <= P[j]:
                return (t, j, i)
        t += 1
    return None

for k in range(3, 11):
    N = N_table(k, 2600)
    first = None; holes = []
    for n in range(1, 2501):
        v = narrow_violation(n, k, N)
        if v and first is None:
            first = n
        elif first is not None and not v:
            holes.append(n)
    print(f"    k={k}: narrow reading: first failing n = {first}; non-failing n in (first, 2500]: "
          f"{holes[:15]}{'...' if len(holes) > 15 else ''} (count {len(holes)})")

# (B)
mp.mp.dps = 60
for k in range(2, 9):
    roots = mp.polyroots([1] + [-1] * k, maxsteps=300, extraprec=200)
    dpsi = lambda y: k * y ** (k - 1) - sum((k - 1 - i) * y ** (k - 2 - i) for i in range(k - 1))
    C = [y ** k / dpsi(y) for y in roots]
    N = N_table(k, 40)
    err = max(abs(sum(c * y ** m for c, y in zip(C, roots)) - N[m]) for m in range(41))
    print(f"(B) k={k}: max_m<=40 |sum_j C_j y_j^m - N(m)| with C_j = y_j^k/psi'(y_j): {mp.nstr(err, 5)}; "
          f"min |C_j| = {mp.nstr(min(abs(c) for c in C), 6)}")

# (C)
k = 3
roots = sorted(mp.polyroots([1, -1, -1, -1], maxsteps=300, extraprec=400), key=lambda z: -abs(z))
mp.mp.dps = 200
roots = sorted(mp.polyroots([1, -1, -1, -1], maxsteps=500, extraprec=800), key=lambda z: -abs(z))
phi = mp.re(roots[0]); dpsi = lambda y: 3 * y ** 2 - 2 * y - 1
C1 = phi ** 3 / dpsi(phi)
N = N_table(3, 400)
for t in (36, 37, 38, 49, 50, 61, 62, 63, 64, 87, 88, 89):
    e = N[3 * t] / (C1 * phi ** (3 * t)) - 1
    print(f"(C) k=3 t={t}: sign e(3t) = {'+' if e > 0 else '-'}  (e = {mp.nstr(e, 4)})")

# (D) PROOF_DRAFT section-3 persistence remark (k = 3, witness i = floor(n/2), n <= 600, as in the project's probe):
#     onset of I_n(floor(n/2)) < I_n(3t+1) and the n after onset where it does NOT hold.
N = N_table(3, 700)
for t in (11, 23, 37, 38, 48, 49, 62, 63, 64, 74, 88, 89):
    j = 3 * t + 1
    fails = [n for n in range(10, 601) if j < n // 2 and N[n // 2 - 1] * N[n - n // 2] < N[j - 1] * N[n - j]]
    if not fails:
        print(f"(D) k=3 t={t}: no failure with i=floor(n/2) for n <= 600"); continue
    nonf = [n for n in range(fails[0], 601) if n not in fails]
    print(f"(D) k=3 t={t} (j={j}): onset n={fails[0]}; non-failing n in (onset, 600]: {nonf[:10]}{'...' if len(nonf) > 10 else ''}")
