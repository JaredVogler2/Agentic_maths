"""Full endpoint proof for the 24 unchanged tasks in Theorem J1. No solver needed."""
import argparse
from collections import defaultdict
from itertools import product
from math import gcd, lcm

from layout import EDGES, TASKS, read_counts
from solve import fixed, interval, point_totals, twice_spearman


MANDATORY = (7, 9, 16, 22, 30)
RESULT = {2: (306, 916), 4: (312, 910), 5: (316, 890),
          6: (304, 904), 8: (304, 912), 12: (312, 890),
          13: (300, 918), 17: (306, 884), 23: (310, 890)}
ZERO = (0, 0, 0, 0)


def save(table, key, low, high):
    if key in table:
        old_low, old_high = table[key]
        if low < old_low or high > old_high:
            table[key] = min(low, old_low), max(high, old_high)
    else:
        table[key] = low, high


def rank(points, alternate):
    if not alternate:
        return twice_spearman(points)
    # Compute twice rho from tied-rank sums, with zero for a complete tie.
    ranks = [sum((x > y) - (x < y) for y in points) for x in points]
    gap = ranks[-1] - ranks[0]
    if sum(v*v for v in ranks) == 6:
        return 0, gap // 3
    return gap // 2, 0


def profile_options(scores, support, sizes, weights, alternate):
    # Each entry stores a rank/point change key with all possible changes in
    # higher-profile count and the two associated dissent extrema.
    options = {}
    for t in TASKS:
        edges = [support[t, 255, e] for e in EDGES]
        if alternate:
            from retest import by_ballot
            cells = [{s: (lo, hi) for s, (cost, lo, hi) in by_ballot(*edge).items() if not cost}
                     for edge in edges]
        else:
            cells = []
            for edge in edges:
                left, right = interval(edge)
                cells.append({s: fixed(edge, s)[1:] for s in range(left, right+1)})
        points = point_totals(sizes[t]//3, *(scores[t, e][1] for e in EDGES))
        a, b = rank(points, alternate)
        # An exact macro sum requires compatibility with the other weights.
        modulus = gcd(*(w for i, w in weights.items() if i != t))
        here = defaultdict(list)
        for u, v, w in product(*cells):
            higher = u + v - w
            if (higher * weights[t]) % modulus:
                continue
            i, g = w-u, u-v
            final = points[0]+i, points[1]+g, points[2]-i-g
            # The default obtains outer bounds even allowing separated data
            # ranked by points. The alternate enforces finite fitted strengths.
            if alternate and (min(final) <= 0 or max(final) >= 2*sizes[t]//3):
                continue
            c, d = rank(final, alternate)
            lo, hi = map(sum, zip(cells[0][u], cells[1][v], cells[2][w]))
            here[i, g, c-a, d-b].append((higher, lo, hi))
        options[t] = dict(here)
    assert tuple(t for t in TASKS if ZERO not in options[t]) == MANDATORY
    return options


def viable(options, must, extras):
    # Prune only score/rank keys that no possible sixth changed task can cancel.
    cap = max(i for t in extras for i, *_ in options[t])
    prefix = [{ZERO}]
    for j, t in enumerate(must):
        rest = sum(max(v[0] for v in options[r]) for r in must[j+1:])
        prefix.append({(i+x, g+y, a+c, b+d)
                       for i, g, a, b in prefix[-1] for x, y, c, d in options[t]
                       if i+x+rest+cap >= 0})
    final = {(-i, -g, -a, -b) for t in extras for i, g, a, b in options[t]}
    prefix[-1].intersection_update(final)
    for j in reversed(range(len(must))):
        prefix[j] = {(i, g, a, b) for i, g, a, b in prefix[j]
                     if any((i+x, g+y, a+c, b+d) in prefix[j+1]
                            for x, y, c, d in options[must[j]])}
    return prefix


def first_five(options, weights, must, extras):
    allowed = viable(options, must, extras)
    states = {ZERO: {(0, 0): (0, 0)}}
    for j, t in enumerate(must):
        nxt = defaultdict(dict)
        for (i, g, a, b), old in states.items():
            for (x, y, c, d), moves in options[t].items():
                key = i+x, g+y, a+c, b+d
                if key not in allowed[j+1]:
                    continue
                out = nxt[key]
                for z, lo, hi in moves:
                    shift = z*weights[t]
                    for (weighted, count), (left, right) in old.items():
                        save(out, (weighted+shift, count+z), left+lo, right+hi)
        states = nxt
    return states


def sixth(states, options, weights, t):
    out = {}
    for (i, g, a, b), old in states.items():
        for z, lo, hi in options[t].get((-i, -g, -a, -b), ()):
            shift = z*weights[t]
            for (weighted, count), (left, right) in old.items():
                save(out, (weighted+shift, count+z), left+lo, right+hi)
    return out


def unchanged(options, sizes, must, extra, alternate):
    # Convolve unchanged tasks of equal size. Their higher-profile change
    # is the common edge change. A second ordering is available for a retest.
    groups = {}
    for t in reversed(TASKS) if alternate else TASKS:
        if t in must or t == extra:
            continue
        n = sizes[t]
        nxt = {}
        for old, (left, right) in groups.get(n, {0: (0, 0)}).items():
            for z, lo, hi in options[t][ZERO]:
                save(nxt, old+z, left+lo, right+hi)
        groups[n] = nxt
    return groups


def complete(states, groups, scale, alternate):
    order = ([39, 69, 48, 51, 54, 33, 66, 45, 60, 36, 63, 42] if alternate
             else [69, 39, 51, 48, 54, 33, 66, 60, 45, 36, 42, 63])
    for n in order:
        if n not in groups:
            continue
        entries = groups.pop(n)
        weight = scale//n
        # For remaining weights w_i, take b equal to any one of them.
        # Weighted - b * count must be a multiple of gcd(w_i - b).
        later = [scale//size for size in groups]
        base = later[0] if later else 0
        modulus = gcd(*(w-base for w in later))
        buckets = defaultdict(list)
        for z, (lo, hi) in entries.items():
            rem = (base-weight)*z
            buckets[rem % modulus if modulus else rem].append((z, lo, hi))
        nxt = {}
        for (weighted, count), (left, right) in states.items():
            rem = weighted-base*count
            for z, lo, hi in buckets.get(rem % modulus if modulus else rem, ()):
                if not later and count+z:
                    continue
                save(nxt, (weighted+weight*z, count+z), left+lo, right+hi)
        states = nxt
    assert not groups and set(states) <= {(0, 0)}
    return states.get((0, 0))


def check(alternate=False):
    scores, support = read_counts()
    sizes = {t: 3*scores[t, "IG"][0] for t in TASKS}
    scale = lcm(*sizes.values())
    weights = {t: scale//n for t, n in sizes.items()}
    must = (16, 30, 7, 9, 22) if alternate else MANDATORY
    extras = [t for t in TASKS if t not in must]
    options = profile_options(scores, support, sizes, weights, alternate)
    states = first_five(options, weights, must, extras)
    result = {}
    for t in extras:
        partial = sixth(states, options, weights, t)
        if partial:
            groups = unchanged(options, sizes, must, t, alternate)
            answer = complete(partial, groups, scale, alternate)
            if answer is not None:
                result[t] = answer
    assert result == RESULT
    assert min(lo for lo, hi in result.values()) == 300
    assert max(hi for lo, hi in result.values()) == 918
    print("All 25 possibilities for the sixth changed task checked. Nine are feasible.")
    print("For 24 identical likelihoods, both means and all pooled pair counts: 300 to 918, step 2.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alternate", action="store_true",
                        help="Require finite fits, use ballot recursion, centered ranks and an alternate order.")
    check(parser.parse_args().alternate)
