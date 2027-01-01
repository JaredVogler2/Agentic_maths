"""Offline transfer test on public 2026 summaries without task-to-quality links."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from json import loads
from pathlib import Path

if __package__:
    from . import voice_check
else:
    import voice_check

DATA = Path(__file__).resolve().parents[1] / "evidence"
FLAGS = ("nonresponse", "interruption", "selectivity", "monologue", "tool_misuse")
CHECKSUMS = {
    "voice.json": "3ca28e63db55ed2fab260711d90ad1c47d2feb4e7b560698396ad389bd613cfb",
    "voice_pairs.json": "369d09317b7b23e561622a38c0cbdb40ec98bd1b06e83d5d5dd366872bc34b42",
    "voice_sources.json": "caddd5ff86d4de376ee93205e7c2a0d1bc1818872017192009bdf71f5cf1f164",
}


def read():
    for name, check in CHECKSUMS.items():
        assert sha256((DATA / name).read_bytes()).hexdigest() == check
    data = loads((DATA / "voice.json").read_text())
    keys = data["g_new"].keys()
    assert len(keys) == 18 and len(data) == 4
    for arm in data.values():
        assert arm.keys() == keys
        for s, n, tab, hist, faults, omitted in arm.values():
            assert 0 <= s <= n <= 50 and len(tab) == 9 and min(tab) >= 0
            assert n == sum(tab) == sum(c for x, c, u in hist)
            assert sum(tab[2::3]) == sum(u for x, c, u in hist)
            assert all(x >= 0 and 0 <= u <= c for x, c, u in hist)
            assert len(faults) == 2 and all(len(h) == 6 and sum(h) == n for h in faults)
            assert all(sum(faults[0][:i]) >= sum(faults[1][:i]) for i in range(6))
            known, possible = sum(tab[:3]), n - sum(tab[3:6])
            assert known == sum(faults[1][:2]) and possible == sum(faults[0][:2])
            assert len(omitted) == len(FLAGS)
            for on, unknown, lo, hi in omitted:
                assert 0 <= on <= on + unknown <= n
                assert known <= lo <= hi <= n and possible <= hi
    return data


def curve(cdf):
    """Lead for fixed signed success CDFs with an initial empty threshold.

    Result is an integer d and a dictionary a with D(eta) =
    d + sum_k a[k] * min(1, k*eta). The companion note proves the recurrence.
    """
    length = len(cdf[0])
    assert length >= 2 and all(r[0] == 0 and len(r) == length for r in cdf)
    base = max(map(sum, zip(*cdf)))
    gain = [[0] * length for i in range(length)]
    for i, row in enumerate(gain):
        for scores in cdf:
            best = scores[i]
            for j in range(i, length):
                best = max(best, scores[j])
                row[j] += best
    prev = gain[0]
    S = [0, prev[-1]]
    for k in range(2, length + 1):
        prev = [max(prev[i] + gain[i][j] for i in range(j + 1)) for j in range(length)]
        S.append(prev[-1])
    assert S[-1] - S[-2] == base
    weights = {k: 2*S[k] - S[k-1] - S[k+1] for k in range(1, length)}
    assert min(weights.values()) >= 0 and sum(weights.values()) + base == S[1]
    return base, {k: v for k, v in weights.items() if v}


def quality(row, rule):
    """(task successes, calls, documented passes, potentially passing calls)."""
    s, n, tab, hist, faults, omitted = row
    dims = {"I": [0], "G": [1], "IG": [0, 1]}[rule]
    states = [(divmod(i, 3), cnt) for i, cnt in enumerate(tab)]
    known = sum(cnt for pair, cnt in states if all(pair[h] == 0 for h in dims))
    possible = sum(cnt for pair, cnt in states if all(pair[h] != 1 for h in dims))
    return s, n, known, possible


def bins(rows, rule):
    return {key: tuple(quality(side, rule) for side in pair) for key, pair in rows.items()}


def interval(row, uncertain=True):
    s, n, passed, possible = row
    return max(0, s + passed - n), min(s, possible if uncertain else passed)


def lead(pair, uncertain=True):
    (a, b), (c, d) = (interval(row, uncertain) for row in pair)
    return a - d, b - c


def total(pairs, uncertain=True):
    return tuple(map(sum, zip(*(lead(pair, uncertain) for pair in pairs.values()))))


def matched(dec, emit):
    """Restrict credit to the same jointly successful tasks in each arm."""
    counts = loads((DATA / "voice_pairs.json").read_text())
    assert counts.keys() == dec.keys()
    for key, row in counts.items():
        both, a, b, neither = row
        assert all(type(v) is int and v >= 0 for v in row)
        assert sum(row) == 50 and (both+a, both+b) == tuple(r[0] for r in dec[key])
    totals = tuple(map(sum, zip(*counts.values())))
    assert totals == (732, 60, 63, 45)
    emit("December paired task counts. Both, A only, B only, neither", *totals)
    emit("Credit only the 732 shared successes. All 50 quality rows remain eligible in each cell.")
    target = {"I": ((29, 315), (24, 322)), "G": ((-128, 186), (-219, 196)),
              "IG": ((-5, 214), (-15, 222))}
    checked = 0
    for gate in target:
        # Only the eligible success count changes. Keep the full cell's
        # quality counts and its original size in the intersection bounds.
        paired = {k: tuple((counts[k][0], *r[1:]) for r in pair)
                  for k, pair in bins(dec, gate).items()}
        for uncertain in (False, True):
            arms = []
            for side in (0, 1):
                bounds = []
                for k, pair in paired.items():
                    lo, hi = interval(pair[side], uncertain)
                    actual = voice_check.matched_counts(dec[k][side][2], counts[k][0], gate, uncertain)
                    assert actual == set(range(lo, hi+1))
                    bounds.append((min(actual), max(actual)))
                    checked += 1
                arms.append(tuple(map(sum, zip(*bounds))))
            delta = arms[0][0]-arms[1][1], arms[0][1]-arms[1][0]
            assert delta == total(paired, uncertain) == target[gate][uncertain]
            emit(gate, "stress" if uncertain else "known", "A/B", *arms, "lead", delta)
    assert checked == 216
    emit("Matched checks. Observed arm-cell-gate cases and three-row controls",
         checked, voice_check.matched_control())


def pool(pairs, fn):
    group = defaultdict(list)
    for key, pair in pairs.items():
        group[fn(key, pair)].append(pair)
    return {name: tuple(tuple(map(sum, zip(*arm))) for arm in zip(*items))
            for name, items in group.items()}


def signs(pair):
    a, b = pair
    return a[0] + a[2] - a[1], b[3] - b[0]


def sign_group(key, pair):
    return tuple(x < 0 for x in signs(pair))


def pool_audit(pairs, fn):
    """Exact loss of the lower bound when some cell labels are suppressed."""
    pooled = pool(pairs, fn)
    sums = defaultdict(list)
    for key, pair in pairs.items():
        sums[fn(key, pair)].append(signs(pair))
    loss = sum(min(sum(max(0, z) for z in column), sum(max(0, -z) for z in column))
               for values in sums.values() for column in zip(*values))
    after = total(pooled)
    before = total(pairs)
    assert before[0] - after[0] == loss and after[1] >= before[1]
    if fn == sign_group:
        assert len(pooled) <= 4 and loss == 0
    return len(pooled), after


def sharp_four_groups():
    # With two successes of four and either one or three passes in each
    # arm, any merging of distinct sign pairs must change the lower bound.
    p = {(u, v): ((2, 4, u, u), (2, 4, v, v)) for u, v in product((1, 3), repeat=2)}
    assert pool_audit(p, sign_group)[0] == 4
    for labels in product(range(3), repeat=4):
        names = dict(zip(p, labels))
        assert pool_audit(p, lambda k, row: names[k])[1][0] < total(p)[0]


def burdens(one, feature, optimistic, top):
    """Counts by burden in an extremal rating or missing-count completion."""
    s, n, tab, hist, faults, omitted = one
    if feature == "faults":
        return Counter(dict(enumerate(faults[0 if optimistic else 1])))
    if feature == "relax":
        # 0 = passes with all five criteria, 1 = passes only when dropping
        # nonresponse, 2 = fails either way. The two pass sets are nested.
        strict = sum(faults[0 if optimistic else 1][:2])
        loose = omitted[0][3 if optimistic else 2]
        return Counter({0: strict, 1: loose-strict, 2: n-loose})
    if feature in ("I", "G", "IG"):
        _, _, known, possible = quality(one, feature)
        p = possible if optimistic else known
        return Counter({0: p, 1: n-p})
    counts = Counter()
    for u, c, unscored in hist:
        hidden = {"literal": 0, "zero": (c if u == 0 else 0), "missing": unscored}[feature]
        counts[u] += c - hidden
        counts[0 if optimistic else top] += hidden
    return +counts


def envelope(rows, feature, upper):
    """Compute by direct Frechet CDFs, then recheck by ordered assignment and flow."""
    top = 1 + max(x for pair in rows.values() for row in pair for x, c, u in row[3])
    hist = [[burdens(row, feature, upper == (side == 0), top)
             for side, row in enumerate(pair)] for pair in rows.values()]
    ranks = [-1] + sorted({x for pair in hist for h in pair for x in h})
    flow_inputs, cdfs = [], []
    for pair, hh in zip(rows.values(), hist):
        signed, assignment = [0] * len(ranks), []
        for side, ((s, n, *_), h) in enumerate(zip(pair, hh)):
            assert sum(h.values()) == n
            best = upper == (side == 0)
            selected = Counter(sorted(h.elements(), reverse=not best)[:s])
            assignment.append(selected)
            accepted, count = 0, 0
            for i, x in enumerate(ranks):
                count += h[x]
                accepted += selected[x]
                bound = min(s, count) if best else max(0, s+count-n)
                assert accepted == bound
                signed[i] += (-1 if side else 1) * bound
        flow_inputs.append(assignment)
        cdfs.append(signed)
    d, terms = curve(cdfs)
    assert (d, terms) == voice_check.transport(flow_inputs)
    thresholds = dict(zip(ranks, map(sum, zip(*cdfs))))
    assert max(thresholds.values()) == d
    return d, terms, thresholds


def value_at(board, cap):
    return board[max(x for x in board if x <= cap)]


def capped(rows, cap):
    intervals = []
    for i in range(2):
        accepted = []
        for pair in rows.values():
            s, n, tab, hist, *_ = pair[i]
            p = sum(c for u, c, missing in hist if u <= cap)
            accepted.append(interval((s, n, p, p)))
        intervals.append(tuple(map(sum, zip(*accepted))))
    return tuple(intervals)


def run():
    data = read()
    dec = {key: (a, data["o_new"][key]) for key, a in data["g_new"].items()}
    oct_all = {key: (a, data["o_old"][key]) for key, a in data["g_old"].items()}
    assert all(row[1] == 50 for pair in dec.values() for row in pair)
    deficit = sum(b[0] - a[0] for a, b in dec.values())
    assert deficit > 0
    oct_clean = {k: pair for k, pair in oct_all.items() if all(row[1] == 50 for row in pair)}
    assert len(oct_clean) == 13
    records = []

    def emit(*parts):
        records.append(" ".join(map(str, parts)))

    emit("Voice v2 transfer test. Direction A (Google package) minus B (OpenAI package).")
    emit("I means Interaction, G means Generation and IG requires both. Intervals use counts.")
    emit("Known requires explicit passes. Stress allows unscored components to resolve either way.")
    emit("Arms       task successes / scored     errors     zero utterances     official mean cell reward")
    for arm in ("g_new", "o_new", "g_old", "o_old"):
        rows = data[arm].values()
        n = sum(r[1] for r in rows)
        s = sum(r[0] for r in rows)
        zeros = sum(c for r in rows for u, c, z in r[3] if not u)
        score = sum(Fraction(r[0], r[1]) for r in rows) / len(rows)
        emit(f"{arm:10} {s:5} / {n:3} {900-n:19} {zeros:17} {float(score):22.9f}")
    emit("Historical joint complete-cell sample excludes", ", ".join(sorted(oct_all.keys()-oct_clean.keys())))
    emit("")
    for name, panel in (("December", dec), ("December matched cells", {k: dec[k] for k in oct_clean}),
                        ("October matched cells", oct_clean)):
        sa, sb = (sum(r[i][0] for r in panel.values()) for i in range(2))
        emit(name, len(panel)*50, "slots per arm. Raw A/B", sa, sb, "lead", sa-sb)
        for feature in ("I", "G", "IG"):
            p = bins(panel, feature)
            margins = [tuple(map(sum, zip(*(row[i][2:] for row in p.values())))) for i in range(2)]
            emit(feature, "pass counts (known, possible) A/B", *margins, "lead known", total(p, False),
                 "stress", total(p))
            if name == "December":
                joint = [tuple(map(sum, zip(*(interval(row[i]) for row in p.values())))) for i in (0, 1)]
                emit(feature, "joint counts under stress A/B", *joint)
                assert (joint[0][0] - joint[1][1], joint[0][1] - joint[1][0]) == total(p)
            pool_audit(p, sign_group)
    emit("")
    matched(dec, emit)
    emit("")
    emit("December with unscored components free. Each row gives raw task lead, I bounds and IG bounds.")
    interests = [bins(dec, k) for k in ("I", "IG")]
    for key in sorted(dec):
        a, b = dec[key]
        emit(f"{key:12} {a[0]-b[0]:3}   {str(lead(interests[0][key])):12} {lead(interests[1][key])}")
    emit("")
    for feature, p in zip(("I", "IG"), interests):
        lo, hi = total(p)
        emit(feature, "stress. Strict positive lead possible above discount", Fraction(deficit, deficit+hi),
             "and forced above", Fraction(deficit, deficit+lo))
        emit("Information retained, group count, lead interval")
        for name, fn in (("Pooled", lambda k, x: 0), ("Domain", lambda k, x: k.split("/")[1]),
                         ("Language", lambda k, x: k.split("/")[0]), ("Lower signs", sign_group),
                         ("zh/airline separately", lambda k, x: k == "zh/airline"),
                         ("All cells", lambda k, x: k)):
            emit(name, *pool_audit(p, fn))
        for label, fn in (("cell", lambda k: k), ("language", lambda k: k.split("/")[0]),
                          ("domain", lambda k: k.split("/")[1])):
            drops = {}
            for item in sorted(set(map(fn, p))):
                q = {k: r for k, r in p.items() if fn(k) != item}
                drops[item] = (sum(a[0]-b[0] for a, b in q.values()), *total(q))
            raw, lower, _ = zip(*drops.values())
            emit("Delete one", label, "raw range", (min(raw), max(raw)), "lower range",
                 (min(lower), max(lower)), "minimum at", min(drops, key=lambda k: drops[k][1]))
        emit("")
    emit("Interaction variants. Keep the failure threshold of two, dropping one criterion at a time.")
    for name, panel in (("December", dec), ("October matched cells", oct_clean)):
        for h, flag in enumerate(FLAGS):
            alternatives = {k: tuple((*r[:2], *r[5][h][2:]) for r in pair) for k, pair in panel.items()}
            margins = [tuple(map(sum, zip(*(row[i][5][h][:2] for row in panel.values())))) for i in (0, 1)]
            emit(name, flag, "(flagged, unknown) A/B", *margins, "lead after omission", total(alternatives))
            if name == "December" and h == 0:
                relaxed = total(alternatives)
    # A binary status correction changes any hard-gate bound by at most one.
    # Construct a tie by reclassifying B failures, preserving task-success counts.
    margin = total(interests[0])[0]
    remaining = margin
    changed = {}
    for key, (a, b) in interests[0].items():
        s, n, observed, possible = b
        flips = min(remaining, max(0, s-possible))
        assert possible + flips <= n
        changed[key] = a, (s, n, observed+flips, possible+flips)
        remaining -= flips
    assert remaining == 0 and total(changed)[0] == 0
    emit("Minimum binary Interaction verdict changes to erase strict guarantee", margin)
    emit("")
    emit("December curves. Base + sum of multiplicity times min(1, index * eta).")
    emit("Top bucket is one above the maximum reported count. The empty cap is -1.")
    for feature in ("I", "G", "IG", "faults", "relax", "literal", "zero", "missing"):
        ends = [envelope(dec, feature, upper) for upper in (False, True)]
        for title, (d, terms, scores) in zip(("lower", "upper"), ends):
            caps = [x for x, y in scores.items() if y == d]
            emit(feature, title, "base", d, "index-to-multiplicity", terms,
                 "D(1)", d + sum(terms.values()), "first best common cap", min(caps))
        if feature in ("I", "G", "IG"):
            assert tuple(e[2][0] for e in ends) == total(bins(dec, feature))
            continue
        if feature in ("faults", "relax"):
            outcomes = [tuple(e[2][x] for e in ends) for x in range(6 if feature == "faults" else 3)]
            assert outcomes[-1] == (-deficit, -deficit)
            if feature == "faults":
                assert outcomes[1] == total(interests[0])
                emit("All flag count caps 0 through 5", outcomes)
            else:
                hard = total(interests[0])
                assert outcomes[:2] == [hard, relaxed]
                emit("Relaxing nonresponse only. Hard gate, relaxed gate, all", *outcomes)
                emit("Strict guarantee at full discount iff relaxation below",
                     Fraction(hard[0], hard[0] - relaxed[0]))
                for label, hard_end, loose_end in zip(("lower", "upper"), hard, relaxed):
                    emit(label, "coefficients for (1, lambda, lambda*theta)",
                         (-deficit, deficit + hard_end, loose_end - hard_end))
            continue
        for cap in (9, 19, 58):
            lo, hi = (value_at(end[2], cap) for end in ends)
            if feature == "literal":
                a, b = capped(dec, cap)
                assert (lo, hi) == (a[0]-b[1], a[1]-b[0])
                emit("cap", cap, "A", a, "B", b, "lead", (lo, hi))
            else:
                emit("cap", cap, "lead", (lo, hi))
    sharp_four_groups()
    cases = voice_check.brute_force(curve)
    emit("")
    emit("Verified 16 complete curves by independent integer flow and 81 attempted mergers of four sign cells.")
    emit("Exhaustive check. Marginal panels, distinct linked signed panels counted within each, prices", *cases)
    return "\n".join(records) + "\n"


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the checks execute")
    result = run()
    assert result == (DATA / "voice_results.txt").read_text()
    print(result, end="")
    print("PASS voice transfer, complete scalar curves and independent checks")


if __name__ == "__main__":
    main()
