"""Exact randomized certificates for MIXTURES.md. Python 3.10+, no packages."""
from fractions import Fraction as F
from math import comb, lcm
import sys

if not __debug__:
    raise SystemExit("Enable assertions")

# Each entry gives times, then futility cutoffs. The solver's guesses are
# untrusted. Reconstruct the mixture, multipliers and complete search.
SUPPORT = {
    (6, 68): [
        ((33, 43, 52, 60, 67), (7, 11, 15, 19, 24)),
        ((30, 40, 49, 60, 68), (6, 10, 14, 19, 25)),
        ((30, 40, 49, 60, 67), (6, 10, 14, 19, 24))],
    (6, 69): [
        ((24, 35, 47, 59, 69), (5, 9, 14, 19, 25)),
        ((22, 32, 42, 54, 68), (4, 8, 12, 17, 24)),
        ((25, 35, 47, 59, 69), (5, 9, 14, 19, 25))],
    (10, 71): [
        ((39, 50, 58, 65, 70), (16, 23, 29, 35, 40)),
        ((39, 48, 58, 65, 70), (16, 22, 29, 35, 40)),
        ((39, 50, 58, 65, 71), (16, 23, 29, 35, 40))],
    (10, 72): [
        ((25, 37, 48, 59, 71), (10, 17, 24, 31, 40)),
        ((25, 37, 48, 59, 72), (10, 17, 24, 31, 41)),
        ((25, 35, 48, 59, 72), (10, 16, 24, 31, 41))],
}


def forward(h, times, cuts):
    # Convolve whole cohorts. Count live ordered histories exactly.
    en, live, last, old = F(0), [1], 0, 0

    def survival(q):
        return F(sum(count*q**j*(20-q)**(last-j)
                     for j, count in enumerate(live)), 20**last)

    for t, c in zip(times, cuts, strict=True):
        assert 0 < c-old <= t-last
        en += (t-last)*survival(h)
        nxt = [0]*(t+1)
        for i, m in enumerate(live):
            for k in range(t-last+1):
                if i+k > c:
                    nxt[i+k] += m*comb(t-last, k)
        last, old, live = t, c, nxt
    return en, survival(h)-F(1, 10), F(9, 10)-survival(h+3)


def cross(u, v):
    return [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]


def dot(u, v):
    return sum(x*y for x, y in zip(u, v, strict=True))


def parameters(h, support):
    e, a, b = zip(*(forward(h, *d) for d in support))
    normal = cross(a, b)
    w = [z/sum(normal) for z in normal]
    assert min(w) > 0 and sum(w) == 1 and dot(w, a) == dot(w, b) == 0
    value = dot(w, e)
    d = cross([row[1]-row[0] for row in (e, a, b)],
              [row[2]-row[0] for row in (e, a, b)])
    A, B = d[1]/d[0], d[2]/d[0]
    assert min(A, B) > 0
    assert all(e[i]+A*a[i]+B*b[i] == value for i in range(3))
    return w, value, A, B


def kernel(h, horizon, A, B, value):
    D = lcm(A.denominator, B.denominator, value.denominator, 10)
    scale = 20**horizon

    def mass(q, t, k):
        return q**k*(20-q)**(t-k)*20**(horizon-t)

    sample = [[D*mass(h, t, j) for j in range(t+1)] for t in range(horizon+1)]
    stop = [[int(B*D)*mass(h+3, t, j) for j in range(t+1)] for t in range(horizon+1)]
    reject = [int(A*D)*mass(h, horizon, j) for j in range(horizon+1)]
    target = (value+(A+B)/10)*scale*D
    assert target.denominator == 1
    return sample, stop, reject, target.numerator


def back(x):
    return [a+b for a, b in zip(x, x[1:])]


def check_decisions(h, calendar, cuts, A, B, value):
    # Independently optimize each binary decision at the claimed calendar.
    sample, stop, y, target = kernel(h, calendar[-1], A, B, value)
    for t, c in reversed(list(zip(calendar, cuts))):
        assert all((z < u if j <= c else z > u)
                   for j, (z, u) in enumerate(zip(stop[t], y, strict=True)))
        y = [min(z, u) for z, u in zip(stop[t], y)]
        prev_time = calendar[calendar.index(t)-1] if t != calendar[0] else 0
        for i in range(t-1, prev_time-1, -1):
            y = [u+v for u, v in zip(back(y), sample[i], strict=True)]
    assert y == [target]


def calendars(h, n, A, B, value):
    """All five-look calendars attaining at most the dual target, at N=n."""
    x, stop, reject, target = kernel(h, n, A, B, value)
    choose = [[comb(i, j) for j in range(i+1)] for i in range(n+1)]
    final = [min(a, b) for a, b in zip(reject, stop[n])]
    if dot(final, choose[n]) > target:
        return None  # excludes every shorter horizon by padding

    def act(y, i, gap):
        return [min(a, b+gap*c) for a, b, c in zip(stop[i], y, x[i], strict=True)]

    def adaptive(src):
        # Relax the next time independently for each past history.
        out = [row[:] for row in stop[:len(src)-1]]
        for t, y in enumerate(src):
            if y is None:
                continue
            for i in range(t-1, 0, -1):
                y = back(y)
                out[i] = [min(a, b+(t-i)*c) for a, b, c in
                          zip(out[i], y, x[i], strict=True)]
        return out

    q4 = adaptive([None]*n+[final])
    q3 = adaptive(q4)
    q2 = adaptive(q3)

    def query(y, t, allowed):
        out = []
        for i in range(t-1, min(allowed)-1, -1):
            y = back(y)
            if i in allowed:
                score = i*x[0][0]+dot(choose[i], act(y, i, t-i))
                if score <= target:
                    out.append(i)
        return out

    pairs = {}
    for t in range(2, n-2):
        z = query(q2[t], t, range(1, t))
        if z:
            pairs[t] = z
    triples = {}
    for u in range(3, n-1):
        y = q3[u]
        for t in range(u-1, 1, -1):
            y = back(y)
            if t in pairs:
                z = query(act(y, t, u-t), t, pairs[t])
                if z:
                    triples.setdefault(u, {})[t] = z
    retained = set()
    for v in range(4, n):
        y = q4[v]
        for u in range(v-1, 2, -1):
            y = back(y)
            if u not in triples:
                continue
            r = act(y, u, v-u)
            for t in range(u-1, 1, -1):
                r = back(r)
                if t in triples[u]:
                    z = query(act(r, t, u-t), t, triples[u][t])
                    retained.update((i, t, u, v, n) for i in z)
    return retained


def power_limit(h, n):
    budget = F(20**n, 10)
    power = 0
    for j in range(n, -1, -1):
        q0, q1 = (comb(n, j)*q**j*(20-q)**(n-j) for q in (h, h+3))
        used = min(budget, q0)
        power += used*F(q1, q0)
        budget -= used
    return power/20**n


def main():
    assert sys.argv[1:] in ([], ["--scan"])
    for (h, n), support in SUPPORT.items():
        w, value, A, B = parameters(h, support)
        if sys.argv[1:]:
            print(h, n, int(A*10**9), int(B*10**9), int((value+(A+B)/10)*10**12)+1)
            continue
        print("p0", h, "/20 cap", n)
        if (h, n-1) not in SUPPORT:
            limit = power_limit(h, n-1)
            assert limit < F(9, 10)
            print("power ceiling at", n-1, f"{float(limit):.12f}")
        print("dual A", A, "B", B)
        print("mean", value, f"{float(value):.12f}")
        for weight, (times, cuts) in zip(w, support, strict=True):
            check_decisions(h, times, cuts, A, B, value)
            e, a, b = forward(h, times, cuts)
            print("schedule", " ".join(f"{c}/{t}" for t, c in zip(times, cuts)))
            print("mix", weight, f"{float(weight):.12f}")
            print("EN0 alpha beta", *(f"{float(z):.12f}" for z in
                                     (e, a+F(1, 10), b+F(1, 10))))
        found = set()
        for t in range(n, 4, -1):
            result = calendars(h, t, A, B, value)
            if result is None:
                print("weighted error excludes N <=", t)
                break
            found.update(result)
        assert found == {d[0] for d in support} and len(found) == 3
        print("exact attaining calendars", *sorted(found))


if __name__ == "__main__":
    main()
