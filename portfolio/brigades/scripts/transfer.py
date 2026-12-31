"""Rational polynomial transfer for uniform initial gaps. No numerical hull routines."""

from itertools import combinations
from math import factorial, prod
from functools import lru_cache
import sympy as s


def exps(k, h):
    if k == 1:
        yield (h,)
    else:
        for i in range(h + 1):
            for a in exps(k - 1, h - i):
                yield (i,) + a


@lru_cache(None)
def triangulate(constraints, d):
    if d == 0:
        return [((),)]
    # inequalities affine forms >=0, each has constant term last
    Q = s.Matrix(constraints)
    verts = set()
    for J in combinations(range(Q.rows), d):
        A = Q[list(J), :d]
        if not A.det():
            continue
        v = A.inv() * (-Q[list(J), d])
        if min(Q * v.col_join(s.Matrix([1]))) >= 0:
            verts.add(tuple(v))
    verts = sorted(verts)
    faces = [
        frozenset(i for i, v in enumerate(verts) if not (row * s.Matrix(v + (1,)))[0])
        for row in [Q[i, :] for i in range(Q.rows)]
    ]

    def pull(I, k):
        j = min(I)
        if k == 0:
            assert len(I) == 1
            yield (verts[j],)
            return
        for F in set(H & I for H in faces if j not in H):
            if len(F) < k:
                continue
            if s.Matrix([verts[i] + (1,) for i in F]).rank() != k:
                continue
            for part in pull(F, k - 1):
                yield (verts[j],) + part

    assert len(verts) > d
    return list(pull(frozenset(range(len(verts))), d))


def integrate(poly, vars_, simplices):
    m = len(vars_)
    if not m:
        return poly
    t = s.symbols("t:" + str(m + 1))
    out = 0
    for simplex in simplices:
        mat = s.Matrix([u + (1,) for u in simplex])
        sub = dict(zip(vars_, (mat.T * s.Matrix(t))[:m]))
        for powers, val in s.Poly(poly.subs(sub), *t).terms():
            out += (
                abs(mat.det())
                * val
                * prod(factorial(i) for i in powers)
                / factorial(m + sum(powers))
            )
    return out


def build(r):
    n = len(r)
    blocks = [S for k in range(n, 0, -1) for S in combinations(range(n), k)]
    basis = [(S, e) for S in blocks for e in exps(len(S), n - len(S))]
    # Store each monomial normalized to integral 1 on its simplex.
    idx = {key: i for i, key in enumerate(basis)}
    P = s.zeros(len(basis))
    for S in blocks:
        n0 = n - 1
        if n0 not in S or len(S) == 1:
            target = tuple(sorted((i + 1) % n for i in S))
            for e in exps(len(S), n - len(S)):
                P[idx[target, e], idx[S, e]] = 1
            continue
        for h in range(len(S)):
            for missing in combinations(S[:-1], h):
                keep = [i for i in S if i not in missing]
                J = keep[0]
                target = (0,) + tuple(i + 1 for i in keep[:-1])
                y = s.symbols("y:" + str(len(keep)))
                u = s.symbols("u:" + str(h))
                off = dict(zip(missing, u))
                duration = (1 - sum(off[i] for i in missing if i < J)) / s.Integer(r[J])
                cond = list(u) + [duration]
                old = {n0: y[0] * duration}
                for i in S[:-1]:
                    j = next(j for j in keep if j > i)
                    excess = (r[i] - r[j]) * duration - sum(
                        off[b] for b in missing if i < b < j
                    )
                    if i in missing:
                        cond.append(excess - off[i])
                        old[i] = y[0] * off[i]
                    else:
                        old[i] = y[keep.index(i) + 1] + y[0] * excess
                assert s.expand(sum(old.values()) - sum(y)) == 0
                constraints = tuple(
                    tuple(b.coeff(z) for z in u) + (b.subs(dict.fromkeys(u, 0)),)
                    for b in cond
                )
                cells = triangulate(constraints, h)
                for e in exps(len(S), n - len(S)):
                    f = (
                        prod(old[i] ** a for i, a in zip(S, e))
                        * y[0] ** h
                        / s.Integer(r[J])
                    )
                    image = integrate(f, u, cells)
                    for g, val in s.Poly(image, *y).terms():
                        assert sum(g) == n - len(keep)
                        P[idx[target, g], idx[S, e]] += (
                            val
                            * prod(factorial(i) for i in g)
                            / prod(factorial(i) for i in e)
                        )
    assert min(P) >= 0 and all(sum(P[:, i]) == 1 for i in range(P.cols))
    return P[:-n, :-n]


if __name__ == "__main__":
    for speeds in [(2, 1), (3, 2, 1), (4, 3, 2, 1), (7, 6, 3, 1), (5, 4, 3, 2, 1)]:
        P = build(speeds)
        n = len(speeds)
        D = min(speeds[j - 1] * speeds[n - j - 1] for j in range(1, n))
        x = s.eye(P.rows)[:, 0]
        times = (s.eye(P.rows) - P).inv() * x
        E = sum(times)
        costs = []
        for k in range(n, 1, -1):
            for support in combinations(range(n), k):
                for powers in exps(k, n - k):
                    costs.append(
                        s.Rational(powers[-1] + 1, n) if support[-1] == n - 1 else 0
                    )
        H = (s.Matrix([costs]) * times)[0]
        assert len(costs) == P.rows and 0 < H <= E
        if n == 2:
            assert H == s.Rational(speeds[0], 2 * (speeds[0] - 1))
        print("clock mean", H, "approx", float(H), "mean excess", float(E - n * H))
        print(
            "rates", speeds, "dimension", P.rows, "mean", E, "approx", float(E), "D", D
        )
        P = s.SparseMatrix(P)
        values = []
        for t in range(120 * n + 1):
            values.append(sum(x))
            x = P * x
        print(
            "ratios at 20 and 120 turns",
            float(values[19 * n] / values[20 * n]),
            float(values[-n - 1] / values[-1]),
        )
        assert abs(float(values[-n - 1] / values[-1]) - D) < 0.001
        if n <= 4:
            z = s.Symbol("z")
            # derive rational generating function by Cayley-Hamilton
            den = s.Poly(
                P.charpoly().as_expr().subs({P.charpoly().gen: 1 / z}) * z**P.rows, z
            )
            num = s.Poly(
                sum(v * z**i for i, v in enumerate(values[: P.rows])) * den.as_expr(), z
            ).rem(s.Poly(z**P.rows, z))
            G = s.factor(num.as_expr() / den.as_expr())
            assert G.subs(z, 1) == E
            print("survival GF", G)
        print("survival at multiples of n", [float(v) for v in values[: 6 * n + 1 : n]])
        if speeds == (4, 3, 2, 1):
            for m, N in enumerate([50000, 16733, 2303, 297, 45, 4, 1]):
                p = float(values[4 * m])
                assert abs(N - 50000 * p) < 6 * (50000 * p * (1 - p)) ** 0.5 + 1
