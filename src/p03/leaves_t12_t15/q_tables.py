"""Gallai-join tables: minimum possible e(Q) for a 9-critical Q on t vertices, over all decompositions
Q = K_a v F_1 v ... v F_r (F_j k_j-critical with connected complement, so n_j >= 2k_j - 1 (Gallai), k_j >= 3,
k_j = 3 means F_j = odd cycle C_{n_j}, n_j >= 5).  Edge lower bounds for F_j (k >= 4): max of the min-degree bound
ceil((k-1)n/2) (+1 if a (k-1)-regular graph would be forced: Brooks), Kostochka-Yancey, and Gallai f_k(n) when
k+2 <= n <= 2k-1.  Prints every decomposition whose lower bound is <= the budget."""
import itertools, math, sys

def C2(n): return n * (n - 1) // 2
def KY(k, n): return math.ceil(((k + 1) * (k - 2) * n - k * (k - 3)) / (2 * (k - 1)))
def f(k, n): return C2(n) - (n - k) ** 2 - 1

def emin(k, n):
    if k == 3: return n if n % 2 == 1 and n >= 5 else None
    b = math.ceil((k - 1) * n / 2)
    if (k - 1) * n % 2 == 0: b += 1            # (k-1)-regular k-critical => K_k (Brooks), impossible here
    b = max(b, KY(k, n))
    if k + 2 <= n <= 2 * k - 1: b = max(b, f(k, n))
    return b

def factor_multisets(ksum, nsum, kmin=3):
    """multisets of (k, n) with sum k = ksum, sum n = nsum, n >= 2k-1"""
    if ksum == 0:
        if nsum == 0: yield []
        return
    for k in range(kmin, ksum + 1):
        for n in range(2 * k - 1, nsum + 1):
            for rest in factor_multisets(ksum - k, nsum - n, k):
                if rest and (rest[0][0] == k and rest[0][1] < n): continue
                yield [(k, n)] + rest

def table(t, budget):
    rows = []
    for a in range(0, 9):
        for fs in factor_multisets(9 - a, t - a):
            e = C2(a) + a * (t - a)
            ok = True
            for k, n in fs:
                em = emin(k, n)
                if em is None: ok = False; break
                e += em
            if not ok: continue
            e += sum(n1 * n2 for (k1, n1), (k2, n2) in itertools.combinations(fs, 2))
            rows.append((e, a, fs))
    rows.sort()
    return [r for r in rows if r[0] <= budget], rows

for t, budget in ((12, 57), (15, 69)):
    ok, rows = table(t, budget)
    print(f't={t}: {len(rows)} decompositions; those with lower bound <= {budget}: {ok}')
