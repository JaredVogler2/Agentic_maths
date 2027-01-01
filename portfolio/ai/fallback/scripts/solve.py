"""Optional certificate generator. replay.py independently checks its rational output."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from model import banking_cases, cases, counts, digest, dot, law, load
from frontier import distance_problem

if not __debug__:
    raise RuntimeError("Run without -O.")


def sparse(values):
    parts = [F(float(z)).limit_denominator(10**6) for z in values]
    return {str(j): str(x) for j, x in enumerate(parts) if x}


def lp(A, b, objective):
    sol = linprog(np.asarray(objective, dtype=float), A_eq=np.asarray(A, dtype=float),
                  b_eq=np.asarray(b, dtype=float), bounds=(0, None), method="highs")
    assert sol.success, sol.message
    return {"primal": sparse(sol.x), "dual": sparse(sol.eqlin.marginals)}


def optimize(A, b, D, W, sign):
    # Dinkelbach iteration. Rational recomputation prevents dependence on a stopping tolerance.
    q = F(0)
    for _ in range(100):
        c = [sign * (w - q*d) for w, d in zip(W, D)]
        cert = lp(A, b, c)
        x = [F(cert["primal"].get(str(j), "0")) for j in range(len(c))]
        if dot(x, c) == 0:
            return {"recovery": str(q), **cert}
        q = F(dot(W, x), dot(D, x))
    raise ArithmeticError("Dinkelbach iteration failed")


def trace(W, side):
    # Two neighboring knots suffice once a shared feasible dual line supports both.
    points = {}

    def add(g):
        A, b, c = distance_problem(W, side, g)
        cert = lp(A, b, c)
        dual = [F(cert["dual"].get(str(j), 0)) for j in range(len(b))]
        points[g] = (dot(dual, b), dual[-1], cert)

    def refine(x, y):
        v, a, _ = points[x]
        w, b, _ = points[y]
        if v + a*(y-x) == w or w - b*(y-x) == v:
            return
        assert a < b
        z = (v - a*x - w + b*y)/(b-a)
        assert x < z < y
        add(z)
        refine(x, z)
        refine(z, y)

    add(F(0))
    add(F(5))
    refine(F(0), F(5))
    return {str(k): points[k][2] for k in sorted(points)}


def build():
    groups = load()
    result = {"panel_sha256": digest(), "bounds": {}}
    historical = [(n, *counts(r, k), k, len(r[0][0])) for n, r, k in cases(groups)]
    modern = [(n, D, W, k, 4) for n, D, W, k in banking_cases()]
    for name, D, W, k, m in historical + modern:
        for regime in "UBP":
            A, b = law(m, k, regime)
            result["bounds"][name + "_" + regime] = [
                optimize(A, b, D, W, s) for s in (1, -1)]
    result["distance"] = {str(s): trace(counts(groups["retail"], 2)[1], s)
                          for s in [1, -1]}
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="a new filename to use with replay.py --cert")
    options = p.parse_args()
    bundle = build()
    with options.output.open("x", encoding="ascii") as stream:
        json.dump(bundle, stream, indent=1)
        stream.write("\n")
    print("Generated", len(bundle["bounds"])*2, "ratio certificates.",
          sum(map(len, bundle["distance"].values())), "distance certificates.")
