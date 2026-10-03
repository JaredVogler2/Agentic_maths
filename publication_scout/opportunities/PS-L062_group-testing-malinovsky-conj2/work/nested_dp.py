"""PS-L062 implementation A: exact optimum over ALL nested group-testing procedures
(Sobel-Groll 1959 class as quoted in Malinovsky 2020 p.3), plus GPTA (Malinovsky 2020 Def. 1) for every order.

State (B, D): B = binomial set (prior, independent), D = contaminated set (>=1 defective, else prior), disjoint
bitmasks over units 0..N-1. Classified units are the rest. Number type is generic (Fraction or float).

V(empty, empty) = 0.
D nonempty (|D|>=2): test proper nonempty D' of D.
   P(D' positive | D contaminated) = (1 - Q(D')) / (1 - Q(D)).
   positive -> (B u (D - D'), D');  negative -> (B, D - D')  (|D - D'| = 1 -> classified, i.e. (B, empty)).
D empty: test nonempty B' of B: negative (prob Q(B')) -> (B - B', empty); positive -> (B - B', B')
   (|B'| = 1 -> classified).
"""
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
import sys

sys.setrecursionlimit(100000)


def submasks(m):
    s = m
    while s:
        yield s
        s = (s - 1) & m


def make_solver(q, maxsize=None, one=1):
    """q: list of probabilities of being good. maxsize: restrict tests from B to size<=maxsize (None = all)."""
    N = len(q)
    full = (1 << N) - 1
    Q = [one] * (1 << N)
    for m in range(1, 1 << N):
        low = m & -m
        i = low.bit_length() - 1
        Q[m] = Q[m ^ low] * q[i]
    pc = [bin(m).count("1") for m in range(1 << N)]

    @lru_cache(maxsize=None)
    def V(B, D):
        if D == 0:
            if B == 0:
                return 0 * one
            best = None
            for Bp in submasks(B):
                if maxsize is not None and pc[Bp] > maxsize:
                    continue
                rest = B ^ Bp
                qn = Q[Bp]
                vneg = V(rest, 0)
                vpos = V(rest, 0) if pc[Bp] == 1 else V(rest, Bp)
                val = 1 + qn * vneg + (1 - qn) * vpos
                if best is None or val < best:
                    best = val
            return best
        # D contaminated, |D| >= 2
        best = None
        den = 1 - Q[D]
        for Dp in submasks(D):
            if Dp == D:
                continue
            rest = D ^ Dp
            ppos = (1 - Q[Dp]) / den
            vpos = V(B | rest, 0) if pc[Dp] == 1 else V(B | rest, Dp)
            vneg = V(B, 0) if pc[rest] == 1 else V(B, rest)
            val = 1 + ppos * vpos + (1 - ppos) * vneg
            if best is None or val < best:
                best = val
        return best

    return V, full


def gpta_cost(q, order, one=1):
    """Expected tests of GPTA with initial order (list of unit indices). Returned unit goes to the FRONT."""
    @lru_cache(maxsize=None)
    def E(left, k):
        # left: index of returned unit or -1; k: position in order of next fresh unit
        rem = [left] if left >= 0 else []
        rem += list(order[k:k + 2 - len(rem)])
        nk = k + (2 - (1 if left >= 0 else 0))
        if not rem:
            return 0 * one
        if len(rem) == 1:
            return 1 + 0 * one
        a, b = rem
        nk = k + (1 if left >= 0 else 2)
        # test {a,b}; if positive test the one with larger q (ties: first)
        if q[b] > q[a]:
            a, b = b, a
        qa, qb = q[a], q[b]
        # negative: qa*qb -> E(-1,nk) ; positive and a good: (1-qb)*qa -> 2 + E(-1,nk);
        # a defective: (1-qa) -> 2 + E(b, nk)
        return (qa * qb * (1 + E(-1, nk)) + qa * (1 - qb) * (2 + E(-1, nk))
                + (1 - qa) * (2 + E(b, nk)))
    return E(-1, 0)


def gpta_best(q, one=1):
    N = len(q)
    best, arg = None, None
    for perm in permutations(range(N)):
        if N >= 2 and perm[0] > perm[1]:
            continue  # first pair is symmetric
        c = gpta_cost(q, perm, one)
        if best is None or c < best:
            best, arg = c, perm
    return best, arg


def pairwise_adaptive(q, one=1):
    """Optimal adaptive pairwise policy: state (leftover or -1, remaining fresh set); choose partner(s) adaptively,
    keeping GPTA's within-pair rule (test the larger-q unit). Lower bound for every GPTA order."""
    N = len(q)

    @lru_cache(maxsize=None)
    def W(left, R):
        cand = []
        units = [i for i in range(N) if R >> i & 1]
        if left < 0:
            if not units:
                return 0 * one
            if len(units) == 1:
                return 1 + 0 * one
            pairs = [(a, b) for ai, a in enumerate(units) for b in units[ai + 1:]]
        else:
            if not units:
                return 1 + 0 * one
            pairs = [(left, b) for b in units]
        best = None
        for (a, b) in pairs:
            R2 = R & ~(1 << a) & ~(1 << b)
            x, y = (a, b) if q[a] >= q[b] else (b, a)
            qa, qb = q[x], q[y]
            val = (qa * qb * (1 + W(-1, R2)) + qa * (1 - qb) * (2 + W(-1, R2)) + (1 - qa) * (2 + W(y, R2)))
            if best is None or val < best:
                best = val
        return best
    return W(-1, (1 << N) - 1)
