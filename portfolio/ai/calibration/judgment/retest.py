"""Alternate ballot recursion, coarser denominator DP, cut checks and graph census."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
import json
from math import gcd, isqrt, lcm

from layout import EDGES, EVIDENCE, PANELS, TASKS, read_counts
from solve import fixed, distance


@lru_cache(None)
def by_ballot(p, m, a, b):
    # At each net head change and raw dissent count, retain least direct use.
    values = {(0, 0): 0}
    for count, direction, direct in ((p, 1, 1), (m, -1, 1), (a, 1, 0), (b, -1, 0)):
        for _ in range(count):
            nxt = {}
            for (net, dissent), cost in values.items():
                for key, c in (((net, dissent), cost + direct),
                               ((net + direction, dissent + 1), cost)):
                    nxt[key] = min(nxt.get(key, c), c)
            values = nxt
    groups = defaultdict(dict)
    for (net, d), cost in values.items():
        groups[net][d] = cost
    out = {}
    for net, costs in groups.items():
        best = min(costs.values())
        feasible = sorted(d for d, c in costs.items() if c == best)
        assert feasible == list(range(min(feasible), max(feasible)+1, 2))
        out[net] = best, min(feasible), max(feasible)
        assert out[net] == fixed((p, m, a, b), net)
    assert set(out) == set(range(-m-b, p+a+1))
    return out


def local_tables(scores, support, k):
    groups = {}
    for t in TASKS:
        choices = [by_ballot(*support[t, k, e]) for e in EDGES]
        valid = set.intersection(*(set(row) for row in choices))
        groups[t] = {z: tuple(map(sum, zip(*(row[z] for row in choices)))) for z in valid}
    return groups


def combine(a, b):
    return tuple(x+y for x, y in zip(a, b))


def keep(table, key, candidate):
    c, lo, hi = candidate
    if key not in table or table[key][0] > c:
        table[key] = candidate
    elif table[key][0] == c:
        table[key] = c, min(lo, table[key][1]), max(hi, table[key][2])


def grouped(rows, sizes, macro, micro, pairs, budget):
    # Merge equal denominators first. Work in progressively smaller units.
    bins = {}
    minima = {t: min(v[0] for v in choices.values()) for t, choices in rows.items()}
    slack = budget - sum(minima.values())
    for t, options in rows.items():
        n = sizes[t]
        old, bins[n] = bins.get(n, {0: (0, 0, 0)}), {}
        for b, summary in old.items():
            for z, x in options.items():
                if x[0] <= minima[t]+slack and (not pairs or z == 0):
                    keep(bins[n], b+z, combine(summary, x))
    # For an exact sum, after processing each block the remaining target
    # must have a denominator dividing the lcm of unprocessed sizes.
    states = {(0, 0): (0, 0, 0)}
    while bins:
        def denominator_drop(n):
            remaining = lcm(*(m for m in bins if m != n))
            return n // gcd(n, remaining), n
        size = max(bins, key=denominator_drop)
        choices = bins.pop(size)
        common = lcm(*bins)
        nxt = {}
        for (residual, pooled), old in states.items():
            for z, b in choices.items():
                value = combine(old, b)
                if value[0] > budget:
                    continue
                change = residual - Q(z, size) if macro else 0
                if common % change.denominator:
                    continue
                keep(nxt, (change, pooled + z if micro else 0), value)
        states = nxt
    return states[0, 0]


def pooled(support, k):
    # No overrides. Enumerate two optional counts directly.
    cells = []
    for e in EDGES:
        p, m, a, b = support[0, k, e]
        opts = defaultdict(set)
        for x, y in product(range(a+1), range(b+1)):
            opts[p-m+x-y].add(p+m+x+y)
        cells.append(opts)
    all_counts = set()
    for z in set.intersection(*(set(row) for row in cells)):
        values = {0}
        for row in cells:
            values = {u+v for u in values for v in row[z]}
        all_counts.update(values)
    return all_counts


def price_checks(rows, sizes, human):
    # A second proof for the two rounded endpoints, using rational prices.
    for denom, fn, j, d in [(33, min, 1, 260), (48, max, 2, 881)]:
        slope = Q(1, denom*30)
        value = human - d*slope
        for t, options in rows.items():
            best = min(choice[0] for choice in options.values())
            value += fn(Q(z, 30*sizes[t]) + slope*choice[j]
                        for z, choice in options.items() if choice[0] == best)
        if j == 1:
            assert value == Q(64603546769, 96376119840) > Q(6695, 10000)
        else:
            assert value == Q(46003493137, 68840085600) < Q(6685, 10000)


def witness_check(scores, support):
    # Rebuild the rank correlation by midranks and squared norms.
    def rank_code(values):
        centered = [sum((v > u) - (v < u) for u in values) for v in values]
        norm = sum(x*x for x in centered)
        if not norm:
            return 0, 0
        sq = Q((centered[-1]-centered[0])**2, 2*norm)
        sign = (centered[-1] > centered[0]) - (centered[-1] < centered[0])
        if sq == Q(3, 4):
            return 0, sign
        assert sq in (0, Q(1, 4), 1)
        return sign * isqrt(int(4*sq)), 0

    with (EVIDENCE / "jb_witness.csv").open(encoding="ascii", newline="") as f:
        rows = [list(map(int, r)) for r in list(csv.reader(f))[1:]]
    for offset in (1, 4):
        changes, ranks_before, ranks_after, exact = [], [], [], 0
        low = high = 0
        for r in rows:
            t = r[0]
            s = Counter()
            a = Counter()
            rate_change = 0
            for e, z in zip(EDGES, r[offset:offset+3]):
                m, h = scores[t, e][:2]
                s[e[0]] += m-h
                s[e[1]] += h
                a[e[0]] += m-h-z
                a[e[1]] += h+z
                rate_change += z if e[1] != "I" else -z
                c, lo, hi = by_ballot(*support[t, 255, e])[z]
                assert c == 0
                low += lo
                high += hi
            exact += s == a
            changes.append(Q(rate_change, 3*m))
            ranks_before.append(rank_code([s[x] for x in "IGE"]))
            ranks_after.append(rank_code([a[x] for x in "IGE"]))
        assert sum(changes) == 0 and exact == 24
        assert list(map(sum, zip(*ranks_before))) == list(map(sum, zip(*ranks_after))) == [51, 2]
        assert (low, high) == ((300, 878) if offset == 1 else (400, 918))


def compare_counts():
    scores, support = read_counts()
    archive = json.loads((EVIDENCE / "jb_solutions.json").read_text(encoding="ascii"))
    for vec in product(range(5), repeat=4):
        by_ballot(*vec)
    n = {t: 3*scores[t, "IG"][0] for t in TASKS}
    for k in PANELS:
        rows = local_tables(scores, support, k)
        d = sum(distance([support[t, k, e] for e in EDGES]) for t in TASKS)
        c = sum(min(x[0] for x in opts.values()) for opts in rows.values())
        if k == 255:
            price_checks(rows, n, Q(archive["task_mean_rates"][0]))
            assert (d, c) == (16, 16)
        if k == 96:
            assert (d, c) == (89, 94)
        for name, row in archive["panels"][str(k)].items():
            goal = row["direct"], row["minimum"], row["maximum"]
            if name == "pooled":
                values = pooled(support, k)
                assert values == set(range(goal[1], goal[2]+1)) and not goal[0]
                continue
            macro = name in ("tasks_mean", "tasks_both")
            micro = name in ("tasks_micro", "tasks_both")
            assert grouped(rows, n, macro, micro, name == "task_pairs", goal[0]) == goal
    witness_check(scores, support)
    print("Ballot recursion, grouped rational search, price bounds and alternate rank check passed.")


def brute(arcs, n):
    attainable = defaultdict(set)
    required = sum(f for _, _, f in arcs)
    for chosen in product((0, 1), repeat=len(arcs)):
        delta = [0]*n
        cost = required
        for use, (u, v, f) in zip(chosen, arcs):
            if use:
                delta[u] -= 1
                delta[v] += 1
                cost -= f
        d = sum(max(x, 0) for x in delta)
        attainable[d, cost].add(sum(chosen))
    return attainable


def graph_check():
    census = json.loads((EVIDENCE / "jb_graph.json").read_text(encoding="ascii"))
    assert (census["outputs"], census["people"], census["blocks"]) == (1311, 51, 510)
    assert census["pair_multiplicities"] == [[1, 1524], [2, 3]]
    cost = census["forced_crossing"]
    possible = {0}
    arcs, forced, components = census["crossing"], cost, 0
    for item in census["components"]:
        edges = item["edges"]
        q = 1 + max(max(x[:2]) for x in edges)
        choices = brute(edges, q)
        best = min(c for d, c in choices if not d)
        for _ in range(item["multiplicity"]):
            cost += best
            arcs += len(edges)
            forced += sum(x[2] for x in edges)
            components += 1
            possible = {a+b for a in possible for b in choices[0, best]}
    assert (arcs, forced, components, cost) == (1184, 149, 40, 136)
    assert possible == set(range(39, 118, 3)) | set(range(41, 120, 3))
    block_cost = cycles = must = free = total = 0
    for b in census["block_types"]:
        f, n = b["forced"], b["count"]
        cycles += n*b["cyclic"]
        total += n
        if b["cycle_available"]:
            assert b["cyclic"]
            if f:
                must += n
            else:
                free += n
        else:
            block_cost += n*f
    assert (total, cycles, must, free, block_cost) == (510, 63, 13, 26, 136)
    print("Output and evaluator-task checks passed. Both need 136 overrides.")


@lru_cache(None)
def chains(n):
    # All strict chains of nonempty proper subsets, including the empty chain.
    def descend(parent):
        yield ()
        for s in range(1, parent):
            if s & parent == s:
                for tail in descend(s):
                    yield (s,) + tail
    return tuple(descend((1 << n)-1))


def cut_test(n, arcs):
    choices = brute(arcs, n)
    g = [0]*(1 << n)
    for u, v, f in arcs:
        for s in range(1 << n):
            src, dst = (s >> u) & 1, (s >> v) & 1
            g[s] += f*src*(1-dst) - dst*(1-src)
    D = max(g)
    C = min(c for d, c in choices if not d)
    assert D == min(d for d, c in choices if not c)
    best = [-10**6]*n
    for seq in chains(n):
        correction = sum(f * ((t >> u) & 1) * (1-((s >> v) & 1))
                         for s, t in zip(seq, seq[1:]) for u, v, f in arcs)
        bound = sum(g[s] for s in seq) - correction
        best[len(seq)] = max(best[len(seq)], bound)
    for d in range(len(arcs)+1):
        actual = min(c for error, c in choices if error <= d)
        assert actual == max(x - depth*d for depth, x in enumerate(best))
        assert max(0, D-d) <= actual <= (n-1)*max(0, D-d)
        if n == 3:
            assert actual == max(0, D-d, C-2*d)


def exhaustive():
    # One absent, optional or forced copy of each directed edge.
    for state in product(range(3), repeat=6):
        cut_test(3, [(u, v, s-1) for (u, v), s in zip(
            ((i, j) for i in range(3) for j in range(3) if i != j), state) if s])
    # A single unordered battle per edge in K4. Both orientations and statuses.
    for state in product(range(5), repeat=6):
        arcs = []
        for (u, v), s in zip(combinations(range(4), 2), state):
            if s:
                a, b = (u, v) if s <= 2 else (v, u)
                arcs.append((a, b, (s-1) % 2))
        cut_test(4, arcs)
    for n in range(2, 6):
        arcs = [(u, u+1, 1) for u in range(n-1) for _ in range(2)]
        cut_test(n, arcs)
    print("Nested cuts versus exhaustive selectors passed on 729 + 15,625 graphs and 4 paths.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    compare_counts()
    graph_check()
    exhaustive()
