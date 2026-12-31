"""Compare a truncated population chain directly with the mean-value formula."""

from functools import lru_cache
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for i in range(n + 1):
            for v in compositions(n - i, k - 1):
                yield (i,) + v


@lru_cache(None)
def states(k, cap):
    s = [v for n in range(cap + 1) for v in compositions(n, k)]
    return s, {v: i for i, v in enumerate(s)}


def direct(mu, lam, g, cap):
    k = len(mu)
    v, I = states(k, cap)
    row = []
    col = []
    val = []
    for i, x in enumerate(v):
        total = 0
        for j in range(k):
            rates = [(1, lam[j])] if sum(x) < cap else []
            if x[j]:
                rates.append((-1, x[j] * g[j] * mu[j] / np.dot(x, g)))
            for step, rate in rates:
                to = list(x)
                to[j] += step
                row.append(I[tuple(to)])
                col.append(i)
                val.append(rate)
                total += rate
        row.append(i)
        col.append(i)
        val.append(-total)
    B = coo_matrix((val, (row, col))).tocsc()
    e = np.zeros(len(v))
    e[0] = 1
    # A rank-one update at empty gives an unnormalised invariant column.
    M = B.copy()
    M[0, 0] += 1
    y = spsolve(M, e)
    y /= y.sum()
    assert np.max(np.abs(B @ y)) < 1.0e-10 and y.min() > -1.0e-12
    return np.array(v).T @ y


def predicted(mu, lam, g):
    h = mu * g
    C = lam * g / (h[:, None] + h[None, :])
    T = np.linalg.solve(np.diag(1 - C.sum(1)) - C, 1 / mu)
    return lam * T


if __name__ == "__main__":
    # Static loads. The cap rejects arrivals once full, inducing bias.
    for service, base in [
        ([4, 2, 1], [6, 3, 2]),
        ([4, 4, 1], [4, 1, 1]),
        ([5, 2, 1], [1, 2, 3]),
    ]:
        mu = np.array(service, float)
        lam = mu * np.array([0.04, 0.045, 0.055])
        previous = []
        for k in (0, 1, 2, 3):
            g = np.array(base, float) * 2.0 ** (np.arange(3) < k)
            f = predicted(mu, lam, g)
            err = []
            for cap in (6, 10, 16):
                p = direct(mu, lam, g, cap)
                err.append(np.linalg.norm(p - f, np.inf))
            assert err[-1] < 1.0e-8 and err[-1] < err[0] * 0.00001
            if k in (1, 2):
                assert f.sum() < previous[0] and p.sum() < previous[1]
            if k == 3:
                assert abs(f.sum() - previous[0]) < 1.0e-12
            if k == 0:
                previous = [f.sum(), p.sum()]
        print("passed 4 weight configurations and 3 caps for service rates", service)
