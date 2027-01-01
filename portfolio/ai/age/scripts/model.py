"""Exact cohort and scalar tail calculations with class 0 winning index ties."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache

K = range(2)


@dataclass(frozen=True)
class Model:
    gamma: tuple
    p: tuple
    alpha: F
    w: tuple
    power: tuple = (1, 1)

    def f(self, k, n):
        return self.w[k] * n ** self.power[k]

    def prefix(self, k, n):
        s = F(n * (n + 1), 2)
        return self.w[k] * (s if self.power[k] == 1 else s * F(2 * n + 1, 3))

    def expected(self, k, n):
        """E f(n+X), X geometric on zero, one, ... with success probability p."""
        p = self.p[k]
        q = 1 - p
        if self.power[k] == 1:
            return self.w[k] * (n + q/p)
        assert self.power[k] == 2
        return self.w[k] * (n*n + 2*n*q/p + q*(1 + q)/(p*p))

    @lru_cache(maxsize=16384)
    def score(self, k, n):
        return self.p[k] * (n*self.expected(k, n+1) - self.prefix(k, n)), -k

    def rates(self, m):
        return tuple(self.gamma[k] / (1 + self.p[k]*m[k]) for k in K)


class Cut:
    """G and H count passive ages on the two sides of the dual cut."""
    def __init__(self, model):
        self.model = model
        m = [0, 0]
        while True:
            self.G = tuple(m)
            self.pivot = min(K, key=lambda k: model.score(k, m[k]+1))
            m[self.pivot] += 1
            self.H = tuple(m)
            if sum(model.rates(m)) <= model.alpha:
                break
        self.L = max(self.H)
        b = self.pivot
        self.price = model.score(b, m[b])[0]
        mu = list(model.rates(m))
        mu[b] = model.alpha - mu[1-b]
        self.mu = tuple(mu)
        self.interior = self.mu[b] > model.rates(m)[b]
        self.P = max(model.p)
        self.q = 1 - self.P
        self.ok = all(
            (1 - model.p[k]/self.P) * (min(model.alpha, model.gamma[k])-mu[k])
            <= model.p[k]*mu[k] for k in K
        )
        self.cost = tuple(
            (model.p[k]*model.prefix(k, m[k]) + model.expected(k, m[k]+1)
             + self.price)/(1 + model.p[k]*m[k]) for k in K
        )
        assert sum(model.rates(self.G)) > model.alpha
        assert all(model.rates(self.H)[k] <= mu[k] <= model.rates(self.G)[k] for k in K)

    def bias(self, k, n):
        model = self.model
        h = self.H[k] + 1
        g = self.cost[k]
        if n >= h:
            return (model.expected(k, n) + self.price - g)/model.p[k]
        return (n-1)*g - model.prefix(k, n-1)

    def bellman_check(self, k, n):
        p = self.model.p[k]
        base = self.model.f(k, n) - self.cost[k] - self.bias(k, n)
        v = self.bias(k, n+1)
        residuals = (base + v, base + self.price + (1-p)*v)
        assert min(residuals) == 0 and residuals[int(n > self.H[k])] == 0
        if n == self.H[k] and k == self.pivot:
            assert residuals == (0, 0)
        return residuals

    def envelope(self, tails, D):
        """Both endpoint sets include D, so width is invariant to translating D."""
        lower, upper = [D], [D]
        for k in K:
            p = self.model.p[k]
            for m, arr in ((self.H[k], upper if k == 0 else lower),
                                 (self.G[k], lower if k == 0 else upper)):
                for j in range(m+1):
                    target = (1 + p * (m-j)) * self.mu[k]
                    r = D + (1-2*k)*(tails[k][j] - target)/p
                    arr.append(r)
        return min(lower), max(upper)


def tail(row):
    """T[j] is the mass with age strictly greater than j."""
    s = sum(row)
    values = [s]
    for x in row:
        s -= x
        values.append(s)
    return values


def pad(values, limit):
    return values + [F(0)] * max(0, limit+1-len(values))


def allocation_from_tails(model, tails):
    """Take cuts after each class-0 age, without actually serving any cohort."""
    best = F(0)
    for j, mass in enumerate(tails[0]):
        if not mass:
            break
        limit = model.score(0, j+1)
        beat = next((v for i, v in enumerate(tails[1]) if model.score(1, i+1) > limit), F(0))
        best = max(best, min(mass, model.alpha - beat))
    return best, model.alpha - best


def serve_cohorts(model, hist):
    """Separate implementation by merging age cohorts and spending capacity."""
    remaining = model.alpha
    updates = [[F(0)] * len(row) for row in hist]
    candidates = [(model.score(k, j+1), k, j) for k in K for j, x in enumerate(hist[k]) if x]
    for _, k, j in sorted(candidates, reverse=True):
        updates[k][j] = min(hist[k][j], remaining)
        remaining -= updates[k][j]
        if not remaining:
            break
    assert remaining == 0
    nxt = []
    for k in K:
        wins = [model.p[k]*x for x in updates[k]]
        nxt.append([sum(wins)] + [x-y for x,y in zip(hist[k], wins)])
    return tuple(map(sum, updates)), nxt


def audit_step(cut, hist, D, start, elapsed):
    """One fluid step with both allocation formulas and the strengthened bound."""
    model = cut.model
    tails = [pad(tail(row), cut.L) for row in hist]
    assert tuple(z[0] for z in tails) == model.gamma
    m, M = cut.envelope(tails, D)
    a, nxt = serve_cohorts(model, hist)
    assert a == allocation_from_tails(model, tails)
    e = a[0] - cut.mu[0]
    assert e == cut.mu[1] - a[1]
    assert cut.P*(m-D) <= e <= cut.P*(M-D)
    for k in K:
        for x, actual in zip(tails[k], tail(nxt[k])[1:]):
            assert actual == x - model.p[k]*min(x, a[k])
    D2 = D + e
    m2, M2 = cut.envelope([pad(tail(row), cut.L) for row in nxt], D2)
    if cut.ok:
        assert m <= m2 <= M2 <= M
        m0, M0, D0 = start
        q = cut.q**(elapsed+1)
        assert q*D0 + (1-q)*m0 <= D2 <= q*D0 + (1-q)*M0
        if elapsed + 1 == cut.L:
            assert q*D0 + (1-q)*m0 <= m2 <= M2 <= q*D0 + (1-q)*M0
            assert M2-m2 <= (1-q)*(M0-m0)
    return nxt, D2, (m2, M2)
