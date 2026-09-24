"""Join-factor structures of k-critical graphs on n vertices with at most emax edges.
A k-critical graph = K_a v F_1 v ... v F_s with F_j k_j-critical, connected complement, k_j >= 3, |F_j| >= 2k_j - 1
(Gallai), a + sum k_j = k.  Edge lower bound per factor: odd cycle (k=3), else max(Gallai f_k (k+2<=n<=2k-1),
Kostochka-Yancey, min-degree).  Prints every structure whose lower bound is <= emax, with omega lower bound.
Usage: factor_table.py k n emax
"""
import sys, math, itertools
C = math.comb
def lb(k, m):
    if k == 3:
        return m if m % 2 == 1 and m >= 5 else None
    if m < 2 * k - 1:
        return None                      # connected complement needs >= 2k-1 vertices
    ky = math.ceil(((k + 1) * (k - 2) * m - k * (k - 3)) / (2 * (k - 1)))
    g = C(m, 2) - (m - k) ** 2 - 1 if k + 2 <= m <= 2 * k - 1 else 0
    return max(ky, g, math.ceil(m * (k - 1) / 2))
def parts(rem, mink):
    yield []
    for k in range(mink, rem + 1):
        for rest in parts(rem - k, k):
            yield [k] + rest
k, n, emax = map(int, sys.argv[1:4])
rows = []
for ks in parts(k, 3):
    a = k - sum(ks)
    if a < 0: continue
    if not ks:
        if a == n and C(n, 2) <= emax: rows.append((a, [], C(n, 2)))
        continue
    for ns in itertools.product(*[range(2 * kk - 1, n + 1) for kk in ks]):
        if a + sum(ns) != n: continue
        es = [lb(kk, m) for kk, m in zip(ks, ns)]
        if None in es: continue
        e = C(a, 2) + sum(es) + a * sum(ns) + sum(ns[i] * ns[j] for i in range(len(ns)) for j in range(i + 1, len(ns)))
        if e <= emax: rows.append((a, list(zip(ks, ns)), e))
for r in sorted(rows, key=lambda r: r[2]):
    print(f'K_{r[0]} v ' + ' v '.join(f'F[k={kk},n={m}]' for kk, m in r[1]), ' min edges', r[2])
