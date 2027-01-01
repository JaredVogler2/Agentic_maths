"""Exact partial-release audit of the four most recent pinned voice-v2 submissions.

Run with Python 3.10+ and no dependencies. A cell contains 50 paired task outcomes.
Mask bits 1,2,4,8 mark failure of G,O,A,P respectively. No seed is resampled.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
from json import loads
from math import prod
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "evidence"
LANG = ("en", "es", "hi", "ko", "pt", "zh")
DOM = ("airline", "retail", "telecom")
CLASSES = ("constant", "domain", "language", "joint")
ACTIONS = ("stop", "A", "P", "AP", "PA")
PAIR = tuple(x for x in range(16) if x.bit_count() <= 2)
TRIPLE = (7, 11, 13, 14)
ZERO = (0,) * 16


def group(key, mode):
    language, domain = key
    return {"constant": "all", "domain": domain, "language": language,
            "joint": language + "/" + domain}[mode]


def add(rows):
    return tuple(map(sum, zip(*rows)))


def moments(table, indices):
    """Numbers failing every member of S, regardless of other outcomes."""
    return tuple(sum(n for x, n in enumerate(table) if (x & s) == s) for s in indices)


def subset_method(known):
    """Recover a 16-bin table by enumerating all remaining all-failure counts."""
    def invert(values, mask):
        # Fill atoms of the marginal on 'mask' with the top moment set to 0.
        return {x: sum((-1) ** ((s ^ x).bit_count()) * v for s, v in values.items()
                       if (s & mask) == s and (s & x) == x)
                for x in range(16) if (x & mask) == x}

    def interval(base, mask):
        # Inversion adds the unknown top moment with alternating signs.
        low = max(-v for x, v in base.items() if not (mask ^ x).bit_count() % 2)
        high = min(v for x, v in base.items() if (mask ^ x).bit_count() % 2)
        return range(low, high + 1)

    limits = [interval(invert(known, mask), mask) for mask in TRIPLE]
    for z in product(*limits):
        base = invert(known | dict(zip(TRIPLE, z)), 15)
        for h in interval(base, 15):
            yield tuple(base[x] + (-1) ** x.bit_count() * h for x in range(16))


def conditional_method(known):
    """Independently split each of the four (G,O) groups by A, then P."""
    n = (known[0] - known[1] - known[2] + known[3],
         known[1] - known[3], known[2] - known[3], known[3])

    def splits(arm):
        # Here z is the number of failures of this arm inside the G,O failure group.
        g, o = known[arm | 1], known[arm | 2]
        for z in range(min(g, o, n[3]) + 1):
            b = known[arm] - g - o + z, g - z, o - z, z
            if all(0 <= x <= m for x, m in zip(b, n)):
                yield b

    for a, p in product(splits(4), splits(8)):
        bounds = [range(max(0, x + y - m), min(x, y) + 1) for x, y, m in zip(a, p, n)]
        for first in product(*bounds[:3]):
            last = known[12] - sum(first)
            if last not in bounds[3]:
                continue
            out = [0] * 16
            for j, both in enumerate((*first, last)):
                out[j] = n[j] - a[j] - p[j] + both
                out[j | 4] = a[j] - both
                out[j | 8] = p[j] - both
                out[j | 12] = both
            yield tuple(out)


@lru_cache(maxsize=None)
def completions(pair_counts):
    fixed = dict(zip(PAIR, pair_counts))
    tables = set(conditional_method(fixed))
    assert tables and tables == set(subset_method(fixed))
    assert all(min(t) >= 0 and moments(t, PAIR) == pair_counts for t in tables)
    return tables


def rescue(table):
    """Eligible, rescued by A, rescued by P, rescued by at least one."""
    both, only_p, only_a, neither = (table[x] for x in (3, 7, 11, 15))
    union = both + only_a + only_p
    return union + neither, both + only_a, both + only_p, union


def quarter(table):
    d, a, p, u = rescue(table)
    return 0, 4*a - d, 4*p - d, 4*u - 2*d + a, 4*u - 2*d + p


@lru_cache(maxsize=None)
def bound(pair_counts):
    return tuple(map(min, zip(*(quarter(t) for t in completions(pair_counts)))))


def load_panel():
    raw = (DATA / "voice_retry.json").read_text(encoding="ascii").encode("ascii")
    assert sha256(raw).hexdigest() == "5ec70a24304d49e649812089bebab000bdc3325aea3a62cbf7c6e172074e87d2"
    hist = loads(raw)
    assert set(hist) == set(DOM)
    panel = {}
    for d in DOM:
        records = hist[d]
        assert len({tuple(v[1:]) for v in records}) == len(records)
        assert all(len(v) == 7 and type(v[0]) is int and v[0] > 0 and
                   all(type(x) is int and 0 <= x < 16 for x in v[1:]) for v in records)
        for i, lang in enumerate(LANG, 1):
            table = tuple(sum(v[0] for v in records if v[i] == x) for x in range(16))
            assert sum(table) == 50
            panel[lang, d] = table
    return hist, panel


def releases(panel):
    print("Joint failure histograms, newest two G,O first. Conditional masks 1,2,4,8 = G,O,A,P.")
    overall = add(panel.values())
    successes = tuple(900 - n for n in moments(overall, (1, 2, 4, 8)))
    print("Individual success counts", successes, "eligible/A/P/either", rescue(overall))
    assert successes == (792, 795, 786, 786) and rescue(overall) == (45, 13, 13, 21)
    assert tuple(overall[x] for x in (3, 7, 11, 15)) == (5, 8, 8, 24)
    # Check the common December outcome counts used in the companion audit.
    pair = tuple(sum(overall[x] for x in range(16) if x & 3 == a) for a in (0, 2, 1, 3))
    assert pair == (732, 60, 63, 45)
    options = {key: completions(moments(t, PAIR)) for key, t in panel.items()}
    assert all(t in options[k] for k, t in panel.items())
    counts = [len(v) for v in options.values()]
    print("Local and global numbers of four-way count tables", sum(counts), prod(counts))
    assert sum(counts) == 317 and prod(counts) == 92_483_016_192_000

    def extra(table):
        d, a, p, u = rescue(table)
        return a, p, a-p, u, u-a, u-p

    print("Extra all-failure counts | extrema for A, P, A minus P, either, P after A, A after P")
    for masks in ((), (7, 11), (7, 11, 13), (7, 11, 14), TRIPLE, (*TRIPLE, 15)):
        subsets = [[extra(t) for t in v if moments(t, masks) == moments(panel[k], masks)]
                   for k, v in options.items()]
        bounds = [add(tuple(map(fn, zip(*v))) for v in subsets) for fn in (min, max)]
        print(masks, list(zip(*bounds)))
        if masks == ():
            assert bounds == [(9, 7, -16, 13, 2, 2), (29, 26, 20, 39, 23, 25)]
        elif masks == (7, 11):
            assert [v[-1] for v in bounds] == [6, 11]
        elif masks == TRIPLE:
            assert [v[-1] for v in bounds] == [7, 8]
    return options


def common_witness(panel, options):
    # Select once per cell. The same completion is used under every action
    # grouping and every nonnegative price. Lexicographic tie-breaking.
    witness = {k: min(v, key=lambda t: (rescue(t)[1], rescue(t)[3], rescue(t)[2], t))
               for k, v in options.items()}
    print("Per-cell feasible common witness in failure-mask order, 0..15")
    for k in sorted(witness):
        print("/".join(k), len(options[k]), *witness[k])
    limits = {k: tuple(map(min, zip(*(rescue(t) for t in opts)))) for k, opts in options.items()}
    print("Grouping, block, eligibility, separate lower counts A/P/either, witness A/P/either")
    results = []
    for mode in CLASSES:
        blocks = defaultdict(list)
        for k in panel:
            blocks[group(k, mode)].append(k)
        totals = [0] * 6
        for b, keys in sorted(blocks.items()):
            d, a, p, u = add(limits[k] for k in keys)
            dd, aa, pp, uu = rescue(add(witness[k] for k in keys))
            assert d == dd and u == uu and max(a, p) == max(aa, pp)
            # Equal maxima and minimal union give the saddle certificate for
            # EVERY price. A fixed arm with the larger guaranteed rescue count
            # attains that count even at this witness.
            print(mode, b, d, a, p, u, aa, pp, uu)
            q = add(bound(moments(panel[k], PAIR)) for k in keys)
            true = quarter(add(panel[k] for k in keys))
            for offset, length in enumerate((3, 5)):
                i = max(range(length), key=q.__getitem__)
                robust = q[i]
                r = max(a, p)
                values = [0, 4*r - d] + ([4*u - 2*d + r] if length == 5 else [])
                assert robust == max(values) == max(quarter(add(witness[k] for k in keys))[:length])
                totals[offset] += robust
                totals[2 + offset] += true[i]
                totals[4 + offset] += max(true[:length])
                if length == 5 and mode == "joint" and i:
                    print("Selected", b, ACTIONS[i], "guarantee in quarters", robust)
        results.append(totals)
    assert results == [[0, 0, 0, 0, 7, 7], [1, 1, 1, 1, 7, 11],
                       [8, 8, 12, 12, 22, 26], [17, 18, 17, 18, 34, 38]]
    print("Quarter units for one/two backups. Columns are guarantee, actual replay, full-info optimum")
    for mode, totals in zip(CLASSES, results):
        print(mode, *totals)


def family_holdout(hist, panel):
    # Train only on retained records. No fixed full-panel witness is imposed in
    # a training fold. A deterministic action maximizes the worst training value.
    # For reference fit another action to the full training table.
    records = {mode: Counter() for mode in CLASSES}
    n, seen, checks = 0, 0, []
    for domain, bins in hist.items():
        for mult, *masks in bins:
            n += mult
            test = {(lang, domain): tuple(int(i == m) for i in range(16))
                    for lang, m in zip(LANG, masks)}
            seen += mult * int(any(rescue(t)[0] for t in test.values()))
            train = {k: tuple(a - b for a, b in zip(v, test.get(k, ZERO))) for k, v in panel.items()}
            assert sum(sum(v) for v in train.values()) == 894
            assert min(min(v) for v in train.values()) >= 0
            checks.append(tuple(mult * v for v in add(test.values())))
            for mode in CLASSES:
                fields = defaultdict(list)
                for k, t in train.items():
                    fields[group(k, mode)].append((bound(moments(t, PAIR)), quarter(t), quarter(test.get(k, ZERO))))
                for block in fields.values():
                    lower, direct, held = map(add, zip(*block))
                    if any(held):
                        records[mode][lower, direct, held] += mult
    assert (n, seen) == (150, 16) and add(checks) == add(panel.values())
    print("Eligible families", seen, "out of", n, "six-language folds")
    print("Holdout totals in quarters. Default, min/max over all fixed priorities, min/max with stop first")
    points = []
    for mode, rows in records.items():
        scores = []
        for length in (3, 5):
            for fit, label in enumerate(("pair", "observed")):
                def value(order):
                    return sum(row[2][max(order, key=row[fit].__getitem__)] * count
                               for row, count in rows.items())
                choices = {p: value(p) for p in permutations(range(length))}
                default = choices[tuple(range(length))]
                limits = [v for p, v in choices.items() if p[0] == 0]
                print(mode, length // 2, label, default, min(choices.values()),
                      max(choices.values()), min(limits), max(limits))
                scores.append(default)
        points.append(scores)
    assert points == [[0, -9, 0, -26], [-16, -18, -16, -24], [8, 6, 8, -3], [6, 12, 4, 10]]


def gate_checks(panel, options):
    # Missed joint failures and false extra calls are upper bounds. Existing
    # successes are retained. False calls add cost only. One backup is allowed.
    full = rescue(add(panel.values()))
    assert full[1] == full[2]
    scope = {}
    for k, table in panel.items():
        values = bound(moments(table, PAIR))
        arm = max(range(3), key=values.__getitem__)
        if arm:
            scope[k] = arm
    assert scope == {("ko", "airline"): 1, ("pt", "airline"): 2, ("zh", "airline"): 1}
    clients = sum(sum(panel[k]) for k in scope)
    eligible = sum(rescue(panel[k])[0] for k in scope)
    floor = sum(min(rescue(t)[arm] for t in options[k]) for k, arm in scope.items())
    assert (eligible, floor, clients - eligible) == (15, 8, 135)
    assert sum(rescue(panel[k])[arm] for k, arm in scope.items()) == floor
    for d, r, solved in ((full[0], full[1], 900-full[0]), (eligible, floor, clients-eligible)):
        margin = 4*r - d
        for misses in range(d + 1):
            # Enumerate the unknown numbers of missed rescues and nonrescues.
            worst = min(4*(r-x) - (d-x-y) for x in range(r+1) for y in range(d-r+1)
                        if x+y <= misses)
            assert worst == margin - 3*min(misses, r)
            for false in range(solved + 1):
                assert (worst - false > 0) == (3*misses + false < margin)
        print("Single-backup robustness: eligible, rescued, solved in scope, strict budget", d, r, solved, margin)


def main():
    if not __debug__:
        raise SystemExit("Run without -O to execute all checks")
    histogram, cells = load_panel()
    feasible = releases(cells)
    common_witness(cells, feasible)
    family_holdout(histogram, cells)
    gate_checks(cells, feasible)
    print("PASS two independent integer enumerators agree for", completions.cache_info().currsize,
          "distinct sets of pair counts, including family holdouts")


if __name__ == "__main__":
    main()
