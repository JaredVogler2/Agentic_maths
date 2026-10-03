#!/usr/bin/env python3
"""SAT search for First-Fit walls on interval graphs (PS-L042, A1).

Question: does there exist an interval graph with clique number <= w on which
First-Fit can be forced to use colour k?  Equivalent (see deep_dive.md, Lemma
chain L1-L4) to the existence of a 0/1 matrix x[p][c], p in [P], c in [k], with
P <= 2^(k-1), such that
  (a) every column has at most w ones                    (clique bound, Helly)
  (b) some x[p][k] = 1                                     (colour k used)
  (c) for every c, every maximal run of consecutive ones in row c, and every
      j < c, the run contains a column p with x[p][j] = 1  (FF support)
Optional WLOG constraints (completeness argued in deep_dive.md):
  (d) nonempty columns form a prefix;
  (e) consecutive nonempty columns are incomparable as sets (maximal cliques).
Single-threaded CaDiCaL via pysat. Optionally writes DIMACS + DRAT proof.

usage: wallsat.py w k P [--no-wlog] [--dimacs F] [--proof F] [--out F]
"""
import sys, json, time, argparse
from pysat.formula import CNF, IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def build(w, k, P, wlog=True):
    pool = IDPool()
    X = lambda p, c: pool.id(('x', p, c))
    cnf = CNF()
    # (a) column sums
    for p in range(P):
        enc = CardEnc.atmost([X(p, c) for c in range(1, k + 1)], bound=w,
                             vpool=pool, encoding=EncType.seqcounter)
        cnf.extend(enc.clauses)
    # (b)
    cnf.append([X(p, k) for p in range(P)])
    # (c) L[p][c][j]: x[p][c] and some column in current run of c, at or left of p, has j
    for c in range(2, k + 1):
        for j in range(1, c):
            L = lambda p: pool.id(('L', p, c, j))
            for p in range(P):
                cnf.append([-L(p), X(p, c)])
                if p == 0:
                    cnf.append([-L(p), X(p, j)])
                else:
                    cnf.append([-L(p), X(p, j), L(p - 1)])
                # end of run at p => L(p)
                if p == P - 1:
                    cnf.append([-X(p, c), L(p)])
                else:
                    cnf.append([-X(p, c), X(p + 1, c), L(p)])
    if wlog:
        E = lambda p: pool.id(('E', p))  # column p nonempty
        for p in range(P):
            cnf.append([-E(p)] + [X(p, c) for c in range(1, k + 1)])
            for c in range(1, k + 1):
                cnf.append([E(p), -X(p, c)])
        for p in range(P - 1):
            cnf.append([E(p), -E(p + 1)])  # nonempty prefix
            # if both nonempty: exists c in p not in p+1, and exists c in p+1 not in p
            A = [pool.id(('A', p, c)) for c in range(1, k + 1)]
            B = [pool.id(('B', p, c)) for c in range(1, k + 1)]
            for i, c in enumerate(range(1, k + 1)):
                cnf.append([-A[i], X(p, c)]); cnf.append([-A[i], -X(p + 1, c)])
                cnf.append([-B[i], -X(p, c)]); cnf.append([-B[i], X(p + 1, c)])
            cnf.append([-E(p + 1)] + A)
            cnf.append([-E(p + 1)] + B)
    return cnf, pool, X


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('w', type=int); ap.add_argument('k', type=int); ap.add_argument('P', type=int)
    ap.add_argument('--no-wlog', action='store_true')
    ap.add_argument('--dimacs'); ap.add_argument('--out'); ap.add_argument('--solver', default='cadical153')
    a = ap.parse_args()
    cnf, pool, X = build(a.w, a.k, a.P, wlog=not a.no_wlog)
    if a.dimacs:
        cnf.to_file(a.dimacs)
    print(f"w={a.w} k={a.k} P={a.P} wlog={not a.no_wlog} vars={cnf.nv} clauses={len(cnf.clauses)}", flush=True)
    t = time.time()
    with Solver(name=a.solver, bootstrap_with=cnf.clauses) as s:
        res = s.solve()
        dt = time.time() - t
        print(f"result={'SAT' if res else 'UNSAT'} time={dt:.2f}s", flush=True)
        if res:
            m = set(l for l in s.get_model() if l > 0)
            M = [[1 if X(p, c) in m else 0 for p in range(a.P)] for c in range(1, a.k + 1)]
            cols = [p for p in range(a.P) if any(M[c][p] for c in range(a.k))]
            M = [[row[p] for p in cols] for row in M]
            for c in range(a.k, 0, -1):
                print(f"{c:2d} " + ''.join('#' if v else '.' for v in M[c - 1]))
            if a.out:
                json.dump({'w': a.w, 'k': a.k, 'matrix_rows_colour1_first': M}, open(a.out, 'w'))


if __name__ == '__main__':
    main()
