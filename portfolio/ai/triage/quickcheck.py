"""Check two exact synthetic assignments against every capped NASA test histogram."""
from collections import Counter
from fractions import Fraction as F
from math import sqrt
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError("Run without -O.")
ROOT = Path(__file__).resolve().parent


def inspect(frequencies, changes):
    n = sum(frequencies.values())
    k = (n+4)//5
    r = sum(v for y, v in frequencies.items() if y <= 15)
    target = sorted(frequencies.elements())
    assert r <= k <= n-r and target[k-1] < target[k]
    cutoff = target[k-1]
    # Each matrix has keys (true cycles, forecast cycles).
    bad = Counter(zip(target[r:r+k]+target[:r]+target[r+k:], target))
    good = Counter({(v, v): count for v, count in frequencies.items()})
    for y, x, count in changes:
        assert isinstance(count, int) and count > 0 and x != y and y > 15
        good[y, y] -= count
        good[y, x] += count
    out = []
    for table in [bad, good]:
        actual, forecasts, errors = Counter(), Counter(), Counter()
        omitted = selected = 0
        for (y, x), count in table.items():
            assert count >= 0
            actual[y] += count
            forecasts[x] += count
            errors[x-y] += count
            omitted += count*(y <= 15 and x > cutoff)
            selected += count*(x <= cutoff)
        assert actual == forecasts == frequencies and selected == k
        out.append((omitted, errors))
    assert [item[0] for item in out] == [r, 0] and out[0][1] == out[1][1]
    errors = out[0][1]
    assert sum(e*c for e, c in errors.items()) == 0
    square = sum(e*e*c for e, c in errors.items())
    centered = sum(y*y for y in target)-F(sum(target)**2, n)
    rho = 1-F(square)/(2*centered)
    assert rho > F(9, 10)
    return n, r, k, square, rho


def main(path=ROOT/"evidence/trades.json"):
    data = json.loads((ROOT/"evidence/distributions.json").read_text(encoding="ascii"))
    proof = json.loads(path.read_text(encoding="ascii"))
    assert set(proof) == set(data) and len(data) == 4
    totals = [0, 0, 0]
    for name, expected in zip(sorted(data), (9682, 82224, 16042, 57332)):
        counts = Counter(dict(data[name]["truth_counts"]))
        n, r, k, s, rho = inspect(counts, proof[name]["good_trades"])
        assert s == expected
        totals = [a+b for a, b in zip(totals, (n, r, k))]
        print(name, "urgents", r, "slots", k, "SSE", s,
              "RMSE %.4f correlation %.5f" % (sqrt(s/n), float(rho)))
    assert totals == [707, 102, 142]
    print("PASS. Same forecast and signed-error histograms. One assignment misses 102, the other zero.")


if __name__ == "__main__":
    main()
