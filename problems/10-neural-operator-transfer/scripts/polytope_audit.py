"""Independent audits of selection.tex Theorem 4. See POLYTOPES.md."""
from csv import DictReader
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from random import Random
import json

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

if not __debug__:
    raise RuntimeError("Enable assertions")


def lp(*args, **kwargs):
    ans = linprog(*args, **kwargs, method="highs",
                  options={"primal_feasibility_tolerance": 1e-10,
                           "dual_feasibility_tolerance": 1e-10})
    if not ans.success:
        raise ArithmeticError(ans.message)
    return ans


def form(P):
    A, d = zip(*P)
    return np.array(A, dtype=float), np.array(d, dtype=float)


def solve_product(polytopes):
    """Implement both LPs of Theorem 4. No calls to the interval game."""
    n, m = len(polytopes), len(polytopes[0][0][0])
    Id = np.eye(m)
    free = (None, None)
    r = np.empty((n, m))
    for s, P in enumerate(polytopes):
        A, d = form(P)
        # Variables y, z, lambda. Maximize lambda with y_j fixed to one.
        H = np.vstack([np.c_[A, -d, np.zeros(len(d))],
                       np.c_[-Id, np.zeros(m), np.ones(m)]])
        for j in range(m):
            result = lp([0]*(m+1)+[-1], H, np.zeros(len(H)),
                        A_eq=[[*Id[j], 0, 0]], b_eq=[1],
                        bounds=[free]*m+[(0, None), free])
            r[s, j] = -1/result.fun
            assert r[s, j] >= 1-1e-9

    blocks = []
    for t, P in enumerate(polytopes):
        A, d = form(P)
        for j, k in product(range(m), repeat=2):
            if r[t, k] > 1+1e-9:
                continue
            a = max(1, *[r[s, j] for s in range(n) if s != t]) if n > 1 else 1
            # Write D (y,z,h) >= f. The two opposite rows impose y_k=1.
            D = np.vstack([np.c_[-A, d, np.zeros(len(d))],
                           [0]*m+[1, 0],
                           np.c_[Id, np.zeros((m, 2))],
                           [*(-Id[k]), 0, 0],
                           [0]*m+[0, 1],
                           [*(-Id[j]), 0, 1]])
            f = [0]*(len(d)+1)+[1]*m+[-1, a, 0]
            blocks.append((D, f))

    # Variables p, v and a nonnegative multiplier vector per feasible block.
    width = m+1+sum(len(f) for D, f in blocks)
    E = lil_matrix((1+(m+2)*len(blocks), width))
    B = lil_matrix((len(blocks), width))
    E[0, :m] = 1
    rhs = [1]
    start = m+1
    for i, (D, f) in enumerate(blocks):
        a, b = 1+i*(m+2), start+len(f)
        E[a:a+m, :m] = Id
        E[a:a+m+2, start:b] = D.T
        rhs += [0]*(m+1)+[1]
        B[i, m], B[i, start:b] = 1, -np.array(f)
        start = b
    obj = np.zeros(width)
    obj[m] = -1
    fit = lp(obj, B.tocsr(), np.zeros(len(blocks)), E.tocsr(), rhs,
             bounds=[(0, None)]*m+[free]+[(0, None)]*(width-m-1))
    return fit.x[m], fit.x[:m]


def box(lo, hi):
    rows = []
    for j, (x, y) in enumerate(zip(lo, hi, strict=True)):
        e = [int(i == j) for i in range(len(lo))]
        rows.extend([(e, y), ([-v for v in e], -x)])
    return rows


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def intersection(equations):
    """Rational Gauss-Jordan elimination. Return None for singular systems."""
    n = len(equations)
    T = [list(map(Q, row))+[Q(rhs)] for row, rhs in equations]
    for j in range(n):
        k = next((i for i in range(j, n) if T[i][j]), None)
        if k is None:
            return None
        T[j], T[k] = T[k], T[j]
        T[j] = [x/T[j][j] for x in T[j]]
        for i in range(n):
            if i != j and T[i][j]:
                T[i] = [x-T[i][j]*y for x, y in zip(T[i], T[j])]
    return tuple(row[-1] for row in T)


def regions(P):
    """Vertices in the original score coordinates before normalization."""
    m = len(P[0][0])
    for k in range(m):
        H = P+[([int(i == k)-int(i == j) for i in range(m)], 0)
               for j in range(m) if j != k]
        vertices = set()
        for rows in combinations(H, m):
            x = intersection(rows)
            if x and all(dot(a, x) <= b for a, b in H):
                assert min(x) == x[k] > 0
                vertices.add(tuple(t/x[k] for t in x))
        if vertices:
            yield sorted(vertices)


def tables(P, R):
    """Cut every product of normalized regions along each same-model tie."""
    for U, V in product(regions(P), regions(R)):
        yield from product(U, V)
        for fixed, varying in [(U, V), (V, U)]:
            for a in fixed:
                for b, c in combinations(varying, 2):
                    for x, y, z in zip(a, b, c):
                        if min(y, z) < x < max(y, z):
                            w = (x-y)/(z-y)
                            yield a, tuple(u+w*(v-u) for u, v in zip(b, c))


def exact_two(P, R):
    """Evaluate the realized comparator on whole tables, then solve exactly."""
    G = set()
    for a, b in tables(P, R):
        cmp = min(map(max, zip(a, b)))
        for row in (a, b):
            G.add(tuple(cmp-u for u in row))
    # A smaller row gives a tighter constraint for every lottery.
    keep = []
    for row in sorted(G):
        if not any(all(x <= y for x, y in zip(other, row)) for other in keep):
            keep.append(row)
    m = len(keep[0])
    rows = [(list(g)+[-1], 0) for g in keep]
    rows += [([int(i == k) for i in range(m+1)], 0) for k in range(m)]
    candidates = []
    for active in combinations(rows, m):
        x = intersection([([1]*m+[0], 1), *active])
        if x and all(dot(a, x) >= 0 for a, _ in rows):
            candidates.append(x[-1])
    return max(candidates), keep


def examples():
    first = box([1, 2, 3], [1, 2, 3])
    second = box([6, 4, Q(3, 2)], [8, Q(16, 3), 2])
    segment = second+[([2, -3, 0], 0), ([-2, 3, 0], 0),
                      ([1, 0, -4], 0), ([-1, 0, 4], 0)]
    yield "segment", first, segment, Q(7, 15)
    yield "box", first, second, Q(-5, 46)
    yield "one_score", first, box([6, 4, Q(3, 2)], [6, 4, Q(5, 2)]), Q(0)
    tie = box([2, 2, 2], [2, 2, 2])
    yield "all_tied", tie, tie, Q(0)

    rand = Random(290117)
    for number in range(36):
        pair = []
        for _ in range(2):
            lo = [rand.randrange(1, 7) for _ in range(3)]
            hi = [x+rand.randrange(1, 5) for x in lo]
            P = box(lo, hi)
            for vec in ([1, 1, 1], [1, -2, 1]):
                mid = Q(dot(vec, lo)+dot(vec, hi), 2)
                P.append((vec, mid))
                if number % 3 == 0:
                    P.append(([-v for v in vec], -mid))
            pair.append(P)
        yield f"joint_{number:02}", *pair, None


def measured():
    records = list(DictReader(Path("results/panel.csv").read_text().splitlines()))
    target = json.loads(Path("results/uncertain.json").read_text())
    systems = sorted({r["system"] for r in records})
    models = sorted({r["model"] for r in records})
    assert len(records) == len(systems)*len(models) == 50
    for regime, cases in target.items():
        scores = {(r["system"], r["model"]): int(r[regime]) for r in records}
        rel, ab = ((460854, 12622) if regime == "simulated_training" else (148164, 1620))
        widths = {"nominal": (0, 0), "rounding": (0, Q(1, 2)),
                  "1 percent": (Q(1, 100), 0), "1.5 percent": (Q(3, 200), 0)}
        for i, edge in enumerate(["lower", "upper"]):
            widths["relative "+edge] = (Q(rel+i, 10**7), 0)
            widths["absolute "+edge] = (0, Q(ab+i, 1000))
        for name, (frac, shift) in widths.items():
            inputs = []
            for s in systems:
                x = [scores[s, model] for model in models]
                inputs.append(box([u*(1-frac)-shift for u in x],
                                  [u*(1+frac)+shift for u in x]))
            val, _ = solve_product(inputs)
            expected = Q(cases[name]["gain"])
            assert abs(val-float(expected)) < 1e-9 and val*float(expected) > 0
            print(regime, name, "matches", f"{100*float(expected):.9f}", "pp")


if __name__ == "__main__":
    count = 0
    for name, P, R, expected in examples():
        truth, payoffs = exact_two(P, R)
        if expected is not None:
            assert truth == expected
        value, p = solve_product([P, R])
        assert abs(value-float(truth)) < 1e-9
        assert abs(min(dot(p, g) for g in payoffs)-float(truth)) < 1e-9
        print(name, "exact", truth, "joint LP value and policy pass")
        count += 1
    print(count, "two-system tests within 1e-9")
    measured()
    print("16 panel tests within 1e-9 and all signs agree")
