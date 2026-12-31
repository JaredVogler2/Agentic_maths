"""Parametric LP: sweep a common relative residual cap against allowed calibration drift."""

import csv, datetime, json
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
import sympy as sp
from scipy.optimize import linprog
from scipy.linalg import qr


def read():
    with open("data/days.csv") as f:
        raw = {r["day"]: r for r in csv.DictReader(f) if r["status"] == "paired"}
    with open("data/field_check.csv") as f:
        a = {r[0]: list(map(F, r[1:])) for r in list(csv.reader(f))[1:]}
    assert raw.keys() == a.keys() and len(a) == 20
    for k, (g, *row) in a.items():
        assert abs(g - F(raw[k]["gauge"])) < F("1e-8") and abs(
            sum(row) - F(raw[k]["depth0.5"])
        ) < F("1e-8")
    return a


def model(panel, calendar=True):
    A = []
    B = []
    L = []
    names = []
    n = 3 * len(panel) + 1

    def add(co, r, t, label):
        A.append([F(co.get(i, 0)) for i in range(n)])
        B.append(F(r))
        L.append(F(t))
        names.append(label)

    last = None
    for i, (day, (g, *row)) in enumerate(panel.items()):
        date = datetime.date.fromisoformat(day)
        for s in (-1, 1):
            add(
                {3 * i + j: s * u / g for j, u in enumerate(row)},
                s,
                1,
                day + (" high" if s > 0 else " low"),
            )
            for j in range(3):
                h = 3 * i + j
                add({h: s}, F(4 if s > 0 else -2, 3), 0, day + " box")
                if i:
                    add(
                        {
                            h: s,
                            h - 3: -s,
                            n - 1: -(date - last).days if calendar else -1,
                        },
                        0,
                        0,
                        day + " drift",
                    )
        last = date
    add({n - 1: -1}, 0, 0, "nonnegative")
    return A, B, L, names


def frontier(panel, calendar=True, single=None):
    A, B, L, names = model(panel, calendar)
    n = len(A[0])
    M = np.array(A, float)
    c = np.eye(n)[-1]

    @lru_cache(None)
    def oracle(t):
        rhs = [u + v * t for u, v in zip(B, L)]
        ans = linprog(
            c,
            M,
            np.array(rhs, float),
            bounds=(None, None),
            method="highs-ds",
            options={
                "primal_feasibility_tolerance": 1e-9,
                "dual_feasibility_tolerance": 1e-9,
            },
        )
        assert ans.success
        active = np.where(ans.slack < 1e-8)[0]
        for scale in (100, 10000, 1):
            order = qr(
                (M[active] * (1 + scale * abs(ans.ineqlin.marginals[active, None]))).T,
                pivoting=True,
                mode="economic",
            )[2][:n]
            ids = [int(i) for i in active[order]]
            try:
                inv = sp.Matrix([A[i] for i in ids]).inv()
            except ValueError:
                continue
            dual = [F(u) for u in inv[-1, :]]
            if max(dual) > 0:
                continue
            x = [F(u) for u in inv * sp.Matrix([rhs[i] for i in ids])]
            if any(
                sum(u * v for u, v in zip(row, x) if u) > b for row, b in zip(A, rhs)
            ):
                continue
            slope = sum(u * L[i] for u, i in zip(dual, ids))
            return x[-1], slope, x, {i: z for i, z in zip(ids, dual) if z}
        raise ArithmeticError(str(t))

    if single is not None:
        value, slope, x, d = oracle(single)
        return dict(
            t=str(single),
            x=list(map(str, x)),
            dual={str(i): str(u) for i, u in d.items()},
        )

    def split(lo, hi):
        f, p, *_ = oracle(lo)
        g, q, *_ = oracle(hi)
        if f + p * (hi - lo) == g or g - q * (hi - lo) == f:
            return [lo]
        assert p < q
        mid = (g - f + p * lo - q * hi) / (p - q)
        assert lo < mid < hi
        if oracle(mid)[0] == f + p * (mid - lo):
            return [lo, mid]
        return split(lo, mid) + split(mid, hi)

    end = F(1, 4)
    # start at smallest tolerance at which every day is individually possible
    start = max(
        [F(0)]
        + [
            max(1 - F(4, 3) * sum(row) / g, F(2, 3) * sum(row) / g - 1)
            for g, *row in panel.values()
        ]
    )
    knots = split(start, end) + [end]
    knots = sorted(knots + [(u + v) / 2 for u, v in zip(knots, knots[1:])])
    cert = []
    for t in knots:
        value, slope, x, d = oracle(t)
        cert.append(
            dict(
                t=str(t),
                x=list(map(str, x)),
                dual={str(i): str(u) for i, u in d.items()},
            )
        )
        print(
            "%.9f %.9f" % (float(t), float(value)),
            ",".join(names[i] for i in d if L[i]),
        )
    return cert


if __name__ == "__main__":
    a = read()
    for kind in ["days", "events"]:
        print(kind)
        data = frontier(a, kind == "days")
        with open("evidence/" + kind + ".json", "w") as f:
            json.dump(data, f, indent=1)
    dates = "20240710 20240715 20240716 20240804 20240813 20240818".split()
    points = {
        omit: frontier({k: v for k, v in a.items() if k != omit}, single=F("0.157"))
        for omit in ["all"] + dates
    }
    with open("evidence/deletions.json", "w") as f:
        json.dump(points, f, indent=1)
