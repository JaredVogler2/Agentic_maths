"""Negative controls and independent z cross-check for the red-team replicator."""
import random, itertools, subprocess
from fractions import Fraction
from collections import Counter
from lp_certify import certify, lp_float, min_pattern_cost

def z_brute(L, items):
    # independent exact z: recursive search over the bin containing the largest remaining item
    items = sorted(items, reverse=True)
    best = [0]
    def rec(rem, k):
        if k + sum(rem) // L <= best[0]: return
        best[0] = max(best[0], k)
        if not rem: return
        first = rem[0]; rest = rem[1:]
        # bin containing `first`, OR discard `first`
        idx = range(len(rest))
        for r in range(0, len(rest) + 1):
            for comb in itertools.combinations(idx, r):
                s = first + sum(rest[i] for i in comb)
                if s >= L and all(s - rest[i] < L for i in comb):
                    rem2 = [rest[i] for i in idx if i not in comb]
                    rec(rem2, k + 1)
        rec(rest, k)
    rec(items, 0)
    return best[0]

ok = 0; fail = 0
# C1: published instance E1 (Martinovic preprint Remark 1): gap 43/42 must be FLAGGED
L = 42; items = [21] + [14] * 2 + [6] * 6
z = z_brute(L, items)
bound, val, st = certify(L, z, items)
print("C1 E1: z=", z, "float zLP=", val, "cert bound=", bound, "gap~", val - z)
if bound > z + 1: ok += 1; print("  C1 flagged (bound > z+1): OK")
else: fail += 1; print("  C1 NOT flagged: FAIL")
# C1b: E2 gap 20/21 must NOT be flagged, float gap ~ 20/21
L2 = 81; items2 = [62, 40, 37, 32, 29, 16, 9, 6, 6, 4]
z2 = z_brute(L2, items2); b2, v2, _ = certify(L2, z2, items2)
print("C1b E2: z=", z2, "zLP=", v2, "gap~", v2 - z2, "expected 20/21=", 20/21)
if abs((v2 - z2) - 20/21) < 1e-7 and b2 <= z2 + 1: ok += 1
else: fail += 1; print("  C1b FAIL")
# C2: residual instances with z deliberately decremented must be flagged
res = [list(map(int, l.split())) for l in open("/tmp/claude-0/rt34/resid.txt")]
random.seed(20261003); samp = random.sample(res, 200)
flag = sum(1 for v in samp if certify(v[0], v[1] - 1, v[2:])[0] > v[1])
print("C2 z-1 mutants flagged:", flag, "/ 200 (only those with true gap > 0 must flag; count reported)")
# C3: dual vector shrunk by 1% must fail the exact knapsack feasibility check
c3 = 0
for v in samp[:100]:
    c = Counter(v[2:]); lens = tuple(sorted(c)); b = [c[x] for x in lens]
    _, duals, _ = lp_float(v[0], lens, b)
    u = [max(Fraction(0), Fraction(d).limit_denominator(2000)) * Fraction(99, 100) for d in duals]
    if min_pattern_cost(v[0], lens, u) < 1: c3 += 1
print("C3 shrunk duals rejected:", c3, "/ 100"); ok += (c3 == 100); fail += (c3 != 100)
# C4: independent z on random instances from the WHOLE region (not only residuals) vs enum_ip
out = subprocess.run(["./zdump"], capture_output=True, text=True).stdout.split("\n")
rows = [list(map(int, l.split())) for l in out if l.strip()]
random.seed(7); s4 = random.sample(rows, 3000); mism = 0
for v in s4:
    if z_brute(v[0], v[2:]) != v[1]: mism += 1; print("  MISMATCH", v)
print("C4 z cross-check (C++ bitmask DP vs Python recursive):", len(s4), "instances,", mism, "mismatches")
ok += (mism == 0); fail += (mism != 0)
print("CONTROLS ok=%d fail=%d" % (ok, fail))
