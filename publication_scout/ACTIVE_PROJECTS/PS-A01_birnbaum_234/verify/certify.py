"""Standalone verifier (Python, integers/fractions only, no third-party packages) for the certificates of
PROOF_DRAFT.md: each record (k, n, i, j) claims that conjecture (2.34) fails, i.e. j = t*k + 1 with t >= 2, j < i,
n >= 2i (both in the first half), and I_n(i) < I_n(j) at p = 1/2 for the Lin/Con/k/n:F system.
N(m) (strings of length m with no k consecutive zeros) is computed here with the order-(k+1) recursion
N(m) = 2 N(m-1) - N(m-k-1) (m > k), N(m) = 2^m (m < k), N(k) = 2^k - 1 -- a different formula from the discovery code.
Birnbaum importance is computed from Lemma 0, I_n(x) = (R(x-1) R(n-x) - R(n)) / q with R(m) = N(m)/2^m, q = 1/2, as
exact fractions. Self-tests: N against brute-force enumeration; Lemma 0 against brute-force BI (definition) for small n.
Usage: python3 verify/certify.py certificates/first_counterexamples.json"""
import sys, json, math
from fractions import Fraction as Fr
from itertools import product


def N_table(k, M):
    N = []
    for m in range(M + 1):
        if m < k: N.append(2 ** m)
        elif m == k: N.append(2 ** k - 1)
        else: N.append(2 * N[m - 1] - N[m - k - 1])
    return N


def works(bits, k):  # bits: tuple of 0/1 (1 = component works); system works iff no k consecutive failures
    run = 0
    for b in bits:
        run = 0 if b else run + 1
        if run >= k: return False
    return True


def bi_formula(N, n, x):
    R = lambda m: Fr(N[m], 2 ** m)
    return (R(x - 1) * R(n - x) - R(n)) / Fr(1, 2)


def self_test():
    for k in range(1, 6):
        N = N_table(k, 14)
        for m in range(0, 15):
            assert N[m] == sum(works(b, k) for b in product((0, 1), repeat=m)), ("N", k, m)
    for k in range(2, 5):
        for n in range(k, 13):
            N = N_table(k, n)
            for x in range(1, n + 1):
                tot = Fr(0)
                for b in product((0, 1), repeat=n - 1):
                    up = b[:x - 1] + (1,) + b[x - 1:]; down = b[:x - 1] + (0,) + b[x - 1:]
                    tot += works(up, k) - works(down, k)
                assert tot / 2 ** (n - 1) == bi_formula(N, n, x), ("BI", k, n, x)
    print("self-test passed: N vs enumeration (k 1..5, m <= 14); Lemma 0 vs definition (k 2..4, n <= 12, all x)")


def check(rec):
    k, n, i, j = rec["k"], rec["n"], rec["i"], rec["j"]
    t, r = divmod(j - 1, k)
    assert r == 0 and t >= 2, "j is not tk+1 with t >= 2"
    conv = rec.get("convention", "floor")          # 'floor': n >= 2i ; 'ceil': i <= ceil(n/2)  (Yao 2011, p. 10, states both)
    assert j < i and (2 * i <= n if conv == "floor" else i <= (n + 1) // 2), "ranges violated (first-half convention)"
    N = N_table(k, n)
    Ii, Ij = bi_formula(N, n, i), bi_formula(N, n, j)
    assert Ii < Ij, "no violation"
    g = (Ij - Ii) / Ij
    return t, math.log10(g.numerator) - math.log10(g.denominator)


if __name__ == "__main__":
    self_test()
    recs = json.load(open(sys.argv[1]))
    for rec in recs:
        t, g = check(rec)
        print(f"k={rec['k']:2d} n={rec['n']:4d} i={rec['i']:4d} j={rec['j']:4d} (t={t:2d}): I_n(i) < I_n(j) at p=1/2  VERIFIED"
              f"  (log10 relative gap {g:.2f})")
    print(f"ALL {len(recs)} CERTIFICATES VERIFIED")
