"""Uniform advantage over the best fixed choice on the same perturbed panel."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json
import sys

if not __debug__:
    raise SystemExit("Enable assertions")


def panel(path, regime):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == "22c12e235d7335668787055757e287cf5137e3021c0220e0c8721c7a3fbc5811"
    data = json.loads(raw, parse_float=F)["records"]
    rows = [r for r in data if r["paradigm"] == regime and r["model"] != "DMD"]
    systems = sorted({r["dataset"] for r in rows})
    models = sorted({r["model"] for r in rows})
    scores = {(r["dataset"], r["model"]): r["rmse"] for r in rows}
    assert len(scores) == len(rows) == len(systems)*len(models) == 50
    A = [[scores[d, m] for m in models] for d in systems]
    assert all(v > 0 and (10000*v).denominator == 1 for row in A for v in row)
    return systems, models, A


def bounds(A, radius, relative):
    def endpoint(v, sign):
        return v + sign * radius * (v if relative else 1)
    L, U = [[[endpoint(v, sign) for v in row] for row in A] for sign in (-1, 1)]
    assert min(map(min, L)) > 0 and radius >= 0
    return L, U


def game(L, U):
    # Each row is a fixed model's worst ratio minus all ratios on one system.
    n, m = len(L), len(L[0])
    rows = {}
    for j in range(m):
        outside = [max(F(1), L[s][j]/min(U[s][i] for i in range(m) if i != j))
                   for s in range(n)]
        for t in range(n):
            a = max([F(1)] + outside[:t] + outside[t+1:])
            cap = min(U[t])
            for k in range(m):
                if L[t][k] > cap:
                    continue
                for b in sorted({L[t][k], cap, L[t][j]/a, U[t][j]/a}):
                    if not L[t][k] <= b <= cap:
                        continue
                    x = U[t][:]
                    x[j] = min(U[t][j], max(L[t][j], a*b))
                    x[k] = b
                    assert min(x) == b
                    c = max(a, x[j]/b)
                    row = tuple(c-v/b for v in x)
                    rows.setdefault(row, (j, t, k, b))
    return list(rows), list(rows.values())


def equilibrate(A):
    # Solve Ax = v1 together with sum(x)=1 by rational elimination.
    n = len(A)
    mat = [[*row, F(-1), F(0)] for row in A] + [[F(1)]*n + [F(0), F(1)]]
    for col in range(n+1):
        i = next(i for i in range(col, n+1) if mat[i][col])
        mat[col], mat[i] = mat[i], mat[col]
        mat[col] = [x/mat[col][col] for x in mat[col]]
        for i in range(n+1):
            if i != col:
                mat[i] = [x - mat[i][col]*y for x, y in zip(mat[i], mat[col])]
    return [row[-1] for row in mat]


def solve(A, support=None):
    m = len(A[0])
    if support is None:
        # Discovery only. The inequalities below certify optimality.
        from scipy.optimize import linprog
        fit = linprog([0]*m+[-1], [[-float(v) for v in row]+[1] for row in A],
                      [0]*len(A), [[1]*m+[0]], [1], bounds=[(0, None)]*m+[(None, None)],
                      options=dict(primal_feasibility_tolerance=1e-10,
                                   dual_feasibility_tolerance=1e-10))
        assert fit.success
        I = [i for i, x in enumerate(fit.ineqlin.marginals) if x < -1e-9]
        J = [j for j, x in enumerate(fit.x[:m]) if x > 1e-9]
    else:
        I, J = support
    assert len(I) == len(J)
    M = [[A[i][j] for j in J] for i in I]
    *p, v = equilibrate(M)
    *q, w = equilibrate(list(zip(*M)))
    assert v == w and min(p+q) >= 0 and sum(p) == sum(q) == 1
    assert min(sum(row[j]*x for j, x in zip(J, p)) for row in A) == v
    assert max(sum(A[i][j]*x for i, x in zip(I, q)) for j in range(m)) == v
    return dict(zip(J, p)), dict(zip(I, q)), v


def corners(L, U):
    # Allow only interval endpoints. Set every free coordinate high.
    n, m = len(L), len(L[0])
    rows = {}
    for j in range(m):
        worst = []
        for l, u in zip(L, U):
            x = u[:]
            x[j] = l[j]
            worst.append(x[j] / min(x))
        for t in range(n):
            a = max([F(1)] + worst[:t] + worst[t+1:])
            for k in range(m):
                for left in [L, U]:
                    for right in [L, U]:
                        x = U[t][:]
                        x[j], x[k] = left[t][j], right[t][k]
                        b = min(x)
                        c = max(a, x[j]/b)
                        rows.setdefault(tuple(c-v/b for v in x), (j, t, k, b))
    return list(rows), list(rows.values())


REGIMES = ("simulated_training", "real_finetuning")


def experiments(regime):
    yield "nominal", F(0), True, game
    yield "rounding", F(1, 20000), False, game
    yield "1 percent", F(1, 100), True, game
    yield "1.5 percent", F(3, 200), True, game
    if regime == "real_finetuning":
        yield "1.5 percent corners", F(3, 200), True, corners
    for relative, cut in [(True, 460854 if regime == REGIMES[0] else 148164),
                          (False, 12622 if regime == REGIMES[0] else 1620)]:
        for i in (cut, cut+1):
            kind = "relative" if relative else "absolute"
            yield kind + (" lower" if i == cut else " upper"), F(i, 10**7), relative, game


def main():
    certificates = {}
    discover = sys.argv[2] == "--search"
    saved = {} if discover else json.loads(Path(sys.argv[2]).read_text())
    for regime in REGIMES:
        D, M, A = panel(sys.argv[1], regime)
        cert = certificates[regime] = {}
        for key, r, rel, method in experiments(regime):
            B, labels = method(*bounds(A, r, rel))
            basis = None if discover else saved[regime][key]["basis"]
            p, q, v = solve(B, basis)
            if key.endswith("lower"):
                assert v > 0
            if key.endswith("upper"):
                assert v < 0
            if key == "nominal":
                nominal = p
            frozen = min(sum(row[j]*x for j, x in nominal.items()) for row in B)
            cert[key] = {
                "radius": str(r), "relative": rel, "rows": len(B),
                "basis": [list(q), list(p)], "gain": str(v),
                "policy": {M[j]: str(x) for j, x in p.items()},
                "dual": [[str(x), M[j], D[t], M[k], str(b)]
                         for i, x in q.items() for j, t, k, b in [labels[i]]],
            }
            if not discover:
                assert saved[regime][key] == cert[key]
                print(regime, key, f"{float(r):.7f}", len(B),
                      "optimal_pp %.9f frozen_pp %.9f" % (100*v, 100*frozen))
    if discover:
        print(json.dumps(certificates, indent=2))


if __name__ == "__main__":
    main()
