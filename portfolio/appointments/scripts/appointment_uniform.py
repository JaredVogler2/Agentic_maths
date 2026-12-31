"""Second proof checker using a potential-completion clock, without Taylor integrals."""

from itertools import permutations
from fractions import Fraction as Q
from pathlib import Path
import json


S = 10**42
# Service mixture probability, number of stages and probability of stage exit per tick times 12.
chains = {
    "A": [(Q(1), 1, 3)],
    "B": [(Q(4, 5), 2, 12), (Q(1, 5), 2, 2)],
    "C": [(Q(1), 2, 6)],
}


def divup(a, b):
    return -(-a // b)


def advance(initial, x, p, q):
    # State j is the number of outstanding stages. The last q stages belong to
    # the second job and use exit probability p[1]/12.
    top, bottom = 4 * x.numerator, x.denominator
    assert 0 < top < 40 * bottom
    v = list(initial)
    total = list(initial)
    assert sum(v) <= S and min(v) >= 0
    weight = normalizer = S
    depth = 190
    for n in range(1, depth + 1):
        w = [0] * len(v)
        for j, count in enumerate(v):
            z = 0 if j == 0 else p[0] if j > q else p[1]
            w[j] += (12 - z) * count
            if j:
                w[j - 1] += z * count
        v = [a * top // (12 * n * bottom) for a in w]
        total = [a + b for a, b in zip(total, v)]
        weight = divup(weight * top, n * bottom)
        normalizer += weight
    # Higher scalar terms have ratios below 1/4. Twice the final term safely
    # bounds the omitted sum, even when the upward division has already rounded.
    assert top * 4 < (depth + 1) * bottom
    normalizer += 2 * weight
    answer = [S * a // normalizer for a in total]
    assert 0 <= S - sum(answer) < 10**10
    return answer


def evaluate(pair, g, point):
    a, b = [Q(x, 10**19) for x in point]
    assert a > 0 and b > 0
    i, j = pair[:2]
    W2 = W3 = q2 = q3 = surv = Q(0)
    for u, m, r in chains[i]:
        for v, k, s in chains[j]:
            x = advance([0] * m + [S], a, [r, 0], 0)
            y = advance([0] * k + x, b, [r, s], k)
            z = advance([0] * k + [S], b, [0, s], k)
            q2 += u * v * Q(x[0], S)
            q3 += u * v * Q(y[0], S)
            surv += u * v * Q(sum(z[1:]), S)
            W2 += u * v * sum(Q(count * 3 * h, S * r) for h, count in enumerate(x))
            W3 += (
                u
                * v
                * sum(
                    Q(count, S) * (Q(3 * max(h - k, 0), r) + Q(3 * min(h, k), s))
                    for h, count in enumerate(y)
                )
            )
    # Each time is bounded by six per omitted unit of probability.
    err = Q(1, 10**30)
    fixed = W2 + W3
    idle = a + b - 2 + W3
    cost = fixed + g * idle
    err_cost = (2 + g) * err
    dx = q2 * (1 + (g + 1) * surv) - 1
    dy = (g + 1) * q3 - 1
    lo = cost - (abs(dx) + abs(dy) + (5 + 4 * g) * err) * max(a + b, 2 + 3 / g)
    hi = cost + err_cost
    assert hi - lo < Q(1, 10**13)
    return lo, hi, fixed + 2 * err, idle + err


def run():
    data = json.loads(Path("evidence/appointment_path.json").read_text())
    grid = [Q(x) for x in data.pop("grid")]
    assert grid[0] == Q(1, 20) and grid[-1] == 9 and 4 in grid and Q(41, 10) in grid
    all_values = {
        (Q(x), o): evaluate(o, Q(x), p) for x, d in data.items() for o, p in d.items()
    }

    def val(t, z):
        return all_values[t, z]

    tests = 0
    mingap = Q(1)
    for left, right in zip(grid, grid[1:]):
        assert left < right
        best = "CAB" if left < Q(41, 10) else "CBA"
        _, _, f, idle = val((left + right) / 2, best)
        for other in map("".join, permutations("ABC")):
            if other == best or (left == 4 and other == "CBA"):
                continue
            for g in [left, right]:
                gap = val(g, other)[0] - f - idle * g
                assert gap > 0
                mingap = min(mingap, gap)
                tests += 1
    before = 10 * (val(Q(4), "CBA")[1] - val(Q(39, 10), "CBA")[0])
    after = 10 * (val(Q(42, 10), "CAB")[0] - val(Q(41, 10), "CAB")[1])
    assert before < after - Q(14, 10000)
    l = Q(40083627640, 10**10)
    h = Q(40083627642, 10**10)
    assert val(l, "CBA")[0] - val(l, "CAB")[1] > Q(57, 10**14)
    assert val(h, "CAB")[0] - val(h, "CBA")[1] > Q(97, 10**14)
    print("uniformization profiles", len(all_values), "endpoint comparisons", tests)
    print("minimum gap in 1e-9 units", mingap * 10**9 // 1, "bracket and slopes OK")


if __name__ == "__main__":
    run()
