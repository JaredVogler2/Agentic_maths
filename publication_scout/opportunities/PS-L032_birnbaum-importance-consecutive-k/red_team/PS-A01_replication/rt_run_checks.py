#!/usr/bin/env python3
"""
Driver for the red-team replication of PS-A01.  Run:  python3 rt_run_checks.py
Sections:
  1. cross-validation of the three BI computations (brute force / DP / closed form)
  2. the five claimed witnesses, with both DP and closed form
  3. k = 3, n = 71: exhaustive check that (2.34) has NO violation; and n <= 72 scan
  4. mutation tests (perturbed witnesses must be rejected)
  5. smallest failing n for k = 3..5 by the DP method (no product formula)
"""
import sys
import time
from fractions import Fraction
from rt_bi import (works, bi_bruteforce_general, bi_bruteforce_half, bi_dp_numerator,
                   bi_dp_general, bi_closed_numerator, N_table, violations_234,
                   has_violation_fast, check_witness, count_working_with_fixed)
from itertools import product

FAIL = []


def expect(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


def section(s):
    print("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


# ---------------------------------------------------------------------------
section("1. Cross-validation of BI computations")
# 1a. N(m) against brute-force string counting
for k in range(1, 7):
    N = N_table(k, 14)
    for m in range(0, 15):
        bf = sum(1 for x in product((0, 1), repeat=m) if works(x, k))
        if bf != N[m]:
            expect(False, f"N({m}) k={k}: table {N[m]} vs brute {bf}")
expect(True, "N(m) table == brute-force string count for k=1..6, m=0..14")

# 1b. general-p brute force (definition, exact rationals) vs weighted DP, small n
cnt = 0
for k in (2, 3, 4):
    for n in range(1, 10):
        for i in range(1, n + 1):
            for p in (Fraction(1, 2), Fraction(1, 3), Fraction(4, 5)):
                a = bi_bruteforce_general(n, k, i, p)
                b = bi_dp_general(n, k, i, p)
                if a != b:
                    expect(False, f"general-p mismatch k={k} n={n} i={i} p={p}: {a} vs {b}")
                cnt += 1
expect(True, f"definition-level brute force (difference quotient) == weighted DP in {cnt} cases (k=2..4, n<=9, p in {{1/2,1/3,4/5}})")

# 1c. at p=1/2: brute-force integer numerator == DP == closed form, n <= 16
cnt = 0
bad = 0
for k in range(2, 7):
    for n in range(1, 17):
        N = N_table(k, n)
        for i in range(1, n + 1):
            a = bi_bruteforce_half(n, k, i)
            b = bi_dp_numerator(n, k, i)
            c = bi_closed_numerator(n, k, i, N)
            cnt += 1
            if not (a == b == c):
                bad += 1
                print("   mismatch", k, n, i, a, b, c)
            # and the definition-level value equals numerator / 2^(n-1)
            if n <= 9 and k <= 4:
                v = bi_bruteforce_general(n, k, i)
                if v != Fraction(a, 2 ** (n - 1)):
                    bad += 1
                    print("   scale mismatch", k, n, i)
expect(bad == 0, f"brute force == DP == closed form at p=1/2 in {cnt} cases (k=2..6, n=1..16, all i)")

# 1d. DP vs closed form on larger n (random-ish sample)
bad = 0
cnt = 0
for k in (3, 4, 5, 7, 12):
    for n in (40, 71, 72, 78, 96, 131, 200):
        N = N_table(k, n)
        for i in range(1, n + 1, max(1, n // 17)):
            cnt += 1
            if bi_dp_numerator(n, k, i) != bi_closed_numerator(n, k, i, N):
                bad += 1
expect(bad == 0, f"DP == closed form for larger n ({cnt} cases)")

# 1e. symmetry I_n(i) = I_n(n+1-i)
bad = 0
for k in (2, 3, 5):
    for n in range(1, 60):
        N = N_table(k, n)
        for i in range(1, n + 1):
            if bi_closed_numerator(n, k, i, N) != bi_closed_numerator(n, k, n + 1 - i, N):
                bad += 1
expect(bad == 0, "symmetry I_n(i) = I_n(n+1-i)")

# ---------------------------------------------------------------------------
section("2. Claimed witnesses (k, n, i, j)")
witnesses = [(3, 72, 36, 34), (4, 78, 39, 37), (5, 96, 48, 46), (12, 298, 149, 145), (40, 3127, 1563, 1561)]
for (k, n, i, j) in witnesses:
    ok1, msg1, d1 = check_witness(k, n, i, j, "closed")
    t0 = time.time()
    ok2, msg2, d2 = check_witness(k, n, i, j, "dp")
    dt = time.time() - t0
    expect(ok1 and ok2 and d1 == d2, f"k={k} n={n} i={i} j={j}: closed: {msg1} | DP agrees: {d1 == d2} ({dt:.1f}s)")

# ---------------------------------------------------------------------------
section("3. k = 3: no violation for n <= 71, violation at n = 72")
k = 3
first = None
for n in range(1, 73):
    v = violations_234(n, k)
    if v and first is None:
        first = n
    if n == 71:
        expect(len(v) == 0, f"n=71: exhaustive (t>=2, t*k+1 < i <= 35): {len(v)} violations")
        # count the pairs actually tested
        h = n // 2
        pairs = sum(1 for t in range(2, 100) if 3 * t + 1 < h for i in range(3 * t + 2, h + 1))
        print(f"       pairs (t, i) tested at n=71: {pairs}")
    if n == 72:
        print("       violations at n=72 (t, j, i):", [(a, b, c) for (a, b, c, _, _) in v])
expect(first == 72, f"smallest n with a violation for k=3 is {first}")
# the same with the DP method only (no closed form)
first_dp = None
for n in range(1, 73):
    h = n // 2
    D = [None] + [bi_dp_numerator(n, 3, i) for i in range(1, h + 1)]
    viol = [(t, 3 * t + 1, i) for t in range(2, 40) if 3 * t + 1 < h
            for i in range(3 * t + 2, h + 1) if D[i] <= D[3 * t + 1]]
    if viol and first_dp is None:
        first_dp = n
        print("       DP: violations at first failing n:", viol)
expect(first_dp == 72, f"DP-only method: smallest failing n for k=3 is {first_dp}")

# ---------------------------------------------------------------------------
section("4. Mutation tests (each must be REJECTED)")
mutants = [
    ((3, 72, 34, 36), "swap i and j"),
    ((3, 71, 36, 34), "n=71 (i leaves first half)"),
    ((3, 71, 35, 34), "n=71, i=35"),
    ((3, 72, 35, 34), "i=35"),
    ((3, 72, 36, 31), "j=31 (t=10)"),
    ((3, 72, 36, 33), "j=33 not = 1 mod 3"),
    ((3, 72, 37, 34), "i=37 beyond n/2"),
    ((3, 20, 10, 4), "t=1"),
    ((4, 77, 38, 37), "k=4 n=77"),
    ((4, 78, 39, 33), "k=4 other j"),
    ((5, 95, 47, 46), "k=5 n=95"),
    ((5, 96, 47, 46), "k=5 i=47"),
    ((12, 297, 148, 145), "k=12 n=297"),
    ((12, 298, 149, 133), "k=12 j=133"),
    ((40, 3126, 1563, 1561), "k=40 n=3126"),
    ((40, 3127, 1562, 1561), "k=40 i=1562"),
    ((2, 60, 30, 5), "k=2 (claimed to hold)"),
]
for (k, n, i, j), label in mutants:
    ok, msg, _ = check_witness(k, n, i, j, "closed")
    expect(not ok, f"mutant {label} {(k, n, i, j)} rejected: {msg}")

# NOTE: an early version of this list contained (3, 73, 36, 34) as a "mutant";
# it is NOT rejected, because it is itself a violation of (2.34): the same pair
# (i, j) = (36, 34) also violates at n = 73.  Kept here as a positive control.
ok, msg, _ = check_witness(3, 73, 36, 34, "closed")
expect(ok, f"positive control (3, 73, 36, 34) is also a violation: {msg}")

# ---------------------------------------------------------------------------
section("5. Smallest failing n for k = 4, 5 by DP only")
for k, claimed in ((4, 78), (5, 96)):
    first_dp = None
    for n in range(1, claimed + 1):
        h = n // 2
        D = [None] + [bi_dp_numerator(n, k, i) for i in range(1, h + 1)]
        viol = [(t, k * t + 1, i) for t in range(2, 60) if k * t + 1 < h
                for i in range(k * t + 2, h + 1) if D[i] <= D[k * t + 1]]
        if viol:
            first_dp = n
            print(f"       k={k}: first failing n={n}, violations {viol}")
            break
    expect(first_dp == claimed, f"k={k}: DP-only smallest failing n = {first_dp} (claimed {claimed})")

# ---------------------------------------------------------------------------
section("6. Convention sensitivity: 'first half' = i <= ceil(n/2) (includes the middle component for odd n)")
# Yao 2011, p.10 says both 'first half components i <= ceil(n/2)' and 'i.e., n >= 2i'.
# Under the ceil reading the middle component of an odd-length line is admissible.
for (k, n, i, j) in [(3, 65, 33, 31), (3, 71, 36, 34), (4, 77, 39, 37), (5, 95, 48, 46), (12, 297, 149, 145)]:
    Di, Dj = bi_dp_numerator(n, k, i), bi_dp_numerator(n, k, j)
    Ni = N_table(k, n)
    same = (Di == bi_closed_numerator(n, k, i, Ni)) and (Dj == bi_closed_numerator(n, k, j, Ni))
    expect(2 * i == n + 1 and (j - 1) % k == 0 and (j - 1) // k >= 2 and Di < Dj and same,
           f"ceil-reading witness (k,n,i,j)={(k, n, i, j)}: i is the middle component, DP: I(i) < I(j) strictly: {Di < Dj}; closed form agrees: {same}")
first = None
for n in range(1, 73):
    if violations_234(n, 3, half="ceil"):
        first = n
        break
expect(first == 65, f"ceil reading, k=3: smallest failing n = {first} (vs 72 under n >= 2i)")
holes = [n for n in range(65, 80) if not violations_234(n, 3, half="ceil")]
print(f"       ceil reading, k=3: non-failing n in [65, 80): {holes}")

# ---------------------------------------------------------------------------
section("7. Lin/Con/k/n:G at p = 1/2 has the same BI as the F system (Yao states (2.34) for 'either F or G')")


def works_G(x, k):
    r = 0
    for b in x:
        r = r + 1 if b else 0
        if r >= k:
            return True
    return False


bad = 0
for k in (2, 3, 4):
    for n in range(1, 14):
        for i in range(1, n + 1):
            sG = sum((1 if x[i - 1] else -1) for x in product((0, 1), repeat=n) if works_G(x, k))
            bad += sG != bi_bruteforce_half(n, k, i)
expect(bad == 0, "G-system BI numerator == F-system BI numerator at p = 1/2 (k = 2..4, n <= 13, all i)")

print("\nSUMMARY:", "ALL CHECKS PASSED" if not FAIL else f"{len(FAIL)} FAILURES")
sys.exit(1 if FAIL else 0)
