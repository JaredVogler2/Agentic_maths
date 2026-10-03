#!/usr/bin/env python3
"""Red-team checks of F04 (PS-L023): Delta(1,n) <= B(n) = w1 - w2 L(n), Lemmas A-D, and an explicit Lemma E.

Everything acceptance-relevant is exact (Fraction). The analytic majorant in Lemma E' (power with real exponent)
is evaluated with mpmath at 60 digits and reported with its margin (it is not an acceptance criterion of F04
itself; the exact identity it rests on is checked exactly).
Usage: python3 check_F04.py [NSETS] [NMAX]
"""
import random
import sys
from fractions import Fraction as F
import mpmath as mp
from rt_dp import solve_fast, solve

mp.mp.dps = 60
NSETS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 200
random.seed(4041003)


def rq(lo=1, hi=30, dhi=12):
    return F(random.randint(lo, hi), random.randint(1, dhi))


def L_direct(n, a, al):
    """L(n) = sum_{j<n} a/(a+j) prod_{i=j+1}^{n} i/(i+al), straight from the F04 definition."""
    s = F(0)
    for j in range(n):
        p = F(1)
        for i in range(j + 1, n + 1):
            p *= F(i) / (i + al)
        s += a / (a + j) * p
    return s


def gen(kind):
    mu1, mu2, g1, g2, w1, w2 = (rq() for _ in range(6))
    if kind == "mu1<mu2":
        mu1, mu2 = min(mu1, mu2), max(mu1, mu2)
    elif kind == "w1<w2":
        w1, w2 = min(w1, w2), max(w1, w2)
    elif kind == "C1fail":  # w1 mu1 < w2 mu2, by a modest margin
        w1 = w2 * mu2 / mu1 * F(random.randint(70, 97), 100)
    elif kind == "C1tight":
        w1 = w2 * mu2 / mu1 * F(random.randint(990, 999), 1000)
    elif kind == "gcommon":
        g2 = g1
    return (mu1, mu2, g1, g2, w1, w2)


# --- 0. model sanity: CGL Table 1 published counterexamples, exact values recorded in F01 ---
t1 = [(("0.7146", "0.8717", "0.4053", "0.4541", "0.6819", "0.5551"), (1, 3),
       F("-544669054659337117555678208389/1958030982636050951886661437600000")),
      (("0.1426", "0.1243", "0.7188", "0.4059", "0.3377", "0.3787"), (1, 3),
       F("-263805627965393794281268400727/318135152935593105603664361500000"))]
for ps, st, val in t1:
    p = tuple(F(x) for x in ps)
    _, D, _ = solve(p, st[0], st[1], "law")
    assert D[st] == val, (ps, D[st])
print("[model] CGL Table 1 rows 1-2: my 'law' DP reproduces the F01 exact Delta at (1,3): 2 values")

kinds = ["general", "mu1<mu2", "w1<w2", "C1fail", "C1tight", "gcommon"]
n_sets = n_states = n_lemA = n_lemC = n_Bid = n_Ldir = n_Lrec = n_Eid = 0
n_cross = 0
min_gap = None
witness = []
lemE_worst = mp.mpf(0)
for s in range(NSETS):
    kind = kinds[s % len(kinds)]
    p = gen(kind)
    mu1, mu2, g1, g2, w1, w2 = p
    a, al = mu2 / g2, mu1 / g2
    R, D, C = solve_fast(p, 1, NMAX)
    if s < 12:  # cross-check the fast recursion against the forward 'race' law on a 1 x 40 strip
        R2, D2, _ = solve(p, 1, 40, "race")
        assert all(D2[k] == D[k] for k in D2)
        n_cross += len(D2)
    # Lemma A: R(0,k) = w2 sum_{j<k} a/(a+j)
    f = [F(0)]
    for k in range(1, NMAX + 1):
        f.append(f[-1] + w2 * a / (a + k - 1))
        assert R[(0, k)] == f[k]
        n_lemA += 1
        assert R[(1, k)] >= R[(0, k)]  # Lemma C
        n_lemC += 1
    L = [F(0)]
    for n in range(1, NMAX + 1):
        L.append(F(n) / (n + al) * (L[-1] + a / (a + n - 1)))  # my recursion (derived in the report)
        n_Lrec += 1
        B = w1 + C[1][(0, n)] - R[(0, n)]
        assert B == w1 - w2 * L[n]           # Lemma D identity (via DP), equals w1 - w2 L(n)
        n_Bid += 1
        if n <= 25 and s < 40:
            assert L_direct(n, a, al) == L[n]
            n_Ldir += 1
        d = D[(1, n)]
        assert d <= B, (p, n)                # the F04 inequality
        gap = B - d
        min_gap = gap if min_gap is None else min(min_gap, gap)
        n_states += 1
    # Lemma E': exact identity D_n = P(0,n) D_0 + sum_{k=1}^n P(k,n) e_k, P(k,n)=prod_{i=k+1}^n i/(i+al),
    # e_k = a(1-a)/((k+al)(a+k-1)), D_n = L(n) - a/al; then majorant with P(k,n) <= ((k+1+al)/(n+1+al))^al.
    for n in (1, 7, 50, NMAX):
        P = [F(1)] * (n + 1)
        for k in range(n - 1, -1, -1):
            P[k] = P[k + 1] * F(k + 1) / (k + 1 + al)
        rhs = P[0] * (-a / al) + sum(P[k] * a * (1 - a) / ((k + al) * (a + k - 1)) for k in range(1, n + 1))
        assert L[n] - a / al == rhs
        n_Eid += 1
        alm, am = mp.mpf(al.numerator) / al.denominator, mp.mpf(a.numerator) / a.denominator
        maj = ((1 + alm) / (n + 1 + alm)) ** alm * am / alm + sum(
            ((k + 1 + alm) / (n + 1 + alm)) ** alm * am * abs(1 - am) / ((k + alm) * (am + k - 1))
            for k in range(1, n + 1))
        for k in range(0, n + 1):  # the product majorant itself, k = 0..n
            assert mp.mpf(P[k].numerator) / P[k].denominator <= ((k + 1 + alm) / (n + 1 + alm)) ** alm * (1 + mp.mpf(10) ** -50)
        actual = abs(mp.mpf((L[n] - a / al).numerator) / (L[n] - a / al).denominator)
        assert actual <= maj * (1 + mp.mpf(10) ** -50)
        lemE_worst = max(lemE_worst, actual / maj)
    # witnesses when C1 fails
    if w1 * mu1 < w2 * mu2:
        nstar = next((n for n in range(1, NMAX + 1) if w1 - w2 * L[n] < 0), None)
        if nstar is not None:
            assert D[(1, nstar)] < 0
            witness.append((s, kind, nstar))
    n_sets += 1

print("[F04] parameter sets: %d (kinds %s), n <= %d" % (n_sets, kinds, NMAX))
print("[F04] Delta(1,n) <= w1 - w2 L(n) checked exactly at %d states; min slack B-Delta = %.3e (>= 0)"
      % (n_states, float(min_gap)))
print("[F04] Lemma A checks %d, Lemma C checks %d, Lemma D identity B = w1 + W1(0,n) - R(0,n) = w1 - w2 L(n): %d, "
      "L direct-sum vs recursion: %d" % (n_lemA, n_lemC, n_Bid, n_Ldir))
print("[F04] fast-vs-race DP cross-check Delta values: %d" % n_cross)
print("[F04] Lemma E' exact error-representation identities: %d; majorant holds, worst |D_n|/majorant = %s"
      % (n_Eid, mp.nstr(lemE_worst, 6)))
c1f = sum(1 for s in range(n_sets) if True)
print("[F04] C1-violating sets with B(n*)<0 for some n* <= %d: %d witnesses, Delta(1,n*) < 0 confirmed exactly "
      "for all; largest n* = %s" % (NMAX, len(witness), max((w[2] for w in witness), default=None)))
assert n_sets == NSETS and n_states == NSETS * NMAX
