#!/usr/bin/env python3
"""SAT (CaDiCaL via PySAT) version of the relaxed consecutive-moduli template of template_free.py.

Moduli exactly [M, U]; each class has 2 or 3 points; every point of [1, n] covered once.  (The number of triples is
then forced by the point count.)  Exactly-one constraints use the sequential-counter encoding.  A SAT answer is
re-checked with least_length.check and written to certs/; UNSAT says only that this restricted template has no
solution, not that no cover of length n exists.
Usage: template_sat.py n M U [SOLVER]
"""
import json, sys, time
from pathlib import Path
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
from least_length import check
HERE = Path(__file__).resolve().parent


def build(n, M, U):
    pool = IDPool()
    y = {}
    for m in range(M, U + 1):
        for a in range(1, m + 1):
            if len(range(a, n + 1, m)) in (2, 3):
                y[a, m] = pool.id((a, m))
    clauses = []
    groups = [[y[a, m] for a in range(1, m + 1) if (a, m) in y] for m in range(M, U + 1)]
    groups += [[v for (a, m), v in y.items() if a <= x and (x - a) % m == 0] for x in range(1, n + 1)]
    for g in groups:
        if not g:
            return None, y
        clauses += CardEnc.equals(lits=g, bound=1, vpool=pool, encoding=EncType.seqcounter).clauses
    return clauses, y


if __name__ == "__main__":
    n, M, U = map(int, sys.argv[1:4])
    name = sys.argv[4] if len(sys.argv) > 4 else "cadical195"
    t0 = time.time()
    cl, y = build(n, M, U)
    if cl is None:
        res = None
    else:
        with Solver(name=name, bootstrap_with=cl) as s:
            res = s.solve()
            model = set(l for l in s.get_model() if l > 0) if res else set()
    out = {"n": n, "M": M, "U": U, "solver": name, "result": {True: "SAT", False: "UNSAT", None: "TRIVIAL_UNSAT"}[res],
           "secs": round(time.time() - t0, 1)}
    if res:
        sol = [c for c, v in y.items() if v in model]
        check(n, sol, M)
        (HERE / "certs").mkdir(exist_ok=True)
        (HERE / "certs" / f"M{M:03d}_n{n}.json").write_text(json.dumps(
            {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
    print(json.dumps(out), flush=True)
