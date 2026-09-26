#!/usr/bin/env python3
"""T2-N01 (session 3): checks of the two E1 encoders (t2n01_multi.build as used by the E1 sweep, and the independent
t2n01_e1_indep_cnf.encode).  A DRAT proof certifies UNSAT of a CNF; these checks address whether the CNF says what
it should.

(A) completeness on known objects: every known odd IRDCS (certs/emanuel, certs/odd, certs/odd_ext, ...) is a model of
    the UNFORCED odd CNF of its length, for both encoders.  multi: the class variables are fixed by assumptions and a
    SAT solver (python-sat Minisat22) must find values for the auxiliary sequential-counter variables, and the full
    assignment is re-evaluated clause by clause; indep: no auxiliary variables, every clause is evaluated directly.
(B) forced-class pruning: every repository IRDCS (results/P05/base/P, all moduli allowed, minimum modulus >= 3) that
    contains a class (r, 3) is a model of build(n, [], seed 0, force=[(r, 3)]) (the E1 encoder with the family
    predicate switched off), and is NOT a model when a different residue r' is forced (mutation test).
(C) mutation tests: for every known odd cover, dropping one class, or moving one class to another residue, gives an
    assignment that is NOT a model of either encoder.
(D) solver runs: cadical on the unforced odd CNF (encoder multi, seed 0) at given lengths; every model is decoded and
    checked with t2n01_check.check (family odd) and verifiers/p05_verify.py; decoded covers are written to
    certs/odd_enccheck/.

    python3 t2n01_e1_encoding_check.py --solve 101 106 --solve-time 120
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import random
import subprocess
import sys
import time

from pysat.solvers import Minisat22

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402
import t2n01_e1_indep_cnf as indep  # noqa: E402
from t2n01_multi import build, run_cadical, budget_add, LEDGER  # noqa: E402


def multi_is_model(enc, var, classes):
    """fix every class variable (true iff the class is in `classes`), let Minisat complete the auxiliaries,
    then evaluate every clause on the completed assignment"""
    cl = {tuple(c) for c in classes}
    if not cl <= set(var):
        return False, "some class is not a variable of the encoding"
    assum = [v if k in cl else -v for k, v in var.items()]
    with Minisat22(bootstrap_with=enc.clauses) as s:
        if not s.solve(assumptions=assum):
            return False, "no completion of the auxiliary variables"
        model = set(l for l in s.get_model() if l > 0)
    for c in enc.clauses:
        if not any((l > 0 and l in model) or (l < 0 and -l not in model) for l in c):
            return False, f"clause {c} violated by the completed assignment"
    return True, "model"


def indep_is_model(clauses, var, classes):
    cl = {tuple(c) for c in classes}
    if not cl <= set(var):
        return False, "some class is not a variable of the encoding"
    true = {var[k] for k in cl}
    for c in clauses:
        if not any((l > 0 and l in true) or (l < 0 and -l not in true) for l in c):
            return False, f"clause {c} violated"
    return True, "model"


def known_odd():
    out = []
    for sub in ("emanuel", "odd", "odd_ext", "odd_new", "odd_enccheck"):
        for f in sorted(glob.glob(os.path.join(HERE, "certs", sub, "*.json"))):
            d = json.load(open(f))
            out.append((f, d["n"], [tuple(c) for c in d["classes"]]))
    return out


def p05_verify(path):
    pr = subprocess.run([sys.executable, os.path.join(REPO, "verifiers", "p05_verify.py"), "--min-modulus", "3", path],
                        capture_output=True, text=True, timeout=120)
    return pr.returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--solve", type=int, nargs="*", default=[])
    ap.add_argument("--solve-time", type=float, default=120)
    ap.add_argument("--solve-seeds", type=int, nargs="*", default=[0])
    ap.add_argument("--skip-abc", action="store_true")
    args = ap.parse_args(argv)
    rng = random.Random(2026)
    report = {}
    if not args.skip_abc:
        # (A) + (C)
        ok_m = ok_i = mut_m = mut_i = 0
        files = known_odd()
        cache = {}
        for f, n, classes in files:
            if n not in cache:
                enc, var, err = build(n, ["odd"], 0)
                clauses, ivar = indep.encode(n, 0, 3)
                cache[n] = (enc, var, clauses, ivar)
            enc, var, clauses, ivar = cache[n]
            a, why_a = multi_is_model(enc, var, classes)
            b, why_b = indep_is_model(clauses, ivar, classes)
            assert a and b, (f, why_a, why_b)
            ok_m += a
            ok_i += b
            # (C) mutations: drop one class / move one class to another residue
            for _ in range(2):
                i = rng.randrange(len(classes))
                dropped = classes[:i] + classes[i + 1:]
                am, _ = multi_is_model(enc, var, dropped)
                bm, _ = indep_is_model(clauses, ivar, dropped)
                a0, m0 = classes[i]
                choices = [a1 for a1 in range(1, min(m0, n - m0) + 1) if a1 != a0]
                if choices:
                    moved = dropped + [(rng.choice(choices), m0)]
                    am2, _ = multi_is_model(enc, var, moved)
                    bm2, _ = indep_is_model(clauses, ivar, moved)
                else:
                    am2 = bm2 = False
                assert not (am or bm or am2 or bm2), (f, i)
                mut_m += 2
                mut_i += 2
        report["A_known_odd_covers_are_models"] = {"files": len(files), "multi": ok_m, "indep": ok_i,
                                                   "lengths": sorted({n for _, n, _ in files})}
        report["C_mutants_rejected"] = {"multi": mut_m, "indep": mut_i}
        # (B) forced-class pruning with the family predicate off
        nb = nmut = 0
        for f in sorted(glob.glob(os.path.join(REPO, "results", "P05", "base", "P", "*.json"))):
            d = json.load(open(f))
            n, classes = d["n"], [tuple(c) for c in d["classes"]]
            ok, msg = check(n, classes, [])
            assert ok, (f, msg)
            r3 = [a for a, m in classes if m == 3]
            if not r3:
                continue
            r = r3[0]
            enc, var, err = build(n, [], 0, force=[(r, 3)])
            assert enc is not None, (f, err)
            a, why = multi_is_model(enc, var, classes)
            assert a, (f, why)
            nb += 1
            for r2 in range(1, 4):
                if r2 == r:
                    continue
                enc2, var2, err2 = build(n, [], 0, force=[(r2, 3)])
                if enc2 is None:
                    nmut += 1
                    continue
                a2, _ = multi_is_model(enc2, var2, classes)
                assert not a2, (f, r2)
                nmut += 1
        report["B_forced_class_pruning"] = {"repository_covers_with_modulus_3": nb, "models_with_true_residue": nb,
                                            "rejected_with_other_residue": nmut}
        print(json.dumps(report), flush=True)
    # (D) solver runs on the unforced odd CNF (encoder multi, seed = CNF permutation seed)
    for n in args.solve:
        for seed in args.solve_seeds:
            enc, var, err = build(n, ["odd"], seed)
            st, lits, dt = run_cadical(enc, args.solve_time, seed, ["--sat"])
            budget_add(f"E1 encoding check: unforced odd CNF n={n} seed={seed} {st}", dt)
            rec = {"n": n, "seed": seed, "status": st, "time": round(dt, 2), "nvars": enc.nv,
                   "nclauses": len(enc.clauses)}
            if st == "SAT":
                classes = sorted([list(k) for k, v in var.items() if v in lits], key=lambda c: (c[1], c[0]))
                ok, msg = check(n, classes, ["odd"])
                rec["t2n01_check"] = msg
                known = {frozenset(map(tuple, c)) for _, nn, c in known_odd() if nn == n}
                rec["equal_to_a_stored_cover"] = frozenset(map(tuple, classes)) in known
                p = os.path.join(HERE, "certs", "odd_enccheck", f"n{n:04d}_seed{seed}.json")
                os.makedirs(os.path.dirname(p), exist_ok=True)
                json.dump({"n": n, "classes": classes, "family": ["odd"],
                           "found_by": "t2n01_e1_encoding_check.py: cadical 1.7.3 --sat on the UNFORCED odd CNF of "
                                       "t2n01_multi.build (the E1-sweep encoder), seed " + str(seed),
                           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(p, "w"))
                rec["p05_verify_exit"] = p05_verify(p)
                rec["file"] = os.path.relpath(p, HERE)
            with open(LEDGER, "a") as f:
                f.write(json.dumps({**rec, "families": ["odd"], "method": "E1 encoding check (unforced odd CNF, "
                                    "t2n01_multi.build seed-permuted, cadical --sat)",
                                    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
            print(json.dumps(rec), flush=True)
            if st == "SAT":
                break


if __name__ == "__main__":
    main()
