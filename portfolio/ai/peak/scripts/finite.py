"""Finite repairs for simultaneous decoder cohorts.

The clipping pass stores the largest initial excesses of earlier processed
jobs at each endpoint. All arithmetic is exact. See Theorem 5 and Proposition 6.
"""
from fractions import Fraction
from math import isqrt

from .model import Job, late, pages, peak


def require_base(jobs, block, capacity, gamma, joint=True):
    if block < 1 or gamma < 1 or capacity < 0:
        raise ValueError("Require B >= 1, Gamma >= 1 and C >= 0")
    if len({j.i for j in jobs}) != len(jobs):
        raise ValueError("Job indices must be distinct")
    if peak(jobs, block, gamma, "nominal") > capacity:
        raise ValueError("Require nominal feasibility")
    if joint and peak(jobs, block, gamma, "tail") > capacity:
        raise ValueError("Require joint-cap feasibility")


def parameters(jobs, block):
    """Minimum first charge a and maximum extra pages r across any extension."""
    a = min((pages(j, 1, block) for j in jobs), default=1)
    delta = max((j.u - j.d for j in jobs), default=0)
    return a, (delta + block - 1) // block


def survivor_growth(jobs, block):
    """Maximum growth of a nominal survivor across another job's extension."""
    return max((Fraction(pages(i, min(i.d, j.u), block), pages(i, j.d, block))
                for j in jobs for i in jobs if min(i.d, j.u) > j.d),
               default=Fraction(1))


def longest(jobs, block, capacity, gamma):
    """Latest-deadline deletion. Nominal feasibility alone suffices.

    This construction allows all survivors to reach their caps simultaneously.
    """
    require_base(jobs, block, capacity, gamma, joint=False)
    ranked = late(jobs)
    _, r = parameters(jobs, block)
    balance = -len(jobs) * r
    k = 0
    while balance < 0:
        balance += pages(ranked[k], 1, block) + r
        k += 1
    return ranked[k:]


def reserve_choice(jobs, block, gamma):
    """A convenient K, a multiple of Gamma. Other K >= Gamma are valid."""
    a, r = parameters(jobs, block)
    if not r:
        return gamma
    return gamma * (1 + isqrt((len(jobs)*r - 1) // (gamma*a)))


def clipped(jobs, block, capacity, gamma, K):
    """Return retained jobs and (rejected job, triggering tick) witnesses.

    A final, separate deletion reserves K latest nominal jobs. A job that
    triggers rejection has not been inserted in the excess lists yet.
    """
    require_base(jobs, block, capacity, gamma)
    if not isinstance(K, int) or K < gamma:
        raise ValueError("Require integer K >= Gamma")
    a, _ = parameters(jobs, block)
    w = K * a // gamma
    ticks = sorted({t for j in jobs for t in (j.d, j.u)})
    load = {t: sum(pages(i, t, block) for i in jobs if i.d >= t) for t in ticks}
    top = {t: [] for t in ticks}
    kept, rejected = [], []
    for j in late(jobs):
        excess = pages(j, 1, block) - w + 1
        updates = {}
        if excess > 0:
            for t in ticks:
                if j.d < t <= j.u:
                    extra = sorted(top[t] + [excess], reverse=True)[:gamma]
                    if load[t] + sum(extra) > capacity:
                        rejected.append((j, t))
                        for s in ticks:
                            if s <= j.d:
                                load[s] -= pages(j, s, block)
                        break
                    updates[t] = extra
            else:
                top.update(updates)
                kept.append(j)
        else:
            kept.append(j)
    return kept[K:], rejected


def one_drop_example(m, block, gamma, min_prompt, delta):
    """Witnesses for the exact one-deletion threshold.

    The returned value is the loss of this particular construction. A value
    of two demonstrates failure of the one-deletion guarantee. Larger losses
    can occur in other cohorts with the same parameter restrictions.
    """
    if min(m, block, gamma, min_prompt, delta)<1:
        raise ValueError("Require positive parameters")
    first = (min_prompt+block)//block
    r = (delta+block-1)//block
    if gamma>=m:
        jobs = [Job(i,min_prompt,1,1) for i in range(m)]
        return jobs,m*first,0
    if gamma==m-1 or first>=(m-1)*r:
        jobs = [Job(i,block*first-1,1 if i==0 else 2,2) for i in range(m)]
        return jobs,max(m*first,(m-1)*(first+1)),1
    a = (m-1)*r-1
    L = a+r
    T = block*r+2
    p = block*a-1
    jobs = [Job(0,p+block,1,1+delta), Job(1,p,T-1,T)]
    jobs.extend(Job(i,p,T,T) for i in range(2,m))
    return jobs,(m-1)*L,2
