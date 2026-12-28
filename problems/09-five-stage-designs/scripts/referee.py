"""Check the support theorem and quantify near-optimality directly from Table 2."""
from fractions import Fraction as Q
from math import comb, lcm
from functools import lru_cache
from pathlib import Path
import re

if not __debug__:
    raise SystemExit("Enable Python assertions")

C = Q(1, 10)                      # each error budget
# Row number to replace, challenger calendar, cutoffs and enumeration band.
SWAP = {
    68: (3, (30, 40, 49, 58, 67), (6, 10, 14, 18, 24), Q(1, 10)),
    69: (2, (22, 32, 45, 57, 68), (4, 8, 13, 18, 24), Q(1, 5)),
    71: (3, (39, 48, 58, 65, 71), (16, 22, 29, 35, 40), Q(1, 10)),
    72: (3, (25, 35, 48, 59, 71), (10, 16, 24, 31, 40), Q(1, 10)),
}
CASES = [(6, 68), (6, 69), (10, 71), (10, 72)]


def table():
    # Use the integer input in the manuscript, with no original code or logs.
    source = Path("calendars.tex").read_text(encoding="utf-8")
    block = source.split(r"\label{tab:witness}")[1].split(r"\end{tabular}")[0]
    rows = [s.rstrip("\\").split("&") for s in block.splitlines() if r"\enspace" in s]
    assert len(rows) == 12
    for g, (h, M) in enumerate(CASES):
        data = {}
        for index, (p, cap, w, times, alpha, beta) in enumerate(rows[3*g:3*g+3]):
            if index == 0:
                assert Q(p) == Q(h, 20) and int(cap) == M
            else:
                assert not (p.strip() or cap.strip())
            pairs = re.findall(r"(\d+)/(\d+)", times)
            dates = tuple(int(t) for cut, t in pairs)
            cuts = tuple(int(cut) for cut, t in pairs)
            assert len(dates) == 5 and 0 < dates[0] < M and dates[-1] <= M
            assert all(0 < b-a <= t-s and b < t for a, b, s, t in
                       zip((0,)+cuts, cuts, (0,)+dates, dates))
            data[dates] = cuts, Q(w), Q(alpha), Q(beta)
        assert len(data) == 3
        yield h, M, data


def evaluate(h, dates, cuts):
    # Forward probability flux after each single Bernoulli observation.
    def law(q):
        alive = [1]
        size = Q(0)
        cut = dict(zip(dates, cuts, strict=True))
        for t in range(1, dates[-1]+1):
            size += Q(sum(alive), 20**(t-1))
            alive = [(20-q)*a+q*b for a, b in zip(alive+[0], [0]+alive)]
            if t in cut:
                alive[:cut[t]+1] = [0]*(cut[t]+1)
        return Q(sum(alive), 20**dates[-1]), size

    alpha, e = law(h)
    power, _ = law(h+3)
    return alpha-C, 1-power-C, e


def solve(matrix, rhs):
    # Exact Gauss-Jordan elimination.
    rows = [[Q(x) for x in row]+[Q(y)] for row, y in zip(matrix, rhs, strict=True)]
    n = len(rows)
    for i in range(n):
        pivot = next(j for j in range(i, n) if rows[j][i])
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [x/rows[i][i] for x in rows[i]]
        for j in range(n):
            if i != j:
                rows[j] = [a-b*rows[j][i] for a, b in zip(rows[j], rows[i], strict=True)]
    return [row[n] for row in rows]


def masses(h, M):
    return [[h**j*(20-h)**(t-j)*20**(M-t) for j in range(t+1)] for t in range(M+1)]


def back(row, t):
    for _ in range(len(row)-1-t):
        row = [x+y for x, y in zip(row, row[1:])]
    return row


class Savings:
    """Integer savings over accepting the null at once, before paying any cost."""

    def __init__(self, h, M, A, B, v):
        d = lcm(A.denominator, B.denominator, v.denominator, C.denominator)
        self.unit = d*20**M
        self.M = M
        self.offset = B-C*(A+B)
        null = masses(h, M)
        other = masses(h+3, M)
        self.cost = [[d*x for x in row] for row in null]
        u, v1 = int(A*d), int(B*d)
        self.raw = [[v1*y-u*x for x, y in zip(r, s)]
                    for r, s in zip(null, other)]
        self.numbers = [[comb(t, j) for j in range(t+1)] for t in range(M+1)]

    def root(self, row):
        t = len(row)-1
        return sum(a*b for a, b in zip(self.numbers[t], row))-t*self.unit

    def prepend(self, future, t):
        gap = len(future)-1-t
        return [y-gap*x for y, x in zip(back(future, t), self.cost[t])]

    def fixed(self, dates, cuts=None):
        # On a named calendar check the optimal action strictly at every count.
        row = None
        for i in range(len(dates)-1, -1, -1):
            t = dates[i]
            diff = self.raw[t] if row is None else self.prepend(row, t)
            if cuts is not None:
                assert all(x < 0 if j <= cuts[i] else x > 0 for j, x in enumerate(diff))
            row = [max(x, 0) for x in diff]
        return self.offset-Q(self.root(row), self.unit)

    def envelope(self, prev):
        # At each count the next date can be chosen separately. Keeping n as
        # an option in every layer allows all shorter calendars as well.
        n = len(prev)-1
        out = [[0]*(s+1) for s in range(n)]+[prev[n]]
        for t in range(2, n+1):
            if prev[t] is None:
                continue
            row = prev[t]
            for s in range(t-1, 0, -1):
                row = [x+y for x, y in zip(row, row[1:])]
                out[s] = [max(a, b-(t-s)*c) for a, b, c in zip(out[s], row, self.cost[s])]
        return out

    def band(self, v, width):
        # Include ties and all near calendars through v + width.
        threshold = (self.offset-v-width)*self.unit
        assert threshold.denominator == 1
        threshold = int(threshold)
        near = {}
        coverage = [0]*5
        visits = [0]*5
        for n in range(1, self.M+1):
            final = [max(x, 0) for x in self.raw[n]]
            # The terminal experiment with just one unit of sample cost
            # is more favorable than any earlier stopping policy ending at n.
            if self.root(final)+(n-1)*self.unit < threshold:
                for k in range(5):
                    coverage[k] += comb(n-1, k)
                continue
            layers = [[None]*n+[final]]
            for _ in range(4):
                layers.append(self.envelope(layers[-1]))

            @lru_cache(maxsize=8192)
            def bound(depth, suffix):
                if len(suffix) == 1:
                    return layers[5-depth][suffix[0]]
                diff = self.prepend(bound(depth, suffix[1:]), suffix[0])
                return [max(x, 0) for x in diff]

            def descend(prefix):
                depth = len(prefix)
                visits[depth] += 1
                last = prefix[-1] if depth else 0
                if depth:
                    if self.root(bound(depth, prefix)) < threshold:
                        for k in range(depth, 5):
                            coverage[k] += comb(n-last-1, k-depth)
                        return
                # A separate exact leaf at every depth. No padding or
                # assumptions on ignored looks are needed.
                dates = prefix+(n,)
                coverage[depth] += 1
                value = self.fixed(dates)
                if value <= v+width:
                    near[dates] = value
                if depth < 4:
                    for s in range(last+1, n):
                        descend(prefix+(s,))
            descend(())
            bound.cache_clear()
        assert coverage == [comb(self.M, k) for k in range(1, 6)]
        print("calendar counts by number of looks", *coverage)
        print("prefixes visited by number of interim looks", *visits)
        return near


def check(h, M, data):
    print("p0", h, "/20 cap", M)
    a, b, e = zip(*(evaluate(h, t, row[0]) for t, row in data.items()))
    w = solve([a, b,[1]*3], [0, 0, 1])
    A, B, v = solve(zip(a, b,[-1]*3), [-x for x in e])
    assert all(sum(x*y for x, y in zip(w, row)) == 0 for row in [a, b])
    assert min(A, B,*w) > 0 and sum(w) == 1 and sum(x*y for x, y in zip(w, e)) == v
    base = Savings(h, M, A, B, v)
    for i, (t, (cuts, weight, alpha, beta)) in enumerate(data.items()):
        assert round(w[i], 9) == weight and round(a[i]+C, 6) == alpha and round(b[i]+C, 6) == beta
        assert base.fixed(t, cuts) == v
    pos, dates, cuts, width = SWAP[M]
    assert dates not in data and 1 <= dates[0] and dates[-1] <= M
    assert len(dates) == len(cuts) == 5
    assert all(0 < y-x <= t-s and y < t for x, y, s, t in
               zip((0,)+cuts, cuts, (0,)+dates, dates))
    replacement = evaluate(h, dates, cuts)
    x, y, f = zip(*(replacement if j == pos else z for j, z in enumerate(zip(a, b, e), 1)))
    new = solve([x, y,[1]*3], [0, 0, 1])
    assert min(new) > 0 and sum(new) == 1
    assert sum(u*s for u, s in zip(new, x)) == sum(u*s for u, s in zip(new, y)) == 0
    delta = sum(u*s for u, s in zip(new, f))-v
    assert 0 < delta < width
    near = base.band(v, width)
    assert min(near.values()) == v
    assert {t for t, z in near.items() if z == v} == data.keys()
    assert dates in near
    gap = min(z-v for z in near.values() if z > v)
    print("mean", "%.12f" % v, "calendars within", width, len(near),
          "next penalized gap", "%.12f" % gap)
    print("replace row", pos, "by", *dates, "cutoffs", *cuts)
    print("replacement mixture", *("%.12f" % u for u in new))
    print("increase", "%.15f" % delta, "exact", delta)

    for k, omitted in enumerate(data):
        dA, dB = solve([(x, y) for i, (x, y) in enumerate(zip(a, b)) if i != k], [delta]*2)
        U, V = A+dA, B+dB
        assert min(U, V)>0
        lam = min(U/A, V/B)
        endpoint = M if lam >= 1 else 1
        # Every calendar beyond the original band stays strictly above the target.
        floor = lam*(v+width)+(1-lam)*endpoint-C*(U-lam*A+V-lam*B)
        assert floor >= v+delta
        alt = Savings(h, M, U, V, v)
        equality = set()
        for t in near:
            z = alt.fixed(t, data[t][0] if t in data else None)
            target = v+delta if t != omitted else v+delta-delta/w[k]
            assert z >= target, (k, t)
            if z == target:
                equality.add(t)
        expected = set(data)
        if k == pos-1:
            expected.add(dates)
            assert alt.fixed(dates, cuts) == v+delta
        assert equality == expected
        print("tilt", k+1, "multipliers", "%.9f" % U, "%.9f" % V,
              "equalities", len(equality), "outside margin", "%.12f" % (floor-v-delta))
    print("PASS", flush=True)


if __name__ == "__main__":
    for case in table():
        check(*case)
