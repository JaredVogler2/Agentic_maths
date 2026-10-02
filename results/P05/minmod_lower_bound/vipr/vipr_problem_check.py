#!/usr/bin/env python3
"""Check that a VIPR certificate states exactly the claim "no IRDCS of [1, n] has every modulus >= M".

viprchk checks that the derivation in the certificate is sound for the problem written in the certificate's own
VAR/INT/CON/RTP sections.  This script closes the remaining gap: it re-derives the problem from the definition and
checks that the certificate's problem is no weaker.  Accepted:
  * VAR: one variable per class (a, m) with M <= m <= n-1, 1 <= a <= m, a + m <= n (>= 2 points in [1, n]);
    the name must end in y_<a>_<m> (SCIP may add a "t_" prefix);
  * INT: every variable;
  * OBJ: anything (irrelevant for RTP infeas);
  * CON: every constraint must be one of
      - a bound x >= 0 or x <= 1 on a single variable with coefficient 1;
      - "sum of the classes of modulus m <= 1" (exact variable set, all coefficients 1);
      - "sum of the classes containing point p" = 1, or >= 1, or <= 1 (exact set, all coefficients 1);
    and, together, the constraints must contain every point equality (as E, or as both G and L), every modulus
    constraint and both bounds for every variable;
  * RTP: infeas.
With --fix A,M' the certificate may (and must) contain one extra constraint y_A_M' >= 1: it then certifies the case
"the class (A, M') is used" of a case split (see vipr_split.py).
Usage: vipr_problem_check.py FILE.vipr N M [--fix A,M']      (exit status 0 = OK)
"""
import sys
from fractions import Fraction as Fr


def tokens(path):
    with open(path) as f:
        for line in f:
            if line.startswith("%"):
                continue
            yield from line.split()


def main(path, n, M, fix=None):
    cls = [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]
    t = tokens(path)
    nxt = lambda: next(t)
    assert nxt() == "VER"; ver = nxt(); assert ver.startswith("1."), ver
    assert nxt() == "VAR"; nv = int(nxt())
    names = [nxt() for _ in range(nv)]
    var = []
    for s in names:
        parts = s.split("_")
        assert len(parts) >= 3 and parts[-3].endswith("y"), s
        var.append((int(parts[-2]), int(parts[-1])))
    assert sorted(var) == sorted(cls) and len(set(var)) == len(var), "VAR set differs from the class set"
    assert nxt() == "INT"; ni = int(nxt())
    ints = {int(nxt()) for _ in range(ni)}
    assert ints == set(range(nv)), "not every variable is integer"
    assert nxt() == "OBJ"; sense = nxt()
    k = int(nxt())
    for _ in range(2 * k):
        nxt()
    assert nxt() == "CON"; nc = int(nxt()); nb = int(nxt())
    mods = {m: frozenset(i for i, (a, mm) in enumerate(var) if mm == m) for m in range(M, n)}
    mods = {m: s for m, s in mods.items() if s}
    pts = {p: frozenset(i for i, (a, m) in enumerate(var) if a <= p and (p - a) % m == 0) for p in range(1, n + 1)}
    mod_sets = {s: m for m, s in mods.items()}
    pt_sets = {s: p for p, s in pts.items()}
    seen_fix = False
    seen_mod, seen_ge, seen_le, lo, hi = set(), set(), set(), set(), set()
    for _ in range(nc):
        name, sense, rhs, k = nxt(), nxt(), Fr(nxt()), int(nxt())
        if k == 0 and False:
            pass
        terms = {}
        for _ in range(k):
            i = int(nxt()); c = Fr(nxt())
            assert i not in terms, f"{name}: repeated index"
            terms[i] = c
        S = frozenset(terms)
        allone = all(c == 1 for c in terms.values())
        if fix is not None and allone and sense == "G" and rhs == 1 and len(S) == 1 and var[next(iter(S))] == fix:
            seen_fix = True; continue
        if len(S) == 1 and allone and ((sense == "G" and rhs == 0) or (sense == "L" and rhs == 1)):
            (lo if sense == "G" else hi).add(next(iter(S)))
            if S not in pt_sets and S not in mod_sets:
                continue
        if allone and sense == "L" and rhs == 1 and S in mod_sets:
            seen_mod.add(mod_sets[S]); continue
        if allone and rhs == 1 and S in pt_sets:
            p = pt_sets[S]
            if sense in ("E", "G"):
                seen_ge.add(p)
            if sense in ("E", "L"):
                seen_le.add(p)
            continue
        if len(S) == 1 and allone and ((sense == "G" and rhs == 0) or (sense == "L" and rhs == 1)):
            continue
        raise AssertionError(f"constraint {name} is not part of the model: {sense} {rhs} {sorted(var[i] for i in S)[:6]}")
    assert seen_mod == set(mods), "missing modulus constraints"
    assert seen_ge == set(pts) == seen_le, "missing point constraints"
    assert lo == hi == set(range(nv)), "missing bounds"
    assert seen_fix == (fix is not None), "fixing constraint missing"
    assert nxt() == "RTP"; assert nxt() == "infeas", "RTP is not infeas"
    print(f"OK: certificate problem = IRDCS model n={n} M={M} ({nv} classes, {nc} constraints), RTP infeas" + (f", case y{fix} = 1" if fix else ""))


if __name__ == "__main__":
    fix = None
    if len(sys.argv) == 6 and sys.argv[4] == "--fix":
        fix = tuple(int(v) for v in sys.argv[5].split(","))
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), fix)
