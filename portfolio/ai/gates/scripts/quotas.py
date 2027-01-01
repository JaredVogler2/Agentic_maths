"""Small exhaustive controls for QUOTAS.md. Standard library, no network."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import ceil
from pathlib import Path
import json

DATA = Path(__file__).resolve().parents[1] / "evidence"


def bits(n):
    return [1 << i for i in range(n)]


def masks(n, k):
    return [sum(sel) for sel in combinations(bits(n), k)]


def subpartitions(n, k):
    """All k nonempty disjoint groups, some rows may be unused."""
    for labels in product(range(k + 1), repeat=n):
        groups = [sum(1 << i for i, t in enumerate(labels) if t == v) for v in range(k)]
        if groups[0] and all(a < b for a, b in zip(groups, groups[1:])):
            yield groups


def exchange_failure(bases, units):
    for x, y in product(bases, repeat=2):
        if (x & ~y).bit_count() <= 1:
            continue
        adds = [u for u in units if u & y & ~x]
        for i in units:
            if i & x & ~y and not any(x ^ i ^ j in bases for j in adds):
                return x, y, i


def families():
    """Independent gate and completion enumerations for all small basis families."""
    totals = Counter()
    for n in range(1, 6):
        for k in range(1, n + 1):
            possible = masks(n, k)
            controls = []
            for groups in subpartitions(n, k):
                # The fixed opponent has one row of each group type. The remaining
                # A types can always receive credit, all types on an antichain.
                allowed = ((1 << n) - 1) ^ sum(groups)
                gates = [(allowed | sum(g), len(g)) for r in range(k + 1)
                         for g in combinations(groups, r)]
                deficiency = {b: k - sum(bool(g & b) for g in groups) for b in possible}
                controls.append((gates, deficiency))
            for selection in range(1, 1 << len(possible)):
                bases = {m for i, m in enumerate(possible) if selection >> i & 1}
                failure = exchange_failure(bases, bits(n))
                totals["nonmatroid" if failure else "matroid"] += 1
                smallest = [min((g & b).bit_count() for b in bases) for g in range(1 << n)]
                gaps = 0
                for gates, deficit in controls:
                    d = min(deficit[b] for b in bases)
                    l = max(smallest[g] - charge for g, charge in gates)
                    assert l <= d
                    gaps += d > l
                    totals["family_opponents"] += 1
                assert bool(gaps) == bool(failure)
                if failure:
                    x, y, i = failure
                    groups = [u for u in bits(n) if u & x & ~i] + [y & ~x]
                    d = (y & ~x).bit_count()
                    best = max(sum(bool(g & b) for g in groups) for b in bases)
                    # Mixture has (d-1)/d on x and 1/d on y. Match each B
                    # group independently up to its capacity, after scaling by d.
                    fractional = sum(min(d, (g & x).bit_count() * (d - 1)
                                             + (g & y).bit_count()) for g in groups)
                    assert best == k - 1 and fractional == d * best + 1
                    totals["strict_fractional_witness"] += 1
    return dict(totals)


def tiny_match(a, b, p, q):
    """Pick no pair, one of four pairs, or one of two permutations."""
    avail = [[b[j] & ~a[i] == 0 for j in (0, 1)] for i in (0, 1)]
    single = [q - p * (i != j) for i, j in product(range(2), repeat=2) if avail[i][j]]
    direct = 2 * q * int(avail[0][0] and avail[1][1])
    cross = 2 * (q - p) * int(avail[0][1] and avail[1][0])
    return 2 * q - max([direct, cross] + single)


def grid():
    """Every two-cell panel, two rows per arm per cell, one success per cell."""
    fields = list(combinations_with_replacement(range(4), 2))
    arms = list(product(fields, repeat=2))
    choices = [list(product(*a)) for a in arms]
    inputs = list(product(range(4), repeat=2))
    price_counts = {}
    curves = [[[] for _ in arms] for _ in arms]
    for p, q in [(0, 1), (1, 2), (1, 1), (1, 3), (2, 3)]:
        functions = [g for g in product(range(q+1), repeat=4)
                     if g[0] >= max(g[1:3]) and g[3] <= min(g[1:3])]
        gates = [(f, g) for f in functions for g in functions
                 if max(abs(x-y) for x, y in zip(f, g)) <= p]
        price_counts[f"{p}/{q}"] = len(gates)
        rows = {}
        for a in arms:
            (u, v), (x, y) = a
            rows[a] = ([min(f[u], f[v]) + min(g[x], g[y]) for f, g in gates],
                       [max(f[u], f[v]) + max(g[x], g[y]) for f, g in gates])
        values = {(a, b): tiny_match(a, b, p, q) for a in inputs for b in inputs}
        for i, a in enumerate(arms):
            for j, b in enumerate(arms):
                by_gate = max(u - v for u, v in zip(rows[a][0], rows[b][1]))
                complete = [values[x, y] for x in choices[i] for y in choices[j]]
                assert by_gate == min(complete)
                if q <= 2:
                    curves[i][j].append(tuple(c * (2 // q) for c in complete))
    positive = 0
    for line in curves:
        for obs in line:
            lo, mid, hi = [min(t) for t in obs]
            gap = F(2 * mid - lo - hi, 4)
            regret = min(max(x - lo, y - mid, z - hi) for x, y, z in zip(*obs))
            assert 0 <= F(regret, 2) <= ceil(gap)
            positive += regret > 0
    assert positive > 0
    return {"panels": len(arms)**2, "gate_counts": price_counts,
            "gate_matching_comparisons": len(arms)**2 * len(price_counts),
            "panels_requiring_positive_regret": positive}


def covers():
    tested = 0
    for n in range(1, 6):
        edges = list(combinations(bits(n), 2))
        for flags in range(1 << len(edges)):
            subset = [e for j, e in enumerate(edges) if flags >> j & 1]
            opt = min(c.bit_count() for c in range(1 << n)
                      if all(c & (x | y) for x, y in subset))
            # Enumerate edges' arm-A success slots and count distinct target types.
            best = min(len(set(s)) for s in product(*subset))
            assert opt == best
            tested += 1
    return tested


def cycles():
    for length in range(2, 20, 2):
        def walk(i, seen, selected):
            if i == length:
                yield selected
                return
            for v in (i, (i+1) % length):
                if v not in seen:
                    yield from walk(i+1, seen | {v}, selected | ({v} if i % 2 == 0 else set()))

        assert list(walk(0, set(), set())) == [set(range(0, length, 2)), set(range(1, length, 2))]
    tested, unsat = 0, 0
    # Literal number 2*i+b is satisfied when variable i has value b.
    clauses = list(combinations_with_replacement(range(4), 3))
    for length in range(1, 4):
        for formula in combinations_with_replacement(clauses, length):
            rows = [[], []]
            for label, clause in enumerate(formula):
                for lit in clause:
                    good = lit % 2
                    rows[lit // 2].append(tuple(label if b == good else -1 for b in (0, 1)))
            pooled = Counter(t for block in rows for pair in block for t in pair)
            assert all(pooled[i] == 3 for i in range(length))
            gaps = []
            for truth in product(range(2), repeat=2):
                used = {pair[b] for block, b in zip(rows, truth) for pair in block} - {-1}
                gap = length - len(used)
                missed = sum(not any(truth[x // 2] == x % 2 for x in clause) for clause in formula)
                assert gap == missed
                gaps.append(gap)
            unsat += min(gaps) > 0
            tested += 1
    assert unsat > 0
    return {"cycle_lengths": 9, "formulas": tested, "unsatisfiable": unsat}


def partitions(n, first=1):
    if n == 0:
        yield ()
    for a in range(first, n + 1):
        for rest in partitions(n - a, a):
            yield (a,) + rest


def values(spec):
    c = [0]
    for a in spec:
        c.append(c[-1] + a)
    k = len(spec)
    costs = {}
    for i, j in combinations(range(k + 1), 2):
        tau = F(j - i, c[j] - c[i])
        direct = sum(max(0, 1 - x * tau) for x in spec[i:j])
        assert direct == sum(abs(1 - x * tau) for x in spec[i:j]) / 2
        assert direct <= (c[j] - c[i]) * (F(1, spec[i]) - F(1, spec[j-1])) / 4
        costs[i, j] = direct
    dp = [F(c[j] - j) for j in range(k + 1)]
    opt = []
    while True:
        opt.append(min(max(z, k - j) for j, z in enumerate(dp)))
        if opt[-1] == 0:
            return tuple(opt)
        dp = [min([dp[j]] + [max(dp[i], costs[i, j]) for i in range(j)]) for j in range(k + 1)]


def realized(spec):
    """Enumerate actual completions in the sharp construction. B types are unique."""
    by_block = []
    for a in spec:
        if a == 1:
            by_block.append({(0, 1)})
            continue
        group = set()
        for chosen in product(*[(i, i+1) for i in range(a-1)]):
            supply = chosen + (0,)
            types = set(supply)
            locals_ = {i for i, v in enumerate(supply) if i == v}
            group.add((a - len(types), len(types - locals_)))
        by_block.append(group)
    return sorted({(sum(z[0] for z in t), sum(z[1] for z in t)) for t in product(*by_block)})


def exhaustive_menu(spec, target):
    lines = realized(spec)
    knots = {F(0), F(1)} | {F(1, a) for a in spec}
    for (a, b), (c, d) in combinations(lines, 2):
        if b != d:
            x = F(c - a, b - d)
            if 0 <= x <= 1:
                knots.add(x)
    loss = []
    for eta in knots:
        base = sum(min(1, a * eta) for a in spec)
        per_line = [a + b * eta - base for a, b in lines]
        assert min(per_line) == 0
        loss.append(per_line)
    # Remove pointwise dominated lines before taking all subsets.
    use = [i for i, (a, b) in enumerate(lines)
           if not any(j != i and c <= a and c + d <= a + b for j, (c, d) in enumerate(lines))]
    for h, best in enumerate(target, 1):
        opt = min(max(min(row[i] for i in js) for row in loss)
                  for js in combinations(use, h))
        assert opt == best


def menus():
    tested = brute = 0
    attained = {}
    for total in range(21):
        worst = defaultdict(int)
        for spec in partitions(total):
            opt = values(spec)
            assert len(opt) == 1 + len(set(spec) - {1})
            if total <= 11:
                exhaustive_menu(spec, opt)
                brute += 1
            k = len(spec)
            gap = max(sum(min(1, a * x) for a in spec) - k * x
                      for x in {F(0)} | {F(1, a) for a in spec})
            assert opt[0] == ceil(gap)
            assert all(a >= b for a, b in zip(opt, opt[1:]))
            for h, value in enumerate(opt, 1):
                worst[h] = max(worst[h], value)
            tested += 1
        assert worst[1] == (total + 2) // 4
        for h in range(1, total + 2):
            if total < h * (h + 3) // 2:
                assert worst[h] == 0
            else:
                assert F(total, 24*h**3) <= worst[h] <= F(27*total, 4*h**3)
        attained[str(total)] = [str(worst[h]) for h in sorted(worst) if worst[h]]
    return {"spectra": tested, "physical_menu_checks": brute,
            "maximum_regret_by_total_and_h_omitting_zeros": attained}


def run():
    if not __debug__:
        raise RuntimeError("Run without -O")
    return {"exchange": families(), "quotas": grid(), "cover_graphs": covers(),
            "cycles": cycles(), "menus": menus()}


if __name__ == "__main__":
    result = run()
    assert result == json.loads((DATA / "quotas.json").read_text())
    print("PASS", result["quotas"]["gate_matching_comparisons"], "gate checks,",
          result["menus"]["spectra"], "spectra and both complexity constructions")
