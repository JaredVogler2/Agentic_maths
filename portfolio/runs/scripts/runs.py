"""Exact run counts and finite onset cases for Note 7."""

from collections import deque
from fractions import Fraction as F
from math import comb
from itertools import product


def counts(k, end, start=0):
    # Only a moving k+1 window is needed, plus the requested output slice.
    a = deque([2**i for i in range(k)] + [2**k - 1], maxlen=k + 1)
    out = {i: v for i, v in enumerate(a) if start <= i <= end}
    for i in range(k + 1, end + 1):
        a.append(2 * a[-1] - a[-k - 1])
        if i % k == 0:
            assert 2 * a[-1] == sum(a)
        if i >= start:
            out[i] = a[-1]
    return out


def segmented(k, m):
    # Inclusion-exclusion by runs after a working symbol or at the left end.
    return sum(
        (-1) ** j
        * (comb(m - k * j, j) * 2 ** (m - (k + 1) * j) if m >= (k + 1) * j else 0)
        for j in range(m // (k + 1) + 1)
    ) - sum(
        (-1) ** j * comb(m - k - k * j, j) * 2 ** (m - k - (k + 1) * j)
        for j in range((m - k) // (k + 1) + 1)
    )


def check(k):
    m = k * (k - 1)
    a = counts(k, m + 35, m)
    assert a[m] == segmented(k, m) and a[m + 1] == segmented(k, m + 1)
    for l in range(2, 35):
        assert a[m + l] == segmented(k, m + l)
        for d in range(1, l // 2 + 1):
            if a[m + d] * a[m + l - d] < a[m] * a[m + l]:
                yield l + 1, d, 2 * d < l
            else:
                assert a[m + d] * a[m + l - d] != a[m] * a[m + l]


def mag(k):
    q = F(3, 2) * F(3, 4) ** k
    return 8 * k * k * F(9, 8) ** k * q / (1 - q)


if __name__ == "__main__":
    # Compare two count formulae with exhaustive words.
    for k in range(2, 9):
        a = counts(k, 14)
        for m in range(15):
            assert (
                a[m]
                == segmented(k, m)
                == sum("0" * k not in "".join(w) for w in product("01", repeat=m))
            )
    print("k,center_offset,center_d,floor_offset,floor_d")
    for k in range(16, 256):
        for i, item in enumerate(check(k)):
            if i == 0:
                middle = item[:2]
            if item[2]:
                floor = item[:2]
                break
        else:
            raise AssertionError(k)
        assert floor[0] < 2 * k + 3
        if k >= 33:
            assert middle == floor == (7, 2)
        print(k, *middle, *floor, sep=",")
    assert mag(256) < F(1, 10**9)
    # Uniform intervals for the normalized first term for all k>=256
    bounds = []
    for r in range(7):
        low = F(r + 1)
        for i in range(r):
            low *= F(255 - i, 510 - i)
        high = F(r + 1, 2**r) / (1 - F(1, 2**256)) ** r
        bounds.append((low - F(1, 10**8), high + F(1, 10**8)))
    for l in range(2, 6):
        for d in range(1, l // 2 + 1):
            assert bounds[d][0] + bounds[l - d][0] - bounds[0][1] - bounds[l][1] > F(
                1, 25
            )
    assert bounds[2][1] + bounds[4][1] - bounds[0][0] - bounds[6][0] < -F(1, 25)
