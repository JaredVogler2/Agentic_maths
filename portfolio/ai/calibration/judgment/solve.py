"""Exact integer audit of post-selection, task likelihoods and the two published means."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import json
from math import gcd, lcm
from pathlib import Path

from layout import EDGES, EVIDENCE, PANELS, POOLED, TASKS, read_counts


def interval(edge):
    p, m, a, b = edge
    return p - m - b, p - m + a


def fixed(edge, z):
    """Minimum direct overrides and disagreement interval (step two) for change z."""
    p, m, a, b = edge
    r = z - (p - m)
    drop_up, drop_down = max(0, -b - r), max(0, r - a)
    p -= drop_up
    m -= drop_down
    r += drop_up - drop_down
    assert p >= 0 and m >= 0 and -b <= r <= a
    return drop_up + drop_down, p + m + abs(r), p + m + a + b - abs(a - b - r)


def task_table(edges):
    """Enumerate common changes on the three edges that preserve task likelihood."""
    left = max(-m - b for p, m, a, b in edges)
    right = min(p + a for p, m, a, b in edges)
    return {z: tuple(map(sum, zip(*(fixed(edge, z) for edge in edges))))
            for z in range(left, right + 1)}


def distance(edges):
    lo, hi = zip(*(interval(e) for e in edges))
    return max(0, max(lo) - min(hi))


def point_totals(m, u, v, w):
    # Numbers of wins for I, G and E when head counts are u, v and w.
    return m - u + w, m - v + u, m - w + v


def twice_spearman(points):
    """Represent 2*rho as a + b*sqrt(3), exactly, using averaged ranks."""
    i, _, e = points
    if i == e:
        return 0, 0
    if len(set(points)) == 2:
        return 0, (1 if i < e else -1)
    return sum(x < e for x in points) - sum(x < i for x in points), 0


def source_stats(scores, support):
    m = {t: scores[t, "IG"][0] for t in TASKS}
    assert sum(m.values()) == 510
    assert Counter(m.values()) == {11: 2, 12: 2, 13: 1, 14: 2, 15: 4, 16: 3, 17: 5,
                                   18: 1, 19: 1, 20: 1, 21: 4, 22: 3, 23: 1}
    rates = []
    for ix in range(1, 10):
        heads = {t: [scores[t, e][ix] for e in EDGES] for t in TASKS}
        wins = [u + v + m[t] - w for t, (u, v, w) in heads.items()]
        rates.append(sum(Q(win, 3*m[t]) for t, win in enumerate(wins, 1)) / 30)
        if ix == 1:
            assert sum(wins) == 1023
            assert tuple(map(sum, zip(*heads.values()))) == (348, 323, 158)
            assert point_totals(510, 348, 323, 158) == (320, 535, 675)
            points = {t: point_totals(m[t], *row) for t, row in heads.items()}
            assert all(0 < min(row) <= max(row) < 2*m[t] for t, row in points.items())
            assert [t for t, row in points.items() if len(set(row)) < 3] == [7, 16, 24]
            assert Counter(map(twice_spearman, points.values())) == {
                (2, 0): 24, (1, 0): 3, (0, 1): 2, (0, 0): 1}
        else:
            for e in EDGES:
                p, f, a, b = support[0, 1 << (ix-2), e]
                assert a == b == 0
                assert sum(scores[t, e][ix] - scores[t, e][1] for t in TASKS) == p - f
    assert [round(1000*x) for x in rates] == [669, 890, 852, 820, 819, 875, 599, 702, 841]
    assert [1530 - sum(sum(support[0, 1 << i, e][:2]) for e in EDGES)
            for i in range(8)] == [1004, 962, 955, 945, 980, 811, 894, 972]
    return rates


def published_witnesses(scores, support):
    """Verify two all-machine certificates. The converse is checked in sharp.py."""
    with (EVIDENCE / "jb_witness.csv").open(encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    assert tuple(int(r["task"]) for r in rows) == TASKS
    cover = set()
    for lab, limits in (("A", (300, 878)), ("B", (400, 918))):
        low = high = 0
        moves, ranks, changed = [], [], []
        rate_delta = Q(0)
        for t, record in enumerate(rows, 1):
            m = scores[t, "IG"][0]
            delta = tuple(int(record[lab + "_" + e]) for e in EDGES)
            moves.append(delta)
            if len(set(delta)) != 1:
                changed.append(t)
            u, v, w = delta
            rate_delta += Q(u + v - w, 3*m)
            selected = point_totals(m, *(scores[t, e][1] + x for e, x in zip(EDGES, delta)))
            assert 0 < min(selected) <= max(selected) < 2*m
            ranks.append(twice_spearman(selected))
            for e, x in zip(EDGES, delta):
                edge = support[t, 255, e]
                c, lo, hi = fixed(edge, x)
                assert c == 0
                low += lo
                high += hi
        assert changed == [7, 9, 13, 16, 22, 30]
        assert tuple(map(sum, zip(*moves))) == (0, 0, 0)
        assert tuple(map(sum, zip(*ranks))) == (51, 2)
        assert rate_delta == 0 and (low, high) == limits
        cover.update(range(low, high+1, 2))
    assert cover == set(range(300, 919, 2))


def task_data(scores, support, k):
    return [(t, 3*scores[t, "IG"][0], task_table([support[t, k, e] for e in EDGES]))
            for t in TASKS]


def prove_upper_bound(rows, support):
    # Without overrides, four incompatible tasks plus the task with unique factor 19.
    costs = {t: min(opt[0] for opt in choices.values()) for t, n, choices in rows}
    assert {t: c for t, c in costs.items() if c} == {7: 3, 9: 2, 22: 3, 30: 8}
    assert [t for t, n, _ in rows if n % 19 == 0] == [16]
    assert [z for z, (c, _, _) in rows[15][2].items() if c == 0] == [-4, -3, -2, -1]
    delta_i = {t: interval(support[t, 255, "EI"])[1] - interval(support[t, 255, "IG"])[0]
               for t in (7, 9, 16, 22, 30)}
    assert delta_i == {7: -3, 9: 0, 16: 3, 22: -3, 30: -8}
    assert sum(delta_i.values()) == -11


def aggregate(rows, macro=False, micro=False, per_pair=False, target=0):
    """Keep minimum cost and *all* disagreement counts at each surviving pair of sums."""
    if len(rows) == len(TASKS):
        order = [23, 19, 17, 13, 11, 22, 16, 18, 14, 21, 12, 20, 15]
        rows = sorted(rows, key=lambda row: order.index(row[1]//3))
    scale = lcm(*(n for _, n, _ in rows))
    weights = [scale//n if macro else 0 for _, n, _ in rows]
    remaining = [gcd(*weights[j:]) for j in range(1, len(rows)+1)]
    states = {(0, 0): (0, 1, 0, 0, (), ())}
    peak = 0
    for (t, n, choices), weight, divisor in zip(rows, weights, remaining):
        nxt = {}
        for (mean, pooled), (cost, bits, low, high, seq_lo, seq_hi) in states.items():
            for z, (direct, lo, hi) in choices.items():
                if per_pair and z:
                    continue
                key = mean + weight*z, pooled + (z if micro else 0)
                residual = target - key[0]
                if (residual % divisor if divisor else residual):
                    continue
                new_cost = cost + direct
                old = nxt.get(key)
                if old and old[0] < new_cost:
                    continue
                mask = 0
                for b in range(lo, hi+1, 2):
                    mask |= bits << b
                left, right = low + lo, high + hi
                path_lo, path_hi = seq_lo + ((t, z),), seq_hi + ((t, z),)
                if old and old[0] == new_cost:
                    mask |= old[1]
                    if old[2] <= left:
                        left, path_lo = old[2], old[4]
                    if old[3] >= right:
                        right, path_hi = old[3], old[5]
                nxt[key] = new_cost, mask, left, right, path_lo, path_hi
        states = nxt
        peak = max(peak, len(states))
    cost, bits, low, high, path_lo, path_hi = states[target, 0]
    assert (bits & -bits).bit_length()-1 == low and bits.bit_length()-1 == high
    # Compress a support exactly, including any holes.
    support = [n for n in range(low, high+1) if bits >> n & 1]
    step = 1 if len(support) <= 1 else support[1] - low
    gaps = [n for n in range(low, high+1, step) if not (bits >> n & 1)]
    if any((n-low) % step for n in support):
        step = 1
        gaps = [n for n in range(low, high+1) if not (bits >> n & 1)]
    result = dict(direct=cost, minimum=low, maximum=high, step=step, gaps=gaps,
                  min_z=[z for t, z in sorted(path_lo)], max_z=[z for t, z in sorted(path_hi)],
                  peak_states=peak)
    # Independent check of both saved witnesses, using rational sums.
    for endpoint, which, j in [(low, "min_z", 1), (high, "max_z", 2)]:
        path = result[which]
        ordered = sorted(rows)
        actual = [choices[z] for z, (t, n, choices) in zip(path, ordered)]
        assert sum(x[0] for x in actual) == cost and sum(x[j] for x in actual) == endpoint
        if macro:
            assert sum(Q(z, n) for z, (_, n, _) in zip(path, ordered)) == Q(target, scale)
        if micro:
            assert sum(path) == 0
        if per_pair:
            assert not any(path)
    return result


def rounded(rows, human):
    """Bounds at printed precision. Witnesses are checked on both parities."""
    results, cover = {}, set()
    for index, name in [(1, "low"), (2, "high")]:
        states = {0: (Q(0), ())}
        for t, n, entries in rows:
            best = min(x[0] for x in entries.values())
            nxt = {}
            for old, (rate, seq) in states.items():
                for z, choice in entries.items():
                    if choice[0] != best:
                        continue
                    key = old + choice[index]
                    new = rate + Q(z, 30*n)
                    if key not in nxt or (new < nxt[key][0] if index == 1 else new > nxt[key][0]):
                        nxt[key] = new, seq + (z,)
            states = nxt
        # For any assignment with a smaller minimum (larger maximum),
        # even its most favorable shift falls outside the printed bin.
        for total in sorted(states, reverse=index == 2):
            rate, seq = states[total]
            if round(1000 * (rate + human)) == 669:
                break
            assert (rate + human > Q(6695, 10000) if index == 1 else rate + human < Q(6685, 10000))
        assert total == (261 if index == 1 else 880)
        neighbor = list(seq)
        neighbor[0 if index == 1 else 2] += (-1 if index == 1 else 1)
        for label, path in [(name, seq), (name + "_other_parity", neighbor)]:
            rate = human + sum(Q(z, 30*n) for z, (_, n, _) in zip(path, rows))
            cost, lo, hi = map(sum, zip(*(entries[z] for z, (_, n, entries) in zip(path, rows))))
            assert cost == 16 and round(1000*rate) == 669
            cover.update(range(lo, hi+1, 2))
            results[label] = dict(z=list(path), rate=str(rate), minimum=lo, maximum=hi)
    assert cover == set(range(261, 881))
    return results


def pooled_panel(support):
    singles, feasible = [], []
    for k in POOLED:
        d = distance([support[0, k, e] for e in EDGES])
        if k.bit_count() == 1:
            singles.append((d, k))
        elif k.bit_count() == 2 and not d:
            feasible.append(k)
    assert min(singles) == (65, 64) and len(feasible) == 11
    return feasible


def output():
    scores, support = read_counts()
    rates = source_stats(scores, support)
    published_witnesses(scores, support)
    rows = task_data(scores, support, 255)
    prove_upper_bound(rows, support)
    scale = lcm(*(n for _, n, _ in rows))
    assert scale == 16062686640
    near = aggregate(rows, macro=True, target=1)
    assert near["direct"] == 16
    negative = sum(Q(min(z for z, v in opts.items() if v[0] == min(x[0] for x in opts.values())),
                     30*n) for _, n, opts in rows)
    assert rates[0] + negative == Q(22066279931, 37067738400) < rates[0]
    results = dict(task_mean_rates=list(map(str, rates)), pooled_pairs=pooled_panel(support),
                   scale=scale, rounded=rounded(rows, rates[0]), scaled_residual_one=near, panels={})
    for k in PANELS:
        rows = task_data(scores, support, k)
        tables = [(0, 1530, task_table([support[0, k, e] for e in EDGES]))]
        details = dict(pooled=aggregate(tables), tasks=aggregate(rows),
                       tasks_mean=aggregate(rows, macro=True), task_pairs=aggregate(rows, per_pair=True))
        if k in (255, 96):
            details.update(tasks_micro=aggregate(rows, micro=True),
                           tasks_both=aggregate(rows, macro=True, micro=True))
        results["panels"][str(k)] = details
    expected = dict(pooled=(0, 264, 1063, 1), tasks=(16, 259, 911, 1),
                    tasks_mean=(17, 267, 875, 1), task_pairs=(25, 248, 854, 2),
                    tasks_micro=(16, 264, 874, 2), tasks_both=(17, 270, 872, 2))
    for name, goal in expected.items():
        row = results["panels"]["255"][name]
        assert (row["direct"], row["minimum"], row["maximum"], row["step"]) == goal
        assert not row["gaps"]
    return results


def quick():
    scores, support = read_counts()
    source_stats(scores, support)
    published_witnesses(scores, support)
    prove_upper_bound(task_data(scores, support, 255), support)
    print("JudgmentBench: both exact mean recoveries and all pooled pair counts.")
    print("At most 24/30 task likelihoods. Machine-only witnesses include 300 and 918 disagreements.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", type=Path, help="Write a new JSON result file")
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    if args.quick:
        quick()
    else:
        result = output()
        if args.emit:
            with args.emit.open("x", encoding="ascii", newline="\n") as fd:
                json.dump(result, fd, indent=2, sort_keys=True)
                fd.write("\n")
        else:
            assert result == json.loads((EVIDENCE / "jb_solutions.json").read_text(encoding="ascii"))
        quick()
        print("Seven panel tests passed. All task scores need 16 overrides, exact additional mean 17.")
        print("Disagreements at those minima: 261-880 at printed precision, 267-875 for exact equality.")
