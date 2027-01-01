"""Exact inverse and forward worst counts for unrestricted page sharing.

    python -B scripts/shared_retention.py --retain 100 --budget 4
    python -B scripts/shared_retention.py --population 32
    python -B scripts/shared_retention.py

No arguments runs the independent replay. The other modes use integers only.
"""
import argparse
from fractions import Fraction
from functools import lru_cache
import json
from math import isqrt
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/retention.json"


def minimum_population(n, q=1, budget=1):
    """Least nominal-plus-joint-feasible population guaranteeing n survivors."""
    if n < 0 or q < 1 or budget < 1:
        raise ValueError("Require n >= 0, q >= 1 and budget >= 1")
    if n <= budget:
        return n
    j = max(q, (1+isqrt(1+4*((n-1)//budget)))//2)
    h = (n+j-1)//j
    while j > q:
        j -= 1
        h = (n+(j+1)*(budget-1+h)+2*j)//(2*j+1)
    return n+h


def worst_omissions(m, q=1, budget=1):
    """Worst loss over eligible launches of m jobs with unrestricted fanout."""
    if m < 0 or q < 1 or budget < 1:
        raise ValueError("Require m >= 0, q >= 1 and budget >= 1")
    a, b = 0, m+1
    while b-a > 1:
        mid = (a+b)//2
        if minimum_population(mid, q, budget) > m:
            b = mid
        else:
            a = mid
    return m-a


def run():
    counts = dict(forward=0, inverse=0, rational_bounds=0, breakpoints=0)
    for g in (1, 2, 3, 4, 8, 16, 29, 64, 100):
        # Original finite recurrence evaluated directly, without binary search.
        @lru_cache(maxsize=None)
        def original(m, q):
            if m < 2:
                return 0
            N = (m+q)//(q+1)
            best = min(g, N)
            for e in range(1, m//(q+1)+1):
                best = max(best, min(e+original(m-e, q+1), N-max(0, e-g)))
            return best
        for q in range(1, 13):
            retained = []
            for m in range(202):
                loss = min(max(0, m-g), original(m, q))
                assert worst_omissions(m, q, g) == loss
                retained.append(m-loss)
                counts["forward"] += 1
            for n in range(101):
                required = minimum_population(n, q, g)
                assert retained.index(n) == required
                counts["inverse"] += 1
                if n <= g:
                    continue
                j = q
                while g*j*(j+1) < n:
                    j += 1
                estimate = Fraction(n, j)
                for a in range(j-1, q-1, -1):
                    estimate = (n+(a+1)*(g+estimate))/(2*a+1)
                assert n+estimate-2 < required < n+estimate+1
                counts["rational_bounds"] += 1
        for j in range(1, 101):
            n = g*j*(j+1)
            assert minimum_population(n, j, g) == n + g*(j+1)
            next_one = minimum_population(n+1, j, g)
            assert next_one >= n+g*(j+1)
            assert Fraction(n + (j+1)*(g + Fraction(n, j+1)), 2*j+1) == Fraction(n, j)
            counts["breakpoints"] += 1
        original.cache_clear()
    table = [[g, minimum_population(100, 1, g)] for g in (1, 2, 4, 8, 16, 25, 50, 99, 100)]
    large = [[n, minimum_population(n)] for n in (1000, 10000, 10**6, 10**9, 10**12)]
    return dict(audits=counts, target_100=table, one_extension=large)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Unrestricted sharing, one tick per overrunning job")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--retain", type=int, help="target survivors")
    target.add_argument("--population", type=int, help="eligible launch size")
    parser.add_argument("--q", type=int, default=1, help="private floor")
    parser.add_argument("--budget", type=int, default=1, help="simultaneous extension limit")
    args = parser.parse_args()
    if args.retain is not None:
        print(minimum_population(args.retain, args.q, args.budget))
    elif args.population is not None:
        print(worst_omissions(args.population, args.q, args.budget))
    else:
        if not __debug__:
            raise SystemExit("Enable assertions")
        assert run() == json.loads(OUTPUT.read_text())
        print("PASS inverse population, forward loss and proportional-budget regimes")
