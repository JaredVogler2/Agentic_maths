#!/usr/bin/env python3
"""Census of the regular substructure of every P02 object known to the repository.

Objects: the 21 sextuples of ``known.known_sextuples()``, the 5 almost-septuples of
``known.known_almost_septuples()``, and the two quadruples with several quintuple
extensions (Gibbs 2016: six; Dujella-Kazalicki-Petricevic 2018: five) with their
compatibility graphs.  Everything is exact (``Fraction``); PARI is used only for the
optional triple-curve ranks and canonical heights (``--pari``), sympy only for the
optional symbolic identities (``--symbolic``).

1. Regularity as one symmetric polynomial (derived here, sympy-checked in symbolic_checks)
------------------------------------------------------------------------------------------
For k = 3, 4, 5 values with elementary symmetric polynomials s_1..s_k (s_j = 0 for j > k)
put
        F_k = (s_1 - s_5)^2 - 4 (s_2 + s_4 + 1).
  * k = 3: F_3 = (c - a - b)^2 - 4(ab + 1).  F_3 = 0 iff c = a + b +- 2 sqrt(ab+1) (a
    "regular triple", Euler's pair extension).  F_3 = 0 forces ab+1, ac+1, bc+1 to be
    squares (F_3 is symmetric and equals (c-a-b)^2 - 4(ab+1)).
  * k = 4: F_4 = (a + b - c - d)^2 - 4(ab + 1)(cd + 1) = (d - a - b - c - 2abc)^2
    - 4(ab+1)(ac+1)(bc+1): the regularity relation of regular.is_regular_quadruple.  It is
    S4-symmetric as a polynomial, so the three pairings always agree, and d is d_+ or d_-
    of {a, b, c} iff F_4 = 0.  Also e_+ e_- = F_4 / (abcd - 1)^2.
  * k = 5: F_5 = Dujella's (abcde + 2abc + a + b + c - d - e)^2 - 4(ab+1)(ac+1)(bc+1)(de+1)
    = (abcd - 1)^2 e^2 - 2[(a+b+c+d)(abcd+1) + 2(abc+abd+acd+bcd)] e + F_4(a,b,c,d).
    So F_5 is S5-symmetric AS A POLYNOMIAL (not only on regular quintuples), and e is
    e_+ or e_- of {a,b,c,d} iff F_5 = 0 (abcd != 1).
  F_4(a,b,c,0) = F_3 and F_5(a,b,c,d,0) = F_4: the three relations are one polynomial.
Square classes.  Write [uv] for the class of uv + 1 in Q*/Q*^2.  F_4 = 0 gives [ab][cd] = 1
for the three matchings and [ab][ac][bc] = 1 for the four triangles; F_5 = 0 gives
[ab][ac][bc][de] = 1 for the ten splits; F_3 = 0 gives [ab] = [ac] = [bc] = 1.  Consequently
a regular quadruple is Diophantine as soon as two pairs sharing an element are squares,
and a regular quintuple as soon as its ten classes satisfy 5 independent conditions
(rank of the split system over F_2 is 5).

2. Group law on the triple curve (derived here, sympy-checked)
---------------------------------------------------------------
E_abc: y^2 = (ax+1)(bx+1)(cx+1), S = (0, 1), and R = (1/abc, rst/abc) with r, s, t the roots
of ab+1, ac+1, bc+1.  R is a rational point for every triple, and R lies in 2E(Q)
(X - e_i = D^2 (bc+1) etc. are squares in the monic model of regular.monic_model).  Then
    d_+-(a,b,c)        = x(R + S), x(R - S)          (the regular quadruple extensions),
    e_+-(a,b,c,d)      = x(P_d + R), x(P_d - R)      (P_d any point with x(P_d) = d),
as unordered pairs.  So on E_abc a regular quadruple {a,b,c,d} is an "R-edge" between
P_d and S (x = 0), and a regular quintuple {a,b,c,d,e} is an R-edge between P_d and P_e.
For regular triples R = +-2S.  psi_3(x(R)) is proportional to disc_d G(a,b,c,d) (G of
regular.sextuple_discriminant): with psi_3 = 2 f f'' - f'^2 for f(x) = (ax+1)(bx+1)(cx+1),
psi_3(1/A) = [(C+3A)^2 - (A^2+1)(C^2-4B-3)] / A^2, the bracket being the reduced discriminant of
G = (A^2+1) d^2 - 2(C+3A) d + (C^2-4B-3), a quarter of the full one (A = abc, B = ab+ac+bc,
C = a+b+c; only its vanishing is used).  So R has order 3 iff (C+3A)^2 = (A^2+1)(C^2-4B-3): one
condition on the triple, regular or not; then the R-edges close into 3-cycles
{d, e_+, e_-} (the DKMS / order-3 mechanism of research/P02_FROZEN_STATEMENT.md section 4).
R has order 4 with 2R = (-1/a, 0) iff a^2 bc - a b^2 c - a b c^2 - 2bc - 1 = 0.  On a regular
triple R = +-2S, so R has order 4 iff S has order 8 (torsion Z/2 x Z/8); these triples are
parametrised by the rational points of C8: s^2 = -4r^4 + 4r^2 + 1, an elliptic curve of rank 1
(order4_regular_triple, order4_family): infinitely many, e.g. {-36/35, 49/60, -85/84}.  On such
a triple the R-orbit of a point P closes after 4 steps (r_orbit): a "4-cycle" of regular
quintuples.  Conversely (triple_from_points), a curve with full 2-torsion, a point S and a
point R in 2E(Q) with X(R) - X(S) a nonzero square give a Diophantine triple; so triples with
R of finite order n = 3, 4 come from curves with torsion Z/2 x Z/2n, and on each such curve the
admissible S lie on the genus-2 curve w^2 = X(R) - X(S).

3. The census (census())
------------------------
For an object (elements + labels) every Diophantine sub-tuple is examined:
  regular_triples       3-subsets with F_3 = 0;
  triple_extensions     (T, m, sign): element m equals d_sign(T) (regular.triple_ext,
                        nonnegative roots);
  regular_quadruples    Diophantine 4-subsets with regular.is_regular_quadruple (all three
                        pairings are evaluated and must agree);
  quadruple_extensions  (Q, m, sign): element m equals e_sign(Q) (regular.quad_ext);
  zero_extensions       (Q, sign) with e_sign(Q) = 0 (exactly the regular quadruples);
  regular_quintuples    Diophantine 5-subsets for which some element is e_+- of the other
                        four; for each, the ten splits of regular.regular_quintuple_relation
                        are evaluated, and every element is checked to be e_+- of the others;
  dkms_quadruples       Diophantine 4-subsets whose e_+ e_- + 1 is a square (G a square).
"Relations" = regular triples + regular quadruples + regular quintuples, as index sets.

4. Types (type_signature())
---------------------------
The type of an object is the isomorphism class of (n, the non-square pairs, the relation
hyperedges labelled by size) under all permutations of the elements.  It is computed as a
canonical form (vertex-invariant refinement plus exhaustive search inside the classes)
and printed as "n7 miss1 R3:0 R4:5 R5:1 #<8 hex digits of its SHA-256>".

5. Heuristic dimension (heuristic_dimension())
-----------------------------------------------
dimV = n - rank J, J the Jacobian of the relation polynomials F_k at the object (exact rank
over Q).  If rank J = number of relations (true for every known object), the relation
variety is smooth of dimension n - rank J there: a rigorous local statement.
Square conditions are counted with a build order (elements added one at a time):
an element is DETERMINED if some relation contains it and otherwise only earlier elements;
then its required pairs to earlier elements are free if they lie in such a relation (section
1: the relation plus the squares among earlier elements imply them) and cost 1 each
otherwise.  A FREE element absorbs up to 2 of its required pairs (a conic with the rational
point x = 0) or 3 pairs to a triangle of earlier elements (the curve E_T, positive rank),
the classical facts behind "triples are 3-dimensional, quadruples 4-dimensional"; every
further required pair costs 1.  cost_opt = minimum over all build orders (exact dynamic
programme over subsets); cost_Q = minimum over orders that add the base quintuple first
(extensions last).  delta = dimV - cost.  Calibration: a generic m-tuple (no relations)
gets delta = 4, 4, 3, 1 for m = 4, 5, 6, 7 and a generic almost-septuple 2.  The septuple
condition x*y + 1 = square lies in no relation, so it costs exactly 1 more.  These are
HEURISTIC counts (EXPERIMENTAL_SIGNAL); only dimV is rigorous.

6. Relation patterns (enumerate_patterns())
------------------------------------------
Hypothetical almost-septuple patterns: sets of relations (R4 and R5, optionally R3) on the
vertices q1..q5, x, y, none containing both x and y, up to S5 x S2, filtered by necessary
consistency conditions (pattern_consistent), with the counts of section 5 for each class.

Usage:
    python3 -m src.p02.structure                 # full census, types, mechanisms, dimensions
    python3 -m src.p02.structure --pari --cache C.json   # + triple-curve ranks and heights of
                                                 #   every object (cached, resumable)
    python3 -m src.p02.structure --patterns 6    # + hypothetical relation patterns (R4, R5; <= 6)
    python3 -m src.p02.structure --patterns 5 --pattern-sizes 345 --pattern-checkpoint P.json
                                                 # + patterns with regular triples R3 (~2 min)
    python3 -m src.p02.structure --symbolic      # + sympy proofs of sections 1 and 2 (16 identities)
    python3 -m src.p02.structure --markdown      # Appendix A of research/P02_STRUCTURE.md
    python3 -m src.p02.structure --json OUT.json --certs OUT.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, permutations, product
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

try:  # package import (python3 -m src.p02.structure, tests)
    from . import known as K
    from .regular import (InducedCurve, is_diophantine_tuple, is_regular_quadruple, quad_ext,
                          rational_sqrt, regular_quintuple_relation, sextuple_discriminant,
                          triple_ext)
except ImportError:  # pragma: no cover - executed as a plain script from src/p02
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import known as K  # type: ignore
    from regular import (InducedCurve, is_diophantine_tuple, is_regular_quadruple,  # type: ignore
                         quad_ext, rational_sqrt, regular_quintuple_relation,
                         sextuple_discriminant, triple_ext)

fmt = K.fmt
Idx = Tuple[int, ...]


# ============================================================================
# 1. regularity as one symmetric polynomial
# ============================================================================
def esym(vals: Sequence) -> List[Fraction]:
    """[e_0, e_1, ..., e_k] elementary symmetric polynomials of the values (exact)."""
    e = [Fraction(1)]
    for v in vals:
        v = Fraction(v)
        e = [e[0]] + [e[k] + v * e[k - 1] for k in range(1, len(e))] + [v * e[-1]]
    return e


def regularity_form(vals: Sequence) -> Fraction:
    """F_k = (s1 - s5)^2 - 4(s2 + s4 + 1) for k = 3, 4, 5 values (section 1)."""
    if len(vals) not in (3, 4, 5):
        raise ValueError("regularity_form needs 3, 4 or 5 values")
    e = esym(vals) + [Fraction(0)] * 6
    return (e[1] - e[5]) ** 2 - 4 * (e[2] + e[4] + 1)


def regularity_gradient(vals: Sequence) -> List[Fraction]:
    """dF_k / dv_i at the point (exact).  ds_j/dv_i = e_{j-1}(the other values)."""
    vals = [Fraction(v) for v in vals]
    e = esym(vals) + [Fraction(0)] * 6
    out = []
    for i in range(len(vals)):
        eo = esym(vals[:i] + vals[i + 1:]) + [Fraction(0)] * 6
        out.append(2 * (e[1] - e[5]) * (eo[0] - eo[4]) - 4 * (eo[1] + eo[3]))
    return out


def is_square(v) -> bool:
    return rational_sqrt(v) is not None


def diophantine(xs: Sequence[Fraction], idx: Iterable[int]) -> bool:
    """All products + 1 inside the sub-tuple are squares (0 = 0^2 allowed, as in regular.py)."""
    idx = list(idx)
    return all(is_square(xs[i] * xs[j] + 1) for i, j in combinations(idx, 2))


# ============================================================================
# 2. group law on the triple curve
# ============================================================================
def r_point(a, b, c) -> Tuple[Fraction, Fraction]:
    """R = (1/abc, rst/abc) on E_abc (r, s, t >= 0 the roots of ab+1, ac+1, bc+1)."""
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    r, s, t = (rational_sqrt(u * v + 1) for u, v in ((a, b), (a, c), (b, c)))
    if None in (r, s, t):
        raise ValueError("not a Diophantine triple")
    return (1 / (a * b * c), r * s * t / (a * b * c))


def point_order(E: InducedCurve, P, max_order: int = 12) -> Optional[int]:
    """Order of P on E if <= max_order (None otherwise)."""
    Q = P
    for n in range(1, max_order + 1):
        if Q is None:
            return n
        Q = E.add(Q, P)
    return None


def group_law_check(xs: Sequence[Fraction], relation: Idx) -> Tuple[int, int]:
    """(checks, failures) of section 2 on one relation, for every choice of the base triple.

    Quadruple {a,b,c,d}: for each 3-subset T, the fourth element is in {x(R+S), x(R-S)} on
    E_T.  Quintuple: for each 3-subset T and each w of the other two, the last element is
    in {x(P_w + R), x(P_w - R)} on E_T.  Triples: nothing to check (0, 0).
    """
    checks = fails = 0
    rel = list(relation)
    if len(rel) == 4:
        for T in combinations(rel, 3):
            (d,) = [i for i in rel if i not in T]
            E = InducedCurve(*(xs[i] for i in T))
            Rp = r_point(*(xs[i] for i in T))
            vals = {E.add(Rp, E.S)[0], E.add(Rp, E.neg(E.S))[0]}
            checks += 1
            fails += xs[d] not in vals
    elif len(rel) == 5:
        for T in combinations(rel, 3):
            rest = [i for i in rel if i not in T]
            E = InducedCurve(*(xs[i] for i in T))
            Rp = r_point(*(xs[i] for i in T))
            for w, z in (rest, rest[::-1]):
                Pw = E.point(xs[w])
                vals = set()
                for P in (E.add(Pw, Rp), E.add(Pw, E.neg(Rp))):
                    if P is not None:
                        vals.add(P[0])
                checks += 1
                fails += xs[z] not in vals
    return checks, fails


def r_orbit(T: Sequence, P, max_len: int = 12) -> Optional[List[Fraction]]:
    """x(P), x(P + R), x(P + 2R), ... on E_T until the orbit closes (None if longer than max_len).

    Consecutive values are R-neighbours, so T + {x(P + iR), x(P + (i+1)R)} is a regular
    quintuple whenever P lies in S + 2E(Q) (section 2).  For R of order n the orbit has n
    points: n = 3 is the DKMS 3-cycle, n = 4 the 4-cycle of section 6.3 of the research note.
    """
    E = InducedCurve(*T)
    Rp = r_point(*T)
    out, Q = [], P
    for _ in range(max_len):
        if Q is None:
            return None
        out.append(Q[0])
        Q = E.add(Q, Rp)
        if Q == P:
            return out
    return None


# Regular triples with R of order 4 (derived here; research note section 6.3).  Write a
# regular triple as {a, b, c} with b = (r^2 - 1)/a and c = a + b + 2r.  Let
# w_c = c^2 ab - c a b^2 - c a^2 b - 2ab - 1 be the order-4 form of section 2 with a and c
# exchanged (w_c = 0 iff 2R = (-1/c, 0)).  On these triples
#     a w_c = 2r(r^2 - 1) a^2 + (4r^4 - 6r^2 + 1) a + 2r(r^2 - 1)^2,
# a quadratic in a with discriminant -4r^4 + 4r^2 + 1.  Every element of a regular triple
# can play the role of c, so the regular triples with R of order 4 (equivalently S of
# order 8, torsion Z/2 x Z/8) come from the rational points of the genus-1 curve
#     C8 :  s^2 = -4r^4 + 4r^2 + 1,
# which is Y^2 = X^3 + X^2 + X + 1 via r = Y/(1 + X^2), s = (X^2 + 2X - 1)/(1 + X^2)
# (conductor 128; PARI: rank 1, generator (0, 1), torsion Z/2).  sympy: symbolic_checks.
ORDER4_FAMILY_AINVS = [0, 1, 0, 1, 1]


def order4_regular_triple(X, Y) -> Optional[Tuple[Fraction, Fraction, Fraction]]:
    """The regular triple with R of order 4 attached to the point (X, Y) of
    Y^2 = X^3 + X^2 + X + 1 (None at the degenerate points r in {0, 1, -1} or a = 0)."""
    X, Y = Fraction(X), Fraction(Y)
    if Y * Y != X ** 3 + X ** 2 + X + 1:
        raise ValueError("(X, Y) is not on Y^2 = X^3 + X^2 + X + 1")
    r = Y / (1 + X * X)
    s = (X * X + 2 * X - 1) / (1 + X * X)
    if r in (0, 1, -1):
        return None
    a = (s - (4 * r ** 4 - 6 * r * r + 1)) / (4 * r * (r * r - 1))
    if a == 0:
        return None
    b = (r * r - 1) / a
    return (a, b, a + b + 2 * r)


# The first members of the family: order4_regular_triple(nG) for G = (0, 1), n = 2..5.  Each
# is a regular Diophantine triple with R of order 4, S of order 8 and no zero square
# (tested).  PARI 2.15.4 ellrank bounds of E_T: [0,0], [0,2], [1,1], [1,1] (research note,
# section 6.3).  For n = 4, 5 (and n = 8) no point of infinite order was found, so the lower bound
# 1 rests on PARI's parity step (no divisible 2-primary part in Sha): "rank 1" is conditional
# there (referee item S15).  The first is the Z/2 x Z/8 triple of tests/p02/test_known.py.
ORDER4_TRIPLES = (
    ("-36/35", "49/60", "-85/84"),
    ("9600/8897", "-6727/9840", "-32759/52080"),
    ("-12588840/3438799", "803551/15461160", "-202620431/111998040"),
    ("443606486400/78353251967", "-110805013463/632190765360", "116417548327079/20562616147920"),
)


def order4_family(n_max: int = 8) -> List[dict]:
    """The regular order-4 triples attached to nG, G = (0, 1) on Y^2 = X^3 + X^2 + X + 1,
    for n = 2..n_max (exact chord-tangent arithmetic; n = 1 is degenerate: r = 1).

    Each record: n, the point, the triple, and the exact checks (Diophantine, regular,
    no zero square, order of R and of S by the group law on E_T)."""
    def add(P, Q):
        if P is None:
            return Q
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2:
            if y1 + y2 == 0:
                return None
            lam = (3 * x1 * x1 + 2 * x1 + 1) / (2 * y1)
        else:
            lam = (y2 - y1) / (x2 - x1)
        x3 = lam * lam - 1 - x1 - x2
        return (x3, -(y1 + lam * (x3 - x1)))

    G = (Fraction(0), Fraction(1))
    P, out = None, []
    for n in range(1, n_max + 1):
        P = add(P, G)
        if P is None:
            break
        T = order4_regular_triple(*P)
        if T is None:
            continue
        E = InducedCurve(*T)
        out.append({"n": n, "X": P[0], "Y": P[1], "triple": T,
                    "diophantine": is_diophantine_tuple(T), "regular": regularity_form(list(T)) == 0,
                    "zero_square": any(u * v == -1 for u, v in combinations(T, 2)),
                    "order_R": point_order(E, r_point(*T)), "order_S": point_order(E, E.S, 20)})
    return out


def triple_from_points(e: Sequence, S: Tuple, R: Tuple) -> Tuple[Fraction, Fraction, Fraction]:
    """Inverse construction (section 2 of the research note): a curve Y^2 = prod (X - e_i),
    a rational point S (not 2-torsion) and a point R in 2E(Q) with X(R) - X(S) a nonzero
    square give the Diophantine triple {a, b, c} with bc, ac, ab = (X(S) - e_i)/(X(R) - X(S)).

    Translating X(S) to 0 and scaling by lam^2 = 1/(X(R) - X(S)) turns the curve into
    Y^2 = (X + bc)(X + ac)(X + ab) with S = (0, +-abc) and R = (1, ...); then
    ab + 1 = X(R) - e_3 (scaled) is a square because R is in 2E(Q), and likewise for ac, bc.
    The sign of abc = Y(S) lam^3 is a choice ({a,b,c} and {-a,-b,-c} induce the same curve).
    """
    e = [Fraction(v) for v in e]
    xs, ys = Fraction(S[0]), Fraction(S[1])
    xr = Fraction(R[0])
    lam = rational_sqrt(1 / (xr - xs))
    if lam is None:
        raise ValueError("X(R) - X(S) is not a nonzero rational square")
    bc, ac, ab = ((xs - ei) * lam * lam for ei in e)
    abc = ys * lam ** 3
    if abc * abc != ab * ac * bc or abc == 0:
        raise ValueError("S is not a rational point of the curve (or is 2-torsion)")
    return (abc / bc, abc / ac, abc / ab)


# ============================================================================
# 3. the census of one object
# ============================================================================
@dataclass
class Census:
    name: str
    kind: str                         # sextuple | almost_septuple | multi_extension | tuple
    elements: Tuple[Fraction, ...]
    labels: Tuple[str, ...]
    missing: Tuple[Tuple[int, int], ...] = ()          # pairs with x_i x_j + 1 not a square
    zero_square: Tuple[Tuple[int, int], ...] = ()      # pairs with x_i x_j = -1
    regular_triples: Tuple[Idx, ...] = ()
    triple_extensions: Tuple[Tuple[Idx, int, str], ...] = ()
    regular_quadruples: Tuple[Idx, ...] = ()
    quadruple_extensions: Tuple[Tuple[Idx, int, str], ...] = ()
    zero_extensions: Tuple[Tuple[Idx, str], ...] = ()
    regular_quintuples: Tuple[Idx, ...] = ()
    quintuple_members_extending: Dict[Idx, Idx] = field(default_factory=dict)
    quintuple_split_counts: Dict[Idx, int] = field(default_factory=dict)
    dkms_quadruples: Tuple[Idx, ...] = ()
    abcd_one: Tuple[Idx, ...] = ()
    pairing_consistent: bool = True
    form_consistent: bool = True
    meta: dict = field(default_factory=dict)

    @property
    def n(self) -> int:
        return len(self.elements)

    @property
    def relations(self) -> List[Idx]:
        return sorted(list(self.regular_triples) + list(self.regular_quadruples)
                      + list(self.regular_quintuples), key=lambda r: (len(r), r))

    @property
    def double_extensions(self) -> List[Tuple[Idx, int, int]]:
        """(Q, m+, m-): sub-quadruples both of whose regular extensions are elements (DKMS type)."""
        by: Dict[Idx, Dict[str, int]] = {}
        for Q, m, sign in self.quadruple_extensions:
            by.setdefault(Q, {})[sign] = m
        return sorted((Q, d["+"], d["-"]) for Q, d in by.items() if "+" in d and "-" in d)

    @property
    def twin_d_triples(self) -> List[Tuple[Idx, int, int]]:
        """(T, m+, m-): sub-triples both of whose regular extensions d_+, d_- are elements.

        Then T + {d_+, d_-} is a Diophantine quintuple, i.e. d_+ d_- + 1 = F_3(T) + 1 is a
        square (two regular quadruples sharing the triple T)."""
        by: Dict[Idx, Dict[str, int]] = {}
        for T, m, sign in self.triple_extensions:
            by.setdefault(T, {})[sign] = m
        return sorted((T, d["+"], d["-"]) for T, d in by.items() if "+" in d and "-" in d)

    def lab(self, idx: Iterable[int], sep: str = ",") -> str:
        return sep.join(self.labels[i] for i in idx)

    def relation_text(self, rel: Idx) -> str:
        return "R%d{%s}" % (len(rel), self.lab(rel))


def census(elements: Sequence, labels: Optional[Sequence[str]] = None, name: str = "",
           kind: str = "tuple", meta: Optional[dict] = None) -> Census:
    """Regular substructure of a tuple (section 3).  Non-square pairs are allowed."""
    xs = tuple(Fraction(v) for v in elements)
    n = len(xs)
    if len(set(xs)) != n or 0 in xs:
        raise ValueError("elements must be distinct and nonzero")
    labels = tuple(labels) if labels is not None else tuple("v%d" % (i + 1) for i in range(n))
    missing = tuple((i, j) for i, j in combinations(range(n), 2) if not is_square(xs[i] * xs[j] + 1))
    zsq = tuple((i, j) for i, j in combinations(range(n), 2) if xs[i] * xs[j] == -1)
    c = Census(name=name, kind=kind, elements=xs, labels=labels, missing=missing,
               zero_square=zsq, meta=dict(meta or {}))
    miss = set(missing)

    def dio(idx):
        return not any(p in miss for p in combinations(idx, 2))

    r3, t_ext = [], []
    for T in combinations(range(n), 3):
        if not dio(T):
            continue
        v = [xs[i] for i in T]
        if regularity_form(v) == 0:
            r3.append(T)
        for sign, d in zip("+-", triple_ext(*v)):
            for m in range(n):
                if m not in T and xs[m] == d:
                    t_ext.append((T, m, sign))
    r4, q_ext, zero_ext, dkms, one = [], [], [], [], []
    pairing_ok = form_ok = True
    for Q in combinations(range(n), 4):
        if not dio(Q):
            continue
        a, b, cc, d = (xs[i] for i in Q)
        pr = {is_regular_quadruple(a, b, cc, d), is_regular_quadruple(a, cc, b, d),
              is_regular_quadruple(a, d, b, cc)}
        pairing_ok &= len(pr) == 1
        reg = is_regular_quadruple(a, b, cc, d)
        form_ok &= reg == (regularity_form([a, b, cc, d]) == 0)
        if reg:
            r4.append(Q)
        if a * b * cc * d == 1:
            one.append(Q)
            continue
        if is_square(sextuple_discriminant(a, b, cc, d)):
            dkms.append(Q)
        for sign, e in zip("+-", quad_ext(a, b, cc, d)):
            if e == 0:
                zero_ext.append((Q, sign))
            for m in range(n):
                if m not in Q and xs[m] == e:
                    q_ext.append((Q, m, sign))
    r5, members, splits = [], {}, {}
    for P in combinations(range(n), 5):
        if not dio(P):
            continue
        v = [xs[i] for i in P]
        ext = []
        for k in range(5):
            rest = v[:k] + v[k + 1:]
            if rest[0] * rest[1] * rest[2] * rest[3] != 1 and v[k] in quad_ext(*rest):
                ext.append(P[k])
        n_split = 0
        for tri in combinations(range(5), 3):
            pair = [k for k in range(5) if k not in tri]
            n_split += regular_quintuple_relation(*(v[k] for k in tri), *(v[k] for k in pair))
        is_reg = regularity_form(v) == 0
        form_ok &= is_reg == bool(ext) and n_split in (0, 10) and (n_split == 10) == is_reg
        if ext or is_reg:
            r5.append(P)
            members[P] = tuple(ext)
            splits[P] = n_split
    c.regular_triples, c.triple_extensions = tuple(r3), tuple(t_ext)
    c.regular_quadruples, c.quadruple_extensions = tuple(r4), tuple(q_ext)
    c.zero_extensions, c.dkms_quadruples, c.abcd_one = tuple(zero_ext), tuple(dkms), tuple(one)
    c.regular_quintuples, c.quintuple_members_extending = tuple(r5), members
    c.quintuple_split_counts = splits
    c.pairing_consistent, c.form_consistent = pairing_ok, form_ok
    return c


def census_consistency(c: Census) -> List[str]:
    """Structural facts every census must satisfy (empty list = all hold).

    (1) the three pairings of every Diophantine 4-subset agree; (2) F_k = 0 iff the
    regular.py tests hold; (3) every regular quadruple Q gives exactly 4 triple_extensions
    (each 3-subset extends to the fourth element) and every triple_extension comes from a
    regular quadruple; (4) every regular quintuple has all 5 members extending the other
    four and all 10 splits of Dujella's relation, and gives exactly 5 quadruple_extensions;
    (5) zero_extensions are exactly the regular quadruples (one sign each); (6) every
    relation passes the group-law check of section 2.
    """
    probs = []
    if not c.pairing_consistent:
        probs.append("pairings of is_regular_quadruple disagree")
    if not c.form_consistent:
        probs.append("symmetric form F_k disagrees with regular.py")
    from_quads = {(tuple(sorted(set(Q) - {m})), m) for Q in c.regular_quadruples for m in Q}
    got = {(T, m) for T, m, _ in c.triple_extensions}
    if from_quads != got or len(c.triple_extensions) != 4 * len(c.regular_quadruples):
        probs.append("triple_extensions != 4-subsets of regular quadruples")
    from_quints = {(tuple(sorted(set(P) - {m})), m) for P in c.regular_quintuples for m in P}
    got = {(Q, m) for Q, m, _ in c.quadruple_extensions}
    if from_quints != got or len(c.quadruple_extensions) != 5 * len(c.regular_quintuples):
        probs.append("quadruple_extensions != 4-subsets of regular quintuples")
    for P in c.regular_quintuples:
        if c.quintuple_members_extending[P] != P or c.quintuple_split_counts[P] != 10:
            probs.append("regular quintuple %s not S5-symmetric" % c.lab(P))
    if sorted(Q for Q, _ in c.zero_extensions) != sorted(c.regular_quadruples):
        probs.append("zero extensions != regular quadruples")
    if c.abcd_one:
        probs.append("sub-quadruple with abcd = 1: %s" % [c.lab(Q) for Q in c.abcd_one])
    for rel in c.relations:
        n_chk, n_fail = group_law_check(c.elements, rel)
        if n_fail:
            probs.append("group law fails on %s" % c.relation_text(rel))
    return probs


# ============================================================================
# 4. types (canonical forms)
# ============================================================================
def canonical_form(n: int, hyperedges: Sequence[Sequence[int]], missing: Sequence[Sequence[int]]):
    """Canonical encoding of (n, hyperedges labelled by size, missing pairs) under S_n.

    Vertex invariants are refined until stable; the minimum encoding is taken over all
    orderings that respect the invariant classes (exact: an isomorphism must preserve
    the invariants).  Returns (class sizes, encoding).
    """
    edges = [(len(h), tuple(sorted(h))) for h in hyperedges] + [(2, tuple(sorted(p))) for p in missing]
    inv = {v: tuple(sum(1 for k, h in edges if k == s and v in h) for s in (2, 3, 4, 5))
           for v in range(n)}
    while True:
        sig = {v: (inv[v], tuple(sorted((k, tuple(sorted(inv[u] for u in h if u != v)))
                                        for k, h in edges if v in h))) for v in range(n)}
        keys = sorted(set(sig.values()))
        new = {v: keys.index(sig[v]) for v in range(n)}
        stable = len(set(new.values())) == len(set(inv.values()))
        inv = new
        if stable:
            break
    classes = sorted(set(inv.values()))
    groups = [[v for v in range(n) if inv[v] == cl] for cl in classes]
    best = None
    for perms in product(*(permutations(g) for g in groups)):
        order = [v for p in perms for v in p]
        pos = {v: i for i, v in enumerate(order)}
        enc = tuple(sorted((k, tuple(sorted(pos[u] for u in h))) for k, h in edges))
        if best is None or enc < best:
            best = enc
    return tuple(len(g) for g in groups), best


@dataclass(frozen=True)
class TypeSignature:
    n: int
    missing: int
    counts: Tuple[int, int, int]      # (#R3, #R4, #R5)
    canonical: tuple

    @property
    def digest(self) -> str:
        return hashlib.sha256(repr((self.n, self.canonical)).encode()).hexdigest()[:8]

    def __str__(self) -> str:
        return "n%d miss%d R3:%d R4:%d R5:%d #%s" % ((self.n, self.missing) + self.counts + (self.digest,))


def type_signature(c: Census) -> TypeSignature:
    canon = canonical_form(c.n, c.relations, c.missing)
    return TypeSignature(c.n, len(c.missing), (len(c.regular_triples), len(c.regular_quadruples),
                                                 len(c.regular_quintuples)), canon[1])


# ============================================================================
# 5. heuristic dimension
# ============================================================================
def jacobian_rank(elements: Sequence, relations: Sequence[Idx]) -> int:
    """Exact rank over Q of the Jacobian of the relation polynomials F_k at the point."""
    xs = [Fraction(v) for v in elements]
    rows = []
    for rel in relations:
        g = regularity_gradient([xs[i] for i in rel])
        row = [Fraction(0)] * len(xs)
        for pos, i in enumerate(rel):
            row[i] = g[pos]
        rows.append(row)
    rank, ncol = 0, len(xs)
    for col in range(ncol):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i][col] != 0:
                f = rows[i][col] / rows[rank][col]
                rows[i] = [u - f * w for u, w in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def square_identities(rel: Idx) -> List[FrozenSet[Tuple[int, int]]]:
    """Square-class identities implied by F_k = 0 (section 1), as sets of pairs (product = 1)."""
    rel = tuple(sorted(rel))
    out = []
    if len(rel) == 3:
        out = [frozenset([p]) for p in combinations(rel, 2)]
    elif len(rel) == 4:
        out = [frozenset(combinations(T, 2)) for T in combinations(rel, 3)]
        a, b, c, d = rel
        out += [frozenset([(a, b), (c, d)]), frozenset([(a, c), (b, d)]), frozenset([(a, d), (b, c)])]
    elif len(rel) == 5:
        for T in combinations(rel, 3):
            pair = tuple(i for i in rel if i not in T)
            out.append(frozenset(list(combinations(T, 2)) + [pair]))
    return out


def f2_rank(vectors: Iterable[Iterable[Tuple[int, int]]]) -> int:
    """Rank over F_2 of sets of pairs (each set = the characteristic vector)."""
    index: Dict[Tuple[int, int], int] = {}
    basis: List[int] = []
    for vec in vectors:
        m = 0
        for p in vec:
            m ^= 1 << index.setdefault(p, len(index))
        for b in basis:
            m = min(m, m ^ b)
        if m:
            basis.append(m)
            basis.sort(reverse=True)
    return len(basis)


def free_square_classes(c: "Census") -> int:
    """Number of required square classes left free by the F_2 identities of all relations.

    The relation polynomials force the identities of square_identities(); on the relation
    variety an almost-septuple (or sextuple) therefore needs exactly this many independent
    square conditions (a (Z/2)^k cover of the relation variety), all other squares following.
    """
    miss = set(c.missing)
    required = [p for p in combinations(range(c.n), 2) if p not in miss]
    ids = [idn for r in c.relations for idn in square_identities(r)]
    return len(required) - f2_rank(ids)


def _popcount(m: int) -> int:
    return bin(m).count("1")


def min_accidental_squares(n: int, relations: Sequence[Idx], required: Iterable[Tuple[int, int]],
                           first: Optional[Sequence[int]] = None) -> Tuple[int, List[Tuple[int, str, int]]]:
    """Minimum number of square conditions paid over all build orders (section 5).

    required: the pairs that must be squares.  first: if given, those elements must be
    added before all others (e.g. the base quintuple).  Returns (cost, order) where order
    lists (element, 'free'|'det', cost paid by that element).  Exact dynamic programme
    over subsets: after a set B is built all required pairs inside B are squares, so the
    cost of adding z depends only on B.
    """
    req = [0] * n
    for i, j in required:
        req[i] |= 1 << j
        req[j] |= 1 << i
    rel_of: List[List[int]] = [[] for _ in range(n)]
    for rel in relations:
        for z in rel:
            m = 0
            for w in rel:
                if w != z:
                    m |= 1 << w
            rel_of[z].append(m)
    first_mask = 0
    for i in (first or ()):
        first_mask |= 1 << i

    def triangle(mask: int) -> bool:
        vs = [v for v in range(n) if mask >> v & 1]
        return any(req[u] >> v & 1 and req[u] >> w & 1 and req[v] >> w & 1
                   for u, v, w in combinations(vs, 3))

    INF = 10 ** 9
    best = [INF] * (1 << n)
    step: List[Optional[Tuple[int, int, str, int]]] = [None] * (1 << n)
    best[0] = 0
    for B in range(1 << n):
        if best[B] == INF:
            continue
        for z in range(n):
            if B >> z & 1:
                continue
            if first_mask and not (first_mask >> z & 1) and (B & first_mask) != first_mask:
                continue
            need = req[z] & B
            det_rels = [m for m in rel_of[z] if m & ~B == 0]
            if det_rels:
                cov = 0
                for m in det_rels:
                    cov |= m
                cost, how = _popcount(need & ~cov), "det"
            else:
                p = _popcount(need)
                absorb = min(p, 3 if p >= 3 and triangle(need) else 2)
                cost, how = p - absorb, "free"
            nb = B | 1 << z
            if best[B] + cost < best[nb]:
                best[nb] = best[B] + cost
                step[nb] = (B, z, how, cost)
    full = (1 << n) - 1
    order = []
    cur = full
    while cur:
        B, z, how, cost = step[cur]
        order.append((z, how, cost))
        cur = B
    return best[full], order[::-1]


def heuristic_dimension(c: Census, base: Optional[Sequence[int]] = None,
                        assume_independent: bool = False) -> dict:
    """dimV (rigorous at smooth points), costs and deltas (heuristic) of section 5."""
    rels = c.relations
    rank = len(rels) if assume_independent else jacobian_rank(c.elements, rels)
    miss = set(c.missing)
    required = [p for p in combinations(range(c.n), 2) if p not in miss]
    cost_opt, order_opt = min_accidental_squares(c.n, rels, required)
    out = {"n": c.n, "relations": len(rels), "rank": rank, "dimV": c.n - rank,
           "free_classes": free_square_classes(c),
           "cost_opt": cost_opt, "delta_opt": c.n - rank - cost_opt,
           "order_opt": [(c.labels[z], how, cost) for z, how, cost in order_opt]}
    if base is not None:
        cost_q, order_q = min_accidental_squares(c.n, rels, required, first=base)
        out.update({"cost_Q": cost_q, "delta_Q": c.n - rank - cost_q,
                    "order_Q": [(c.labels[z], how, cost) for z, how, cost in order_q]})
    return out


def generic_delta(m: int) -> int:
    """delta of a generic m-tuple (no relations): m - (m-3)(m-4)/2 for m >= 3."""
    return m - (m - 3) * (m - 4) // 2 if m >= 4 else m


# ============================================================================
# 6. the objects
# ============================================================================
def _src_labels(prefix: str, k: int) -> List[str]:
    return ["%s%d" % (prefix, i + 1) for i in range(k)]


def almost_septuple_objects() -> List[Census]:
    """The 5 almost-septuples, Q in source order (labels a1..a5), then x < y."""
    out = []
    listed = {frozenset(o.elements): o for o in K.ALMOST_SEPTUPLES}
    dkp = K.DKP_2018_QUADRUPLE
    ext_label = {x: "e%d" % (i + 1) for i, x in enumerate(dkp.extensions)}
    for a in K.known_almost_septuples():
        key = frozenset(a.quintuple)
        if key in listed:
            o = listed[key]
            q = list(o.elements)
            labels = _src_labels("a", 5)
            name = o.name.replace("Gibbs 2016 almost-septuple ", "")
            name = "seed " + name.split("seed ")[1].rstrip(")") if "seed" in name else name
            meta = {"source": o.name, "provenance": o.provenance}
        else:
            base = set(dkp.elements)
            if not base <= key:
                raise ValueError("unexpected almost-septuple %s" % a.source)
            (w,) = key - base
            q = list(dkp.elements) + [w]
            labels = _src_labels("b", 4) + [ext_label[w]]
            name = "DKP %s" % ("a" if w == Fraction(551, 3080) else "b")
            meta = {"source": a.source, "provenance": a.provenance,
                    "dkp_labels": {"x": ext_label[a.x], "y": ext_label[a.y]}}
        meta.update({"x": fmt(a.x), "y": fmt(a.y), "xy+1": fmt(a.x * a.y + 1)})
        out.append(census(q + [a.x, a.y], labels + ["x", "y"], name=name,
                          kind="almost_septuple", meta=meta))
    order = {"seed 1": 0, "seed 2": 1, "seed 3": 2, "DKP a": 3, "DKP b": 4}
    out.sort(key=lambda c: order.get(c.name, 9))
    return out


def sextuple_objects() -> List[Census]:
    """The 21 sextuples in construction order (checked against known.known_sextuples())."""
    out = []
    g = K.GIBBS_1999_SEXTUPLE
    out.append(census(g.elements, _src_labels("a", 6), name="Gibbs 1999", kind="sextuple",
                      meta={"source": g.name, "provenance": g.provenance}))
    for o in K.ALMOST_SEPTUPLES:
        tag = "seed " + o.name.split("seed ")[1].rstrip(")")
        x, y = sorted(o.extensions)
        for z, lab in ((x, "x"), (y, "y")):
            out.append(census(o.elements + (z,), _src_labels("a", 5) + [lab],
                              name="%s + %s (%s)" % (tag, lab, fmt(z)), kind="sextuple",
                              meta={"source": o.name, "provenance": o.provenance}))
    for o, tag in ((K.GIBBS_2016_QUADRUPLE_SIX, "Gibbs-6"), (K.DKP_2018_QUADRUPLE, "DKP")):
        elab = {x: "e%d" % (i + 1) for i, x in enumerate(o.extensions)}
        for x, y in o.sextuple_pairs:
            x, y = sorted((x, y), key=lambda v: elab[v])
            out.append(census(o.elements + (x, y), _src_labels("b", 4) + [elab[x], elab[y]],
                              name="%s + {%s, %s}" % (tag, elab[x], elab[y]), kind="sextuple",
                              meta={"source": o.name, "provenance": o.provenance}))
    for t in K.FAMILY_GENERATORS:
        for d in K.family_points(t):
            s = K.family_sextuple(t, d)
            if s is None:
                continue
            out.append(census(s, ["t1", "t2", "t3", "d", "e+", "e-"],
                              name="T(%s), d=%s" % (fmt(t), fmt(d) if len(fmt(d)) < 24 else fmt(d)[:20] + "..."),
                              kind="sextuple", meta={"source": "family T(t) of known.py", "t": fmt(t),
                                                     "d": fmt(d), "provenance": K.DERIVED_HERE}))
    want = {frozenset(s.elements) for s in K.known_sextuples()}
    got = [frozenset(c.elements) for c in out]
    if set(got) != want or len(got) != len(want):
        raise AssertionError("sextuple_objects does not match known.known_sextuples()")
    return out


def multi_extension_objects() -> List[Census]:
    """Gibbs's quadruple with 6 quintuple extensions and DKP's with 5 (labels b1..b4, e1..ek)."""
    out = []
    for o, tag in ((K.GIBBS_2016_QUADRUPLE_SIX, "Gibbs-6"), (K.DKP_2018_QUADRUPLE, "DKP-5")):
        labels = _src_labels("b", 4) + _src_labels("e", len(o.extensions))
        out.append(census(o.elements + o.extensions, labels, name=tag, kind="multi_extension",
                          meta={"source": o.name, "provenance": o.provenance}))
    return out


def all_objects() -> Dict[str, List[Census]]:
    return {"sextuple": sextuple_objects(), "almost_septuple": almost_septuple_objects(),
            "multi_extension": multi_extension_objects()}


# ============================================================================
# 7. mechanisms of the almost-septuples
# ============================================================================
def explain_extension(c: Census, z: int, base: Sequence[int]) -> dict:
    """How z extends the base: its relations inside base + {z}, covered/uncovered elements."""
    allowed = set(base) | {z}
    rels = [r for r in c.relations if z in r and set(r) <= allowed]
    covered = set()
    texts = []
    for r in rels:
        others = [i for i in r if i != z]
        covered |= set(others)
        if len(r) == 5:
            omit = [i for i in base if i not in r]
            sign = [s for Q, m, s in c.quadruple_extensions if m == z and set(Q) == set(others)]
            texts.append("%s = e%s(%s)%s" % (c.labels[z], sign[0] if sign else "?", c.lab(others),
                                             " [base minus %s]" % c.lab(omit) if omit else ""))
        elif len(r) == 4:
            sign = [s for T, m, s in c.triple_extensions if m == z and set(T) == set(others)]
            texts.append("%s = d%s(%s)" % (c.labels[z], sign[0] if sign else "?", c.lab(others)))
        else:
            texts.append("%s = %s + %s +- 2r (regular triple)" % (c.labels[z], c.labels[others[0]],
                                                               c.labels[others[1]]))
    uncovered = [i for i in base if i not in covered]
    code = "+".join("R%d" % len(r) for r in sorted(rels, key=lambda r: -len(r))) or "none"
    return {"relations": [c.relation_text(r) for r in rels], "text": texts,
            "covered": [c.labels[i] for i in sorted(covered)],
            "uncovered": [c.labels[i] for i in uncovered],
            "code": "%s cover %d/%d" % (code, len(covered), len(base))}


def hub_analysis(c: Census, base: Sequence[int], ext: Sequence[int]) -> List[dict]:
    """For every triple T of the base: the R-edges of section 2 among the other points.

    Vertices: base - T, the extensions, and "0" (the point S, x = 0).  An edge u - v is a
    regular quintuple T + {u, v}; an edge u - 0 is a regular quadruple T + {u}.  Every
    edge is re-verified with the group law (group_law_check).
    """
    out = []
    rels = set(c.relations)
    pts = [i for i in base] + list(ext)
    for T in combinations(sorted(base), 3):
        others = [i for i in pts if i not in T]
        edges = []
        for u in others:
            if tuple(sorted(T + (u,))) in rels:
                edges.append((c.labels[u], "0"))
        for u, v in combinations(others, 2):
            if tuple(sorted(T + (u, v))) in rels:
                edges.append((c.labels[u], c.labels[v]))
        ext_edges = [e for e in edges if any(c.labels[i] in e for i in ext)]
        out.append({"hub": c.lab(T), "edges": edges, "extension_edges": len(ext_edges)})
    return out


def explanatory_cores(c: Census, base: Optional[Sequence[int]] = None) -> dict:
    """Minimal relation subsets that explain as many squares as all relations do.

    A core is a subset C of the relations with cost_opt(C) = cost_opt(all relations) and
    no proper subset with that property; the relations outside C are then extra
    coincidences (each lowers dimV by one without saving a square).  Returns the cores
    (as relation texts), their size, and delta_opt / delta_Q of each core (assuming the
    core's relations independent, which holds since the full set is independent).
    """
    rels = c.relations
    miss = set(c.missing)
    required = [p for p in combinations(range(c.n), 2) if p not in miss]
    full_cost, _ = min_accidental_squares(c.n, rels, required)
    good: List[Tuple[Idx, ...]] = []
    for k in range(len(rels) + 1):
        for sub in combinations(rels, k):
            if any(set(g) <= set(sub) for g in good):
                continue
            cost, _ = min_accidental_squares(c.n, sub, required)
            if cost == full_cost:
                good.append(sub)
        if good:
            break
    out = []
    for sub in good:
        rec = {"relations": [c.relation_text(r) for r in sub], "size": len(sub),
               "delta_opt": c.n - len(sub) - full_cost}
        if base is not None:
            cq, _ = min_accidental_squares(c.n, sub, required, first=base)
            rec.update({"cost_Q": cq, "delta_Q": c.n - len(sub) - cq})
        out.append(rec)
    return {"full_cost_opt": full_cost, "core_size": len(good[0]) if good else 0,
            "extra_coincidences": len(rels) - (len(good[0]) if good else 0), "cores": out}


def unexplained_squares(c: Census) -> List[Tuple[int, int]]:
    """Square pairs (i, j) (not in c.missing) that no regular structure explains: the pair lies in no
    relation (R3, R4, R5), and {i, j} is not {e_+, e_-} of a sub-quadruple (the G = square case).

    For an almost-septuple these are its accidental squares, including those inside Q (seed 3 has
    a2*a4 + 1 = (437/277)^2 besides a4*x + 1; research note section 0, referee item S4).
    """
    miss = set(c.missing)
    doubles = {(min(p, m), max(p, m)) for _, p, m in c.double_extensions}
    return [(i, j) for i, j in combinations(range(c.n), 2)
            if (i, j) not in miss and (i, j) not in doubles
            and not any(i in r and j in r for r in c.relations)]


def mechanism(c: Census) -> dict:
    """Mechanism record of an almost-septuple census (base = a1..a5, x, y)."""
    base, x, y = list(range(5)), 5, 6
    internal = [c.relation_text(r) for r in c.relations if set(r) <= set(base)]
    hubs = hub_analysis(c, base, (x, y))
    best = max(h["extension_edges"] for h in hubs)
    return {"internal": internal, "x": explain_extension(c, x, base),
            "y": explain_extension(c, y, base),
            "accidental": [c.lab(p, "·") for p in unexplained_squares(c)],
            "best_hubs": [h for h in hubs if h["extension_edges"] == best and best > 0],
            "all_hubs": [h for h in hubs if h["edges"]],
            "cores": explanatory_cores(c, base),
            "dimension": heuristic_dimension(c, base=base)}


# ============================================================================
# 8. multi-extension objects: compatibility graphs
# ============================================================================
def compatibility(c: Census, n_base: int = 4) -> dict:
    """Extensions of the base quadruple, their relations, the compatibility graph and its paths."""
    base = list(range(n_base))
    ext = list(range(n_base, c.n))
    miss = set(c.missing)
    edges = [(u, v) for u, v in combinations(ext, 2) if (u, v) not in miss]
    per_ext = {c.labels[z]: explain_extension(c, z, base) for z in ext}
    paths = [(u, v, w) for v in ext for u, w in combinations(ext, 2)
             if u != v != w and tuple(sorted((u, v))) in edges and tuple(sorted((v, w))) in edges
             and (min(u, w), max(u, w)) not in edges]
    triangles = [t for t in combinations(ext, 3) if all(p in edges for p in combinations(t, 2))]
    return {"extensions": {c.labels[z]: fmt(c.elements[z]) for z in ext},
            "per_extension": per_ext,
            "edges": [(c.labels[u], c.labels[v]) for u, v in edges],
            "almost_septuples": [("base+%s" % c.labels[v], c.labels[u], c.labels[w]) for u, v, w in paths],
            "septuples": [tuple(c.labels[i] for i in t) for t in triangles]}


# ============================================================================
# 9. hypothetical relation patterns on (Q; x, y)
# ============================================================================
PATTERN_VERTICES = 7   # 0..4 = the quintuple, 5 = x, 6 = y


def pattern_candidates(sizes: Sequence[int] = (4, 5)) -> List[Idx]:
    """Hyperedges on {0..6} of the given sizes that do not contain both x = 5 and y = 6.

    A relation containing both x and y would force x*y + 1 to be a square (every relation
    forces all its pairs to be squares, section 1), so it cannot occur in an almost-septuple.
    """
    return [h for k in sizes for h in combinations(range(PATTERN_VERTICES), k)
            if not (5 in h and 6 in h)]


def _pattern_perms() -> List[Tuple[int, ...]]:
    perms = []
    for p in permutations(range(5)):
        for sw in (False, True):
            perms.append(tuple(p) + ((6, 5) if sw else (5, 6)))
    return perms


_PERMS: Optional[List[Tuple[int, ...]]] = None
_EDGES: List[Idx] = []                 # every nonempty subset of {0..6}, in Python tuple order
_EDGE_RANK: Dict[Idx, int] = {}
_EDGE_IMG: List[List[int]] = []        # _EDGE_IMG[k][rank] = rank of the image under _PERMS[k]


def _pattern_tables() -> None:
    """Rank every subset of {0..6} in tuple order and tabulate its image under the 240
    permutations, so that pattern_canonical works on integers (same result as comparing
    the tuples, because the ranking is order-preserving)."""
    global _PERMS, _EDGES, _EDGE_RANK, _EDGE_IMG
    if _PERMS is not None:
        return
    perms = _pattern_perms()
    edges = sorted(h for k in range(1, PATTERN_VERTICES + 1) for h in combinations(range(PATTERN_VERTICES), k))
    rank = {h: i for i, h in enumerate(edges)}
    _EDGE_IMG = [[rank[tuple(sorted(p[v] for v in h))] for h in edges] for p in perms]
    _EDGES, _EDGE_RANK, _PERMS = edges, rank, perms


def pattern_canonical(pattern: Sequence[Idx]) -> Tuple[Idx, ...]:
    """Minimum relabelling under S5 (on the quintuple) x S2 (x <-> y).

    Returns min over the 240 permutations p of sorted(p(h) for h in pattern), comparing
    tuples of sorted index tuples (computed on integer ranks, see _pattern_tables).
    """
    _pattern_tables()
    ids = [_EDGE_RANK[tuple(sorted(h))] for h in pattern]
    if not ids:
        return ()
    best = None
    for img in _EDGE_IMG:
        enc = sorted(img[i] for i in ids)
        if best is None or enc < best:
            best = enc
    return tuple(_EDGES[i] for i in best)


def pattern_consistent(pattern: Sequence[Idx]) -> bool:
    """Necessary conditions for a pattern of relations to be realisable:
      * <= 2 regular quintuples through a 4-set (e_+, e_-), and <= 1 through a 4-set that
        is itself a regular quadruple (then the other regular extension is 0);
      * <= 2 regular quadruples through a triple (d_+, d_-), and <= 1 through a triple that
        is itself a regular triple (then d_- = 0; F_4(a,b,c,0) = F_3);
      * <= 2 regular triples through a pair {u, v} (the third element is u + v +- 2r).
    Patterns without R3 are tested exactly as before (the R3 clauses are then vacuous).
    """
    trips = {tuple(sorted(h)) for h in pattern if len(h) == 3}
    quads = {tuple(sorted(h)) for h in pattern if len(h) == 4}
    for T in combinations(range(PATTERN_VERTICES), 3):
        k = sum(1 for h in quads if set(T) <= set(h))
        if k > 2 or (k > 1 and T in trips):
            return False
    for Q in combinations(range(PATTERN_VERTICES), 4):
        k = sum(1 for h in pattern if len(h) == 5 and set(Q) <= set(h))
        if k > 2 or (k > 1 and Q in quads):
            return False
    if trips:
        for P in combinations(range(PATTERN_VERTICES), 2):
            if sum(1 for h in trips if set(P) <= set(h)) > 2:
                return False
    return True


def pattern_dimension(pattern: Sequence[Idx]) -> dict:
    """delta_opt, delta_Q of a pattern, assuming its relations are independent."""
    required = [p for p in combinations(range(PATTERN_VERTICES), 2) if p != (5, 6)]
    cost_opt, _ = min_accidental_squares(PATTERN_VERTICES, pattern, required)
    cost_q, _ = min_accidental_squares(PATTERN_VERTICES, pattern, required, first=range(5))
    r = len(pattern)
    cov = {}
    for z in (5, 6):
        covered = set()
        for h in pattern:
            if z in h and 11 - z not in h:
                covered |= set(h) - {z}
        cov[z] = len(covered & set(range(5)))
    free = len(required) - f2_rank([idn for h in pattern for idn in square_identities(tuple(h))])
    return {"relations": r, "cost_opt": cost_opt, "delta_opt": PATTERN_VERTICES - r - cost_opt,
            "cost_Q": cost_q, "delta_Q": PATTERN_VERTICES - r - cost_q,
            "cover_x": cov[5], "cover_y": cov[6], "free": free,
            "r3": sum(1 for h in pattern if len(h) == 3)}


def enumerate_patterns(max_relations: int, sizes: Sequence[int] = (4, 5),
                       progress: bool = False, checkpoint: Optional[str] = None) -> Dict[Tuple[Idx, ...], dict]:
    """All relation patterns up to S5 x S2 with <= max_relations hyperedges (orderly growth).

    Every consistent pattern is reached by adding hyperedges one at a time to a smaller
    consistent pattern, and pattern_consistent is hereditary and invariant under the
    group, so growing canonical representatives only is complete.  ``checkpoint``: a JSON
    file; each finished level is saved there and an interrupted run resumes from it.
    """
    cands = pattern_candidates(sizes)
    out: Dict[Tuple[Idx, ...], dict] = {}
    levels: Dict[int, List[Tuple[Idx, ...]]] = {0: [()]}
    if checkpoint and os.path.exists(checkpoint):
        with open(checkpoint) as fh:
            saved = json.load(fh)
        if saved.get("sizes") == list(sizes):
            for k, reps in saved["levels"].items():
                levels[int(k)] = [tuple(tuple(h) for h in rep) for rep in reps]
            for rep, d in saved["dims"]:
                out[tuple(tuple(h) for h in rep)] = d
    if () not in out:
        out[()] = pattern_dimension(())
    for k in range(1, max_relations + 1):
        if k in levels:
            if progress:
                print("  patterns with %d relations: %d classes (checkpoint)" % (k, len(levels[k])), flush=True)
            continue
        nxt: Dict[Tuple[Idx, ...], None] = {}
        for rep in levels[k - 1]:
            for h in cands:
                if h in rep:
                    continue
                can = pattern_canonical(rep + (h,))
                if can in nxt or not pattern_consistent(can):
                    continue
                nxt[can] = None
        levels[k] = list(nxt)
        for can in levels[k]:
            out[can] = pattern_dimension(can)
        if progress:
            print("  patterns with %d relations: %d classes" % (k, len(nxt)), flush=True)
        if checkpoint:
            tmp = checkpoint + ".tmp"
            with open(tmp, "w") as fh:
                json.dump({"sizes": list(sizes), "levels": {str(j): v for j, v in levels.items()},
                           "dims": [[rep, d] for rep, d in out.items()]}, fh)
            os.replace(tmp, checkpoint)
    return {rep: d for rep, d in out.items() if len(rep) <= max_relations}


def census_pattern(c: Census, sizes: Sequence[int] = (4, 5)) -> Tuple[Idx, ...]:
    """The relation pattern of an almost-septuple census (relations of the given sizes), canonicalised."""
    return pattern_canonical([r for r in c.relations if len(r) in sizes])


# ============================================================================
# 10. PARI: triple-curve ranks and heights (optional, cached)
# ============================================================================
DEFAULT_CACHE = os.path.join(os.environ.get("P02_STRUCTURE_CACHE_DIR", "/tmp"),
                             "p02_structure_triple_curves.json")


def _curve_worker(a: str, b: str, c: str, points: Sequence[str], saturation: int, mode: str = "mw") -> dict:
    """Data of E_abc for triple_curve_data (run in a child process).

    mode 'mw': mw.TripleMW (ellrank up to effort 3 with its points, the isogeny class,
    saturation), as in the extension engine; 'light': one ellrank(E, 1); 'points': no rank
    computation.  Every mode returns the torsion structure, the canonical heights of the
    points with the given x (PARI normalisation, 256 bits) and whether one of them has
    infinite order (then the rank is >= 1 whatever the mode).
    """
    from .mw import HEIGHT_BITS, TripleMW, fraction_to_gen, new_pari, triple_model
    pari = new_pari()
    A, B, C = Fraction(a), Fraction(b), Fraction(c)
    ainvs, D, k = triple_model(A, B, C)
    E = pari.ellinit(ainvs)
    out: dict = {"mode": mode, "saturation": saturation}
    if mode == "mw":
        mw = TripleMW(A, B, C, pari=pari, saturation_bound=saturation)
        out.update({"rank": [mw.rank_lower, mw.rank_upper], "certified": mw.rank_certified})
    elif mode == "light":
        pari.setrand(1)
        rk = pari.ellrank(E, 1)
        out.update({"rank": [int(rk[0]), int(rk[1])], "certified": len(rk[3]) == int(rk[1])})
    elif mode != "points":
        raise ValueError("unknown mode %r" % mode)
    out["torsion"] = [int(v) for v in pari.elltors(E)[1]]
    heights, infinite = {}, False
    for x in points:
        x = Fraction(x)
        f = (A * x + 1) * (B * x + 1) * (C * x + 1)
        y = rational_sqrt(f)
        if y is None:
            heights[fmt(x)] = None
            continue
        P = pari([fraction_to_gen(pari, k * x), fraction_to_gen(pari, D * k * y)])
        if not pari.ellisoncurve(E, P):
            raise AssertionError("point not on the curve")
        heights[fmt(x)] = float(pari.ellheight(E, P, precision=HEIGHT_BITS))
        infinite |= int(pari.ellorder(E, P)) == 0
    out["heights"] = heights
    out["infinite_order_point"] = infinite
    return out


def _run_worker(T, pts: Sequence[str], saturation: int, mode: str, timeout: float) -> dict:
    cmd = [sys.executable, "-c",
           "import json,sys; from src.p02.structure import _curve_worker as w; "
           "print(json.dumps(w(%r, %r, %r, %r, %d, %r)))" % (fmt(T[0]), fmt(T[1]), fmt(T[2]), list(pts),
                                                              saturation, mode)]
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout, cwd=_repo_root())
        res = json.loads(proc.stdout.decode().strip().splitlines()[-1])
    except subprocess.TimeoutExpired:
        res = {"error": "timeout %gs (mode %s)" % (timeout, mode)}
    except Exception as ex:  # pragma: no cover - PARI missing etc.
        res = {"error": "failed (mode %s): %s" % (mode, ex)}
    res["seconds"] = round(time.time() - t0, 2)
    return res


def triple_curve_data(triples: Sequence[Tuple[Fraction, Fraction, Fraction]],
                      points: Dict[Tuple[str, str, str], List[str]], cache: str = DEFAULT_CACHE,
                      timeout: float = 120.0, saturation: int = 100, verbose: bool = False,
                      mode: str = "mw", fallback_timeout: float = 60.0) -> dict:
    """{(a,b,c) as strings: data} with rank bounds, torsion and canonical heights of given points.

    Each curve is computed in a child process (time limit ``timeout`` s, mode as in
    _curve_worker) and the JSON cache is rewritten after every curve, so an interrupted run
    resumes.  A cached curve that lacks some requested heights only gets those heights
    (mode 'points').  If the rank computation times out, the 'points' mode is run instead
    (time limit ``fallback_timeout``): the entry then has no rank, only
    "infinite_order_point" (rank >= 1 if true) and the error message.
    """
    data = {}
    if os.path.exists(cache):
        with open(cache) as fh:
            data = json.load(fh)
    for T in triples:
        key = ",".join(fmt(v) for v in T)
        pts = sorted(set(points.get(tuple(fmt(v) for v in T), [])))
        have = data.get(key)
        if have is not None and set(pts) <= set(have.get("heights", {})):
            continue
        if have is not None and ("rank" in have or "error" in have):
            missing = [x for x in pts if x not in have.get("heights", {})]
            res = _run_worker(T, missing, saturation, "points", fallback_timeout)
            if "error" not in res:
                have.setdefault("heights", {}).update(res["heights"])
                have["infinite_order_point"] = bool(have.get("infinite_order_point")) or res["infinite_order_point"]
                have.setdefault("torsion", res["torsion"])
            else:
                have["heights_error"] = res["error"]
                for x in missing:
                    have.setdefault("heights", {})[x] = None
            res = have
        else:
            res = _run_worker(T, pts, saturation, mode, timeout)
            if "error" in res:
                fb = _run_worker(T, pts, saturation, "points", fallback_timeout)
                if "error" not in fb:
                    fb["error"], fb["seconds"] = res["error"], res["seconds"] + fb["seconds"]
                    res = fb
        data[key] = res
        with open(cache + ".tmp", "w") as fh:
            json.dump(data, fh, indent=0, sort_keys=True)
        os.replace(cache + ".tmp", cache)
        if verbose:
            print("  curve %s: %s" % (key[:60], {k: v for k, v in res.items() if k != "heights"}), flush=True)
    return data


def _repo_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def almost_septuple_curves(c: Census, data: dict) -> dict:
    """Ranks of E_T for the 10 triples T of the base and heights of x, y on them."""
    rows = []
    for T in combinations(range(5), 3):
        key = ",".join(fmt(c.elements[i]) for i in T)
        d = data.get(key, {})
        h = d.get("heights", {})
        rows.append({"T": c.lab(T), "rank": d.get("rank"), "torsion": d.get("torsion"),
                     "certified": d.get("certified"), "error": d.get("error"),
                     "h_x": h.get(fmt(c.elements[5])), "h_y": h.get(fmt(c.elements[6]))})
    ranks = [r["rank"][1] for r in rows if r["rank"] and r["rank"][0] == r["rank"][1]]
    m = min(ranks) if ranks else None
    return {"rows": rows, "min_rank": m, "argmin": [r["T"] for r in rows if r["rank"] and r["rank"][1] == m]}


def object_curve_requests(c: Census) -> List[Tuple[Idx, List[int]]]:
    """(triple T, elements z whose points P_z on E_T get a canonical height) for an object.

    sextuple: all 20 triples, z = the other three elements;
    almost_septuple: the 30 triples not containing both x and y, z in {x, y} when z is
        compatible with T (as in the table of the research note);
    multi_extension: the 4 triples of the base quadruple, z = the fourth base element and
        every extension.
    """
    out = []
    miss = set(c.missing)
    if c.kind == "multi_extension":
        triples = list(combinations(range(4), 3))
    else:
        triples = [T for T in combinations(range(c.n), 3) if not any(p in miss for p in combinations(T, 2))]
    for T in triples:
        zs = [z for z in range(c.n) if z not in T
              and not any((min(i, z), max(i, z)) in miss for i in T)]
        if c.kind == "almost_septuple":
            zs = [z for z in zs if z in (5, 6)]
        out.append((T, zs))
    return out


def object_curve_summary(c: Census, data: dict) -> dict:
    """Ranks of the triple curves of an object (see object_curve_requests) and heights.

    A row's rank is 'exact' when ellrank's bounds agree.  A row without a rank computation
    (timeout; see triple_curve_data) still has the lower bound 1 when one of its points has
    infinite order.  min_rank is the least exact rank; it is 'determined' (the minimum over
    all triples of the object) when no other row can go below it, i.e. every row has a
    lower bound >= min_rank.  For almost-septuples the minimum over the 10 triples of Q is
    also given.
    """
    rows = []
    for T, zs in object_curve_requests(c):
        key = ",".join(fmt(c.elements[i]) for i in T)
        d = data.get(key, {})
        h = d.get("heights", {})
        rank = d.get("rank")
        lower = max(rank[0] if rank else 0, 1 if d.get("infinite_order_point") else 0)
        rows.append({"T": c.lab(T), "idx": T, "rank": rank, "lower": lower,
                     "exact": bool(rank) and rank[0] == rank[1], "torsion": d.get("torsion"),
                     "error": d.get("error"), "mode": d.get("mode", "mw") if d else None,
                     "heights": {c.labels[z]: h.get(fmt(c.elements[z])) for z in zs}})
    exact = [r for r in rows if r["exact"]]
    m = min((r["rank"][0] for r in exact), default=None)
    hist: Dict[str, int] = {}
    for r in rows:
        k = ("%d" % r["rank"][0]) if r["exact"] else (">=%d" % r["lower"] if not r["rank"]
                                                        else "[%d,%d]" % tuple(r["rank"]))
        hist[k] = hist.get(k, 0) + 1
    # argmin lists the exact rows only; a row that is not exact but has lower bound m may attain the
    # minimum too, so "attained only at argmin" needs argmin_complete (referee item S20)
    undecided = [r["T"] for r in rows if not r["exact"] and m is not None and r["lower"] <= m
                 and (not r["rank"] or r["rank"][1] >= m)]
    out = {"rows": rows, "min_rank": m, "argmin": [r["T"] for r in exact if r["rank"][0] == m],
           "argmin_undecided": undecided, "argmin_complete": m is not None and not undecided,
           "min_rank_determined": m is not None and all(r["lower"] >= m for r in rows),
           "rank_histogram": dict(sorted(hist.items())), "not_exact": [r["T"] for r in rows if not r["exact"]],
           "naive_height_max": max(naive_height(v) for v in c.elements)}
    if c.kind == "almost_septuple":
        qrows = [r for r in exact if max(r["idx"]) < 5]
        mq = min((r["rank"][0] for r in qrows), default=None)
        out.update({"min_rank_Q": mq, "argmin_Q": [r["T"] for r in qrows if r["rank"][0] == mq]})
    return out


def order_r_search(n_values: int = 80, extra_pairs: Sequence[Tuple[Fraction, Fraction]] = (),
                   pari=None) -> dict:
    """Grid search for Diophantine triples whose point R has order 3 or 4 (section 2).

    Triples are parametrised by (a, r, m): b = (r^2 - 1)/a, and c on the conic
    {ac+1, bc+1 squares} through c = 0: k = (2a - 2bm)/(bm^2 - a), s = 1 + mk,
    c = (s^2 - 1)/a.  For every (a, r) in the grid (the first n_values rationals p/q,
    |p| <= 9, 1 <= q <= 7, ordered by |p| + q) plus ``extra_pairs``, the numerator of
    disc G (order 3) resp. of x(2R) - (-1/v) for v in {a, b, c} (order 4) is factored over
    Q in PARI and every rational root m is turned into a triple.  Triples with a zero
    square are skipped.  Each hit is re-checked exactly: order of R by the group law.
    Returns {"order3": [...], "order4": [...], "pairs": number of (a, r) tried}; each hit is
    (a, b, c, regular?, order).  EXPERIMENTAL_SIGNAL: a finite grid, no completeness claim.
    """
    if pari is None:
        from .mw import new_pari
        pari = new_pari()
    vals = sorted({Fraction(p, q) for p in range(-9, 10) for q in range(1, 8) if p != 0},
                  key=lambda v: (abs(v.numerator) + v.denominator, v))[:n_values]
    pairs = list(extra_pairs) + [(a, r) for a in vals for r in vals]
    m = pari("m")
    found = {3: {}, 4: {}}
    for a, rr in pairs:
        a, rr = Fraction(a), Fraction(rr)
        b = (rr * rr - 1) / a
        if b == 0 or b == a:
            continue
        A_, B_ = pari(str(a)), pari(str(b))
        k = (2 * A_ - 2 * B_ * m) / (B_ * m ** 2 - A_)
        s = 1 + m * k
        c = (s ** 2 - 1) / A_
        AA, BB, CC = A_ * B_ * c, A_ * B_ + A_ * c + B_ * c, A_ + B_ + c
        disc = (CC + 3 * AA) ** 2 - (AA ** 2 + 1) * (CC ** 2 - 4 * BB - 3)
        xr = 1 / AA
        fx = AA * xr ** 3 + BB * xr ** 2 + CC * xr + 1
        fp = 3 * AA * xr ** 2 + 2 * BB * xr + CC
        x2 = (fp ** 2 / (4 * fx) - BB) / AA - 2 * xr
        targets = [(3, pari.numerator(disc))] + [(4, pari.numerator(x2 + 1 / v)) for v in (A_, B_, c)]
        for order, poly in targets:
            if poly == 0:
                continue
            fac = pari.factor(poly)
            for i in range(int(pari.matsize(fac)[0])):
                g = fac[i, 0]
                if pari.poldegree(g) != 1:
                    continue
                mv = Fraction(str(-pari.polcoef(g, 0) / pari.polcoef(g, 1)))
                den = b * mv * mv - a
                if den == 0:
                    continue
                kv = (2 * a - 2 * b * mv) / den
                cv = ((1 + mv * kv) ** 2 - 1) / a
                if cv == 0 or cv in (a, b) or any(u * v == -1 for u, v in ((a, b), (a, cv), (b, cv))):
                    continue
                if not is_diophantine_tuple((a, b, cv)):
                    continue
                E = InducedCurve(a, b, cv)
                o = point_order(E, r_point(a, b, cv))
                key = frozenset((a, b, cv))
                if o == order and key not in found[order]:
                    found[order][key] = (a, b, cv, regularity_form([a, b, cv]) == 0, o)
    return {"pairs": len(pairs), "order3": list(found[3].values()), "order4": list(found[4].values())}


def naive_height(x: Fraction) -> float:
    import math
    x = Fraction(x)
    return math.log(max(abs(x.numerator), x.denominator))


# ============================================================================
# 11. symbolic proofs (sympy)
# ============================================================================
def symbolic_checks() -> Dict[str, bool]:
    """sympy proofs of the identities of sections 1 and 2.  Every value should be True."""
    import sympy as sp

    a, b, c, d, e, x = sp.symbols("a b c d e x")
    out = {}

    def es(vs, k):
        return sp.Add(*[sp.Mul(*cm) for cm in combinations(vs, k)]) if k <= len(vs) else 0

    def form(vs):
        s = [None] + [es(vs, k) for k in range(1, 6)]
        return (s[1] - s[5]) ** 2 - 4 * (s[2] + s[4] + 1)

    F3, F4, F5 = form([a, b, c]), form([a, b, c, d]), form([a, b, c, d, e])
    p = a * b * c * d
    num = (a + b + c + d) * (p + 1) + 2 * (a * b * c + a * b * d + a * c * d + b * c * d)
    out["F3 = (c-a-b)^2 - 4(ab+1)"] = sp.expand(F3 - ((c - a - b) ** 2 - 4 * (a * b + 1))) == 0
    out["F4 = (a+b-c-d)^2 - 4(ab+1)(cd+1)"] = sp.expand(
        F4 - ((a + b - c - d) ** 2 - 4 * (a * b + 1) * (c * d + 1))) == 0
    out["F4 = (d-a-b-c-2abc)^2 - 4(ab+1)(ac+1)(bc+1)"] = sp.expand(
        F4 - ((d - a - b - c - 2 * a * b * c) ** 2 - 4 * (a * b + 1) * (a * c + 1) * (b * c + 1))) == 0
    out["F5 = Dujella split relation"] = sp.expand(
        F5 - ((a * b * c * d * e + 2 * a * b * c + a + b + c - d - e) ** 2
              - 4 * (a * b + 1) * (a * c + 1) * (b * c + 1) * (d * e + 1))) == 0
    out["F5 = (p-1)^2 e^2 - 2 num e + F4"] = sp.expand(F5 - ((p - 1) ** 2 * e ** 2 - 2 * num * e + F4)) == 0
    out["F5(e=0) = F4, F4(d=0) = F3"] = (sp.expand(F5.subs(e, 0) - F4) == 0 and sp.expand(F4.subs(d, 0) - F3) == 0)

    # group law on y^2 = f(x) = A x^3 + B x^2 + C x + 1: for points P1, P2 (x1 != x2)
    # x(P1+P2) + x(P1-P2) = [(l+^2 + l-^2) - 2B]/A - 2(x1+x2), l+- = (+-y2 - y1)/(x2 - x1);
    # l+^2 + l-^2 = 2(y1^2 + y2^2)/(x2-x1)^2, l+^2 l-^2 = (y2^2 - y1^2)^2/(x2-x1)^4.
    A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
    f = lambda t: A * t ** 3 + B * t ** 2 + C * t + 1  # noqa: E731

    def sum_prod(x1, x2):
        Y1, Y2 = f(x1), f(x2)
        dx2 = (x2 - x1) ** 2
        ssum = 2 * (Y1 + Y2) / dx2
        sprod = (Y2 - Y1) ** 2 / dx2 ** 2
        s0 = x1 + x2
        tot = (ssum - 2 * B) / A - 2 * s0
        # product of (l+^2 - B)/A - s0 and (l-^2 - B)/A - s0
        prod = (sprod - B * ssum + B ** 2) / A ** 2 - s0 * (ssum - 2 * B) / A + s0 ** 2
        return sp.together(tot), sp.together(prod)

    xr = 1 / A
    ssum, sprod = sum_prod(sp.Integer(0), xr)                       # R +- S
    out["d+ + d- = x(R+S) + x(R-S)"] = sp.simplify(ssum - 2 * (a + b + c + 2 * a * b * c)) == 0
    out["d+ d- = x(R+S) x(R-S)"] = sp.simplify(sprod - (C ** 2 - 4 * B - 4)) == 0
    ssum, sprod = sum_prod(d, xr)                                   # P_d +- R
    out["e+ + e- = x(P+R) + x(P-R)"] = sp.simplify(ssum - 2 * num / (p - 1) ** 2) == 0
    out["e+ e- = x(P+R) x(P-R)"] = sp.simplify(sprod - F4 / (p - 1) ** 2) == 0
    # R in 2E: in the monic model X = A x, X - e1 = X + bc = bc(ax + 1); at x = 1/A this is bc + 1
    out["R in 2E: bc(a/A + 1) = bc + 1"] = sp.simplify(b * c * (a * xr + 1) - (b * c + 1)) == 0
    # psi_3(1/A) and disc_d G
    ff = f(x)
    psi3 = sp.expand(2 * ff * sp.diff(ff, x, 2) - sp.diff(ff, x) ** 2)
    discG = (C + 3 * A) ** 2 - (A ** 2 + 1) * (C ** 2 - 4 * B - 3)
    out["psi3(x(R)) = discG/A^2"] = sp.simplify(psi3.subs(x, xr) - discG / A ** 2) == 0
    # order 4 with 2R = (-1/a, 0)
    lam2 = sp.diff(ff, x).subs(x, xr) ** 2 / (4 * ff.subs(x, xr))
    x2R = (lam2 - B) / A - 2 * xr
    w = a ** 2 * b * c - a * b ** 2 * c - a * b * c ** 2 - 2 * b * c - 1
    out["x(2R) + 1/a = w^2 / (4abc(ab+1)(ac+1)(bc+1))"] = sp.simplify(
        x2R + 1 / a - w ** 2 / (4 * a * b * c * (a * b + 1) * (a * c + 1) * (b * c + 1))) == 0
    # order 4 on regular triples: b = (r^2-1)/a, c = a + b + 2r, and w_c (the order-4 form
    # with the roles of a and c exchanged, i.e. 2R = (-1/c, 0)) satisfies
    # a w_c = 2r(r^2-1) a^2 + (4r^4 - 6r^2 + 1) a + 2r(r^2-1)^2, of discriminant -4r^4+4r^2+1.
    r = sp.Symbol("r")
    bb = (r ** 2 - 1) / a
    cc = a + bb + 2 * r
    w_c = cc ** 2 * a * bb - cc * a * bb ** 2 - cc * a ** 2 * bb - 2 * a * bb - 1
    quad = 2 * r * (r ** 2 - 1) * a ** 2 + (4 * r ** 4 - 6 * r ** 2 + 1) * a + 2 * r * (r ** 2 - 1) ** 2
    out["regular triples: a w_c = 2r(r^2-1)a^2 + (4r^4-6r^2+1)a + 2r(r^2-1)^2"] = \
        sp.simplify(a * w_c - quad) == 0
    out["its discriminant in a is -4r^4 + 4r^2 + 1"] = sp.expand(
        (4 * r ** 4 - 6 * r ** 2 + 1) ** 2 - 4 * 2 * r * (r ** 2 - 1) * 2 * r * (r ** 2 - 1) ** 2
        - (-4 * r ** 4 + 4 * r ** 2 + 1)) == 0
    # parametrisation of C8 by Y^2 = X^3 + X^2 + X + 1: r = Y/(1+X^2), so r^2 = (X+1)/(X^2+1)
    X = sp.Symbol("X")
    r2 = (X + 1) / (X ** 2 + 1)
    s_ = (X ** 2 + 2 * X - 1) / (X ** 2 + 1)
    out["C8: -4r^4 + 4r^2 + 1 = ((X^2+2X-1)/(X^2+1))^2 on Y^2 = X^3+X^2+X+1"] = sp.simplify(
        -4 * r2 ** 2 + 4 * r2 + 1 - s_ ** 2) == 0
    return out


# ============================================================================
# 12. reports
# ============================================================================
def relation_table(c: Census) -> List[str]:
    lines = []
    for T, m, s in c.triple_extensions:
        lines.append("d%s(%s) = %s" % (s, c.lab(T), c.labels[m]))
    for r in c.regular_triples:
        lines.append("R3{%s}  (regular triple)" % c.lab(r))
    for Q in c.regular_quadruples:
        lines.append("R4{%s}  (regular quadruple; e_- or e_+ is 0)" % c.lab(Q))
    for Q, m, s in c.quadruple_extensions:
        lines.append("e%s(%s) = %s" % (s, c.lab(Q), c.labels[m]))
    for P in c.regular_quintuples:
        lines.append("R5{%s}  (regular quintuple; all 5 members extend, 10/10 splits)" % c.lab(P))
    return lines


MARKDOWN_BEGIN = "<!-- BEGIN GENERATED: python3 -m src.p02.structure --markdown -->"
MARKDOWN_END = "<!-- END GENERATED -->"


def _md_join(items: Sequence[str]) -> str:
    return "; ".join(items) if items else "none"


def markdown_object(c: Census) -> List[str]:
    """The census record of one object as Markdown lines (exact; re-derived by the tests)."""
    kind = {"sextuple": "sextuple", "almost_septuple": "almost-septuple (Q = first five; x, y)",
            "multi_extension": "quadruple b1..b4 with its quintuple extensions e_i"}[c.kind]
    lines = ["**%s** · `%s` · %s" % (c.name, type_signature(c), kind), ""]
    lines.append("- elements: " + ", ".join("%s = %s" % (lab, fmt(v)) for lab, v in zip(c.labels, c.elements)))
    lines.append("- non-square pairs: " + _md_join(["%s·%s" % (c.labels[i], c.labels[j]) for i, j in c.missing]))
    lines.append("- d-extensions m = d±(T): " + _md_join(
        ["d%s(%s) = %s" % (s, c.lab(T), c.labels[m]) for T, m, s in c.triple_extensions]))
    trip = []
    for T in c.regular_triples:
        a, b, cc = (c.elements[i] for i in T)
        for u, v, w in ((T[0], T[1], T[2]), (T[0], T[2], T[1]), (T[1], T[2], T[0])):
            r = rational_sqrt(c.elements[u] * c.elements[v] + 1)
            for sgn, name in ((1, "+"), (-1, "-")):
                if c.elements[w] == c.elements[u] + c.elements[v] + 2 * sgn * r:
                    trip.append("%s = %s + %s %s 2√(%s·%s+1)" % (c.labels[w], c.labels[u], c.labels[v], name,
                                                               c.labels[u], c.labels[v]))
    lines.append("- regular triples: " + _md_join(trip))
    zero = {Q: s for Q, s in c.zero_extensions}
    lines.append("- regular quadruples (the other regular extension is 0): " + _md_join(
        ["{%s} (e%s = 0)" % (c.lab(Q), zero.get(Q, "?")) for Q in c.regular_quadruples]))
    lines.append("- e-extensions m = e±(Q): " + _md_join(
        ["e%s(%s) = %s" % (s, c.lab(Q), c.labels[m]) for Q, m, s in c.quadruple_extensions]))
    lines.append("- regular quintuples: " + _md_join(["{%s}" % c.lab(P) for P in c.regular_quintuples]))
    both = {Q for Q, _, _ in c.double_extensions}
    regq = set(c.regular_quadruples)
    lines.append("- non-regular sub-quadruples with e₊e₋+1 = □ (G a square; regular ones always have G = (p-1)²): "
                 + _md_join(["{%s}%s" % (c.lab(Q), " (both e± are elements)" if Q in both else "")
                             for Q in c.dkms_quadruples if Q not in regq]))
    lines.append("- square pairs in no relation (no R3, R4, R5 contains the pair, and it is not {e₊, e₋} of a "
                 "sub-quadruple): " + _md_join(["%s·%s" % (c.labels[i], c.labels[j])
                                               for i, j in unexplained_squares(c)]))
    base = list(range(5)) if c.kind == "almost_septuple" else None
    dim = heuristic_dimension(c, base=base)
    lines.append("- dimV = %d (Jacobian rank %d of %d relations), free square classes k = %d, "
                 "cost_opt %d → δ_opt %d%s" % (dim["dimV"], dim["rank"], dim["relations"], dim["free_classes"],
                                              dim["cost_opt"], dim["delta_opt"],
                                              ", cost_Q %d → δ_Q %d" % (dim["cost_Q"], dim["delta_Q"])
                                              if "cost_Q" in dim else ""))
    lines.append("")
    return lines


def markdown_appendix(objs: Optional[Dict[str, List[Census]]] = None) -> str:
    """Appendix A of the research note: every object, in the order almost-septuples,
    sextuples, multi-extension quadruples (between MARKDOWN_BEGIN and MARKDOWN_END)."""
    objs = objs or all_objects()
    lines = [MARKDOWN_BEGIN, ""]
    for kind, title in (("almost_septuple", "A.1 The 5 almost-septuples"), ("sextuple", "A.2 The 21 sextuples"),
                        ("multi_extension", "A.3 The two quadruples with several quintuple extensions")):
        lines += ["### %s" % title, ""]
        for c in objs[kind]:
            lines += markdown_object(c)
    lines.append(MARKDOWN_END)
    return "\n".join(lines) + "\n"


def certificates() -> List[dict]:
    """Every object of the census as a verifier certificate (with the expected verdict)."""
    out = []
    objs = all_objects()
    for c in objs["sextuple"]:
        out.append({"elements": [fmt(v) for v in c.elements], "note": c.name, "size": 6,
                    "expect": "ACCEPT"})
    for c in objs["almost_septuple"]:
        out.append({"elements": [fmt(v) for v in c.elements], "note": c.name, "size": 7,
                    "expect": "REJECT", "nonsquare": [[6, 7]]})
    for c in objs["multi_extension"]:
        for z in range(4, c.n):
            out.append({"elements": [fmt(v) for v in c.elements[:4]] + [fmt(c.elements[z])],
                        "note": "%s base + %s" % (c.name, c.labels[z]), "size": 5, "expect": "ACCEPT"})
    for rec in order4_family(8):
        out.append({"elements": [fmt(v) for v in rec["triple"]],
                    "note": "regular triple with R of order 4, n = %d" % rec["n"], "size": 3, "expect": "ACCEPT"})
    return out


def run_report(args) -> dict:
    objs = all_objects()
    report = {"objects": {}, "types": {}, "mechanisms": {}, "multi": {}}
    bad = 0
    print("== P02 regular-substructure census ==")
    groups: Dict[str, List[str]] = {}
    for kind in ("sextuple", "almost_septuple", "multi_extension"):
        for c in objs[kind]:
            probs = census_consistency(c)
            bad += bool(probs)
            ts = type_signature(c)
            groups.setdefault(str(ts), []).append(c.name)
            dim = heuristic_dimension(c, base=list(range(5)) if kind == "almost_septuple" else None)
            rec = {"kind": kind, "elements": [fmt(v) for v in c.elements], "labels": list(c.labels),
                   "missing": [c.lab(p, "-") for p in c.missing], "type": str(ts),
                   "relations": [c.relation_text(r) for r in c.relations],
                   "table": relation_table(c), "dkms_quadruples": [c.lab(q) for q in c.dkms_quadruples],
                   "dimension": dim, "consistency": probs or "ok"}
            report["objects"][c.name] = rec
            print("\n[%s] %s   type %s   %s" % (kind, c.name, ts, "OK" if not probs else "PROBLEMS: %s" % probs))
            print("   " + "  ".join("%s=%s" % (l, fmt(v) if len(fmt(v)) <= 30 else fmt(v)[:27] + "...")
                                    for l, v in zip(c.labels, c.elements)))
            print("   relations: %s" % (", ".join(rec["relations"]) or "none"))
            extra = []
            if c.twin_d_triples:
                extra.append("twin-d: " + ", ".join("{%s}+{%s,%s}" % (c.lab(T), c.labels[a], c.labels[b])
                                                     for T, a, b in c.twin_d_triples))
            if c.double_extensions:
                extra.append("double e: " + ", ".join("{%s}+{%s,%s}" % (c.lab(Q), c.labels[a], c.labels[b])
                                                       for Q, a, b in c.double_extensions))
            if extra:
                print("   " + "; ".join(extra))
            if args.verbose:
                for line in rec["table"]:
                    print("      " + line)
            print("   dimV = %d (rank %d of %d relations), free square classes %d, cost_opt %d -> delta_opt %d%s"
                  % (dim["dimV"], dim["rank"], dim["relations"], dim["free_classes"], dim["cost_opt"], dim["delta_opt"],
                     ", cost_Q %d -> delta_Q %d" % (dim["cost_Q"], dim["delta_Q"]) if "cost_Q" in dim else ""))
            if kind == "almost_septuple":
                mech = mechanism(c)
                report["mechanisms"][c.name] = {k: v for k, v in mech.items() if k != "dimension"}
                print("   Q internal: %s" % (", ".join(mech["internal"]) or "none"))
                for z in ("x", "y"):
                    e = mech[z]
                    print("   %s = %s: %s; uncovered %s" % (z, c.meta[z], "; ".join(e["text"]) or "irregular",
                                                            e["uncovered"] or "none"))
                print("   accidental squares (pairs in no relation, inside Q too): %s"
                      % (", ".join(mech["accidental"]) or "none"))
                for h in mech["best_hubs"]:
                    print("   hub {%s}: R-edges %s" % (h["hub"], h["edges"]))
                co = mech["cores"]
                print("   explanatory cores (%d relations, %d extra coincidence(s), cost_opt %d):"
                      % (co["core_size"], co["extra_coincidences"], co["full_cost_opt"]))
                for core in co["cores"]:
                    print("      %s  -> delta_opt %d, delta_Q %d" % (", ".join(core["relations"]),
                                                                    core["delta_opt"], core["delta_Q"]))
            if kind == "multi_extension":
                comp = compatibility(c)
                report["multi"][c.name] = comp
                print("   compatibility edges: %s" % comp["edges"])
                print("   almost-septuples (paths): %s ; septuples (triangles): %s"
                      % (comp["almost_septuples"], comp["septuples"]))
                for lab, e in comp["per_extension"].items():
                    print("   %s = %s: %s" % (lab, comp["extensions"][lab][:40],
                                            "; ".join(e["text"]) or "irregular (no relation with the base)"))
    print("\n== regular triples with R of order 4 (S of order 8), from nG on Y^2 = X^3+X^2+X+1 ==")
    fam4 = order4_family(8)
    report["order4_family"] = []
    for rec in fam4:
        ok4 = rec["diophantine"] and rec["regular"] and not rec["zero_square"] and rec["order_R"] == 4 \
            and rec["order_S"] == 8
        bad += not ok4
        report["order4_family"].append({"n": rec["n"], "triple": [fmt(v) for v in rec["triple"]], "ok": ok4})
        shown = ", ".join(fmt(v) if len(fmt(v)) < 40 else fmt(v)[:37] + "..." for v in rec["triple"])
        print("  n=%d  %s  %s" % (rec["n"], "OK (Diophantine, regular, ord R = 4, ord S = 8)" if ok4 else "FAIL", shown))
    print("\n== types ==")
    for ts, names in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print("  %-40s %d: %s" % (ts, len(names), ", ".join(names)))
    report["types"] = groups
    if args.pari:
        kinds = ("almost_septuple",) if args.pari_scope == "almost" else ("almost_septuple", "sextuple",
                                                                          "multi_extension")
        print("\n== triple curves (PARI, cached in %s; scope %s) ==" % (args.cache, args.pari_scope))
        triples, pts = [], {}
        for kind in kinds:
            for c in objs[kind]:
                for T, zs in object_curve_requests(c):
                    key = tuple(fmt(c.elements[i]) for i in T)
                    if key not in pts:
                        triples.append(tuple(c.elements[i] for i in T))
                    pts.setdefault(key, [])
                    pts[key] += [fmt(c.elements[z]) for z in zs]
        data = triple_curve_data(triples, pts, cache=args.cache, timeout=args.timeout, verbose=args.verbose,
                                 mode=args.pari_mode)
        report["curves"] = {}
        for c in objs["almost_septuple"]:
            cur = almost_septuple_curves(c, data)
            report["curves"][c.name] = cur
            print("  %s: min rank over the 10 triples of Q = %s at %s" % (c.name, cur["min_rank"], cur["argmin"]))
            for r in cur["rows"]:
                print("     T={%s}: rank %s torsion %s  h(x)=%s h(y)=%s" % (
                    r["T"], r["rank"], r["torsion"],
                    "%.3f" % r["h_x"] if r["h_x"] is not None else "-",
                    "%.3f" % r["h_y"] if r["h_y"] is not None else "-"))
        report["object_curves"] = {}
        for kind in kinds:
            for c in objs[kind]:
                summ = object_curve_summary(c, data)
                report["object_curves"][c.name] = {k: v for k, v in summ.items() if k != "rows"}
                print("  [%s] %s: min rank %s%s at %s%s; ranks %s; max naive height %.2f" % (
                    kind, c.name, summ["min_rank"], "" if summ["min_rank_determined"] else " (NOT determined)",
                    summ["argmin"], "" if not summ["argmin_undecided"] else
                    " (possibly also at %s: lower bound = min, rank not exact)" % summ["argmin_undecided"],
                    summ["rank_histogram"], summ["naive_height_max"]))
                if args.verbose or kind == "multi_extension":
                    for r in summ["rows"]:
                        if kind != "multi_extension" and r["T"] not in summ["argmin"]:
                            continue
                        print("     T={%s}: rank %s torsion %s  heights %s" % (
                            r["T"], r["rank"], r["torsion"],
                            {k: (round(v, 3) if v is not None else None) for k, v in r["heights"].items()}))
    if args.patterns:
        print("\n== hypothetical relation patterns on (Q; x, y), <= %d relations ==" % args.patterns)
        sizes = tuple(int(ch) for ch in args.pattern_sizes)
        print("   relation sizes %s" % (sizes,))
        pats = enumerate_patterns(args.patterns, sizes=sizes, progress=True, checkpoint=args.pattern_checkpoint)
        report["patterns"] = summarize_patterns(pats, known_patterns(objs["almost_septuple"], sizes))
        for line in report["patterns"]["lines"]:
            print("  " + line)
    if args.symbolic:
        print("\n== symbolic identities (sympy) ==")
        res = symbolic_checks()
        report["symbolic"] = res
        for k, v in res.items():
            print("  %-4s %s" % ("OK" if v else "FAIL", k))
            bad += not v
    report["ok"] = bad == 0
    return report


def pattern_text(pat: Sequence[Idx]) -> str:
    names = ["q1", "q2", "q3", "q4", "q5", "x", "y"]
    return " ".join("R%d{%s}" % (len(h), ",".join(names[v] for v in h)) for h in pat)


def pattern_composition(pat: Sequence[Idx]) -> str:
    """'aR3 bR4 cR5' plus ' +Qint' if some relation lies inside the quintuple Q = {0..4}."""
    k = [sum(1 for h in pat if len(h) == s) for s in (3, 4, 5)]
    qint = any(max(h) < 5 for h in pat)
    return "%dR3 %dR4 %dR5%s" % (k[0], k[1], k[2], " +Qint" if qint else "")


def summarize_patterns(pats: Dict[Tuple[Idx, ...], dict], known: Dict[Tuple[Idx, ...], List[str]]) -> dict:
    """Summary of an enumeration: counts by (delta_Q, delta_opt), the known patterns, and the
    optimal fully explained classes (x and y each covered on all of Q), marked SEEN (as the
    full pattern or an explanatory core of a known almost-septuple) or UNSEEN; the
    self-squaring classes (free square classes = 0) with the fewest relations, by composition."""
    by: Dict[Tuple[int, int], int] = {}
    for d in pats.values():
        by[(d["delta_Q"], d["delta_opt"])] = by.get((d["delta_Q"], d["delta_opt"]), 0) + 1
    levels: Dict[int, int] = {}
    for pat in pats:
        levels[len(pat)] = levels.get(len(pat), 0) + 1
    lines = ["classes by number of relations: %s" % dict(sorted(levels.items())),
             "classes by (delta_Q, delta_opt): %s" % dict(sorted(by.items(), reverse=True)),
             "max delta_Q %d, max delta_opt %d" % (max(d["delta_Q"] for d in pats.values()),
                                                   max(d["delta_opt"] for d in pats.values()))]
    for pat, names in sorted(known.items(), key=lambda kv: kv[1]):
        d = pats.get(pat)
        lines.append("known %-26s %s -> %s" % ("/".join(names), pattern_text(pat),
                                                "dQ=%d dopt=%d" % (d["delta_Q"], d["delta_opt"]) if d
                                                else "(more relations than enumerated)"))
    full = [(pat, d) for pat, d in pats.items() if d["cover_x"] == 5 and d["cover_y"] == 5]
    top = max(((d["delta_Q"], d["delta_opt"]) for _, d in full), default=None)
    best = sorted([(pat, d) for pat, d in full if (d["delta_Q"], d["delta_opt"]) == top],
                  key=lambda t: (t[1].get("r3", 0), t[1]["relations"], t[0]))
    lines.append("optimal fully explained classes (dQ, dopt) = %s: %d (%d with a regular triple R3)"
                 % (top, len(best), sum(1 for _, d in best if d.get("r3"))))
    rows = []
    for pat, d in best:
        seen = known.get(pat)
        lines.append("  %-78s rels=%d %s" % (pattern_text(pat), d["relations"],
                                             "SEEN: %s" % "/".join(seen) if seen else "UNSEEN"))
        rows.append({"pattern": pattern_text(pat), "relations": d["relations"], "seen": seen or [],
                     "r3": d.get("r3", 0), "free": d["free"]})
    selfsq = sorted([(pat, d) for pat, d in pats.items() if d["free"] == 0],
                    key=lambda t: (t[1]["relations"], t[0]))
    rmin = selfsq[0][1]["relations"] if selfsq else None
    top_ss = [(pat, d) for pat, d in selfsq if d["relations"] == rmin]
    comp: Dict[str, int] = {}
    for pat, _ in top_ss:
        comp[pattern_composition(pat)] = comp.get(pattern_composition(pat), 0) + 1
    lines.append("self-squaring classes (free square classes = 0): %d; fewest relations %s "
                 "(dimV = %s): %d classes; by composition %s" % (
                     len(selfsq), rmin, 7 - rmin if rmin else None, len(top_ss), dict(sorted(comp.items()))))
    ss_rows = []
    for pat, d in top_ss:
        seen = known.get(pat)
        lines.append("  %-78s %s" % (pattern_text(pat), "SEEN: %s" % "/".join(seen) if seen else "UNSEEN"))
        ss_rows.append({"pattern": pattern_text(pat), "seen": seen or [], "composition": pattern_composition(pat),
                        "delta_Q": d["delta_Q"], "delta_opt": d["delta_opt"]})
    min_free: Dict[int, int] = {}
    for d in pats.values():
        min_free[d["relations"]] = min(min_free.get(d["relations"], 99), d["free"])
    lines.append("minimum free square classes by number of relations: %s" % dict(sorted(min_free.items())))
    return {"lines": lines, "counts": {str(k): v for k, v in by.items()}, "levels": levels, "optimal": rows,
            "self_squaring": ss_rows, "self_squaring_total": len(selfsq), "min_free": min_free,
            "self_squaring_composition": comp}


def known_patterns(objs: Sequence[Census], sizes: Sequence[int] = (4, 5)) -> Dict[Tuple[Idx, ...], List[str]]:
    """Canonical patterns (relations of the given sizes) of the almost-septuples and of their
    explanatory cores."""
    out: Dict[Tuple[Idx, ...], List[str]] = {}
    for c in objs:
        out.setdefault(census_pattern(c, sizes), []).append(c.name + " (full)")
        rels = {c.relation_text(r): r for r in c.relations}
        for core in explanatory_cores(c, list(range(5)))["cores"]:
            pat = pattern_canonical([rels[t] for t in core["relations"] if len(rels[t]) in sizes])
            if c.name + " (core)" not in out.setdefault(pat, []):
                out[pat].append(c.name + " (core)")
    return out


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pari", action="store_true", help="triple-curve ranks and heights (cypari2)")
    ap.add_argument("--cache", default=DEFAULT_CACHE, help="JSON cache for --pari")
    ap.add_argument("--pari-scope", choices=("almost", "all"), default="all",
                    help="--pari on the almost-septuples only, or on every object (default)")
    ap.add_argument("--timeout", type=float, default=120.0, help="seconds per curve for --pari")
    ap.add_argument("--pari-mode", choices=("mw", "light"), default="light",
                    help="rank computation for curves not in the cache: mw.TripleMW or one ellrank (default)")
    ap.add_argument("--patterns", type=int, default=0, help="enumerate relation patterns up to this size")
    ap.add_argument("--pattern-sizes", default="45", help="relation sizes for --patterns: 45 (default) or 345")
    ap.add_argument("--pattern-checkpoint", default=None, help="JSON checkpoint file for --patterns")
    ap.add_argument("--symbolic", action="store_true", help="sympy proofs of the identities")
    ap.add_argument("--json", help="write the report as JSON")
    ap.add_argument("--certs", help="write every object as a verifier certificate (JSON lines)")
    ap.add_argument("--markdown", action="store_true",
                    help="print Appendix A of research/P02_STRUCTURE.md (the per-object census) and exit")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)
    if args.markdown:
        sys.stdout.write(markdown_appendix())
        return 0
    report = run_report(args)
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(report, fh, indent=1, default=str)
    if args.certs:
        with open(args.certs, "w") as fh:
            for cert in certificates():
                fh.write(json.dumps({"elements": cert["elements"], "note": cert["note"]}) + "\n")
    print("\n%s" % ("ALL CENSUS CHECKS PASSED" if report["ok"] else "SOME CHECKS FAILED"))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
