"""Definition-level checker for 1 | r_j, p_j = p | sum w_j T_j (standard library only, exact integers).

check(p, jobs, starts) -> total weighted tardiness, or raises ValueError if the schedule is infeasible.
  jobs: list of (r, d, w) with integers; starts: list of integer (or Fraction) start times.
  Feasible iff s_j >= r_j for all j and the intervals [s_j, s_j + p) are pairwise disjoint.
  Objective = sum_j w_j * max(0, s_j + p - d_j)   (Chen-Hall Sec. 3, p. 6).
Deliberately independent of construct.py's cost(): different code, positional input, all-pairs overlap test.
"""


def check(p, jobs, starts):
    if p <= 0:
        raise ValueError("p must be positive")
    if len(jobs) != len(starts):
        raise ValueError("every job needs exactly one start")
    for (r, d, w), s in zip(jobs, starts):
        if w <= 0:
            raise ValueError("nonpositive weight")
        if s < r:
            raise ValueError(f"start {s} before release {r}")
    n = len(jobs)
    for a in range(n):
        for b in range(a + 1, n):
            sa, sb = starts[a], starts[b]
            if sa < sb + p and sb < sa + p:
                raise ValueError(f"jobs {a} and {b} overlap")
    return sum(w * max(0, s + p - d) for (r, d, w), s in zip(jobs, starts))
