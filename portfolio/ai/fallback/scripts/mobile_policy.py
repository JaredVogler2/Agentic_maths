"""Exact bounds under a limit on mismatched requests reached before stopping.

Each row is (goal_classes, (arm_1, arm_2, ..., backup)). All arrays have
one entry per label. Each arm uses 1 for success, 0 for failure. Goal
classes are arbitrary hashable identifiers local to that row. Weight all
rows and labels equally. Score units are totals over rows times labels.
Each row may use a distinct coupling with uniform one-way label margins.
"""
from dataclasses import dataclass
from fractions import Fraction as F


def local(systems, group):
    """Greatest possible rescues and least all-failures, attained together."""
    m = len(group)
    f = [sum(1-arm[i] for i in group) for arm in systems]
    return min(*f[:-1], m-f[-1]), max(0, sum(f)-(len(f)-1)*m)


def capacities(goals, systems):
    m, h = len(goals), len(systems)
    if not (h >= 2 and m and all(len(row) == m and set(row) <= {0, 1} for row in systems)):
        raise ValueError("Require at least two binary arrays of equal positive length")
    by_goal = {}
    for i, g in enumerate(goals):
        by_goal.setdefault(g, []).append(i)
    r0, b0 = map(sum, zip(*(local(systems, group) for group in by_goal.values())))
    r, b = local(systems, range(m))
    assert r >= r0 and b <= b0
    return r0, b0, r-r0, b0-b


@dataclass(frozen=True)
class Envelope:
    rescue: int
    bad: int
    both: int
    extra_rescue: int
    extra_avoid: int
    size: int

    def segments(self, price):
        """Positive-slope pieces of the upper net frontier, in descending order."""
        price = F(price)
        if not 0 <= price <= 1:
            raise ValueError("Price must lie between zero and one")
        by_slope = {}
        for slope, length in ((F(1), self.both), (1-price, self.extra_rescue),
                              (price, self.extra_avoid)):
            if slope > 0 and length:
                by_slope[slope] = by_slope.get(slope, 0) + length
        return tuple(sorted(by_slope.items(), reverse=True))

    def baseline(self, price):
        return self.rescue-F(price)*(self.rescue+self.bad)

    def net(self, price, budget):
        """Greatest net total when the mean count of crossed requests is capped."""
        left = F(budget)
        if left < 0:
            raise ValueError("Budget must be nonnegative")
        total = self.baseline(price)
        for slope, length in self.segments(price):
            take = min(left, length)
            total += slope*take
            left -= take
        return total

    def first_break_even(self, price):
        """Smallest budget permitting a nonnegative net, or None if impossible."""
        deficit = -self.baseline(price)
        segments = self.segments(price)
        if deficit <= 0:
            return F(0)
        used = 0
        for slope, length in segments:
            if deficit <= length*slope:
                return used+deficit/slope
            deficit -= length*slope
            used += length
        return None


def envelope(rows, complement=False):
    """Use complement=True and price 1-p, then negate, for lower net at p."""
    shape = None
    size = rescue = bad = both = extra_rescue = extra_avoid = 0
    for goals, scores in rows:
        dimensions = (len(goals), len(scores))
        if shape is not None and shape != dimensions:
            raise ValueError("Use equal array dimensions throughout")
        shape = dimensions
        systems = tuple(scores)
        if complement:
            systems = systems[:-1] + (tuple(1-v for v in systems[-1]),)
        r, b, a, d = capacities(goals, systems)
        size += len(goals)
        rescue += r
        bad += b
        both += min(a, d)
        extra_rescue += max(0, a-d)
        extra_avoid += max(0, d-a)
    if not size:
        raise ValueError("Need at least one row")
    return Envelope(rescue, bad, both, extra_rescue, extra_avoid, size)


if __name__ == "__main__":
    # Two rows of a four-attempt cascade. Class names are local to each row.
    rows = [
        ("abc", [(0, 1, 1), (0, 0, 1), (0, 0, 1), (0, 1, 0)]),
        ("aab", [(0, 1, 0), (1, 0, 0), (0, 1, 1), (0, 0, 0)]),
    ]
    price = F(1, 4)
    upper = envelope(rows)
    print("Upper net totals for budgets 0, 1/2 and 1",
          *(upper.net(price, budget) for budget in (0, F(1, 2), 1)))
    print("First break-even budget", upper.first_break_even(price))
