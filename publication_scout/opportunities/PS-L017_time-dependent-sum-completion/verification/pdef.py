"""Definition-level checker for problem (P) = 1|p_j(t) = 1 + alpha_j t|sum C_j (Gawiejnowicz & Kurc 2020, S1).

Model (S1 Sec. 1): jobs J0..Jn start at time 0, a_j = 1 + alpha_j > 1, C_0 = 1 (the first job starts at t = 0 and
p(0) = 1), C_j = C_{j-1} + p_{pi_j}(C_{j-1}) = 1 + a_{pi_j} C_{j-1}; objective sum_{j=0}^{n} C_j.

Everything here is exact (Python int / fractions.Fraction). This file shares no code with work/A1_exact_enum/venum.c.
The conditions (17) and (18) are coded literally from S1 Theorem 2, with S1's 1-based indexing of a = (a_1..a_n)
(the sequence after the fixed first element a_0).
"""
from fractions import Fraction
from itertools import permutations


def total_completion(seq):
    """seq = full schedule (a_{pi_0}, ..., a_{pi_n}) of coefficients a = 1 + alpha. Exact."""
    C = 1  # C_0: first job starts at time 0, p(0) = 1 + alpha*0 = 1
    tot = C
    for x in seq[1:]:
        C = C + (1 + (x - 1) * C)  # C_j = C_{j-1} + p_j(C_{j-1}),  p_j(t) = 1 + alpha_j t, alpha_j = a_j - 1
        tot += C
    return tot


def brute_force(avals):
    """All (n+1)! orders of the full coefficient list; no structural property assumed. Returns (opt, list of argmins)."""
    best, arg = None, []
    cnt = 0
    for p in permutations(avals):
        cnt += 1
        v = total_completion(p)
        if best is None or v < best:
            best, arg = v, [p]
        elif v == best:
            arg.append(p)
    return best, arg, cnt


def is_v_shaped(s):
    """S1 Definition 1 on a sequence s (0-based list)."""
    m = s.index(min(s))
    return all(s[k] >= s[k + 1] for k in range(m)) and all(s[k] <= s[k + 1] for k in range(m, len(s) - 1))


def prod(xs):
    r = 1
    for x in xs:
        r *= x
    return r


def cond17_18(a):
    """a = (a_1..a_n) as a 0-based Python list representing S1's 1-based a. Returns (m, D17, N18) with
    D17 = Delta_{1,m+1}(a) = sum_{j=1}^{m-1} prod_{k=j}^{m-1} a_k - sum_{i=m+2}^{n} prod_{k=m+2}^{i} a_k,
    N18 = nabla_{1,m-1}(a) = sum_{j=1}^{m-2} prod_{k=j}^{m-2} a_k - sum_{i=m+1}^{n} prod_{k=m+1}^{i} a_k,
    exactly as printed in S1 Theorem 2 (17), (18)."""
    n = len(a)
    A = lambda k: a[k - 1]  # 1-based access
    m = a.index(min(a)) + 1
    D17 = sum(prod(A(k) for k in range(j, m)) for j in range(1, m)) - \
        sum(prod(A(k) for k in range(m + 2, i + 1)) for i in range(m + 2, n + 1))
    N18 = sum(prod(A(k) for k in range(j, m - 1)) for j in range(1, m - 1)) - \
        sum(prod(A(k) for k in range(m + 1, i + 1)) for i in range(m + 1, n + 1))
    return m, D17, N18


def in_V_II(a):
    """S1 second necessary condition (Theorem 1/2): V-shaped, 1 < m < n, (17) D17 >= 0, (18) N18 <= 0."""
    if not is_v_shaped(a):
        return False
    m, D17, N18 = cond17_18(a)
    n = len(a)
    return 1 < m < n and D17 >= 0 and N18 <= 0


def v_shapes(rest):
    """All V-shaped orders of the distinct values `rest` (2^(len-1) of them): each non-minimal element goes left
    (non-increasing prefix) or right (non-decreasing suffix); the minimum sits between."""
    srt = sorted(rest, reverse=True)
    mn = srt[-1]
    others = srt[:-1]
    k = len(others)
    for mask in range(1 << k):
        L = [others[i] for i in range(k) if mask >> i & 1]
        R = [others[i] for i in range(k) if not mask >> i & 1]
        yield L + [mn] + R[::-1]


def theorem3_bounds_ok(a, m):
    """Exact check of S1 Theorem 3(i): d_n < m < g_n, d_n = n log u/(log u + log v), g_n = 1 + n log v/(log u+log v),
    u = min a_i, v = max a_i over a = (a_1..a_n). Equivalent exact forms (u, v > 1):
    d_n < m  <=>  u^(n-m) < v^m ;   m < g_n  <=>  u^(m-1) < v^(n-m+1)."""
    n = len(a)
    u, v = min(a), max(a)
    return (u ** (n - m) < v ** m), (u ** (m - 1) < v ** (n - m + 1))
