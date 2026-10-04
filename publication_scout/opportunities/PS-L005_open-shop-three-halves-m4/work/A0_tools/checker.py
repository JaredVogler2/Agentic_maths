"""Definition-level schedule checker (shares no code with the solvers).

check(P, starts, claimed_makespan) verifies:
  * every nonzero operation (i,j) has an integer start >= 0;
  * no two operations on the same machine overlap; no two operations of the same job overlap;
  * the makespan max(start+p) equals claimed_makespan.
beta_from_data(P) recomputes beta* = max(max machine load, max job length) from the matrix.
Uses fractions.Fraction for ratios. Returns a dict with counts of objects checked.
"""
from fractions import Fraction


def beta_from_data(P):
    m, n = len(P), len(P[0])
    L = max(sum(P[i][j] for j in range(n)) for i in range(m))
    D = max(sum(P[i][j] for i in range(m)) for j in range(n))
    return max(L, D)


def check(P, starts, claimed_makespan):
    m, n = len(P), len(P[0])
    nops = 0
    intervals = []
    for i in range(m):
        for j in range(n):
            if P[i][j] < 0 or int(P[i][j]) != P[i][j]:
                raise AssertionError("bad processing time")
            if P[i][j] == 0:
                continue
            key = (i, j)
            assert key in starts, f"missing op {key}"
            s = starts[key]
            assert isinstance(s, int) and s >= 0, f"bad start {key}"
            intervals.append((i, j, s, s + P[i][j]))
            nops += 1
    pairs = 0
    for a in range(len(intervals)):
        for b in range(a + 1, len(intervals)):
            i1, j1, s1, e1 = intervals[a]
            i2, j2, s2, e2 = intervals[b]
            if i1 == i2 or j1 == j2:
                pairs += 1
                assert e1 <= s2 or e2 <= s1, f"overlap {intervals[a]} {intervals[b]}"
    cmax = max([e for *_, e in intervals] + [0])
    assert cmax == claimed_makespan, f"makespan {cmax} != claimed {claimed_makespan}"
    b = beta_from_data(P)
    return {"ops_checked": nops, "pairs_checked": pairs, "makespan": cmax, "beta": b,
            "ratio": str(Fraction(cmax, b)) if b else "nan"}
