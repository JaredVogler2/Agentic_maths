"""Second implementation of the Li and Zhao main check using binary64.

Use only as a regression test on this dataset. See LABELLED_CHECK.md for the
independent finite enclosure and the exact tests that resolve rounding.
"""
from bisect import bisect_right
import csv
from math import ceil, exp, floor, sqrt

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def tolerance(field):
    return 0.5 * 10**(-len(field.split(".")[1]))


def accepts(field, value):
    return abs(value - float(field)) <= tolerance(field)


def ratios(row, D, N, c):
    a = int(row["a"])
    b, d = D - a, N - D - c
    r = (a / b) / (c / d)
    p = (a / D) / (c / (N - D))
    return r, p


def endpoints(row, D, N, c, r):
    a = int(row["a"])
    b, d = D - a, N - D - c
    w = exp(1.96 * sqrt(1/a + 1/b + 1/c + 1/d))
    return r / w, r * w


def fits(row, D, N, c, check_limits):
    a = int(row["a"])
    b, d = D - a, N - D - c
    r, p = ratios(row, D, N, c)
    if not (accepts(row["ror"], r) and accepts(row["prr"], p)):
        return False
    if row["chi2"]:
        x = N * (a*d - b*c)**2 / (D * (N-D) * (a+c) * (b+d))
        if not accepts(row["chi2"], x):
            return False
    if check_limits:
        lo, hi = endpoints(row, D, N, c, r)
        return accepts(row["lo"], lo) and accepts(row["hi"], hi)
    return True


def possible(row, D, N, check_limits):
    # Scan every c near the reported PRR, without using ROR or chi-squared
    # in the choice of candidates. Pad both ends for floating roundoff.
    factor = int(row["a"]) * (N - D) / D
    p, e = float(row["prr"]), tolerance(row["prr"])
    low = max(1, floor(factor / (p + e)) - 1)
    high = min(N-D-1, ceil(factor / (p - e)) + 1)
    return any(fits(row, D, N, c, check_limits) for c in range(low, high+1))


def greatest(row, D, N):
    # Each ratio and both ROR confidence limits decrease with c.
    def score(c):
        r, p = ratios(row, D, N, c)
        values = (r, p, *endpoints(row, D, N, c, r))
        return max(float(row[k]) - tolerance(row[k]) - v
                   for k, v in zip(("ror", "prr", "lo", "hi"), values))

    c = bisect_right(range(N-D), 0, lo=1, key=score) - 1
    assert fits(row, D, N, c, True) and not fits(row, D, N, c+1, True)
    return c


def main():
    with open("results/li_zhao.csv", newline="") as file:
        rows = list(csv.DictReader(file))
    classes = [row for row in rows if row["table"] == "2"]
    terms = sorted({row["key"]: row for row in rows if row["table"] != "2"}.values(),
                   key=lambda row: -float(row["prr"]))
    assert len(classes) == 26 and len(terms) == 45 and terms[0]["key"] == "4.1"
    # Widen the proved D range and the anchor PRR interval. Use c = 13
    # only for the initial box. The anchor is retested like all other terms.
    points, limits, all_three = [], [], []
    for D in range(3740, 3756):
        factor = D * 13 / int(terms[0]["a"])
        for M in range(floor(3348.93 * factor), ceil(3348.95 * factor) + 1):
            N = D + M
            if not all(possible(q, D, N, False) for q in terms):
                continue
            points.append((D, N))
            if not all(possible(q, D, N, True) for q in terms):
                continue
            limits.append((D, N))
            if all(accepts(q["pct"], 100 * int(q["a"]) / D) for q in classes):
                all_three.append((D, N))
    assert len(points) == 42 and len(limits) == 26
    assert all_three == [(3744, n) for n in range(54336884, 54336896)]
    residuals = [N-D-sum(greatest(q, D, N) for q in classes) for D, N in all_three]
    assert min(residuals) == 8438 and max(residuals) == 8440
    print("Point estimates, confidence limits, percentages", len(points), len(limits), len(all_three))
    print("Shortfalls in increasing N order", *residuals)


if __name__ == "__main__":
    main()
