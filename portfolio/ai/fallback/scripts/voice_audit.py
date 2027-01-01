"""Verifier misses after two agent failures. Stand-alone replay for Python 3.10+.

The default is offline. --verify-sources reads 21 pinned public files in memory
and reconstructs the anonymous histograms below. --archive-dir points to a local
tau2-bench checkout instead. No downloaded code is executed. No task text,
agent traces or audio are needed. Prices, dual checks and risk use integers or
fractions. Decimal checks, optional LP retests and plotting use floating point.
Use --plan 2 3/5 1 to print an optimal schedule under the replay assumptions.

Derived outcomes from Sierra Research's tau2-bench repository. Credits to
Sierra Research, Google, OpenAI, xAI, Phonic and Avartha. See the accompanying
evidence/TAU2-LICENSE.txt, copyright (c) 2025 Sierra Research.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
from json import dumps, loads
from math import comb, lcm
from pathlib import Path
from typing import NamedTuple
from urllib.request import urlopen


class Row(NamedTuple):
    group: int
    domain: str
    language: str
    code: int

    def result(self, tag):
        bit = 1 << BITS.index(tag)
        return None if self.code & (bit << 8) else int(not self.code & bit)

    def eligible(self, pair):
        results = [self.result(t) for t in pair]
        return False if 1 in results else None if None in results else True

    def mask(self):
        assert all(self.result(t) is not None for t in ARMS)
        return "".join(t for t in ARMS if self.result(t))


def load():
    rows = []
    assert tuple(HIST) == DOMAIN
    for dom, hist in HIST.items():
        assert len({z[1:] for z in hist}) == len(hist)
        assert sum(z[0] for z in hist) == 50
        for n, *values in hist:
            assert n >= 1 and len(values) == 6
            assert all(0 <= v < 65536 and not (v & (v >> 8)) for v in values)
            for _ in range(n):
                g = len(rows)//6
                rows.extend(Row(g, dom, lang, v) for lang, v in zip(LANG, values))
    assert len(rows) == 900
    stats = tuple((sum(r.result(t) == 1 for r in rows),
                   sum(r.result(t) is None for r in rows)) for t in BITS)
    assert stats == ((792, 0), (795, 0), (786, 0), (786, 0),
                     (641, 2), (749, 0), (616, 2), (712, 9))
    print("Successful trials and errors by arm", dict(zip(BITS, stats)))
    # The low four bits must project to the original voice_retry.json.
    original = {}
    for domain, codes in HIST.items():
        c = Counter()
        for n, *z in codes:
            c[tuple(v & 15 for v in z)] += n
        original[domain] = [[n, *key] for key, n in sorted(c.items())]
    digest = sha256(dumps(original, separators=(",", ":")).encode("ascii")).hexdigest()
    assert digest == "26fe1c1855456d07d5ad8252c84a98a5d5dc5f5c21ed0f4fcc7fcd2d67b9b6f0"
    print("Scored trials", 8*len(rows)-sum(b for a, b in stats))
    return rows


def families(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.group].append(r)
    return groups


def sorted_names(rows):
    return tuple(sorted(r.mask() for r in rows))


def identify(rows, october, december):
    """Identify families by observed counts. No canonical IDs are retained."""
    groups = families(december)
    assert len(groups) == 16
    targets = (("", "X", "X", "X", "X", "X"), ("", "AX", "P", "XPQ"),
               ("A", "AP", "PQ", "PQ", "XPQ"), ("AXPQ",))
    h, r, t, u = [[g for g, group in groups.items() if sorted_names(group) == target]
                  for target in targets]
    assert list(map(len, (h, r, t, u))) == [1, 1, 1, 3]
    old = Counter((v.group, v.mask()) for v in october if len(v.mask()) == 1)
    assert old[h[0], "X"] == 5
    assert sorted_names(families(october)[h[0]]) == targets[0]
    assert max(n for pair, n in old.items() if pair != (h[0], "X")) == 2
    for languages in combinations(LANG, 4):
        cut = Counter((v.group, v.mask()) for v in october
                      if v.language in languages and len(v.mask()) == 1)
        assert max_orders(cut) == ((h[0], "X"),)
    assert groups[h[0]][0].domain == "airline" and groups[r[0]][0].domain == "retail"
    assert len(families(rows)[h[0]]) == 6
    return h[0], r[0], t[0], tuple(sorted(u))


@lru_cache(None)
def outcome(mask, order):
    for j, arm in enumerate(order, 1):
        if arm in mask:
            return 1, j
    return 0, len(order)


def total(rows, order):
    success = calls = 0
    for row in rows:
        s, c = outcome(row.mask(), order)
        success += s
        calls += c
    return success, calls


def utility(mask, order, price):
    success, calls = outcome(mask, order)
    return success*price.denominator - calls*price.numerator


def max_orders(scores):
    value = max(scores.values())
    return tuple(p for p, v in scores.items() if v == value)


def fit_checks(train, test, orders, special):
    """Fit on all earlier rows and on each six-language exclusion.

    For every fold also certify the whole price interval by comparing lines at
    its endpoints and demanding a unique optimum at the interior price 1/4.
    Independently compare the earlier worst-case objective for two affected
    families at 1/4. Only the held-out rows contribute to the cross-fit total.
    """
    all_train = families(train)
    earlier = {g: Counter(row.mask() for row in group) for g, group in all_train.items()}
    ps = F(1, 4)
    contributions = {}
    for order in orders:
        rs, cs, loss = [0]*150, [0]*150, [0]*150
        for g, group in earlier.items():
            for mask, count in group.items():
                y, j = outcome(mask, order)
                rs[g] += count*y
                cs[g] += count*j
                loss[g] += count*max(0, utility(mask, order, ps))
        top = sorted(range(150), key=loss.__getitem__, reverse=True)[:3]
        contributions[order] = sum(rs), sum(cs), rs, cs, loss, top

    fitted = {}
    for leave in (None, *range(150)):
        corners = ({}, {})
        quarter, robust = {}, {}
        for p, (s, c, rs, cs, loss, top) in contributions.items():
            if leave is not None:
                s, c = s-rs[leave], c-cs[leave]
            corners[0][p], corners[1][p] = 21*s-5*c, 5*s-2*c
            quarter[p] = 4*s-c
            robust[p] = quarter[p]-sum([loss[j] for j in top if j != leave][:2])
        winner = "AP" if leave == special else "AX"
        assert max_orders(quarter) == max_orders(robust) == (winner,)
        assert all(winner in max_orders(edge) for edge in corners)
        fitted[leave] = winner
    assert Counter(fitted.values()) == {"AX": 150, "AP": 1}  # includes the full fit
    evaluated = [outcome(r.mask(), fitted[r.group]) for r in test]
    assert tuple(map(sum, zip(*evaluated))) == (18, 77)
    assert total(test, fitted[None]) == (23, 77)
    return total(train, fitted[None])


def transfer(rows, orders):
    previous = [r for r in rows if r.eligible("go") is True]
    unresolved = [r for r in rows if r.eligible("go") is None]
    current = [r for r in rows if r.eligible("GO")]
    assert len(unresolved) == 2 and not set(unresolved) & set(current)
    assert sorted(r.mask() for r in unresolved) == ["", "AXPQ"]
    assert all(r.eligible("go") is False and not r.eligible("GO")
               for r in rows if r.result("X") is None)
    assert len(set(r.group for r in previous)) == 48
    kept = set(current) & set(previous)
    groups = (previous, current, kept, set(current)-kept, set(previous)-kept)
    totals = [(len(g), *(total(g, a)[0] for a in ARMS)) for g in groups]
    assert totals == [(106, 60, 47, 56, 50), (45, 13, 16, 13, 10),
                      (31, 6, 11, 5, 4), (14, 7, 5, 8, 6), (75, 54, 36, 51, 46)]
    print("Eligible and rescued by A X P Q, before resolving two ambiguous earlier rows")
    for tag, values in zip(("Earlier", "December", "Both", "Added", "Removed"), totals):
        print(tag, *values)
    complete = [r for r in rows if r.code < 256]
    common = [r for r in complete if r.eligible("GO")]
    assert (len(complete), len(common), *(total(common, a)[0] for a in ARMS)) == (887, 42, 11, 15, 13, 10)
    # Either trigger might be misclassified in a thought experiment. A false
    # call can always be placed on a resolved row with all four backups failed.
    assert sum(not r.eligible("GO") and r.result("X") is not None and not r.mask()
               for r in rows) == 15
    roles = identify(rows, previous, current)
    fits = []
    for flags in product((0, 1), repeat=2):
        early = previous + [r for r, keep in zip(unresolved, flags) if keep]
        assert identify(rows, early, current) == roles
        fits.append(fit_checks(early, current, orders, roles[0]))
    assert sorted(fits) == [(80, 152), (80, 154), (81, 153), (81, 155)]
    assert [net(sums(current, lambda row: "AX", F(1, 4)), k) for k in (2, 3)] == [-3, -9]
    print("Earlier exclusive hits select H and X in all 15 four-language subsets.")
    print("All four earlier completions, AX rescues and calls", sorted(fits))
    print("Each 150-fold check gives 149 AX, 1 AP, December 18/77 vs 23/77 fixed")
    return current, roles


def sums(rows, policy, price):
    """A policy maps each row to its order, for deterministic sensitivity checks."""
    amount, loss = 0, Counter()
    for r in rows:
        val = utility(r.mask(), policy(r), price)
        amount += val
        loss[r.group] += max(0, val)
    return amount, sorted(loss.values(), reverse=True)


def net(values, k):
    total, losses = values
    return total-sum(losses[:k])


def pure_checks(rows, orders):
    for k, cutoff, tied in [(2, F(5, 21), "AX"), (3, F(8, 37), "X")]:
        trial = {p: net(sums(rows, lambda r: p, cutoff), k) for p in orders}
        assert max(trial.values()) == trial[tied] == 0
        print("Pure price threshold", k, cutoff, "attained by", tied)
    ps = F(1, 4)
    all_fixed = [sums(rows, lambda r: p, ps) for p in orders]
    values = [F(max(net(v, k) for v in all_fixed), 4) for k in range(5)]
    assert values == [F(19, 4), F(5, 4), 0, 0, 0]
    print("Fixed lists, quarter price, 0..4 affected families", *values)
    # Conditional policy controls. Families lie within domains, allowing the
    # combination of their loss arrays before the adversary chooses its targets.
    by_domain = [[sums([r for r in rows if r.domain == d], lambda r: p, ps)
                  for p in orders] for d in DOMAIN[:2]]
    assert all(r.domain != "telecom" for r in rows)
    combined = [(x+y, sorted(a+b, reverse=True))
                for (x, a), (y, b) in product(*by_domain)]
    assert len(combined) == 4225
    assert [max(net(v, k) for v in combined) for k in (2, 3)] == [1, 0]
    languages = dict(zip(LANG, ("A", "", "X", "P", "", "A")))
    lang = sums(rows, lambda r: languages[r.language], ps)
    assert [net(lang, k) for k in (2, 3)] == [19, 16]
    print("Domain optima at k=2,3 are 1/4 and 0. A language example gives 19/4 and 4.")


def worst(rows, actions, price, k, audit_limit, beta=F(1)):
    """Exact lower certificate, including a grouped adversary.

    actions contains (probability, list, inspected family or None).
    The verifier misses an arbitrary subset of eligible rows in <= k families.
    It cannot react to the realized randomized action. If the audit
    sensitivity is uncertain, use the worst rate in [beta,1] on each
    suppressed row. Rates are fixed before any conditional order draw.
    """
    assert all(p >= 0 for p, order, tag in actions)
    assert sum(p for p, order, tag in actions) == 1
    assert sum(p for p, order, tag in actions if tag is not None) <= audit_limit
    base, damage = 0, Counter()
    for row in rows:
        z = inspected = 0
        for p, order, target in actions:
            val = p*utility(row.mask(), order, price)
            z += val
            if target == row.group:
                inspected += val
        base += z
        damage[row.group] += max(0, z-min(beta*inspected, inspected))
    # Independent check of the top-k loss by enumerating all eligible family choices.
    harm = sum(sorted(damage.values(), reverse=True)[:k])
    denominator = lcm(*(v.denominator for v in damage.values()))
    losses = [int(v*denominator) for v in damage.values()]
    assert harm*denominator == max(sum(subset) for subset in combinations(losses, k))
    return F(base-harm, price.denominator)


def best_order(weights, orders, price):
    """All orders vs independent subset recurrence, with integer-scaled weights."""
    def value(p):
        return sum(n*utility(mask, p, price) for mask, n in weights.items())

    @lru_cache(None)
    def dp(tried):
        remain = {m: n for m, n in weights.items() if not tried.intersection(m)}
        best = 0
        for tag in ARMS:
            if tag not in tried:
                rescue = sum(n for m, n in remain.items() if tag in m)
                gain = price.denominator*rescue-price.numerator*sum(remain.values())
                best = max(best, gain+dp(tried.union(tag)))
        return best

    direct = max(value(p) for p in orders)
    assert direct == dp(frozenset())
    return direct


def attack(rows, roles, k, branch):
    """A distribution over two genuine miss sets for each supporting line."""
    h, r, t, u = roles

    def hit(g, predicate=lambda s: True):
        return {v for v in rows if v.group == g and predicate(v.mask())}

    retail = hit(r, lambda s: "X" in s)
    five = hit(h, lambda s: "X" in s)
    triple = hit(t, lambda s: s in ("XPQ", "A", "AP"))
    assert tuple(map(len, (retail, five, triple))) == (2, 5, 3)
    if branch == 0 and k == 2:
        events = [(F(1, 2), retail | five), (F(1, 2), retail | triple)]
    elif branch == 0 and k == 3:
        events = [(F(3, 5), retail | triple | five),
                  (F(2, 5), retail | triple | hit(u[0]))]
    else:
        anchor = retail if k == 2 else retail | hit(u[0])
        events = [(F(2, 5), anchor | five), (F(3, 5), anchor | hit(u[k-2]))]
    assert sum(p for p, z in events) == 1
    assert all(len(families(z)) == k for p, z in events)
    return {v: sum((p for p, z in events if v in z), F(0)) for v in rows}


def checked_upper(rows, orders, groups, miss, price, alpha, eta):
    """Compare all lists for each possible audit against alpha + eta*I(audit)."""
    scale = lcm(*(p.denominator for p in miss.values()))
    weights = Counter()
    addback = defaultdict(Counter)
    for v in rows:
        a = int(scale*miss[v])
        weights[v.mask()] += scale-a
        addback[v.group][v.mask()] += a
    for target in (None, *groups):
        best = F(best_order(weights + addback[target], orders, price),
                 scale*price.denominator)
        assert best <= alpha + (eta if target is not None else 0)
    return (len(groups)+1)*len(orders)


def lines(price, k):
    p = price
    if k == 2:
        a, slope = 11-39*p, F(5, 2)*(1-p)
        mix = (2*(1-2*p)/3, (1+p)/3, p)
    else:
        a, slope = (48-183*p)/5, 3*(1-p)
        mix = ((4-9*p)/5, (1+4*p)/5, p)
    b = (67-212*p)/5-k*(1-p)
    return (a, slope), (b, 2*(1-p)), mix


def announced(rows, orders, roles, price, k):
    h, r, t, u = roles
    expected = 15-k-(44-k)*price
    assert worst(rows, [(F(1), "X", h)], price, k, 1) == expected
    # Whichever target is announced, the adversary can suppress two X hits
    # in one other family and one all-arm hit in each of k-1 more.
    for protected in families(rows):
        g = r if protected != r else h
        missed = {v for v in rows if v.group == g and "X" in v.mask()}
        missed = set(sorted(missed)[:2])
        for t in [j for j in u if j != protected][:k-1]:
            missed.update(v for v in rows if v.group == t)
        assert len(missed) == k+1 and len(families(missed)) == k
        assert all(v.group != protected for v in missed)
        weights = Counter(v.mask() for v in rows if v not in missed)
        assert best_order(weights, orders, price) == expected*price.denominator
    return expected


def frontier(rows, orders, roles):
    h, r, t, u = roles
    checks = 0
    for k, end in [(2, F(11, 39)), (3, F(16, 61))]:
        for price in (F(7, 29), F(1, 4), end):
            left, right, mix = lines(price, k)
            knot = 2*(2-7*price)/(5*(1-price))
            assert 0 < knot < 1 and left[0] >= 0
            assert left[0]+left[1]*knot == right[0]+right[1]*knot
            assert left[1] > right[1] > 0
            for which, (c, slope) in enumerate((left, right)):
                miss = attack(rows, roles, k, which)
                checks += checked_upper(rows, orders, families(rows), miss, price, c, slope)
            policies = [
                [(p, name, None) for p, name in zip(mix, "AXP")],
                [(price, "A", None), (price, "P", None),
                 (1-2*price-knot, "X", None), (knot, "X", h)],
                [(F(4, 5), "X", h), (F(1, 5), "X", r)]]
            values = []
            for cap, choices in zip((0, knot, 1), policies):
                lower = worst(rows, choices, price, k, cap)
                assert lower == min(a+m*cap for a, m in (left, right))
                values.append(lower)
            public = announced(rows, orders, roles, price, k)
            assert values[2]-public == F(2, 5)*(1-price)
            print("k", k, "price", price, "knot", knot, "values", *values, "announced", public)
        assert values[0] == 0
    # At the quarter price a fractional attack on four families suffices for
    # zero value without an audit. Monotonicity covers all larger k.
    weights = Counter()
    for row in rows:
        g, s = row.group, row.mask()
        w = 5
        if g == r and "X" in s or g == t and s in ("XPQ", "A", "AP") or g == u[0]:
            w = 0
        elif g == h and "X" in s:
            w = 2
        elif g == u[1]:
            w = 3
        weights[s] += w
    assert best_order(weights, orders, F(1, 4)) == 0
    print("Two upper lines for each k. Exact order comparisons", checks,
          "including all active audit choices and no audit.")


def strong_check(rows, roles):
    """High sensitivity. Recovering at least beta of a miss in expectation
    gives the perfect-check frontier with an effective budget of beta*B.
    Check the algebra at endpoints and an interior price and sensitivity.
    """
    h, r, t, u = roles
    tested = 0
    for k, end in ((2, F(11, 39)), (3, F(16, 61))):
        for price in (F(7, 29), F(1, 4), end):
            left, right, mix = lines(price, k)
            knot = 2*(2-7*price)/(5*(1-price))
            for beta in (F(4, 5), F(9, 10), F(1)):
                b = knot/beta
                x = F(4, 5)/beta
                turns = [
                    (0, [(p, name, None) for p, name in zip(mix, "AXP")]),
                    (b, [(price, "A", None), (price, "P", None),
                         (1-2*price-b, "X", None), (b, "X", h)]),
                    (1, [(x, "X", h), (1-x, "X", r)])]
                for cap, actions in turns:
                    value = worst(rows, actions, price, k, cap, beta)
                    assert value == min(a+s*beta*cap for a, s in (left, right))
                    tested += 1
                public = worst(rows, [(F(1), "X", h)], price, k, 1, beta)
                assert public == 15-k-(44-k)*price
                assert value-public == 2*(beta-F(4, 5))*(1-price)
    print("Audit sensitivity >= 4/5. Strategy and effective-budget checks", tested)




def policies(branch, k, b):
    """Scaled schedule and attack at a rational audit sensitivity b.

    Each entry is the probability of the action (target, list) or the
    marginal probability of hitting H or T in a dual attack. The common denominator D is
    positive throughout the interval specified for the branch.
    """
    t = 20-15*b
    # x on (H,X), y split over (T,A) and (T,P), z split over (R,AP)
    # and (R,PA). Residual mass w split over (R,A) and (R,P).
    zero = F(0)
    y = z = e = zero
    if branch == "I":
        D = 24-20*b if k == 2 else t
        x = (10-5*b)/D if k == 2 else 8/D
        y = 1-x
        d = (12-5*b)/D
        e = 1-d if k == 2 else F(1)
    elif branch == "II":
        D = 5*b*t*(t-8)
        x = 8/t
        y = (2-4*x)/(5*b)
        d = (F(48, 5)-2*b)/t
        e = F(2, 5)
    elif branch == "III":
        D = 40-45*b
        x = 14/D
        z = (4*x-2)/3
        d = (12+6*b)/D
        e = (-20+95*b-45*b*b)/D
    elif branch == "IV" and k == 2:
        D = 32-15*b
        x = 18/D
        z = 1-x
        d = (18-5*b)/D
        e = 1-d
    elif branch == "IV":
        D = 5*(8+16*b-15*b*b)
        x = (14+65*b)/D
        y = (34-75*b)/D
        z = 1-x-y
        d = (12+75*b-25*b*b)/D
        e = 5*(-4+29*b-15*b*b)/D
    elif branch == "V":
        D = 25-15*b
        x = 13/D
        z = 1-x
        d = (11-5*b)/D
    else:
        assert branch == "S"
        D = t
        x = 8/t
        d = (8-2*b)/t
    w = 1-x-y-z
    if branch in ("I", "II"):
        tp, rp = y/(4*(1-x)), w/(4*(1-x))
    else:
        tp, rp = y/4, w/2
    ap = 3*z-x if branch == "IV" else z/2
    actions = (x, y-tp, tp, w-rp, rp, ap, z-ap)
    return D, actions, d, e


def shift(poly, c):
    """Coefficients of p(c+x), in ascending powers of x."""
    return [sum(t*comb(j, i)*c**(j-i) for j, t in enumerate(poly) if j >= i)
            for i in range(len(poly))]


def interval_test(poly, a, b, depth=0):
    """For a polynomial on [a,b], nonnegative Bernstein coefficients suffice."""
    n = len(poly)-1
    powers = [t*(b-a)**i for i, t in enumerate(shift(poly, a))]
    coeffs = [sum(powers[j]*F(comb(i, j), comb(n, j)) for j in range(i+1))
              for i in range(n+1)]
    if min(coeffs) >= 0:
        return depth
    assert depth < 6, (poly, a, b, coeffs)
    mid = (a+b)/2
    return max(interval_test(poly, a, mid, depth+1),
               interval_test(poly, mid, b, depth+1))


def signs(poly, left, right):
    """Remove exact quadratic factors at irrational endpoints.

    A boundary is (lower rational, upper rational, descending quadratic
    encoded constant first), with empty quadratic at a rational endpoint.
    """
    poly = list(poly)
    while poly and not poly[-1]:
        poly.pop()
    if not poly:
        return 0
    for boundary, orientation in ((left, -1), (right, 1)):
        lo, hi, root = boundary
        if root:
            def f(x):
                return root[0]+root[1]*x+root[2]*x*x
            assert f(lo) > 0 > f(hi)
            assert root[1]+2*root[2]*right[1] < 0
            while len(poly) >= 3:
                temp = list(poly)
                div = []
                while len(temp) >= 3:
                    c = temp.pop()/root[2]
                    temp[-1] -= c*root[1]
                    temp[-2] -= c*root[0]
                    div.append(orientation*c)
                if any(temp):
                    break
                poly = div[::-1]
    return interval_test(poly, left[0], right[1])


def interpolate(points):
    """Interpolate degree <= 4 by Newton divided differences. Verify extra nodes."""
    ys = list(points.values())[:5]
    xs = list(points)[:5]
    differences, basis, result = ys, [F(1)], [F(0)]*5
    for i, x in enumerate(xs):
        for j, p in enumerate(basis):
            result[j] += p*differences[0]
        differences = [(v-u)/(xs[j+i+1]-xs[j])
                       for j, (u, v) in enumerate(zip(differences, differences[1:]))]
        basis = [p-x*q for p, q in zip([0]+basis, basis+[0])]
    assert all(sum(v*x**j for j, v in enumerate(result)) == y for x, y in points.items())
    return tuple(result)


def supporting_line(k, branch, b):
    D, _, d, e = policies(branch, k, b)
    full = 16-3*k+2*e-(12-15*b)*d  # in quarter units
    slope = 8+4*e-(20-15*b)*d
    return D, full, slope, d, e


def upper_at(k, branch, b, B):
    if branch == "L":
        return (5 if k == 2 else F(9, 5)) + (F(15, 2) if k == 2 else 9)*b*B
    if branch == "M":
        return F(56, 5)-3*k+6*b*B
    _, full, slope, _, _ = supporting_line(k, branch, b)
    return full-slope*(1-B)


def candidate(k, name, b, roles):
    """Scaled knot certificate. A suffix 0 leaves the last singletons unaudited."""
    h, r, t, u = roles
    withhold = name.endswith("0")
    if name == "H0":
        D = 24-15*b if k == 2 else 20-15*b
        B = (10 if k == 2 else 8)/D
        actions = [(B, "X", h), (F(1, 4), "P", None), (F(3, 4)-B, "A", None)]
        return D, actions, B, upper_at(k, "L", b, B)
    j = name.rstrip("0")
    D, masses, _, _ = policies(j, k, b)
    y = None if withhold else r
    pairs = [(h, "X"), (t, "A"), (t, "P"), (y, "A"), (y, "P"),
             (r, "AP"), (r, "PA")]
    actions = [(p, order, g) for p, (g, order) in zip(masses, pairs)]
    B = 1-masses[3]-masses[4] if withhold else F(1)
    if withhold:
        assert supporting_line(k, j, b)[2] == 2*b
    return D, actions, B, upper_at(k, j, b, B)


def certify(samples, left, right):
    """Use identical column values once, including all seven check points."""
    assert len(set(map(len, samples.values()))) == 1
    scenarios = set(zip(*samples.values()))
    depth = 0
    for seq in scenarios:
        poly = interpolate(dict(zip(samples, seq)))
        depth = max(depth, signs(poly, left, right))
    return len(next(iter(samples.values()))), len(scenarios), depth


def sensitivity_bounds(rows, orders, roles):
    """Full price-1/4 diagram, all audit budgets and sensitivities.

    Each scaled inequality is a polynomial of degree at most four. Interpolate
    at five rational points, check two more, then certify its sign throughout.
    Extra rational equalities of degree <=7 are checked at nine points.
    """
    h, r, t, u = roles
    groups = families(rows)
    S = {v: v.mask() for v in rows}
    hit = {v for v in rows if set(S[v]).intersection("AXP")}
    pay = {o: {v: utility(S[v], o, F(1, 4)) for v in rows} for o in orders}
    five = [v for v in groups[h] if "X" in S[v]]
    two = [v for v in groups[r] if "X" in S[v]]
    three = [v for v in groups[t] if S[v] in ("A", "AP", "XPQ")]
    assert (len(five), len(two), len(three)) == (5, 2, 3)

    def linear(values, vs):
        return sum(values[v] for v in vs)

    def effects(a):
        other = [linear(a, groups[g]) for g in u]
        assert len(set(other)) == 1
        return [linear(a, vs) for vs in (rows, five, two, three)] + [other[0]]

    effect = {order: effects(pay[order]) for order in orders}

    def upper(k, branch, b):
        D, V, slope, d, e = supporting_line(k, branch, b)
        residue = (k-1-d-e)/3
        out = [D-1, *[D*z for z in (slope, d, 1-d, e, 1-e, residue, 1-residue)]]
        for order, (s, five0, two0, three0, single) in effect.items():
            if branch == "S" and len(order) > 1:
                continue
            restore = (d*five0, two0, e*three0, residue*single)
            missed = sum(restore)+2*restore[-1]
            out.append(D*(V-s+missed-slope))
            out.extend(D*(V-s+missed-b*value) for value in (0, *restore))
        return tuple(out)

    def lower(k, name, b):
        D, actions, B, V = candidate(k, name, b, roles)
        assert sum(p for p, o, g in actions) == 1
        assert sum(p for p, o, g in actions if g is not None) == B
        assert worst(rows, actions, F(1, 4), k, B, b) == V/4
        out = [D-1, D*B, D*(1-B), *[D*p for p, o, g in actions]]
        avg = {v: sum(p*pay[o][v] for p, o, g in actions) for v in rows}
        scanned = {v: sum(p*pay[o][v] for p, o, g in actions if g == v.group)
                   for v in rows}
        # Rows which all used arms fail never contribute positive loss.
        out.extend(D*scanned[v] for v in hit)
        loss = {v: avg[v]-b*scanned[v] for v in hit}
        common, retail = linear(loss, five), linear(loss, two)
        airline = linear(loss, three) if name in ("I", "H0") and k == 3 else common
        out += [D*(retail-common), D*(airline-common)]
        for g, group0 in groups.items():
            cap = retail if g == r else airline if g == t else common
            group = [v for v in group0 if v in hit]
            for count in range(len(group)+1):
                out.extend(D*(cap-linear(loss, kept)) for kept in combinations(group, count))
        assert D*(linear(avg, rows)-retail-airline-(k-2)*common-V) == 0
        return tuple(out)

    def exact(q):
        return F(q), F(q), ()

    def root(x, z):
        return F(x, 100000), F(x+1, 100000), z

    def interior(l, r, n):
        return [((n+1-i)*l[1]+i*r[0])/(n+1) for i in range(1, n+1)]

    start = root(9667, (8, -90, 75))
    thresholds = {2: root(37124, (48, -146, 45)), 3: root(37440, (36, -113, 45))}
    a, c, f, g = map(exact, (0, F(4, 15), F(34, 75), F(4, 5)))
    total = diverse = depth = contacts = 0
    for k in (2, 3):
        upper_segments = (("I", a, c), ("II", start, c), ("III", c, thresholds[k]),
                          ("IV", thresholds[k], f), ("V", c, g), ("S", c, g))
        lower_segments = (("I", a, start), ("II", start, c), ("III", c, thresholds[k]),
                          ("IV", thresholds[k], f), ("V", f, g), ("S", c, g),
                          ("H0", a, c), ("II0", start, c), ("S0", c, g), ("III0", c, f))
        for test, segments in ((upper, upper_segments), (lower, lower_segments)):
            for branch, left, right in segments:
                samples = {b: test(k, branch, b) for b in interior(left, right, 7)}
                num, distinct, level = certify(samples, left, right)
                total += num
                diverse += distinct
                depth = max(depth, level)
        # The adjoining upper lines agree with each lower knot. After
        # multiplying two denominators of degree <= 3, the scaled equality
        # has degree <= 7, so nine distinct rational checks suffice.
        for name, line, left, right in (
                ("H0", "I", a, c), ("II0", "I", start, c),
                ("S0", "M", c, g), ("S0", "V", c, g),
                ("III0", "V", c, f), ("III0", "IV", thresholds[k], f)):
            for b in interior(left, right, 9):
                _, _, B, V = candidate(k, name, b, roles)
                assert V == upper_at(k, line, b, B)
                contacts += 1
        for j, left, right in lower_segments[2:5]:
            # A strictly positive gap below 0.0895 on the open range.
            gap, spare = {}, {}
            for b in interior(left, right, 7):
                D, v, _, _, _ = supporting_line(k, j, b)
                E, w, _, _, _ = supporting_line(k, "S", b)
                gap[b] = D*E*(v-w)/4
                limit = F(179, 2000) if j == "V" else F(2, 25)
                spare[b] = D*E*limit-gap[b]
            p = interpolate(gap)
            assert interval_test(p, left[0], right[1]) == 0 and any(p)
            for q in (left[0], right[1]):
                assert (sum(v*q**i for i, v in enumerate(p)) == 0) == (q in (c[0], g[0]))
            # A strictly stronger bound implies the displayed strict inequality.
            slack = interpolate(spare)
            depth = max(depth, interval_test([slack[0]-F(1, 1000000), *slack[1:]],
                                             left[0], right[1]))
        # At full budget in phase V, only three joint actions tie the
        # upper attack. D times each slack has degree at most two.
        raw = defaultdict(list)
        for b in (F(34, 75), F(47, 75), F(4, 5)):
            D, V, slope, d, e = supporting_line(k, "V", b)
            p = (k-1-d)/3
            for order, (s, five0, two0, three0, single) in effect.items():
                erased = d*five0+two0+3*p*single
                delta = {h: d*five0, r: two0}
                delta.update({g: p*single for g in u})
                for target in (None, *groups):
                    raw[target, order].append(D*(V-s+erased-b*delta.get(target, 0)))
        assert len(raw) == 1105
        for action, (first, mid, last) in raw.items():
            center = 2*mid-(first+last)/2
            if action in ((h, "X"), (r, "AP"), (r, "PA")):
                assert first == center == last == 0
            else:
                assert min(first, center, last) > 0

        def gap_at(b):
            return (upper_at(k, "V", b, 1)-upper_at(k, "S", b, 1))/4
        assert gap_at(F(3, 5)) == F(39, 440)
        assert gap_at(F(23, 40)) == F(170613, 1907360) > F(894, 10000)
        print("Sensitivity 3/5, k", k, "one backup", upper_at(k, "S", F(3, 5), 1)/4,
              "all orders", upper_at(k, "V", F(3, 5), 1)/4)
    # On phase V the derivative of the premium has the sign of this
    # quartic. Its derivative is strictly negative on the relevant range.
    quartic = (1488, -4952, 5373, -2430, 405)
    def score(b):
        return sum(x*b**i for i, x in enumerate(quartic))
    assert score(F(57426, 100000)) > 0 > score(F(57427, 100000))
    opposite = [F(-j*x) for j, x in enumerate(quartic) if j]
    opposite[0] -= 1
    assert interval_test(opposite, F(34, 75), F(4, 5)) == 0
    print("Maximum premium at full budget, sensitivity strictly between 0.57426 and 0.57427")
    print("Full budget, sensitivity 34/75 to 4/5. Exact contact tests", 2*len(raw))
    print("Sensitivity 0 to 4/5. Sign checks", total, "distinct within branch", diverse,
          "adjoining equalities", contacts, "maximum subdivision depth", depth)


def full_branch(k, b):
    """At the quarter price, identify the final attack using rational tests."""
    if b <= F(4, 15):
        return "I" if 75*b*b-90*b+8 >= 0 else "II"
    if b >= F(34, 75):
        return "V"
    a, d = (146, 48) if k == 2 else (113, 36)
    return "III" if 45*b*b-a*b+d >= 0 else "IV"


def policy_knots(k, beta, price, one, roles):
    """The exact optimal frontier as (budget, value, joint schedule)."""
    if k not in (2, 3) or not 0 <= beta <= 1:
        raise ValueError("Use two or three families and a sensitivity between zero and one.")
    high = F(11, 39) if k == 2 else F(16, 61)
    if not F(7, 29) <= price <= high:
        raise ValueError(f"Use a price between 7/29 and {high}, inclusive.")
    if beta < F(4, 5) and price != F(1, 4):
        raise ValueError("Below 4/5 sensitivity only the quarter price is certified.")
    h, r, t, u = roles
    left, right, mix = lines(price, k)
    turns = [(F(0), left[0], [(p, a, None) for p, a in zip(mix, "AXP")])]
    if beta >= F(4, 15):
        B = 2*(2-7*price)/(5*(1-price)*beta)
        actions = [(price, "A", None), (price, "P", None),
                   (1-2*price-B, "X", None), (B, "X", h)]
        turns.append((B, left[0]+left[1]*beta*B, actions))
    if beta >= F(4, 5):
        x = F(4, 5)/beta
        turns.append((F(1), right[0]+right[1]*beta, [(x, "X", h), (1-x, "X", r)]))
    else:
        end = full_branch(k, beta)
        if beta <= F(4, 15):
            names = ["H0", "I"] if end == "I" else ["H0", "II0", "II"]
        elif one:
            names = ["S0", "S"]
        else:
            names = ["S0", "V"] if end == "V" else ["S0", "III0", end]
        for name in names:
            _, actions, cap, value = candidate(k, name, beta, roles)
            turns.append((cap, value/4, actions))
    for (x, p, a), (y, q, c) in zip(turns, turns[1:]):
        assert x <= y and (x != y or p == q)
    return turns


def choose(turns, B):
    if not 0 <= B <= 1:
        raise ValueError("Use an audit budget between zero and one.")
    for (x, a, p), (y, c, q) in zip(turns, turns[1:]):
        if x <= B <= y and x < y:
            t = (B-x)/(y-x)
            weights = Counter()
            for alpha, choices in ((1-t, p), (t, q)):
                for z, order, g in choices:
                    weights[order, g] += alpha*z
            return a+(c-a)*t, [(z, order, g) for (order, g), z in weights.items() if z]
    raise AssertionError("No adjacent pair brackets the requested budget.")


def planner_checks(rows, roles):
    checked = 0
    for k, end in ((2, F(11, 39)), (3, F(16, 61))):
        for b in (0, 9, 12, 27, 37, 38, 45, 46, 60, 79, 80, 100):
            beta = F(b, 100)
            price = F(1, 4)
            turns = [policy_knots(k, beta, price, one, roles) for one in (False, True)]
            B = F(7, 8)
            margin = F(0)
            for idx, schedule in enumerate(turns):
                value, plan = choose(schedule, B)
                assert worst(rows, plan, price, k, B, beta) == value
                assert max(len(p) for z, p, g in plan) <= (1 if idx else 2)
                margin += value*(1-2*idx)
                checked += 1
            more = F(4, 15) < beta < F(4, 5) and B > 8/(20-15*beta)
            assert 0 <= margin < F(179, 2000) and (margin > 0) == more
        for beta in (F(4, 15), F(34, 75), F(4, 5), F(1)):
            prices = (F(7, 29), end) if beta >= F(4, 5) else (F(1, 4),)
            for price in prices:
                for cap, value, plan in policy_knots(k, beta, price, False, roles):
                    assert worst(rows, plan, price, k, cap, beta) == value
                    checked += 1
    print("Exact planner checks", checked)


def report(k, beta, B, price, one):
    rows = load()
    earlier = [r for r in rows if r.eligible("go")]
    current = [r for r in rows if r.eligible("GO")]
    roles = identify(rows, earlier, current)
    schedule = policy_knots(k, beta, price, one, roles)
    value, plan = choose(schedule, B if beta else F(0))
    assert worst(current, plan, price, k, B, beta) == value
    names = {None: "none", **dict(zip(roles[:3], ("H", "R", "T")))}
    print("December replay. Worst expected gain before audit fees", value)
    print("Expected checks", 6*sum(p for p, o, g in plan if g is not None))
    print("Select at most one family. Joint probabilities with each backup order")
    print("Probability   Audit    Order")
    for p, order, g in plan:
        print(f"{str(p):13} {names[g]:8} {order}")
    print("Applies only to this panel and information restriction. See AUDIT.md.")


def plot(output):
    """Optional PDF. Requires Matplotlib for plotting only."""
    if output.suffix.lower() != ".pdf" or output.exists():
        raise ValueError("Choose an unused .pdf path.")
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    navy, teal, ochre, grid = "#153450", "#08796f", "#a25a0b", "#dce5ed"
    mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "pdf.fonttype": 42,
                         "text.color": navy, "axes.labelcolor": navy, "xtick.color": navy,
                         "ytick.color": navy, "axes.titleweight": "bold"})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.1, 2.85))
    fig.subplots_adjust(left=.072, right=.973, top=.819, bottom=.213, wspace=.33)
    ticks = [0, .25, .5, .75, 1]
    labels = ["0", "25%", "50%", "75%", "100%"]
    for panel in (ax, bx):
        for loc in ("top", "left", "right"):
            panel.spines[loc].set_visible(False)
        panel.spines["bottom"].set_color(grid)
        panel.set_axisbelow(True)
        panel.tick_params(length=0, pad=4)
        panel.set(xticks=ticks, xticklabels=labels, xlim=(0, 1))
        panel.grid(axis="y", color=grid, linewidth=.6)
    ax.set_title("A   Worst expected gain", fontsize=10, loc="left", pad=12)
    for beta, col in ((F(1), teal), (F(3, 5), navy)):
        pts = policy_knots(2, beta, F(1, 4), False, ("H", "R", "T", ()))
        ax.plot([float(x) for x, v, a in pts], [float(v) for x, v, a in pts],
                lw=2.2, color=col, solid_capstyle="round")
    ax.plot([0, 1], [1.25, 2.5], color=ochre, lw=1.25, ls=(0, (3.5, 2)))
    ax.text(.215, 2.24, "Perfect audit", color=teal, fontsize=8.3)
    ax.annotate("Announced", (.83, 2.2875), (.81, 1.26), va="bottom", ha="center",
                color=ochre, arrowprops={"arrowstyle": "-", "color": ochre, "lw": .9},
                bbox={"fc": "white", "ec": "none", "pad": 1})
    ax.text(.18, 1.05, "60% sensitivity", color=navy)
    ax.set(ylim=(.9, 3), yticks=[1, 1.5, 2, 2.5, 3], xlabel="Probability of an audit")
    bx.set_title("B   When a fourth call helps", fontsize=10, loc="left", pad=12)
    x = [float(F(4, 15)+F(8*i, 15*200)) for i in range(201)]
    y = [8/(20-15*b) for b in x]
    bx.fill_between(x, y, 1, color="#caebdf", zorder=2)
    bx.plot([x[0], x[0], *x], [1, y[0], *y], color=teal, lw=1.6)
    bx.text(.485, .825, "Gain < 0.09", ha="center", color=teal, fontsize=8.2, weight="bold")
    bx.text(.53, .23, "One backup suffices", ha="center", color=navy)
    bx.text(.263, .418, "4/15", ha="center", color=teal, fontsize=8.0)
    bx.text(.845, .93, "4/5", ha="center", color=teal, fontsize=8.0)
    bx.set(yticks=ticks, yticklabels=labels, ylim=(0, 1.02), xlabel="Audit sensitivity",
           ylabel="Audit budget")
    fig.savefig(output, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def optional_lp():
    """Independent numerical retest of the primal, using NumPy and SciPy.

    This routine builds a matrix for each baseline and first-success cost by
    maintaining surviving rows. It uses no bound in (1), (2), (4) or (5)
    to solve the LP. Both extreme correction rates are included per row.
    """
    from random import Random
    import warnings
    import numpy as np
    from scipy.optimize import linprog, OptimizeWarning
    from scipy.sparse import csr_matrix, hstack, vstack, eye

    rows = [v for v in load() if v.result("G") == v.result("O") == 0]
    labels = sorted(set(v.group for v in rows))
    n, f = len(rows), len(labels)
    assert (n, f) == (45, 16)
    mask = np.array([[r.group == g for r in rows] for g in labels], dtype=float)

    def setup(one):
        orders = [o for j in range(2 if one else 5) for o in permutations("PXQA", j)]
        called = np.zeros((n, len(orders)))
        failed = np.ones_like(called)
        for j, order in enumerate(orders):
            for arm in order:
                called[:, j] += failed[:, j]
                failed[:, j] *= np.array([1-r.result(arm) for r in rows])
        inspected = np.repeat(np.c_[np.zeros(n), mask.T], len(orders), axis=1)
        charge = np.repeat([0]+[1]*f, len(orders))
        h = len(charge)
        # Variables are joint action probabilities, row losses, family
        # excesses above the common level, and the level itself.
        empty = csr_matrix((n, f+1))
        family = hstack([csr_matrix((f, h)), mask, -eye(f), -np.ones((f, 1))])
        budget = csr_matrix(np.r_[charge, np.zeros(n+f+1)][None, :])
        norm = csr_matrix(np.r_[np.ones(h), np.zeros(n+f+1)][None, :])

        def solve(price, beta, k, B):
            payoff = np.tile(1-failed-float(price)*called, (1, f+1))
            cost = np.r_[-payoff.sum(0), np.zeros(n), np.ones(f), k]
            constraints = [
                hstack([csr_matrix(payoff*(1-rate*inspected)), -eye(n), empty])
                for rate in (float(beta), 1.)]
            matrix = vstack([*constraints, family, budget], format="csr")
            with warnings.catch_warnings():
                # SciPy forwards the thread cap to HiGHS.
                warnings.filterwarnings("ignore", message="Unrecognized options detected.*threads",
                                        category=OptimizeWarning)
                sol = linprog(cost, A_ub=matrix, b_ub=np.r_[np.zeros(2*n+f), float(B)],
                              A_eq=norm, b_eq=[1.], bounds=(0, None), method="highs",
                              options={"threads": 1, "dual_feasibility_tolerance": 1e-9,
                                       "primal_feasibility_tolerance": 1e-9})
            if not sol.success:
                raise RuntimeError(sol.message)
            return -sol.fun
        return solve

    rng = Random(829912)
    cases = []
    for k, end in ((2, F(11, 39)), (3, F(16, 61))):
        for j in (0, 9500, 9667, 9668, 10000, 26500, 26666, 26667, 30000, 37124,
                  37125, 37440, 37441, 40000, 45333, 45334, 57500, 60000, 79999,
                  80000, 80001, 93000, 100000):
            for B in (F(1), F(rng.randrange(1000), 1000)):
                cases.append((F(1, 4), F(j, 100000), k, B))
        for b in (F(4, 15), F(34, 75), F(37124, 100000), F(57, 100)):
            for B in (F(2, 15)/b, 8/(20-15*b)):
                cases.append((F(1, 4), b, k, B))
        for j in range(10):
            price = F(7, 29)+(end-F(7, 29))*F(j, 9)
            b = F(4, 5)+F(rng.randrange(101), 500)
            cases.append((price, b, k, F(rng.randrange(1000), 1000)))
    for one in (True, False):
        solve = setup(one)
        for price, b, k, B in cases:
            numerical = solve(price, b, k, B)
            turns = policy_knots(k, b, price, one, ("H", "R", "T", ()))
            exact, _ = choose(turns, B)
            assert abs(numerical-float(exact)) < 1e-7
    assert len(cases) == 128
    print("PASS 256 independent sparse primal LP values within 1e-7")



def probability(rows, k, tickets):
    """Worst chance of strictly positive realized value at the quarter price.

    Each flagged call gets a fresh independent choice. For fixed families and
    a fixed number of misses remove the largest success probabilities first.
    """
    n = sum(tickets)
    by = defaultdict(list)
    for r in rows:
        by[r.group].append(sum(a for t, a in zip("AXP", tickets) if t in r.mask()))

    @lru_cache(None)
    def polynomial(keep):
        seq = [1]
        for a in keep:
            seq = [x*a+y*(n-a) for x, y in zip([0]+seq, seq+[0])]
        return tuple(seq)

    low, mean = F(1), F(1000)
    for affected in combinations(by, k):
        fixed = [x for g in by if g not in affected for x in by[g]]
        affected = sorted((x for g in affected for x in by[g]), reverse=True)
        for missed in range(len(affected)+1):
            keep = tuple(sorted(fixed+affected[missed:]))
            d = len(keep)
            poly = polynomial(keep)
            assert sum(poly) == n**d
            low = min(low, F(sum(poly[d//4+1:]), n**d))
            mean = min(mean, F(sum(keep), n)-F(d, 4))
    print("Families", k, "AXP weights", tickets, "minimum mean", mean,
          "minimum probability of strict profit", low)
    return mean, low


def risk_checks(rows):
    for k, mix, mean, prob in ((2, (4, 5, 3), F(5, 4), 635421),
                               (3, (7, 8, 5), F(9, 20), 483347),
                               (2, (1, 1, 1), F(3, 4), 587248)):
        margin, chance = probability(rows, k, mix)
        assert margin == mean and int(chance*1_000_000) == prob
    # False flags have sharp cost lambda+rho on a nonempty single-call plan.
    for k, v in [(2, F(5, 4)), (3, F(9, 20))]:
        for rho in (0, 1):
            cut = next(f for f in range(16) if v-f*(F(1, 4)+rho) <= 0)
            assert cut == (1 if rho else 5 if k == 2 else 2)
            print("Families", k, "rollback loss", rho, "false flags to erase advantage", cut)


def search_checks():
    """All ordered nonempty lists against the complete blocker constructions."""
    count = 0
    for m in range(1, 6):
        tests = tuple(range(m))
        for t in range(1, m+1):
            blocked = [set(z) for z in combinations(tests, t-1)]
            assert len(blocked) == comb(m, t-1)
            for ell in range(1, m+1):
                for order in permutations(tests, ell):
                    total_y = total_c = 0
                    for miss in blocked:
                        for j in order:
                            total_c += 1
                            if j not in miss:
                                total_y += 1
                                break
                    assert (m+1)*total_y <= (m-t+2)*total_c
                    if ell == m:
                        assert (m+1)*total_y == (m-t+2)*total_c
                    count += 1
        assert max(t*(m-t+2) for t in range(1, m+1)) == (m+2)**2//4
    print("Extremal family constructions through five backups, ordered lists checked", count)


def verify_sources(archive=None):
    """Read and hash only the named summaries and benchmark documentation."""
    base = "https://raw.githubusercontent.com/" + REPO + "/" + REV + "/"

    def read(path, digest):
        size, expected = digest
        assert 0 < size < 1_000_000
        if archive:
            with (archive/path).open("rb") as f:
                raw = f.read(size+1)
        else:
            with urlopen(base+path, timeout=60) as request:
                raw = request.read(size+1)
        if len(raw) != size or sha256(raw).hexdigest() != expected:
            raise ValueError("Source checksum mismatch for "+path)
        return loads(raw) if path.endswith(".json") else None

    def cells(rows):
        result = {(r["domain"], r["language"]): r for r in rows}
        assert len(rows) == len(result) == 18
        return result

    shared = {key: read(*spec) for key, spec in COMMON.items()}
    names = shared["manifest.json"]["voice_v2_submissions"]
    assert len(names) == 8 and set(names) == {spec[0] for spec in FILES.values()}
    frame = shared["frame.json"]
    assert (frame["benchmark_version"], frame["mode"], frame["revision"]) == (
        "voice-v2", "voice", "regional-release-data-v16")
    official = cells(frame["cells"])
    assert set(official) == set(product(DOMAIN, LANG))
    agents = ("gemini-live-1", "gpt-live-aji-alpha", "avartha", "phonic-1.1",
              "grok-voice-think-fast-2.0", "phonic-1", "gemini-3.8-live-extended-thinking",
              "gpt-live-1")
    conditions = set()
    packed = Counter()
    template = None
    for j, (tag, agent) in enumerate(zip(BITS, agents)):
        slug, trial_digest, meta_digest = FILES[tag]
        prefix = "web/leaderboard/public/submissions/"+slug+"/benchmark-"
        md = read(prefix+"metadata.json", meta_digest)
        assert md["schema_version"] == "benchmark-metadata-v1"
        assert md["submission_date"] == slug[-10:] and md["agent_model"] == agent
        assert md["evidence"] == ("historical-voice-v2-2026-10-02" if tag in "goX" else "matrix")
        obj = read(prefix+"submission.json", trial_digest)
        assert obj["schema_version"] == "benchmark-submission-v1"
        if template is None:
            template = obj["frame"]
        assert obj["frame"] == template and template["trials"] == [0]
        assert all(template[k] == frame[k] for k in ("mode", "revision", "benchmark_version"))
        summary = obj["summary"]
        assert summary["benchmark_version"] == frame["benchmark_version"]
        assert summary["frame_revision"] == frame["revision"]
        if obj["selection"] is not None:
            assert obj["selection"]["cells"] == template["cells"] and obj["requested"] == summary
        else:
            assert obj["requested"] is None
        expected = cells(template["cells"])
        actual = cells(summary["cells"])
        fingerprint = summary["condition_fingerprint"]
        conditions.add(fingerprint)
        outcomes = defaultdict(dict)
        for row in obj["trials"]:
            key = row["domain"], row["language"]
            uid = row["canonical_task_id"]
            assert uid not in outcomes[key]
            assert row["trial"] == 0 and row["condition_fingerprint"] == fingerprint
            assert row["binding_revision"] == official[key]["binding_revision"]
            status, v = row["status"], row["reward"]
            assert (status == "scored" and v in (0, 1)) or (status == "error" and v is None)
            outcomes[key][uid] = v
            packed[key[0], key[1], uid] += (256 if v is None else int(v == 0)) << j
        assert official.keys() == expected.keys() == actual.keys() == outcomes.keys()
        scores, seen = [], 0
        for key, records in outcomes.items():
            assert expected[key]["binding_revision"] == official[key]["binding_revision"]
            assert len(records) == 50 and records.keys() == set(expected[key]["canonical_task_ids"])
            assert records.keys() == outcomes[key[0], "en"].keys()
            grades = [v for v in records.values() if v is not None]
            scores.append(F(sum(int(v) for v in grades), len(grades)))
            seen += len(grades)
            check_summary(actual[key], 50, len(grades), scores[-1])
        check_summary(summary, 900, seen, sum(scores)/18)
    assert len(conditions) == 8 and len(packed) == 900
    for dom in DOMAIN:
        counts = Counter(tuple(packed[dom, lang, uid] for lang in LANG)
                         for uid in outcomes[dom, "en"])
        assert tuple((n, *p) for p, n in sorted(counts.items())) == HIST[dom]
    print("PASS 21 pinned files, 8 aligned frames, 144 cell scores and 8 system scores")


def check_summary(summary, n, seen, rate):
    assert summary["complete"] is True
    assert summary["expected_trials"] == n and summary["scored_trials"] == seen
    assert summary["error_trials"] == n-seen
    assert summary["missing_trials"] == summary["unscored_trials"] == 0
    assert all(abs(summary[key]-float(rate)) < 1e-12 for key in ("score", "observed_score"))


def run():
    if not __debug__:
        raise SystemExit("Run without -O so that all checks execute.")
    rows = load()
    orders = ["".join(z) for j in range(len(ARMS)+1) for z in permutations(ARMS, j)]
    assert len(orders) == len(set(orders)) == 65
    active, roles = transfer(rows, orders)
    pure_checks(active, orders)
    frontier(active, orders, roles)
    strong_check(active, roles)
    sensitivity_bounds(active, orders, roles)
    planner_checks(active, roles)
    risk_checks(active)
    search_checks()
    print("PASS earlier-pair transfer, family miss limits, randomized audit frontier and checks")


REV = "9826b62bc1ef4d00e70339c0d84a083d7e35ec79"
REPO = "sierra-research/tau2-bench"
LANG = ("en", "es", "hi", "ko", "pt", "zh")
BITS = "GOAPXQgo"
ARMS = "AXPQ"
DOMAIN = ("airline", "retail", "telecom")

# Byte length and SHA-256 of each pinned summary and metadata file, respectively.
FILES = {
    "G": ("gemini-live-1_google_2026-12-16",
          (414382, "661c349e67812fc90b463c8a23d61ad2c2587b816de5ada54dd3a99ca74fa7be"),
          (893, "fcf23c0b3d59234835e80afcea9f3c16fa894386250b8f0e5bfbf7db3c565070")),
    "O": ("gpt-live-1-2_openai_2026-12-13",
          (474577, "58f423ffb3497de2ee0e33f4dc88d95fd3c4be7ef5f0b09aa3bbc484d1df4605"),
          (2316, "cabfa757776323a722c80b1c92d8e940da2fc2478de3eb888c07a2055396cc4a")),
    "A": ("ava-zero_avartha_2026-11-19",
          (414358, "b96bdf825ed74465545724cffa7bf3dd22ac9ba675899752eb60c5cbe7d26378"),
          (1530, "c799eae66e0132ae4f5238462db4a4ec33c49fabb15395fe401541f2bc00e438")),
    "P": ("phonic-1-1_phonic_2026-11-23",
          (474741, "43cde600bed149edd6d3a93cf349ff92d931661a00fb09b251be7b697050db47"),
          (909, "bdae8d8a6bdf86397d9a3e4a6c1e5a688627141d379c2f153ebdfbe502922207")),
    "X": ("grok-voice-think-fast-2-0_xai_2026-10-20",
          (414384, "64d959acd4cc26e9b3ec7b503bb923eb9605ff9ca2dc0074ba0a42ac382d5d67"),
          (876, "638e5acc375fe5b4e3087ad39867b2cffb4d7d8ee8555fd81f9097cad770081c")),
    "Q": ("phonic-1_phonic_2026-10-29",
          (474853, "cf402d16f1773ce3d000de43a408e51e0a6f016c83ef81da6d3112613745fa75"),
          (901, "a0db0991e96285097ce031ec942f0dadc8a7ec780d0808178a3e5a19058a65e3")),
    "g": ("gemini-3-8-live-extended-thinking_google_2026-10-07",
          (414502, "d1a5274d4b06c549a23d5532aafed199626300863375a5d7be6c4ed9c08c0592"),
          (1029, "f5f431f2211f4cada74cf38a74ae00b2e0b0fd7df059d9a8cbd7405723b1a617")),
    "o": ("gpt-live-1_openai_2026-10-20",
          (414498, "6ca69a56fc4d8b518c0e49d97a8b468b8885633b8d4194ffe9e2b29dc3f12f1d"),
          (915, "1811d8e3752d3070d15fbd1628dafd5314fb7395d3ef69b6e74defd5004aa0c4")),
}

COMMON = {
    "manifest.json": ("web/leaderboard/public/submissions/manifest.json",
        (4789, "613121ef1c03d6fef430ee6b500862a9257ff6b3d6e52401be94c19504d98deb")),
    "frame.json": ("data/tau2/benchmarks/voice.json",
        (3364, "43408edd4ecaecd1c2fa339ce976bbd392a5e97b8ae817b2fa4dfb3c75f78686")),
    "benchmark_metrics.py": ("src/tau2/metrics/benchmark.py",
        (24073, "0af2ff4f85727888843edff22f07223508f9086467a57e70774a7ac7e85ee384")),
    "publication.md": ("docs/voice-v2-publication.md",
        (9926, "e774cf3699295c186efca9dd92a70c13d48a4b6a3737a9b1a5cac2f737b9607a")),
    "LICENSE": ("LICENSE",
        (1072, "e67c5aa0074dfcaefd3c3a1aedb94cb539234aecd15d5a972574e3200e6252fe")),
}

# Domain histograms. The first entry is the number of distinct canonical families.
# Next come six failure masks in LANG order. The low byte sets bit j for a failure
# of BITS[j]. The high byte sets that bit for a trial error with no binary reward.
# Families with the same six outcomes are distinct throughout, including audit budgets.
HIST = {
    "airline": (
        (2, 0, 0, 0, 0, 0, 64),
        (2, 0, 0, 0, 64, 0, 0),
        (2, 0, 0, 0, 64, 0, 64),
        (1, 0, 0, 0, 64, 66, 17),
        (1, 0, 0, 0, 66, 0, 0),
        (1, 0, 0, 0, 89, 0, 64),
        (1, 0, 0, 0, 96, 0, 16),
        (1, 0, 0, 0, 98, 0, 0),
        (1, 0, 0, 0, 104, 0, 0),
        (1, 0, 0, 0, 120, 0, 65),
        (1, 0, 0, 0, 200, 16, 64),
        (1, 0, 0, 1, 80, 0, 0),
        (1, 0, 0, 16, 8, 0, 64),
        (1, 0, 0, 16, 40, 0, 0),
        (1, 0, 0, 16, 72, 4, 148),
        (1, 0, 0, 16, 88, 0, 0),
        (1, 0, 16, 16, 64, 0, 64),
        (1, 0, 64, 16, 80, 16, 16),
        (1, 0, 64, 64, 96, 64, 64),
        (1, 0, 66, 80, 80, 80, 80),
        (1, 1, 0, 0, 64, 208, 66),
        (1, 1, 136, 0, 82, 0, 0),
        (1, 4, 16, 48, 112, 60, 16),
        (1, 16, 0, 0, 64, 16, 80),
        (1, 16, 16, 16, 80, 0, 0),
        (1, 16, 16, 17, 100, 16, 64),
        (1, 16, 80, 24, 240, 16, 192),
        (1, 16, 81, 0, 80, 0, 16),
        (1, 16, 128, 4, 196, 56, 8),
        (1, 17, 16, 32, 89, 0, 80),
        (1, 20, 12, 0, 208, 6, 20),
        (1, 21, 28, 17, 189, 36, 217),
        (1, 48, 0, 128, 80, 16, 4192),
        (1, 52, 87, 199, 251, 151, 115),
        (1, 64, 0, 96, 88, 32, 65),
        (1, 69, 0, 96, 196, 20, 80),
        (1, 80, 80, 0, 80, 24, 0),
        (1, 90, 146, 178, 64, 112, 248),
        (1, 121, 255, 255, 127, 247, 16443),
        (1, 124, 0, 1, 112, 16, 64),
        (1, 128, 72, 16, 80, 0, 80),
        (1, 134, 80, 45, 120, 0, 3),
        (1, 162, 134, 130, 138, 142, 131),
        (1, 192, 4, 2, 205, 0, 137),
        (1, 239, 239, 239, 255, 239, 239),
        (1, 253, 255, 251, 16427, 255, 253),
        (1, 255, 255, 239, 250, 255, 255),
    ),
    "retail": (
        (2, 0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 16, 64, 64),
        (1, 0, 0, 0, 116, 0, 64),
        (1, 0, 0, 0, 240, 0, 64),
        (1, 0, 0, 32, 41, 16, 0),
        (1, 0, 0, 50, 200, 16, 0),
        (1, 0, 4, 112, 0, 0, 0),
        (1, 0, 16, 192, 101, 128, 64),
        (1, 0, 32, 1, 160, 64, 0),
        (1, 0, 64, 0, 81, 64, 80),
        (1, 0, 64, 0, 112, 18, 0),
        (1, 0, 64, 80, 62, 16, 124),
        (1, 0, 64, 150, 80, 64, 64),
        (1, 0, 80, 136, 208, 0, 64),
        (1, 0, 130, 2, 2, 0, 3),
        (1, 1, 0, 33, 104, 16, 64),
        (1, 1, 178, 244, 240, 16, 16),
        (1, 8, 1, 192, 41, 0, 0),
        (1, 8, 17, 64, 209, 0, 90),
        (1, 8, 40, 121, 254, 16, 4096),
        (1, 16, 0, 0, 32, 16, 16),
        (1, 16, 0, 16, 112, 64, 68),
        (1, 16, 0, 32, 64, 80, 0),
        (1, 16, 0, 40, 56, 16, 0),
        (1, 16, 16, 0, 32, 16, 64),
        (1, 17, 64, 52, 112, 80, 80),
        (1, 18, 96, 48, 120, 80, 144),
        (1, 32, 16, 0, 16, 0, 0),
        (1, 32, 32, 1, 129, 208, 128),
        (1, 38, 0, 33, 112, 64, 1),
        (1, 42, 0, 97, 119, 184, 2),
        (1, 64, 64, 34, 83, 21, 68),
        (1, 68, 178, 199, 235, 191, 247),
        (1, 112, 4, 0, 112, 0, 64),
        (1, 125, 229, 111, 253, 254, 32893),
        (1, 125, 240, 64, 112, 93, 254),
        (1, 128, 0, 250, 32, 16, 16),
        (1, 128, 2, 32, 210, 16, 0),
        (1, 128, 128, 16, 0, 1, 0),
        (1, 129, 128, 128, 0, 104, 2),
        (1, 168, 204, 240, 248, 250, 200),
        (1, 192, 192, 224, 240, 80, 200),
        (1, 196, 16, 32, 224, 24, 80),
        (1, 203, 198, 150, 208, 212, 214),
        (1, 219, 208, 208, 234, 92, 250),
        (1, 228, 208, 153, 72, 232, 233),
        (1, 240, 64, 48, 248, 66, 128),
        (1, 255, 210, 251, 231, 152, 0),
        (1, 255, 255, 255, 253, 255, 32831),
    ),
    "telecom": (
        (2, 0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 0, 64),
        (1, 0, 0, 0, 0, 128, 0),
        (1, 0, 0, 0, 1, 0, 1),
        (1, 0, 0, 0, 2, 128, 32768),
        (1, 0, 0, 0, 32, 8, 0),
        (1, 0, 0, 0, 64, 0, 64),
        (1, 0, 0, 0, 64, 128, 32768),
        (1, 0, 0, 0, 128, 0, 192),
        (1, 0, 0, 0, 128, 128, 128),
        (1, 0, 0, 0, 128, 128, 32768),
        (1, 0, 0, 0, 144, 0, 128),
        (1, 0, 0, 0, 192, 0, 0),
        (1, 0, 0, 0, 192, 0, 32768),
        (1, 0, 0, 1, 2, 0, 18),
        (1, 0, 0, 4, 0, 0, 0),
        (1, 0, 0, 16, 32, 16, 0),
        (1, 0, 0, 64, 0, 4, 0),
        (1, 0, 0, 64, 32, 128, 0),
        (1, 0, 0, 64, 128, 0, 0),
        (1, 0, 0, 128, 0, 0, 0),
        (1, 0, 0, 128, 0, 0, 16),
        (1, 0, 0, 128, 0, 128, 0),
        (1, 0, 0, 32772, 96, 0, 0),
        (1, 0, 1, 4, 4, 80, 32832),
        (1, 0, 4, 0, 0, 0, 0),
        (1, 0, 16, 0, 0, 0, 4),
        (1, 0, 16, 0, 0, 0, 16),
        (1, 0, 16, 0, 64, 0, 0),
        (1, 0, 64, 0, 64, 0, 0),
        (1, 0, 64, 16, 0, 0, 32768),
        (1, 0, 64, 16, 128, 0, 1),
        (1, 0, 65, 0, 0, 192, 4),
        (1, 0, 128, 0, 0, 128, 0),
        (1, 1, 16, 0, 0, 128, 0),
        (1, 8, 18, 16, 4, 64, 0),
        (1, 16, 0, 0, 208, 0, 0),
        (1, 16, 0, 20, 16, 0, 129),
        (1, 16, 20, 0, 0, 0, 192),
        (1, 20, 80, 0, 0, 0, 0),
        (1, 32, 0, 0, 128, 128, 16),
        (1, 64, 0, 0, 0, 0, 2),
        (1, 64, 0, 0, 32, 0, 0),
        (1, 64, 0, 192, 16, 0, 1),
        (1, 68, 68, 192, 64, 68, 192),
        (1, 70, 0, 0, 129, 144, 144),
        (1, 132, 196, 194, 64, 196, 194),
        (1, 136, 4, 66, 198, 64, 70),
        (1, 176, 48, 208, 208, 144, 130),
    ),
}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--verify-sources", action="store_true",
                        help="Verify pinned public files in memory")
    parser.add_argument("--archive-dir", type=Path,
                        help="Check sources using this local tau2-bench repository root")
    parser.add_argument("--plan", type=F, nargs=3, metavar=("K", "BETA", "B"),
                        help="Print an optimal unannounced schedule for K, sensitivity and budget")
    parser.add_argument("--one", action="store_true", help="With --plan, at most one backup")
    parser.add_argument("--price", type=F, default=F(1, 4),
                        help="With --plan, cost of one backup in success units")
    parser.add_argument("--lp-check", action="store_true", help="Optional NumPy and SciPy retest")
    parser.add_argument("--plot", type=Path, help="Draw the optional figure to an unused PDF")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O.")
    if args.plan:
        k, b, limit = args.plan
        if k not in (2, 3):
            parser.error("K must be 2 or 3.")
        try:
            report(int(k), b, limit, args.price, args.one)
        except ValueError as exc:
            parser.error(str(exc))
    elif args.one or args.price != F(1, 4):
        parser.error("--one and --price require --plan")
    else:
        run()
    if args.lp_check:
        optional_lp()
    if args.plot:
        plot(args.plot)
    if args.verify_sources or args.archive_dir is not None:
        verify_sources(args.archive_dir)
