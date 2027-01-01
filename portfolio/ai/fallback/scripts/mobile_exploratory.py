"""Post-protocol diagnostics. These do not select the primary comparison."""
from collections import Counter
from fractions import Fraction as F
from io import StringIO

from mobile import cases, scores
from mobile_law import SEEDS3, extremes, dot, vertices
from mobile_policy import envelope


def goals(code):
    """For three seeds, multiplicities alone recover equality of goal strings."""
    if code == "333":
        return (0, 0, 0)
    if code == "111":
        return (0, 1, 2)
    assert sorted(code) == list("122")
    return tuple(int(k) for k in code)


def recoded(rows):
    """The one-law problem after arbitrary within-template common renaming."""
    d = low = high = 0
    for row in rows:
        a, b, c = (3-sum(s) for s in row)
        d += a*b
        low += a*b-min(a*b, a*c, b*c, 9-3*(a+b+c)+a*b+a*c+b*c)
        high += a*b-max(0, a*(b+c-3), b*(a+c-3), c*(a+b-3))
    return F(low, d), F(high, d)


def mismatch(labeled):
    """Expected mismatched requests on a 348-request scale."""
    run = [0]*27
    all_arms = [0]*27
    for g, (a, b, c) in labeled:
        for t, (i, j, k) in enumerate(SEEDS3):
            all_arms[t] += int(g[i] != g[j] or g[j] != g[k])
            run[t] += int(not a[i] and (g[i] != g[j] or (not b[j] and g[i] != g[k])))
    def bounds(vector):
        (p, _), (q, _) = extremes(tuple(vector))
        return 3*p, F(sum(vector), 9), 3*q
    return bounds(all_arms), bounds(run)


def attribution(rows, groups):
    """Condition on reaching the last arm. Distinguish eligible mixed goals."""
    cells = []
    for i, j, k in SEEDS3:
        eligible = rescued = same = kept = 0
        for g, (x, y, z) in zip(groups, rows, strict=True):
            if x[i] or y[j]:
                continue
            clean = g[i] == g[j] == g[k]
            eligible += 1
            rescued += z[k]
            same += clean
            kept += clean*z[k]
        cells.append((eligible, rescued, same, kept))
    p = tuple(map(sum, zip(*cells)))
    recorded = []
    for v in vertices() + ((1,)*27,):
        d, r, same, saved = [dot(v, col) for col in zip(*cells)]
        x = r-saved
        assert d > same > 0 and r >= x > 0
        recorded.append((F(x, r), F(saved, same), F(x, d-same), F(4*r-d, 4*x)))
    return (*p, *(item for col in zip(*recorded)
                  for item in (min(col[:-1]), col[-1], max(col[:-1]))))



def diagnostics(rows, classes):
    labeled = list(zip(classes, rows, strict=True))
    upper = envelope(labeled)
    lower = envelope(labeled, complement=True)
    full, used = mismatch(labeled)
    assert full == (158, F(622, 3), 232)
    numerator = denominator = 0
    for a, b, c in rows:
        e = sum(not (i or j) for i, j in zip(a, b))
        numerator += e*sum(c)
        denominator += 3*e
    assert upper.rescue+upper.bad > 0 and lower.rescue+lower.bad > 0
    assert upper.net(F(1, 4), 0) < 0 and upper.net(F(1, 2), upper.size) < 0
    return (F(numerator, denominator), *recoded(rows), *used,
            F(lower.bad, lower.rescue+lower.bad), F(upper.rescue, upper.rescue+upper.bad),
            upper.rescue, upper.bad, upper.both, upper.extra_rescue, upper.extra_avoid,
            upper.first_break_even(F(1, 4)))


def local_deletions(parts, which, cutoff=F(1, 4)):
    """Count deletions keeping a strict stop on matched, buy on product or all P."""
    keys = sorted(set(which))
    split, robust = [], []
    for group in keys:
        ys = [scores([t for t, g in zip(rows, which) if g != group]) for rows in parts]
        split.append(all(x["matched"].rate() < cutoff < x["product"].rate() for x in ys))
        robust.append(all(x["matched"].rate() < cutoff < x["P_min"].rate() for x in ys))
    return len(keys), sum(split), sum(robust)


def recoding_demo(rows, fill):
    """Verify the exact interaction terms and two Latin witnesses after b edits."""
    r = fill.count("1")
    variables = []
    for t, row in enumerate(rows, 1):
        if all(len(set(x)) == 2 for x in row):
            sign = (-1)**sum(sum(x) == 1 for x in row)
            rare = tuple(x.index(int(sum(x) == 1)) for x in row)
            variables.append((t, sign, "".join(map(str, rare))))
    assert variables == [(31, -1, "210"), (50, 1, "210"), (65, 1, "222"),
                         (68, -1, "020"), (75, -1, "122"), (77, 1, "122")]
    rows = rows[:]
    for b in range(3):
        if b:
            t, p = [(77, (0, 2, 1)), (50, (0, 2, 1))][b-1]
            rows[t-1] = tuple(tuple(x[j] for j in p) for x in rows[t-1])
        results = scores(rows)
        for sign, design in ((-1, "P_min"), (1, "P_max")):
            law = [(i, j, k) for i, j, k in SEEDS3 if (i-j+k) % 3 == sign % 3]
            n = sum((1-x[i])*(1-y[j])*z[k]
                    for x, y, z in rows for i, j, k in law)
            d = sum((1-x[i])*(1-y[j]) for x, y, z in rows for i, j, k in law)
            assert (n, d) == (76-r+sign*(1+b), 296-3*r)
            assert results[design].rate() == F(n, d)
    return variables


def analyze(aw):
    out = StringIO()
    def write(*fields):
        print(*(v if v is not None else "NA" for v in fields), file=out)
    groups = [goals(t[2]) for t in aw]
    assert Counter(len(set(g)) for g in groups) == {1: 37, 2: 5, 3: 74}
    assert [i for i, t in enumerate(aw, 1) if "?" in t[-1]] == [102]
    assert sum(bool(t[1]) for t in aw) == 3
    write("Exploratory. Counts per 348 opportunities unless noted.")
    write("All-arm mismatches. Common P minimum 158, product 622/3, common P maximum 232.")
    write("S = aligned first pair, product backup. LocalP permits template-wise common renaming.")
    write("Used = mismatches among reached arms. Compatible = zero used mismatches.")
    write("R0 and N0 attain compatible qMax. Both, Ronly, Nonly give segment lengths.")
    write("Cut = smallest mean count of used mismatches for a nonnegative total at 1/4.")
    write("roles fill S LocalPmin LocalPmax UsedPmin UsedProduct UsedPmax",
          "qMin qMax R0 N0 Both Ronly Nonly Cut")
    targets = {"DMG": [], "MUG": []}
    crossing, reversals = [], []
    for roles, fill, rows in cases(aw):
        v = diagnostics(rows, groups)
        write(roles, fill, *v)
        x = scores(rows)
        assert x["matched"].rate() < x["P_min"].rate() <= x["product"].rate()
        assert x["matched"].rate() < F(1, 4) and x["P_max"].rate() < F(1, 2)
        if x["product"].rate() > F(1, 4):
            reversals.append((roles, fill))
            assert x["P_min"].rate() > F(1, 4)
        if x["P_min"].rate() < F(1, 4) < x["P_max"].rate():
            crossing.append((roles, fill))
        if roles in targets:
            targets[roles].append(rows)
        if roles == "MUG":
            recoding_demo(rows, fill)
    assert reversals == [("MUG", f) for f in ("00", "01", "10", "11")]
    assert crossing == [("GUD", f) for f in ("00", "10", "11")]
    write("Product buy, matched stop at 1/4", reversals)
    write("P strict ambiguity at 1/4", crossing)
    write("DMG by number of goal strings. Count, templates, matched/product/Pmin/Pmax rates")
    for count in (1, 2, 3):
        subset = [row for row, g in zip(targets["DMG"][0], groups) if len(set(g)) == count]
        write(count, len(subset), *(x.rate() for x in scores(subset).values()))
    for role, parts in targets.items():
        clean = [[t for t, a in zip(rows, aw) if not a[1]] for rows in parts]
        assert all(sample == clean[0] for sample in clean)
        write(role, "exclude rerun templates", len(clean[0]),
              *(x.rate() for x in scores(clean[0]).values()))
    write("DMG single deletions with maximum P rate still below a quarter")
    for source, group in (("template", range(len(aw))), ("app", [t[0] for t in aw])):
        passed = sum(scores([r for r, g in zip(targets["DMG"][0], group) if g != key])
                     ["P_max"].rate() < F(1, 4) for key in set(group))
        write(source, passed, "of", len(set(group)))
    write("MUG single deletions, intersection over all four completions.")
    write("Group, cases, matched stop & product buy, matched stop & all P buy at 1/4")
    write("template", *local_deletions(targets["MUG"], range(len(aw))))
    write("app", *local_deletions(targets["MUG"], [t[0] for t in aw]))
    write("DMG and MUG mixed-goal rescues. First four counts in product cells out of 3,132.")
    write("Triplets give P minimum, product and P maximum for each statistic separately.")
    write("Roles Fill Eligible Rescued EqualEligible EqualRescued",
          "MixedRescueShare[3] EqualRate[3] MixedRate[3] BreakEvenDiscount[3]")
    for roles, fill, rows in cases(aw):
        if roles in targets:
            write(roles, fill, *attribution(rows, groups))
    return out.getvalue()
