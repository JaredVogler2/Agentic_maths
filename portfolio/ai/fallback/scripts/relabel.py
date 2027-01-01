"""Finite checks for the common relabeling supplement. No external solver."""
from collections import Counter
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, prod
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
LABELS = tuple(range(4))
RENAME = tuple(permutations(LABELS))
CUBE = tuple(product(LABELS, repeat=3))
DIAGONAL = tuple(product((0, 1), repeat=3))
UNIVERSAL = ("0123 1230 3012 2301", "2301 3012 1230 0123")
HISTORICAL = ("2103 1230 3021 0312", "3012 0321 1203 2130")
IDENTITY = (0, 1, 2, 3)
MOVES = {16: "0231", 23: "0231", 58: "0132", 72: "0132", 97: "0132",
         117: "1203", 159: "0132", 208: "1203", 210: "0213", 212: "1302", 260: "1203"}


def check_cyclic(m, h):
    """Both endpoints under one translation per row. Exhaust all binary masks."""
    coeff = [1]*h
    if h % m == 0:
        coeff[-1] = -1
    assert sum(coeff) % m
    support = [[] for _ in range(m)]
    for x in product(range(m), repeat=h):
        support[sum(u*v for u, v in zip(x, coeff)) % m].append(x)
    for group in support:
        assert len(group) == m**(h-1)
        for j in range(h):
            assert len({x[:j]+x[j+1:] for x in group}) == len(group)
    # Store the support of each bit mask in each coordinate as one integer.
    masks = [[sum(1 << k for k, x in enumerate(group) if bits & (1 << x[j]))
              for j in range(h) for bits in range(1 << m)] for group in support[:2]]
    shifted = [[sum(1 << ((i+c) % m) for i in range(m) if a & (1 << i))
                for a in range(1 << m)] for c in range(m)]

    @lru_cache(None)
    def binary(sizes):
        masses = [[], []]
        for flip in product((0, 1), repeat=h):
            masses[sum(flip) % 2].append(prod((m-r) if f else r for f, r in zip(flip, sizes)))
        return prod(sizes)-min(masses[0]), prod(sizes)+min(masses[1])

    for bits in product(range(1 << m), repeat=h):
        lo, hi = binary(tuple(sorted(q.bit_count() for q in bits)))
        for move in shifted:
            u = v = -1
            for j, q in enumerate(bits):
                pos = j*(1 << m)+move[q]
                u &= masks[0][pos]
                v &= masks[1][pos]
            if m*u.bit_count() == lo and m*v.bit_count() == hi:
                break
        else:
            raise AssertionError((m, h, bits, lo, hi))
    return 1 << (m*h)


def latin(text):
    square = tuple(tuple(map(int, d)) for d in text.split())
    assert len(square) == 4
    assert all(sorted(u) == list(LABELS) for u in (*square, *zip(*square)))
    return square


def cells(row, permutation):
    return tuple({permutation[i] for i in x} for x in row)


def z(square, row):
    a, b, c = row
    return sum(square[i][j] in c for i, j in product(a, b))


def ends(row):
    a, b, c = map(len, row)
    low = max(0, a*(b+c-4), b*(a+c-4), c*(a+b-4))
    high = min(a*b, a*c, b*c, 16-4*(a+b+c)+a*b+a*c+b*c)
    return low, high


def universal():
    left, right = map(latin, UNIVERSAL)
    counts = Counter()
    exact = 0
    for labels in combinations_with_replacement(DIAGONAL, 4):
        row = tuple(tuple(i for i, x in enumerate(column) if x) for column in zip(*labels))
        low, high = ends(row)
        number_balanced = sum(len(x) == 2 for x in row)
        scores = []
        for p in RENAME:
            recoded = cells(row, p)
            l, u = z(left, recoded), z(right, recoded)
            assert low <= l <= high and low <= u <= high
            scores.append(max(l-low, high-u))
        err = min(scores)
        if any(len(x) in (0, 4) for x in row):
            assert low == high and err == 0
            continue
        counts[number_balanced] += 1
        assert err <= int(number_balanced == 3)
        exact += err == 0
    assert tuple(counts[k] for k in range(4)) == (40, 72, 48, 12)
    return exact


def balanced_obstruction():
    # Balanced directions are parity characters of two bits.
    first = {0, 1}
    second = ({0, 1}, {0, 2}, {0, 3})
    for p in RENAME:
        for q in RENAME:
            u = {p[i] for i in first}
            v = cells(second, q)
            overlaps = sorted(len(u & x) for x in v)
            assert overlaps in ([0, 1, 1], [1, 1, 2])
    for h in range(3, 7):
        # XOR of all labels is zero. All (h-1)-coordinate projections are uniform.
        law = [x for x in product(LABELS, repeat=h) if xor(x) == 0]
        assert len(law) == 4**(h-1)
        for j in range(h):
            assert len({x[:j]+x[j+1:] for x in law}) == len(law)
        rows = ((first,)*h, second+(first,)*(h-3))
        total = sum(all(i in v for i, v in zip(x, row)) for row in rows for x in law)
        assert F(total, 2*2**(h-1)) == F(3, 4)


def xor(values):
    x = 0
    for i in values:
        x ^= i
    return x


def profiles(m):
    """Concrete sets for the even-dimensional rank and odd-dimensional overlap tests."""
    r = m//2
    a = set(range(r))
    b = set(range(r, 2*r))
    yield a, a, a
    if m % 4 == 2:
        yield a, a, {0} | set(range(r, 2*r-1))
    elif not m % 4:
        n = r//2
        for u in range(1, n+1):
            third = set(range(u)) | set(range(r, 2*r-u))
            yield a, a, third
            yield a, third, a
            yield third, a, a
        for u in range(1, n):
            second = set(range(n)) | set(range(r, r+n))
            third = set(range(u)) | set(range(n, 2*n-u)) | set(range(r+n, 2*r))
            yield a, second, third
    else:
        for u in range(r):
            third = set(range(u)) | set(range(r, 2*r-u))
            yield a, a, third
            yield a, third, a
            yield third, a, a
        for u in range(1, r):
            yield a, b, set(range(r-u)) | set(range(r, r+u))
        last = set(range(r-1)) | {2*r}
        yield a, b, last
        if r == 2:
            yield b, last, a
            yield last, a, b


def check_profiles(m):
    r = m//2
    seen = set()
    for a, b, c in profiles(m):
        assert len(a) == len(b) == len(c) == r and max(a | b | c) < m
        p = tuple(map(len, (a & b, b & c, c & a)))
        if not m % 2:
            p = tuple(min(i, r-i) for i in p)
        assert p not in seen
        seen.add(p)
    if not m % 2:
        assert len(seen) == (m if m % 4 == 0 else 2)
        return
    bound = comb(m, 2) if r == 2 else 2*(m-1)
    assert len(seen) > bound
    for a, b, c in product(range(r+1), repeat=3):
        if not a or a*b != b*c or a*c != b*c:
            continue
        if (r-a)*(r-b) > (r-a)*(1+c) or a*(r-b) > (r-b)*(r-c):
            continue
        if a == r and b == c == 0:
            assert r > 1
            continue
        assert a == b == c and a in (r//2, r)


# Forcing a binary all-failure endpoint forbids all cells belonging to
# an outcome with zero required mass. A singleton line then forces a one.
LINES = tuple(sum(1 << i for i, x in enumerate(CUBE) if (x[j], x[k]) == pair)
              for j, k in combinations(range(3), 2) for pair in product(LABELS, repeat=2))
NEIGHBOR = {1 << i: sum(1 << j for j, y in enumerate(CUBE)
                        if sum(a == b for a, b in zip(x, y)) == 2)
            for i, x in enumerate(CUBE)}


def forbidden(row, target):
    a, b, c = map(len, row)
    values = (16-4*(a+b+c)+a*b+a*c+b*c-target,
              4*c-a*c-b*c+target, 4*b-a*b-b*c+target, b*c-target,
              4*a-a*b-a*c+target, a*c-target, a*b-target, target)
    assert min(values) >= 0 and sum(values) == 16
    return sum(1 << i for i, (x, y, z0) in enumerate(CUBE)
               if not values[4*(x in row[0])+2*(y in row[1])+(z0 in row[2])])


@lru_cache(None)
def close(blocked):
    while True:
        old = blocked
        for line in LINES:
            live = line & ~blocked
            if not live:
                return -1
            blocked |= NEIGHBOR.get(live, 0)
        if old == blocked:
            return blocked


def largest_unchanged(rows):
    """Rigorous pruning by necessary zero-cell constraints, even for fractional laws."""
    variable = {i: row for i, row in enumerate(rows, 1) if ends(row)[0] < ends(row)[1]}
    assert len(variable) == 23
    restrictions = [(i, *(forbidden(row, target) for target in ends(row)))
                    for i, row in variable.items()]
    survivors = []

    def visit(at, chosen, left, right):
        if len(chosen)+len(restrictions)-at < 13:
            return
        if len(chosen) == 13:
            survivors.append((chosen, left, right))
            return
        i, lo, hi = restrictions[at]
        u, v = close(left | lo), close(right | hi)
        if u >= 0 and v >= 0:
            visit(at+1, chosen+(i,), u, v)
        visit(at+1, chosen, left, right)

    visit(0, (), 0, 0)
    assert len(survivors) == 1
    chosen, left, right = survivors[0]
    assert chosen == (16, 61, 72, 97, 120, 124, 157, 159, 202, 210, 212, 218, 231)
    assert left.bit_count() == right.bit_count() == 48
    assert all((line & ~ban).bit_count() == 1 for line in LINES for ban in (left, right))
    t = variable[260]
    for p in RENAME:
        u = cells(t, p)
        assert any(ban | forbidden(u, goal) != ban
                   for goal, ban in zip(ends(t), (left, right)))
    close.cache_clear()
    return chosen


def historical():
    file = EVIDENCE / "panel.csv"
    data = file.read_text(encoding="ascii")
    assert sha256(data.encode("ascii")).hexdigest() == (
        "3b9c49f437cb8f4b990b0e7cdba882eedb25bc320b116d3d303a0780bea2b53d")
    rows = [tuple(tuple(i for i, b in enumerate(t[k]) if int(b)) for k in "CGO")
            for t in csv.DictReader(StringIO(data))]
    assert len(rows) == 278 and len(MOVES) == 11
    pair = list(map(latin, HISTORICAL))
    for j, t in enumerate(rows, 1):
        recoded = cells(t, tuple(map(int, MOVES.get(j, "0123"))))
        assert tuple(z(law, recoded) for law in pair) == ends(t)
    retail = rows[50:164]
    assert len(retail) == 114
    d = sum(len(t[0])*len(t[2]) for t in retail)
    l = latin("0123 1032 3210 2301")
    assert d == 178 and sum(z(l, cells(t, (1, 2, 3, 0) if j == 117 else IDENTITY))
                            for j, t in enumerate(retail, 51)) == 88
    assert sum(ends(t)[0] for t in retail) == 88
    return largest_unchanged(rows)


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    out = StringIO()
    n = sum(check_cyclic(m, h) for m, hs in ((2, (3, 5, 7)), (3, (3, 4, 5))) for h in hs)
    print("Two and three labels. Both endpoints on", n, "binary rows by common translations.", file=out)
    print("Four labels. Universal law pair exact on", universal(), "of 172 nonconstant types.", file=out)
    print("Errors confined to fully balanced rows and at most 1/16 in mass per row.", file=out)
    balanced_obstruction()
    for m in range(4, 66):
        check_profiles(m)
    print("Four-label obstruction and explicit profiles for 4 through 65 labels checked.", file=out)
    chosen = historical()
    print("Historical pooled panel. Only 13-row candidate after zero propagation", chosen, file=out)
    print("Template 260 precludes it. Eleven edits attain both extrema across the panel.", file=out)
    print("One retail edit gives upper rate 45/89 with G last.", file=out)
    print("PASS. Relabeling checks complete.", file=out)
    return out.getvalue()


if __name__ == "__main__":
    observed = run()
    assert observed == (EVIDENCE / "relabel.txt").read_text(encoding="ascii")
    print(observed, end="")
