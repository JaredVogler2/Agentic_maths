from fractions import Fraction as F
import sympy as s

p = s.Symbol("p")
for family in "AB":
    a, b, h, k = (
        (16, 16, 9 + 8 * p, 9)
        if family == "A"
        else (8, 16, s.Rational(509, 96) + 56 * p / 15, 8)
    )

    def run(P, H, exact):
        v = {(0, 0): F(0)}
        g = {}
        for n in range(1, 4):
            for x in range(n + 1):
                y = n - x
                w = v.get((x - 1, y), 0)
                z = v.get((x, y - 1), 0)
                u = P * v.get((x - 1, y + 1), 0) + (1 - P) * w
                if x * y:
                    g[x, y] = u - z
                    choice = (
                        min(u, z)
                        if exact
                        else (u if family == "A" and (x, y) == (1, 1) else z)
                    )
                else:
                    choice = u if x else z
                v[x, y] = (x * H + y * k + a * x * w + b * y * z + 8 * choice) / F(
                    8 + a * x + b * y
                )
        return g

    formulas = (
        {(1, 1): -p / 120, (1, 2): 37 * p / 4200, (2, 1): p * (97 * p + 150) / 21000}
        if family == "A"
        else {(1, 1): s.Rational(1, 512), (1, 2): (2560 * p - 3059) / 215040}
    )
    g = run(p, h, False)
    for i, u in formulas.items():
        assert s.simplify(g[i] - u) == 0
    for j in range(501):
        q = F(j, 500)
        g = run(q, F(h.subs(p, q)), True)
        for i, u in formulas.items():
            assert g[i] == F(u.subs(p, q))
    L = F(1, 5000)
    bound = 6 * (17 if family == "A" else 10) * 4 * L / (a * (a - L))
    assert bound < (F(1, 140) if family == "A" else F(1, 512))
    print(family, formulas, 501, "grid values, bound coefficient", bound)
