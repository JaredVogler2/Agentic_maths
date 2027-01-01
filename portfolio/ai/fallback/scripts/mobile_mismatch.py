"""Additional exact tests for the reached-arm and all-arm mismatch budgets.

The 3-label, 3-arm check enumerates all 1,386 vertices of the one-way
uniform coupling polytope. These differ from the 66 pairwise-uniform
vertices. The last check varies the cascade length independently.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from io import StringIO
from itertools import combinations, permutations, product

from mobile import EVIDENCE, cases, data
from mobile_exploratory import goals
from mobile_policy import capacities, envelope

CUBE = tuple(product(range(3), repeat=3))
PERMS = tuple(permutations(range(3)))
UNIT = 12


def solve_support(cells):
    """Positive solution of all slice constraints on independent columns, if any."""
    n = len(cells)
    table = [[F(c[arm] == label) for c in cells]+[F(1)]
             for arm, label in product(range(3), repeat=2)]
    for j in range(n):
        i = next((k for k in range(j, 9) if table[k][j]), None)
        if i is None:
            return None
        table[i], table[j] = table[j], table[i]
        table[j] = [x/table[j][j] for x in table[j]]
        for k in range(9):
            if k != j and table[k][j]:
                table[k] = [a-b*table[k][j] for a, b in zip(table[k], table[j])]
    if any(r[-1] for r in table[n:]) or any(r[-1] <= 0 for r in table[:n]):
        return None
    weights = tuple(UNIT*r[-1] for r in table[:n])
    assert all(q.denominator == 1 for q in weights)
    return tuple(int(q) for q in weights)


def candidates():
    # An isolated label forces an isolated unit edge. After removing it
    # the remaining support is either a permutation or binary parity.
    yield ((0, 0, 0), (1, 1, 1), (2, 2, 2))
    yield ((0, 0, 0), (1, 1, 1), (1, 2, 2), (2, 1, 2), (2, 2, 1))
    # Otherwise all nine degrees exceed one. Rank 7 allows only 6 or 7
    # cells. In the 7-cell case name each threefold label zero.
    for n in (6, 7):
        sizes = (n-4, 2, 2)
        pools = [tuple(combinations(CUBE[9*i:9*i+9], d)) for i, d in enumerate(sizes)]
        for first, second, third in product(*pools):
            cells = first+second+third
            _, y, z = zip(*cells)
            if all(v.count(0) == n-4 and v.count(1) == 2 for v in (y, z)):
                yield cells


@lru_cache(None)
def vertices():
    all_laws = {}
    for cells in candidates():
        if cells in all_laws:
            continue
        weights = solve_support(cells)
        if not weights:
            continue
        for u, v, w in product(PERMS, repeat=3):
            q = tuple(sorted((u[i], v[j], w[k], a) for (i, j, k), a in zip(cells, weights)))
            support = tuple(t[:3] for t in q)
            all_laws[support] = tuple((9*i+3*j+k, a) for i, j, k, a in q)
    assert Counter(map(len, all_laws)) == {3: 36, 5: 54, 6: 432, 7: 864}
    for cells, law in all_laws.items():
        assert all(sum(a for c, (_, a) in zip(cells, law) if c[i] == j) == UNIT
                   for i, j in product(range(3), repeat=2))
    return tuple(all_laws.values())


def canonical(g, arms):
    blocks = {}
    for label, row in zip(g, zip(*arms)):
        blocks.setdefault(label, []).append(row)
    return tuple(sorted(tuple(sorted(v)) for v in blocks.values()))


@lru_cache(None)
def outcomes(blocks):
    g = tuple(i for i, group in enumerate(blocks) for _ in group)
    x, y, z = zip(*(row for group in blocks for row in group))
    d, r, used, full = [], [], [], []
    for i, j, k in CUBE:
        d.append((1-x[i])*(1-y[j]))
        r.append(d[-1]*z[k])
        used.append((not x[i]) and (g[i] != g[j] or (not y[j] and g[i] != g[k])))
        full.append(not (g[i] == g[j] == g[k]))
    schedules = set()
    laws = set()
    for law in vertices():
        D = R = S = T = 0
        for i, a in law:
            D += d[i]*a
            R += r[i]*a
            S += used[i]*a
            T += full[i]*a
        v = (D, R, S, T)
        if len(law) == 3:
            schedules.add(v)
        laws.add(v)
    # Directly test the analytic cap on every vertex and simultaneous
    # attainment at every integer budget with permutation schedules.
    r0, b0, extra, avoid = (UNIT*a for a in capacities(g, (x, y, z)))
    for D, R, S, _ in laws:
        assert R <= r0+min(S, extra) and D-R >= b0-min(S, avoid)
    for K in (0, UNIT, 2*UNIT, 3*UNIT):
        assert any(S <= K and R == r0+min(K, extra) and D-R == b0-min(K, avoid)
                   for D, R, S, _ in schedules)
    return schedules, laws


def full_hull(laws, price_index):
    """Upper envelope with at most the stated all-arm mismatch count."""
    best = {}
    for d, r, _, t in laws:
        y = 4*r-price_index*d
        if t not in best or best[t] < y:
            best[t] = y
    hull = []
    for x, y in sorted(best.items()):
        if hull and y <= hull[-1][1]:
            continue
        while len(hull) >= 2:
            (a, b), (c, d) = hull[-2:]
            if (y-d)*(c-a) < (d-b)*(x-c):
                break
            hull.pop()
        hull.append((x, y))
    return tuple(hull)


def full_table(panel, price_index=1):
    """Add concave frontiers by merging their slopes."""
    base = 0
    widths = Counter()
    for group, scores in panel:
        sets = outcomes(canonical(group, scores))
        h = full_hull(sets[1], price_index)
        assert h == full_hull(sets[0], price_index)  # empirical property here
        assert h[0][0] == 0
        base += h[0][1]
        for (x, y), (u, v) in zip(h, h[1:]):
            widths[F(v-y, 4*(u-x))] += F(u-x, UNIT)
    policy = envelope(panel)
    total = policy.baseline(F(price_index, 4))
    assert base == 4*UNIT*total and base < 0
    start = total
    used = 0
    break_even = None
    for slope in sorted(widths, reverse=True):
        length = widths[slope]
        if total < 0 <= total+slope*length:
            break_even = used-total/slope
        used += length
        total += slope*length
    assert total == policy.net(F(price_index, 4), policy.size)
    cut = policy.first_break_even(F(price_index, 4))
    assert ((break_even is None and cut is None) or
            (cut is not None and break_even is not None and cut <= break_even <= 3*cut))
    return (start, total, cut, break_even, *(f"{p}*{widths[p]}" for p in sorted(widths, reverse=True)))


def cascade_test():
    """All margins for three labels, up to six arms, two goals of sizes two and one.

    States track unresolved positions and those that have already changed goal.
    Enumerate actual permutation paths. No flow or optimization library is used.
    """
    marks = (0, 0, 1)
    patterns = tuple((int(a > 0), int(a > 1), d) for a in range(3) for d in range(2))

    @lru_cache(None)
    def step(state, arm):
        pending, crossed = state
        out = set()
        for perm in PERMS:
            remain, altered = pending, crossed
            for i in range(3):
                if pending & (1 << i):
                    k = perm[i]
                    if marks[i] != marks[k]:
                        altered |= 1 << i
                    if arm[k]:
                        remain ^= 1 << i
            out.add((remain, altered))
        return out

    @lru_cache(None)
    def reach(prefix):
        if len(prefix) == 1:
            p = sum((1-s) << i for i, s in enumerate(prefix[0]))
            return frozenset([(p, 0)])
        return frozenset(q for z in reach(prefix[:-1]) for q in step(z, prefix[-1]))

    @lru_cache(None)
    def exits(states, last):
        return frozenset((cross.bit_count(), s[0].bit_count()-left.bit_count(), left.bit_count())
                         for s in states for left, cross in step(s, last))

    count = 0
    for h in range(2, 7):
        for arms in product(patterns, repeat=h):
            answer = exits(reach(arms[:-1]), arms[-1])
            r, b, a, d = capacities(marks, arms)
            for c, x, y in answer:
                assert x <= r+min(c, a) and y >= b-min(c, d)
            for k in range(4):
                assert (min(k, max(a, d)), r+min(k, a), b-min(k, d)) in answer
            count += 1
    return count


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    out = StringIO()
    def write(*args):
        print(*(x if x is not None else "NA" for x in args), file=out)
    write("Uniform single-label probabilities. Three arms, three seeds.")
    write("Vertices", len(vertices()), "including 36 permutations.")
    # All 512 binary panels under all five partitions reduce by common
    # relabeling. Separately count where full-budget permutations fail.
    patterns = set()
    for arms in product(product(range(2), repeat=3), repeat=3):
        for classes in ("000", "001", "010", "100", "012"):
            patterns.add(canonical(classes, arms))
    assert len(patterns) == 528
    counts = Counter()
    for p in patterns:
        schedules, laws = outcomes(p)
        for i in range(5):
            if full_hull(schedules, i) != full_hull(laws, i):
                counts[len(p), i] += 1
    write("2,560 binary panel and partition pairs give 528 cases up to common relabeling.")
    write("All reached-arm bounds tight. Full-arm permutation exceptions at prices 0,1/4,1/2,3/4,1")
    for k in (1, 2, 3):
        write(k, "classes", *(counts[k, i] for i in range(5)))
    assert [counts[3, i] for i in range(5)] == [0, 0, 0, 7, 7]
    assert [counts[2, i] for i in range(5)] == [0, 4, 4, 17, 17]
    assert not any(counts[1, i] for i in range(5))
    count = cascade_test()
    assert count == sum(6**i for i in range(2, 7))
    write("Reached-arm permutation checks for 2 through 6 arms and goal sizes 2,1.", count, "panels.")
    aw, _ = data()
    write("AndroidWorld at quarter price. Totals over 348 requests. NA means impossible.")
    write("Roles Fill ZeroMismatchNet FreeNet UsedBreakEven FullBreakEven FullSlopes*Widths")
    for roles, fill, rows in cases(aw):
        panel = [(goals(a[2]), t) for a, t in zip(aw, rows, strict=True)]
        write(roles, fill, *full_table(panel))
        assert full_table(panel, 2)[1] < 0
    write("PASS. Full and reached-arm checks complete.")
    return out.getvalue()


if __name__ == "__main__":
    result = run()
    assert result == (EVIDENCE / "mobile_mismatch.txt").read_text(encoding="ascii")
    print(result, end="")
