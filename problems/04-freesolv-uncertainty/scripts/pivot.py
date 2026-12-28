"""Identify the pivotal uncertainty in the FreeSolv two-release comparison."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import comb, isqrt, lcm
from pathlib import Path
import sys


def read(path, digest):
    raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == digest
    rows = [list(map(str.strip, x.split(";"))) for x in raw.decode().splitlines()
            if x and not x.startswith("#")]
    assert len({r[0] for r in rows}) == len(rows)
    return {r[0]: r for r in rows}


def extrema(records):
    """Enumerate threshold patterns by sorting gap contributions, then certify."""
    order = sorted(records, key=lambda k: (records[k][0], k))
    result = []
    for direction in (-1, 1):
        # For the minimum, use high weights at low deltas and vice versa.
        weights = {k: (max if direction == 1 else min)(w)
                   for k, (delta, w) in records.items()}
        num = sum(records[k][0]*w for k, w in weights.items())
        den = sum(weights.values())
        best = num/den
        for k in order:
            delta, w = records[k]
            if len(w) < 2:
                continue
            step = -direction*(max(w)-min(w))
            num += delta*step
            den += step
            if direction*(num/den-best) > 0:
                best = num/den
        # Independent sign certificate against all admissible choices.
        assert sum(max(direction*(delta-best)*x for x in w)
                   for delta, w in records.values()) == 0
        result.append(best)
    return result


def fixed(data, pivot, sigma):
    return {k: (d, (1/sigma**2,) if k == pivot else w) for k, (d, w) in data.items()}


def decimal(v):
    return f"{float(v):.12f}"


def main():
    old = read(sys.argv[1], "cdd7d3a71c8672eed1474e4362bbd0d264c59436def6feb37bee273c1354a197")
    new = read(sys.argv[2], "2d13f095713bc39b85f85dd7b4e5483fbb12fc694bf253bb1d92a4c4d484f260")
    note = "Experimental uncertainty not presently available, so assigned a default value."
    exceptions = {"mobley_6195751", "mobley_6688723"}
    data = {}
    for k, r in new.items():
        if old[k][1] != r[1]:
            continue
        assert old[k][3:5] == r[3:5]
        delta = abs(F(r[5])-F(r[3])) - abs(F(old[k][5])-F(r[3]))
        w = (1/F(r[4])**2,)
        if r[-1] == note and k not in exceptions and w[0] != F(25, 9):
            w += (F(25, 9),)
        data[k] = delta, w
    base = sum(d*w[0] for d, w in data.values())
    change = {k: d*(w[1]-w[0]) for k, (d, w) in data.items() if len(w) == 2}
    assert len(data) == 640 and len(change) == 103
    print("All choices, MAE gap", *map(decimal, extrema(data)))
    scale = lcm(base.denominator, *(v.denominator for v in change.values()))
    units = {k: int(v*scale) for k, v in change.items()}
    initial = int(base*scale)
    assert initial > 0
    for n in (1, 2, 3):
        reverse = [group for group in combinations(sorted(change), n)
                   if initial+sum(units[k] for k in group) < 0]
        print(n, "resets reversing", len(reverse), "of", comb(len(change), n))
        assert len(reverse) == (14 if n == 3 else 0)
    common = set.intersection(*map(set, reverse))
    print("Shared by every reversing triple", *sorted(common))
    print("Possible third IDs", *sorted(set.union(*map(set, reverse))-common))
    # For each record, minimize the numerator while holding its stored value.
    low = base + sum(min(0, x) for x in change.values())
    keep = {k: low - min(0, x) for k, x in change.items()}
    pivot = "mobley_2850833"
    assert {k for k, x in keep.items() if x >= 0} == {pivot}
    assert keep[pivot] > 0 and pivot in common
    print("Only single stored value blocking reversal", pivot)
    for sigma in (F("0.10"), F("0.60")):
        lo, hi = extrema(fixed(data, pivot, sigma))
        print("Pivot sigma", sigma, "MAE gap", decimal(lo), decimal(hi))
        assert hi > 0 and (lo > 0) == (sigma == F("0.10"))
    for k in sorted(common-{pivot}):
        print("Keep", k, "minimum gap", decimal(extrema(fixed(data, k, F(new[k][4])))[0]))

    others = [v for k, v in data.items() if k != pivot]
    a = sum(min(d*x for x in w) for d, w in others)
    b = sum(max(d*x for x in w) for d, w in others)
    delta, weights = data[pivot]
    assert delta == F(98, 25) and weights[0] == 100
    assert a + 100*delta == keep[pivot] and a < 0 < b
    print("Other numerator extrema", decimal(a), decimal(b))
    critical = -delta/a
    print("Exact critical sigma squared", critical)
    scale = 10**12
    floor = isqrt(critical.numerator*scale**2 // critical.denominator)
    assert F(floor, scale)**2 < critical < F(floor+1, scale)**2
    print("Critical sigma strictly between", decimal(F(floor, scale)),
          "and", decimal(F(floor+1, scale)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
