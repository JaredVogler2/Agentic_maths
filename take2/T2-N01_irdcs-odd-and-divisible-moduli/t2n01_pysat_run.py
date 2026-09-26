#!/usr/bin/env python3
"""Run one python-sat solver on a DIMACS file in THIS process (always call it under the shell's `timeout`, because
some python-sat back-ends ignore interrupts).  Usage: t2n01_pysat_run.py SOLVER CNF OUT
Writes 'SAT' + model line, or 'UNSAT', to OUT.  SOLVER: any python-sat name (cadical153, cadical195, glucose4,
maplechrono, maplecm, lingeling, minisat22, ...)."""
import sys
from pysat.formula import CNF
from pysat.solvers import Solver

name, cnf, out = sys.argv[1], sys.argv[2], sys.argv[3]
f = CNF(from_file=cnf)
with Solver(name=name, bootstrap_with=f.clauses) as s:
    r = s.solve()
    with open(out, "w") as g:
        if r:
            g.write("SAT\n" + " ".join(str(l) for l in s.get_model() if l > 0) + "\n")
        else:
            g.write("UNSAT\n")
