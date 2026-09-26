#!/usr/bin/env python3
"""T2-N01 (session 3): an INDEPENDENT CNF encoder for "odd IRDCS of length n containing the class (r, q)".

Written from the IRDCS definition only; it imports nothing from the other T2-N01 tools (in particular not
t2n01_multi.build, whose encoding is the one used by the E1 sweep).  Differences to t2n01_multi.build on purpose:
no pruning of classes that meet the forced class, no shuffling, the forced class is a unit clause, and every
at-most-one constraint is the plain pairwise encoding (no auxiliary variables at all).

Candidate classes: every (a, m) with m odd, 3 <= m <= n - 1, 1 <= a <= m and a + m <= n (i.e. >= 2 points of [1, n]).
Variable of the j-th candidate (ordered by m, then a) is j (1-based).  Clauses:
  (1) for every x in [1, n]: OR of the classes containing x                    (x is covered)
  (2) for every x and every two classes containing x: (-u or -v)                (x is covered at most once)
  (3) for every modulus m and every two classes of modulus m: (-u or -v)        (moduli pairwise distinct)
  (4) the unit clause of the forced class (r, q)                               (if (r, q) has < 2 points: trivial)
Completeness (every odd IRDCS of length n containing (r, q) gives a model): its classes are candidates (a class with
>= 2 points has a + m <= n, so m <= n - 1; with 1 <= a <= m this is the normalised residue), and (1)-(4) are exactly
the definition.  Soundness (a model gives such an IRDCS): (1)+(2) exact cover, (3) distinct moduli, candidates have
>= 2 points and odd moduli.  Hence: CNF UNSAT <=> no odd IRDCS of length n contains the class (r, q).

    python3 t2n01_e1_indep_cnf.py N R Q out.cnf        (prints the number of variables and clauses, or TRIVIAL)
    python3 t2n01_e1_indep_cnf.py N 0 Q out.cnf        (no forced class: the plain odd-IRDCS CNF of length N)
"""
import sys


def candidates(n):
    out = []
    for m in range(3, n, 2):
        for a in range(1, m + 1):
            if a + m <= n:
                out.append((a, m))
    return out


def encode(n, r, q):
    """returns (clauses, varmap) or (None, reason) when the forced class has fewer than 2 points"""
    cand = candidates(n)
    var = {c: i + 1 for i, c in enumerate(cand)}
    clauses = []
    for x in range(1, n + 1):
        cov = [var[(a, m)] for (a, m) in cand if (x - a) % m == 0]
        clauses.append(list(cov))                      # (1); an empty list is the empty clause
        for i in range(len(cov)):
            for j in range(i + 1, len(cov)):
                clauses.append([-cov[i], -cov[j]])    # (2)
    bym = {}
    for (a, m), v in var.items():
        bym.setdefault(m, []).append(v)
    for m in sorted(bym):
        vs = bym[m]
        for i in range(len(vs)):
            for j in range(i + 1, len(vs)):
                clauses.append([-vs[i], -vs[j]])      # (3)
    if r:
        if (r, q) not in var:
            return None, f"forced class ({r},{q}) has fewer than 2 points in [1,{n}] (or is not an odd candidate)"
        clauses.append([var[(r, q)]])                  # (4)
    return clauses, var


def write_dimacs(path, nvars, clauses):
    with open(path, "w") as f:
        f.write(f"p cnf {nvars} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


if __name__ == "__main__":
    n, r, q, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    clauses, var = encode(n, r, q)
    if clauses is None:
        print("TRIVIAL", var)
        sys.exit(3)
    write_dimacs(out, len(var), clauses)
    print(len(var), len(clauses))
