"""Independent four-user no-reset calculation with a history-dependent tie rule.

Reliabilities are 3/7 and 5/7. A common integer denominator is used for each
slot. Reversing the within-class label order after an odd number of successes
requires carrying that parity in each distribution.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb
import json


SUCCESS = (3, 3, 5, 5)
N = len(SUCCESS)
M = 3


@lru_cache(None)
def score(j, n):
    p = Q(SUCCESS[j], 7)
    q = 1 - p

    def cost(h):
        return q**(-h) / ((h + 2) * (h + 3))

    assert cost(n + 1) > cost(n)
    return p * (n * p * q**(-n - 1) / (n + 3) - sum(cost(h) for h in range(1, n + 1)))


@lru_cache(None)
def decisions(state):
    ages, parity = state
    order = sorted(range(N), key=lambda j: (-score(j, ages[j]), j // 2, -j if parity else j))
    return tuple(order[:M])


@lru_cache(None)
def transitions(state, tag, other):
    """Enumerate ordinary tagged marks, deleting histories that reset the tag."""
    ages, parity = state
    picked = decisions(state)
    ans = []
    for bits in product(range(2), repeat=M):
        z = [x + 1 for x in ages]
        mass = 1
        for i, reset in zip(picked, bits):
            a = 0 if i == other else SUCCESS[i]
            mass *= a if reset else 7 - a
            if reset:
                z[i] = 1
        if mass and z[tag] > 1:
            ans.append(((tuple(z), (parity + sum(bits)) % 2), mass))
    return tuple(ans)


@lru_cache(None)
def forced(state, tag, other):
    """Construct the transition on a smaller sample space with forced failures."""
    ages, parity = state
    picked = decisions(state)
    law = {((), parity): 1}
    for j in range(N):
        if j not in picked:
            choices = [(ages[j] + 1, 1, 0)]
        elif j in (tag, other):
            choices = [(ages[j] + 1, 7, 0)]
        else:
            choices = [(ages[j] + 1, 7 - SUCCESS[j], 0), (1, SUCCESS[j], 1)]
        law = {(part + (age,), (bit + b) % 2): mass * weight
               for (part, bit), mass in law.items() for age, weight, b in choices}
    assert sum(law.values()) == 7**M
    return tuple(law.items())


def run(start, tag, other, horizon, stats):
    ordinary = Counter({(start, 0): 1})
    dual = Counter({((start, 0), 0): 1})
    for t in range(1, horizon + 1):
        nxt = Counter()
        for state, prob in ordinary.items():
            for end, mass in transitions(state, tag, other):
                nxt[end] += mass * prob
        ordinary = nxt
        nxt = Counter()
        for (state, u), prob in dual.items():
            miss = int(tag not in decisions(state))
            for end, mass in forced(state, tag, other):
                nxt[end, u + miss] += mass * prob
        dual = nxt
        assert sum(dual.values()) == 7**(M * t)
        recovered = Counter()
        for (end, u), mass in dual.items():
            recovered[end] += mass * 7**u * (7 - SUCCESS[tag])**(t - u)
        assert recovered == Counter({end: m * 7**t for end, m in ordinary.items()})
        stats["state_mass_equalities"] += len(recovered)
        naive = 7**(M * t - t) * (7 - SUCCESS[tag])**t
        stats["dates_skip_correction_essential"] += int(sum(ordinary.values()) != naive)
        stats["subprobability_laws"] += 1
        if other != -1:
            stats["with_other"] += 1

        # A tag starting this far ahead can only be displaced by users
        # who have yet to succeed. At most one other user is forced.
        if score(tag, start[tag]) > max(score(j, horizon) for j in range(N)):
            for m in range(1, t + 1):
                count = (M - 1) * m
                if count <= N:
                    continue
                num = sum(comb(count, i) * 3**i * 4**(count - i) for i in range(N + 1))
                bound = Q(num, 7**count)
                tail = Q(sum(prob for (_, u), prob in dual.items() if u >= m), 7**(M * t))
                assert tail <= bound
                stats["nonvacuous_binomial_comparisons"] += 1
                stats["positive_idle_tail_cases"] += int(tail > 0)


def controls():
    stats = Counter()
    for tag in range(N):
        for other in range(-1, N):
            if tag == other:
                continue
            high = tuple(22 if j == tag else 31 for j in range(N))
            for start in [(1, 1, 1, 1), (2, 5, 1, 4), high]:
                run(start, tag, other, 7, stats)
    assert stats["dates_skip_correction_essential"] > 0
    return dict(stats)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(controls(), indent=2))
