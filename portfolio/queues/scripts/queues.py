from fractions import Fraction as F
from math import comb


def law(t, p, shift=0):
    m = 1 - p
    h = m + p * m / (m - t)
    A = {shift + t: (h - m) / (h - t), shift + h: (m - t) / (h - t)}
    assert sum(A.values()) == 1 and min(A.values()) > 0
    assert sum(x * y for x, y in A.items()) == m + shift
    assert sum((x - m - shift) ** 2 * y for x, y in A.items()) == p * m
    return A


def both(A, S, n, k):
    assert sum(S.values()) == 1 and sum(x * y for x, y in S.items()) < sum(
        x * y for x, y in A.items()
    )
    X = [(s - a, p * q) for a, p in A.items() for s, q in S.items()]
    walk = ref = {0: F(1)}
    sp = [[F(1)] + [0] * k]
    cs = [None]
    rows = []
    for m in range(1, n + 1):

        def advance(old, reflect):
            out = {}
            for u, p in old.items():
                for v, q in X:
                    x = max(0, u + v) if reflect else u + v
                    out[x] = out.get(x, 0) + p * q
            assert sum(out.values()) == 1
            return out

        walk = advance(walk, False)
        ref = advance(ref, True)
        cs.append(
            [F(1)]
            + [
                sum(p * max(0, x) ** j for x, p in walk.items())
                for j in range(1, k + 1)
            ]
        )
        direct = [sum(p * x**j for x, p in ref.items()) for j in range(k + 1)]
        # log derivative in the horizon variable
        sp.append(
            [
                sum(
                    comb(j, h) * cs[i][h] * sp[m - i][j - h]
                    for i in range(1, m + 1)
                    for h in range(j + 1)
                )
                / m
                for j in range(k + 1)
            ]
        )
        assert sp[-1] == direct
        rows.append(direct[1:])
    return rows


def compare(t, p, S, n, k, shift=0, orient=1):
    a, b = [both(law(h, p, shift), S, n, k) for h in (F(0), orient * t)]
    return [
        [orient * (x - y) for x, y in zip(left, right)] for left, right in zip(a, b)
    ]


if __name__ == "__main__":
    t = F(1, 500)
    simple = compare(t, F(1, 4), {2 * t: F(47, 100), 1: F(53, 100)}, 2, 3)
    print("Small", list(map(str, simple[-1])))
    a, b, c = simple[-1]
    assert 76 < 10**6 * a < 78 and -6 < 10**6 * b < -5 and c > 0 and simple[0][0] < 0
    B = 10000
    t = F(1, 10**8)
    w = F(1, 10 * B)
    rich = compare(t, F(1, 4), {2 * t: F(47, 100) - w, 1: F(53, 100), B: w}, 2, 15)
    assert rich[1][0] > 0 > max(rich[1][1:])
    print(
        "Step 2 with extra atom, baseline minus alternative", list(map(float, rich[-1]))
    )
    for sign in [1, -1]:
        shift = int(sign < 0)
        eta = F(1, 10**6) * shift
        w = F(1, 8 * B)
        S = {y + shift - eta: q for y, q in [(0, F(3, 4) - w), (1, F(1, 4)), (B, w)]}
        cases = compare(t, F(1, 2), S, 7, 9, shift, sign)
        assert all(max(row) < 0 for row in cases[1:]) and min(cases[0][1:]) >= 0
        print(
            "Orientation",
            sign,
            "horizons 2..7, orders 1..9, largest signed gap",
            float(max(map(max, cases[1:]))),
        )
