"""Exact check (integers) of the uniform conjectures at a single rational p (a violation at one p refutes 'for all p').
With p = a/b, S(m) = b^m R(m) is an integer: S(m) = b S(m-1) - a (b-a)^k S(m-k-1) (m > k), S(m) = b^m (m < k),
S(k) = b^k - (b-a)^k. Then q*I_n(i) = R(i-1)R(n-i) - R(n), so b^n q I_n(i) = b*S(i-1)S(n-i) - S(n); comparing I_n(i)
with I_n(j) is comparing S(i-1)S(n-i) with S(j-1)S(n-j).
Usage: python3 notes/exact_small_p_check.py k a b NMAX"""
import sys
k, a, b, NMAX = map(int, sys.argv[1:5])
S = []
for m in range(NMAX + 1):
    if m < k: S.append(b ** m)
    elif m == k: S.append(b ** k - (b - a) ** k)
    else: S.append(b * S[m - 1] - a * (b - a) ** k * S[m - k - 1])
assert all(s > 0 for s in S)
P = lambda n, i: S[i - 1] * S[n - i]
report = {}
for n in range(2 * k + 1, NMAX + 1):
    h = n // 2
    for name, j in (("2.36", k + 1), ("2.35", 2 * k + 1)):
        if j + 1 > h: continue
        Pj = P(n, j)
        fails = [i for i in range(j + 1, h + 1) if not P(n, i) > Pj]
        if fails and name not in report:
            report[name] = (n, fails[:5], len(fails))
    for name, (i, j) in (("2.37", (2 * k + 2, 2 * k + 1)), ("2.38", (2 * k + 1, k + 1)), ("2.39", (3 * k + 2, 3 * k + 1))):
        if 2 * i <= n and not P(n, i) > P(n, j) and name not in report:
            report[name] = (n, [i], 1)
print(f"k={k}, p={a}/{b}, n <= {NMAX}: first failure per conjecture (n, some i, #i failing):", report if report else "none")
