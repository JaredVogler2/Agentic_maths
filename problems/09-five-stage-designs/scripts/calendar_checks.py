"""Sensitivity and independent table checks for calendars.tex, Python 3.10+."""
from fractions import Fraction as F
from math import comb

from mixture import SUPPORT, parameters

if not __debug__:
    raise SystemExit("Enable assertions")

# The two published minimax rows and two earlier repository candidates.
BENCH = {
    6: [((34, 48, 54, 61, 69), (9, 14, 17, 20, 25)),
        ((22, 32, 45, 59, 69), (4, 8, 13, 19, 25))],
    10: [((37, 40, 54, 67, 72), (17, 18, 27, 36, 41)),
         ((26, 38, 52, 63, 72), (10, 17, 26, 33, 41))],
}
TENTH = F(1, 10)


def backward(h, calendar, cuts):
    """Conditional rejection probability and additional sample size by one step."""
    n = calendar[-1]
    cut = dict(zip(calendar, cuts, strict=True))
    assert len(cut) == 5 and all(0 <= c-p <= t-s and t > s for t, c, s, p in
                                zip(calendar, cuts, (0,)+calendar, (0,)+cuts))

    def reject(q):
        prob = [int(k > cut[n]) for k in range(n+1)]
        cost = [0]*(n+1)
        scale = 1
        for t in range(n-1, -1, -1):
            scale *= 20
            for k in range(t+1):
                if k <= cut.get(t, -1):
                    prob[k] = cost[k] = 0
                else:
                    prob[k] = (20-q)*prob[k]+q*prob[k+1]
                    cost[k] = scale+(20-q)*cost[k]+q*cost[k+1]
        return F(prob[0], scale), F(cost[0], scale)

    a, e = reject(h)
    power, _ = reject(h+3)
    return e, a, 1-power


def fmt(q):
    return f"{float(q):.12f}"


def deterministic(h, n, pivot):
    """One fixed look with a lexicographic tie, and the cumulative cutoff bound."""
    D = 20**n
    mass = [[q**j*(20-q)**(n-j) for j in range(n+1)] for q in (h, h+3)]
    tails = [sum(row[j]*comb(n, j) for j in range(pivot+1, n+1)) for row in mass]
    m = (D//10-tails[0])//mass[0][pivot]
    assert 0 < m < comb(n, pivot)
    size, power = [F(v+m*row[pivot], D) for v, row in zip(tails, mass)]
    assert size <= TENTH and power >= 1-TENTH
    print("lexicographic", h, n, pivot, m, "alpha", fmt(size), "power", fmt(power))

    def viable(t, c):
        # Enumerate survivors of this single lower tail by terminal total.
        budget, score = F(D, 10), F(0)
        for j in range(n, -1, -1):
            count = sum(comb(t, i)*comb(n-t, j-i)
                        for i in range(max(c+1, j-(n-t)), min(j, t)+1))
            used = min(budget, count*mass[0][j])
            score += used*F(mass[1][j], mass[0][j])
            budget -= used
            if not budget:
                break
        return score >= 9*D//10

    live = [1]
    for t in range(1, n+1):
        lo, hi = -1, t
        while hi-lo > 1:
            mid = (hi+lo)//2
            if viable(t, mid):
                lo = mid
            else:
                hi = mid
        live = [u+v if j > lo else 0 for j, (u, v) in
                enumerate(zip([0]+live, live+[0]))]
    floor = F(sum(u*v for u, v in zip(live, mass[0])), D)
    print("intersection null probability", fmt(floor))
    assert floor > TENTH
    for d in BENCH[h]:
        e, a, b = backward(h, *d)
        assert a <= TENTH and b <= TENTH
        print("deterministic", *d, "EN0, alpha, beta", fmt(e), fmt(a), fmt(b))


def sensitivity(h, n, support):
    w, value, A, B = parameters(h, support)
    e, a, b = zip(*(backward(h, *d) for d in support))
    for i in range(3):
        assert max(a[i], b[i]) > TENTH
        assert e[i]+A*(a[i]-TENTH)+B*(b[i]-TENTH) == value

    def weights(x, y):
        # Eliminate the third probability and solve a two by two system.
        u, v = a[0]-a[2], a[1]-a[2]
        s, t = b[0]-b[2], b[1]-b[2]
        det = u*t-v*s
        p = ((x-a[2])*t-(y-b[2])*v)/det
        q = ((y-b[2])*u-(x-a[2])*s)/det
        result = [p, q, 1-p-q]
        for rates, total in [(a, x), (b, y), (e, value-A*(x-TENTH)-B*(y-TENTH))]:
            assert sum(k*j for k, j in zip(result, rates)) == total
        return result

    assert w == weights(TENTH, TENTH)
    dx = [p-q for p, q in zip(weights(TENTH+1, TENTH), w)]
    dy = [p-q for p, q in zip(weights(TENTH, TENTH+1), w)]
    r = min(p/(abs(x)+abs(y)) for p, x, y in zip(w, dx, dy))
    assert 0 < r < TENTH
    print("p0", h, "/20 cap", n, "radius", fmt(r), "exact", r)
    edges = []
    for x in (-1, 1):
        for y in (-1, 1):
            z = weights(TENTH+x*r, TENTH+y*r)
            assert min(z) >= 0
            if not min(z):
                assert z.count(0) == 1
                edges.append((x, y, z.index(0)+1))
    assert len(edges) == 1
    print("first corner, missing row", *edges[0])
    roots = [-p/(x+y) for p, x, y in zip(w, dx, dy) if x+y]
    left = max(z for z in roots if z < 0)
    right = min(z for z in roots if z > 0)
    for z in (left, right):
        q = weights(TENTH+z, TENTH+z)
        assert min(q) == 0
        print("common cap edge in millionths", fmt(10**6*z), "mixture", *map(fmt, q))
    return value


if __name__ == "__main__":
    for h, n, k in [(6, 68, 25), (10, 71, 41)]:
        deterministic(h, n, k)
        v = sensitivity(h, n, SUPPORT[h, n])
        other = sensitivity(h, n+1, SUPPORT[h, n+1])
        print("decrease in expected size", fmt(v-other))
