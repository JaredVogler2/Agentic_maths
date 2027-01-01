"""Independent checks. Uses job fields but none of the main solver routines."""
from functools import lru_cache
from itertools import combinations, product
from math import ceil


@lru_cache(None)
def direct(profile, block, gamma):
    """Literal integer lengths and all integer instants, for small jobs."""
    if not profile:
        return (0, 0, 0)
    n = len(profile)
    horizon = max(j[2] for j in profile)
    load = [[ceil((p + t) / block) for t in range(horizon + 1)]
            for p, _, _ in profile]

    def realized(end, keep):
        return max(sum(load[i][t] for i in keep if end[i] >= t)
                   for t in range(1, horizon + 1))

    low = tuple(j[1] for j in profile)
    high = tuple(j[2] for j in profile)
    nom = realized(low, range(n))
    tail = max(realized(high, keep)
               for keep in combinations(range(n), min(n, gamma)))
    robust = max(realized(end, range(n)) for end in product(
        *(range(d, u + 1) for _, d, u in profile))
                 if sum(a != b for a, b in zip(end, low)) <= gamma)
    return nom, tail, robust


def capacities(profile, block, gamma):
    """Least capacity for each output size, by exhaustive subset enumeration."""
    n = len(profile)
    result = []
    for size in range(n + 1):
        costs = [direct(p, block, gamma) for p in combinations(profile, size)]
        result.append(tuple(min(col) for col in zip(*costs)))
    return result


def pressure(jobs, block, gamma):
    """Second implementation of the endpoint formula, with slack tests."""
    nominal = 0
    worst = 0
    for t in set(a.u for a in jobs) | set(a.d for a in jobs):
        base = sum(ceil((a.p + t) / block) for a in jobs if t <= a.d)
        extra = [ceil((a.p + t) / block) for a in jobs if a.d < t <= a.u]
        nominal = max(nominal, base)
        worst = max(worst, base + sum(sorted(extra)[-gamma:]))
    return nominal, worst


def audit_optimum(jobs, kept, block, gamma, capacity, full_load):
    """A feasible witness and infeasibility of every subset one job larger."""
    assert set(kept).issubset(jobs)
    assert len(set(kept)) == len(kept)
    assert pressure(jobs, block, gamma) == (capacity, full_load)
    if len(kept) == len(jobs):
        assert full_load <= capacity
        return 0
    assert pressure(kept, block, gamma)[1] <= capacity
    if len(kept) + 1 == len(jobs):
        assert full_load > capacity
        return 1
    count = 0
    for larger in combinations(jobs, len(kept) + 1):
        assert pressure(larger, block, gamma)[1] > capacity
        count += 1
    return count
