"""Integer algorithms for one synchronous decoder batch. No simulation clocks."""
from dataclasses import dataclass
from fractions import Fraction
from math import ceil


@dataclass(frozen=True)
class Job:
    i: int               # distinct index, used only to break ties
    p: int               # input tokens
    d: int               # nominal output tokens
    u: int               # output cap

    def __post_init__(self):
        if self.p < 1 or self.u < self.d or self.d < 1:
            raise ValueError("Require p >= 1 and 1 <= d <= u")


def pages(j, t, block):
    return (j.p + t + block - 1) // block


def large(items):
    return sorted(items, key=lambda j: (-j.p, j.i))


def late(items):
    return sorted(items, key=lambda j: (-j.d, j.i))


def rows(jobs, gamma, mode="robust"):
    """Yield endpoint rows of the capacity system at a given subset."""
    if mode == "tail":
        for t in sorted({j.u for j in jobs}):
            yield t, large(j for j in jobs if j.u >= t)[:gamma]
    elif mode == "nominal":
        for t in sorted({j.d for j in jobs}):
            yield t, [j for j in jobs if j.d >= t]
    elif mode == "robust":
        for t in sorted({x for j in jobs for x in (j.d, j.u)}):
            active = [j for j in jobs if j.d >= t]
            additions = large(j for j in jobs if j.d < t <= j.u)[:gamma]
            yield t, active + additions
    else:
        raise ValueError(mode)


def peak_row(jobs, block, gamma, mode="robust"):
    best = (0, 0, [])
    for t, support in rows(jobs, gamma, mode):
        z = sum(pages(j, t, block) for j in support)
        if z > best[0]:
            best = (z, t, support)
    return best


def peak(jobs, block, gamma, mode="robust"):
    return peak_row(jobs, block, gamma, mode)[0]


def repair(jobs, block, capacity, gamma, mode="tail"):
    """Exact maximum size for either tail-only or nominal-only constraints."""
    if mode not in ("tail", "nominal"):
        raise ValueError(mode)
    deadline = (lambda j: j.u) if mode == "tail" else (lambda j: j.d)
    width = gamma if mode == "tail" else len(jobs)
    chosen = []
    for j in sorted(jobs, key=lambda item: (-deadline(item), item.i)):
        chosen = large(chosen + [j])
        z = sum(pages(a, deadline(j), block) for a in chosen[:width])
        if z > capacity:
            chosen.pop(0)
    return chosen


def robust_optimum(jobs, block, capacity, gamma):
    """Exact finite search with integer covering bounds. Exponential worst case.

    Each overfull row supplies a lower bound by dropping its heaviest entries.
    If that bound does not suffice, branch on one omission from its support.
    """
    visited = set()
    incumbent = []

    def visit(S):
        nonlocal incumbent
        if len(S) <= len(incumbent):
            return
        key = frozenset(j.i for j in S)
        if key in visited:
            return
        visited.add(key)
        z, t, row = peak_row(S, block, gamma)
        if z <= capacity:
            incumbent = S
            return
        row = large(row)
        cost = 0
        while z > capacity:
            z -= pages(row[cost], t, block)
            cost += 1
        for j in row:
            if len(S) - cost <= len(incumbent):
                break
            visit([a for a in S if a != j])

    visit(list(jobs))
    return incumbent


def growth(jobs, block):
    """Maximum cross-growth including the potentially overrunning job itself."""
    return max([Fraction(1)] + [
        Fraction(pages(j, min(i.u, j.u), block), pages(j, i.d, block))
        for i in jobs for j in jobs if min(i.u, j.u) > i.d
    ])


def triangular(m, gamma, block, first, final, horizon=None):
    """Two-cohort instance. Choose final >= 2 and 1 <= first < final."""
    from math import isqrt
    if gamma < 1 or m < 16 * gamma or first * block < 2 or first >= final:
        raise ValueError("Need m >= 16 gamma, positive prompts and growth")
    T = block * (final - first) + 1 if horizon is None else horizon
    p = block * first - 1
    assert (p + T + block - 1) // block == final
    h = max(0, isqrt(2 * gamma * m * (final - first) // final) - 2 * gamma)
    jobs = []
    for i in range(1, m + 1):
        extra = ((h - i) * final + gamma - 1) // gamma if i <= h else 0
        jobs.append(Job(i - 1, p + block * extra, 1 if i <= h else T, T))
    return jobs, (m - h) * final, h


def thin(jobs, m, block, capacity, gamma, w):
    """Last stage of both proofs. m is the original post-tail cohort size."""
    q = Fraction(gamma * w, capacity) + Fraction(1, m)
    if q > Fraction(1, 2):
        return []
    L = int(1 / q)
    K = ceil(Fraction((gamma + 1) * L, L - 1))
    survivors = []
    bins = {}
    for j in late(jobs)[K:]:
        z = pages(j, 1, block) * m
        if z > capacity:
            # c_j m/C in (2^b, 2^(b+1)].
            b = ((z - 1) // capacity).bit_length() - 1
            if bins.get(b, 0) < 4:
                bins[b] = bins.get(b, 0) + 1
                continue
        survivors.append(j)
    result = []
    for start in range(0, len(survivors), L):
        part = survivors[start:start + L]
        if len(part) == L:
            part.remove(large(part)[0])
        result.extend(part)
    return result


def construct(jobs, block, capacity, gamma, localized=False):
    """Both square-root constructions start with a nominally feasible batch.

    This routine returns the direct proof construction. For small batches its
    conservative reserves can empty the set. Retaining min(gamma, m) jobs of
    a tail-feasible batch is always a separate option.
    """
    if gamma < 1 or peak(jobs, block, gamma, "nominal") > capacity:
        raise ValueError("Require positive gamma and a nominally feasible cohort")
    base = repair(jobs, block, capacity, gamma)
    m = len(base)
    if m <= gamma:
        return base
    c = {j: pages(j, 1, block) for j in base}
    P = 0
    risk = working = base
    if localized:
        k = 1
        while gamma * k**3 < m:
            k += 1
        J = gamma * k
        P = Fraction(capacity, gamma * k**2)
        working = large(base)[J:]
        shield = set()
        total = 0
        risk = []
        for j in late(working):
            if c[j] > P:
                shield.add(j)
                total += c[j]
                if total * J >= gamma * capacity:
                    break
        working = [j for j in working if j not in shield]
        if total * J >= gamma * capacity:
            r = min(j.d for j in shield)
            # A decreases at completions, grows at page boundaries. Search
            # integer intervals by binary search to avoid a token-by-token scan.
            start = r + 1
            for end in sorted({j.d for j in base if j.d > r}):
                live = [j for j in base if j.d >= end]

                def tight(t):
                    return J * sum(pages(j, t, block) for j in live) > (J - gamma) * capacity

                if tight(end):
                    while start < end:
                        mid = (start + end) // 2
                        if tight(mid):
                            end = mid
                        else:
                            start = mid + 1
                    risk = [j for j in working if c[j] > P and j.d < start <= j.u]
                    break
                start = end + 1
    ranked = large(risk)
    # Common denominator C, then add the lower cutoff P only in the last stage.
    cost, h, top = min(
        (l * capacity + gamma * m * z, l, z)
        for l, z in enumerate([c[j] for j in ranked] + [0])
    )
    drop = set(ranked[:h])
    return thin([j for j in working if j not in drop],
                m, block, capacity, gamma, max(top, P))
