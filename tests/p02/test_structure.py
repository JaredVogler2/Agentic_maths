#!/usr/bin/env python3
"""Tests for src/p02/structure.py: every structural claim of research/P02_STRUCTURE.md, re-derived.

    python3 tests/p02/test_structure.py        # ~45 s (PARI, sympy and verifier tests skip if missing)
    python3 tests/p02/test_structure.py -v
    P02_SLOW=1 python3 tests/p02/test_structure.py   # + the R3 self-squaring enumeration (~90 s more)

Independence.  The relation lists are re-derived here from the definitions with this file's
own square test and its own d_+-/e_+- formulas (no call into structure.py), and compared with
structure.census() and with hard-coded tables (the tables of the research note).  The
Jacobian ranks are recomputed with dual numbers on Dujella's split forms (not the symmetric
form used by structure.py); the dynamic programme of min_accidental_squares is checked
against an explicit search over all build orders; the pattern canonical form against an
independent implementation, and the pattern enumerations against brute force (up to 3
relations); the group-law statements, the order-4 family and the 4-cycle diagonal are
checked with regular.InducedCurve (exact arithmetic) on random and explicit triples; Appendix
A of the research note is compared byte for byte with structure.markdown_appendix(); both
repository verifiers are run on every object.
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Fr
from itertools import combinations, permutations
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from src.p02 import known as K  # noqa: E402
from src.p02 import regular as R  # noqa: E402
from src.p02 import structure as S  # noqa: E402

RNG_SEED = 20260924
VERIFIER_A = REPO / "verifiers" / "p02_verify.py"
VERIFIER_B_SRC = REPO / "verifiers" / "p02_verify.c"


# ----------------------------------------------------------------------------
# independent helpers (definitions only)
# ----------------------------------------------------------------------------
def sqrt_or_none(v):
    v = Fr(v)
    if v < 0:
        return None
    n, d = v.numerator, v.denominator
    rn, rd = isqrt(n), isqrt(d)
    return Fr(rn, rd) if rn * rn == n and rd * rd == d else None


def is_sq(v):
    return sqrt_or_none(v) is not None


def dioph(xs):
    return all(is_sq(u * w + 1) for u, w in combinations(xs, 2))


def d_pm(a, b, c):
    r, s, t = sqrt_or_none(a * b + 1), sqrt_or_none(a * c + 1), sqrt_or_none(b * c + 1)
    base = a + b + c + 2 * a * b * c
    return {base + 2 * r * s * t, base - 2 * r * s * t}


def e_pm(a, b, c, d):
    p = a * b * c * d
    if p == 1:
        return set()
    rt = Fr(1)
    for u, w in combinations((a, b, c, d), 2):
        rt *= sqrt_or_none(u * w + 1)
    num = (a + b + c + d) * (p + 1) + 2 * (a * b * c + a * b * d + a * c * d + b * c * d)
    return {(num + 2 * rt) / (p - 1) ** 2, (num - 2 * rt) / (p - 1) ** 2}


def own_relations(xs):
    """Regular triples / quadruples / quintuples of a tuple, from the definitions."""
    n = len(xs)
    out = set()
    for T in combinations(range(n), 3):
        v = [xs[i] for i in T]
        if not dioph(v):
            continue
        for i in range(3):
            a, b, c = v[i], v[(i + 1) % 3], v[(i + 2) % 3]
            r = sqrt_or_none(a * b + 1)
            if c in (a + b + 2 * r, a + b - 2 * r):
                out.add(T)
    for Q in combinations(range(n), 4):
        v = [xs[i] for i in Q]
        if dioph(v) and any(v[k] in d_pm(*(v[:k] + v[k + 1:])) for k in range(4)):
            out.add(Q)
    for P in combinations(range(n), 5):
        v = [xs[i] for i in P]
        if dioph(v) and any(v[k] in e_pm(*(v[:k] + v[k + 1:])) for k in range(5)):
            out.add(P)
    return out


def labelled(c, rels):
    return sorted(" ".join(c.labels[i] for i in r) for r in rels)


class Dual:
    """a + b*eps with eps^2 = 0 (exact first derivatives of polynomials)."""

    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def _c(self, o):
        return o if isinstance(o, Dual) else Dual(o)

    def __add__(self, o):
        o = self._c(o)
        return Dual(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = self._c(o)
        return Dual(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return self._c(o) - self

    def __mul__(self, o):
        o = self._c(o)
        return Dual(self.a * o.a, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __pow__(self, k):
        out = Dual(1)
        for _ in range(k):
            out = out * self
        return out


def split_form(v):
    """Dujella-style forms of regular.py, written out (not the symmetric form of structure.py)."""
    if len(v) == 3:
        a, b, c = v
        return (c - a - b) ** 2 - 4 * (a * b + 1)
    if len(v) == 4:
        a, b, c, d = v
        return (a + b - c - d) ** 2 - 4 * (a * b + 1) * (c * d + 1)
    a, b, c, d, e = v
    return (a * b * c * d * e + 2 * a * b * c + a + b + c - d - e) ** 2 \
        - 4 * (a * b + 1) * (a * c + 1) * (b * c + 1) * (d * e + 1)


def dual_rank(xs, rels):
    rows = []
    for rel in rels:
        row = []
        for i in range(len(xs)):
            v = [Dual(xs[j], 1 if j == i else 0) for j in rel]
            row.append(split_form(v).b if i in rel else Fr(0))
        rows.append(row)
    rank = 0
    for col in range(len(xs)):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i][col] != 0:
                f = rows[i][col] / rows[rank][col]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def brute_cost(n, rels, required, first=None):
    """The cost model of structure.min_accidental_squares by explicit search over all orders."""
    required = {tuple(sorted(p)) for p in required}
    rels = [set(r) for r in rels]
    best = None
    for order in permutations(range(n)):
        if first is not None and set(order[:len(first)]) != set(first):
            continue
        cost, built = 0, []
        for z in order:
            need = [b for b in built if tuple(sorted((z, b))) in required]
            det = [r for r in rels if z in r and r - {z} <= set(built)]
            if det:
                cov = set().union(*[r - {z} for r in det])
                cost += sum(1 for b in need if b not in cov)
            else:
                tri = any(all(tuple(sorted(p)) in required for p in combinations(t, 2))
                          for t in combinations(need, 3))
                cost += len(need) - min(len(need), 3 if len(need) >= 3 and tri else 2)
            built.append(z)
            if best is not None and cost >= best:
                break
        else:
            best = cost if best is None else min(best, cost)
    return best


def euler_quintuple(a, r):
    b = (r * r - 1) / a
    return R.euler_quintuple(a, b)


# ----------------------------------------------------------------------------
# expected tables (the tables of research/P02_STRUCTURE.md)
# ----------------------------------------------------------------------------
FAMILY_RELS = ["t1 t2 t3", "t1 t2 t3 d e+", "t1 t2 t3 d e-", "t1 t2 t3 e+ e-"]
EXPECTED = {  # name: (relations, type digest, Jacobian rank, cost_opt, cost_Q)
    "Gibbs 1999": (["a1 a2 a3 a4 a6", "a1 a2 a4 a5", "a3 a4 a5 a6"], "039c82ba", 3, 0, None),
    "seed 1 + x (196/45)": (["a1 a2 a3 a4 x", "a1 a2 a5 x", "a1 a3 a5 x", "a2 a4 a5 x"], "cbba2b27", 4, 0, None),
    "seed 1 + y (38269/6480)": (["a1 a2 a4 y", "a2 a3 a5 y"], "5fe9b880", 2, 1, None),
    "seed 2 + x (13/105)": (["a1 a2 a3 a5", "a1 a2 a3 x", "a1 a3 a4 a5 x", "a2 a3 a4 x"], "cbba2b27", 4, 0, None),
    "seed 2 + y (43953/39605)": (["a1 a2 a3 a4 y", "a1 a2 a3 a5"], "aa1b4fcd", 2, 1, None),
    "seed 3 + x (100/333)": (["a1 a2 a5 x", "a1 a3 a5 x"], "e12273dd", 2, 2, None),
    "seed 3 + y (166600/37)": (["a1 a2 a3 y", "a1 a3 a4 a5 y"], "aa1b4fcd", 2, 1, None),
    "Gibbs-6 + {e1, e2}": (["b1 b2 b3 e1 e2", "b1 b3 b4 e1 e2", "b2 e1 e2"], "b88bd866", 3, 1, None),
    "DKP + {e3, e4}": (["b1 b2 b3 b4 e4", "b1 b2 e3 e4", "b1 b3 e3 e4"], "cf26cfa9", 3, 1, None),
    "DKP + {e2, e3}": (["b1 b2 b3 e2 e3", "b2 b4 e2 e3"], "aa1b4fcd", 2, 1, None),
    "DKP + {e1, e2}": (["b1 b3 b4 e1", "b1 b4 e1 e2", "b2 b3 b4 e1 e2"], "cf26cfa9", 3, 1, None),
    "seed 1": (["a1 a2 a3 a4 x", "a1 a2 a4 y", "a1 a2 a5 x", "a1 a3 a5 x", "a2 a3 a5 y", "a2 a4 a5 x"],
               "04323e36", 6, 0, 1),
    "seed 2": (["a1 a2 a3 a4 y", "a1 a2 a3 a5", "a1 a2 a3 x", "a1 a3 a4 a5 x", "a2 a3 a4 x"], "4f205ca2", 5, 1, 2),
    "seed 3": (["a1 a2 a3 y", "a1 a2 a5 x", "a1 a3 a4 a5 y", "a1 a3 a5 x"], "97b42e5b", 4, 1, 2),
    "DKP a": (["b1 b2 b3 b4 x", "b1 b2 b3 e3 y", "b1 b2 e3 x", "b1 b3 e3 x", "b2 b4 e3 y"], "62b25c5a", 5, 0, 1),
    "DKP b": (["b1 b2 b3 e2 x", "b1 b3 b4 y", "b1 b4 e2 y", "b2 b3 b4 e2 y", "b2 b4 e2 x"], "d001a8c4", 5, 0, 1),
    "Gibbs-6": (["b1 b2 b3 b4 e4", "b1 b2 b3 b4 e5", "b1 b2 b3 e1 e2", "b1 b3 b4 e1 e2", "b1 b3 b4 e3",
                 "b2 e1 e2"], "ae798ee0", 6, 1, None),
    "DKP-5": (["b1 b2 b3 b4 e4", "b1 b2 b3 b4 e5", "b1 b2 b3 e2 e3", "b1 b2 e3 e4", "b1 b3 b4 e1", "b1 b3 e3 e4",
               "b1 b4 e1 e2", "b2 b3 b4 e1 e2", "b2 b4 e2 e3"], "229193c4", 9, 0, None),
}
EXPECTED_GROUPS = [
    {"seed 1 + x (196/45)", "seed 2 + x (13/105)"},
    {"seed 2 + y (43953/39605)", "seed 3 + y (166600/37)", "DKP + {e2, e3}"},
    {"DKP + {e3, e4}", "DKP + {e1, e2}"},
]

OBJS = S.all_objects()
ALL = OBJS["sextuple"] + OBJS["almost_septuple"] + OBJS["multi_extension"]
BY_NAME = {c.name: c for c in ALL}


# ----------------------------------------------------------------------------
class TestObjects(unittest.TestCase):
    def test_object_counts_and_sets(self):
        self.assertEqual(len(OBJS["sextuple"]), 21)
        self.assertEqual({frozenset(c.elements) for c in OBJS["sextuple"]},
                         {frozenset(s.elements) for s in K.known_sextuples()})
        self.assertEqual(len(OBJS["almost_septuple"]), 5)
        self.assertEqual({(frozenset(c.elements[:5]), frozenset(c.elements[5:])) for c in OBJS["almost_septuple"]},
                         {(frozenset(a.quintuple), frozenset((a.x, a.y))) for a in K.known_almost_septuples()})
        self.assertEqual(len(OBJS["multi_extension"]), 2)

    def test_objects_are_what_they_claim(self):
        for c in OBJS["sextuple"]:
            self.assertTrue(dioph(c.elements) and len(set(c.elements)) == 6 and 0 not in c.elements, c.name)
        for c in OBJS["almost_septuple"]:
            bad = [(i, j) for i, j in combinations(range(7), 2) if not is_sq(c.elements[i] * c.elements[j] + 1)]
            self.assertEqual(bad, [(5, 6)], c.name)
            self.assertEqual(c.missing, ((5, 6),))
        for c in OBJS["multi_extension"]:
            base = list(c.elements[:4])
            for z in c.elements[4:]:
                self.assertTrue(dioph(base + [z]))

    def test_no_zero_squares(self):
        for c in ALL:
            self.assertEqual(c.zero_square, (), c.name)


class TestRelationsRederived(unittest.TestCase):
    def test_relations_match_definitions_and_tables(self):
        for c in ALL:
            own = own_relations(list(c.elements))
            self.assertEqual(labelled(c, own), labelled(c, c.relations), c.name)
            want = FAMILY_RELS if c.name.startswith("T(") else EXPECTED[c.name][0]
            self.assertEqual(labelled(c, c.relations), sorted(want), c.name)

    def test_extension_lists_rederived(self):
        for c in ALL:
            xs = c.elements
            miss = set(c.missing)
            t_ext, q_ext, zero = set(), set(), set()
            for T in combinations(range(c.n), 3):
                if any(p in miss for p in combinations(T, 2)):
                    continue
                for dv in d_pm(*(xs[i] for i in T)):
                    t_ext |= {(T, m) for m in range(c.n) if m not in T and xs[m] == dv}
            for Q in combinations(range(c.n), 4):
                if any(p in miss for p in combinations(Q, 2)):
                    continue
                ev = e_pm(*(xs[i] for i in Q))
                q_ext |= {(Q, m) for m in range(c.n) if m not in Q and xs[m] in ev}
                if 0 in ev:
                    zero.add(Q)
            self.assertEqual(t_ext, {(T, m) for T, m, _ in c.triple_extensions}, c.name)
            self.assertEqual(q_ext, {(Q, m) for Q, m, _ in c.quadruple_extensions}, c.name)
            self.assertEqual(zero, set(c.regular_quadruples), c.name)
            self.assertEqual(S.census_consistency(c), [], c.name)

    def test_quintuples_fully_symmetric(self):
        for c in ALL:
            for P in c.regular_quintuples:
                v = [c.elements[i] for i in P]
                for k in range(5):
                    self.assertIn(v[k], e_pm(*(v[:k] + v[k + 1:])), c.name)
                for tri in combinations(range(5), 3):
                    pair = [k for k in range(5) if k not in tri]
                    self.assertTrue(R.regular_quintuple_relation(*(v[k] for k in tri), *(v[k] for k in pair)))

    def test_mechanism_claims(self):
        """The explanations of x and y quoted in the research note."""
        A = BY_NAME
        m = {n: S.mechanism(A[n]) for n in ("seed 1", "seed 2", "seed 3", "DKP a", "DKP b")}
        self.assertEqual(m["seed 1"]["internal"], [])
        self.assertEqual(sorted(m["seed 1"]["x"]["relations"]),
                         ["R4{a1,a2,a5,x}", "R4{a1,a3,a5,x}", "R4{a2,a4,a5,x}", "R5{a1,a2,a3,a4,x}"])
        self.assertEqual(sorted(m["seed 1"]["y"]["relations"]), ["R4{a1,a2,a4,y}", "R4{a2,a3,a5,y}"])
        self.assertEqual(m["seed 2"]["internal"], ["R4{a1,a2,a3,a5}"])
        self.assertEqual(m["seed 2"]["y"]["uncovered"], ["a5"])
        self.assertEqual(m["seed 3"]["x"]["uncovered"], ["a4"])
        self.assertEqual(sorted(m["seed 3"]["y"]["relations"]), ["R4{a1,a2,a3,y}", "R5{a1,a3,a4,a5,y}"])
        for n in ("seed 1", "DKP a", "DKP b"):
            self.assertEqual((m[n]["x"]["uncovered"], m[n]["y"]["uncovered"]), ([], []), n)
        # three accidental squares in all, one of them inside Q (referee item S4)
        self.assertEqual({n: m[n]["accidental"] for n in m},
                         {"seed 1": [], "seed 2": ["a5·y"], "seed 3": ["a2·a4", "a4·x"], "DKP a": [], "DKP b": []})
        s3 = dict(zip(A["seed 3"].labels, A["seed 3"].elements))
        self.assertEqual(sqrt_or_none(s3["a2"] * s3["a4"] + 1), Fr(437, 277))
        self.assertEqual(sqrt_or_none(s3["a4"] * s3["x"] + 1), Fr(2507, 2493))
        s2 = dict(zip(A["seed 2"].labels, A["seed 2"].elements))
        self.assertEqual(sqrt_or_none(s2["a5"] * s2["y"] + 1), Fr(2487, 89))
        # seed 2: {a5, x} are the two regular extensions d_+-(a1, a2, a3)
        s2 = A["seed 2"].elements
        self.assertEqual(d_pm(s2[0], s2[1], s2[2]), {s2[4], s2[5]})
        self.assertTrue(is_sq(s2[4] * s2[5] + 1))
        # DKP: e1 = d(b1,b3,b4); e4, e5 = e+-(b1..b4); e2, e3 irregular w.r.t. the quadruple
        dk = A["DKP-5"].elements
        self.assertIn(dk[4], d_pm(dk[0], dk[2], dk[3]))
        self.assertEqual(e_pm(*dk[:4]), {dk[7], dk[8]})
        gb = A["Gibbs-6"].elements
        self.assertIn(gb[6], d_pm(gb[0], gb[2], gb[3]))
        self.assertEqual(e_pm(*gb[:4]), {gb[7], gb[8]})
        comp = {c.name: S.compatibility(c) for c in OBJS["multi_extension"]}
        self.assertEqual(comp["Gibbs-6"]["edges"], [("e1", "e2")])
        self.assertEqual(comp["DKP-5"]["edges"], [("e1", "e2"), ("e2", "e3"), ("e3", "e4")])
        self.assertEqual(sorted(comp["DKP-5"]["almost_septuples"]),
                         [("base+e2", "e1", "e3"), ("base+e3", "e2", "e4")])
        for name, irregular in (("Gibbs-6", ["e1", "e2", "e6"]), ("DKP-5", ["e2", "e3"])):
            got = [k for k, e in comp[name]["per_extension"].items() if not e["relations"]]
            self.assertEqual(got, irregular, name)
        # the regular triple inside Gibbs-6 + {e1, e2}: e2 = b2 + e1 +- 2 sqrt(b2 e1 + 1)
        b2, e1, e2 = gb[1], gb[4], gb[5]
        self.assertIn(e2, (b2 + e1 + 2 * sqrt_or_none(b2 * e1 + 1), b2 + e1 - 2 * sqrt_or_none(b2 * e1 + 1)))

    def test_unexplained_squares_rederived(self):
        """Square pairs in no relation and not {e+, e-} of a sub-quadruple, from this file's own
        relation lists and e+- formulas (the new line of Appendix A)."""
        for c in ALL:
            own = own_relations(list(c.elements))
            miss = set(c.missing)
            doubles = set()
            for Q in combinations(range(c.n), 4):
                if any(p in miss for p in combinations(Q, 2)):
                    continue
                ev = e_pm(*(c.elements[i] for i in Q))
                hit = [m for m in range(c.n) if m not in Q and c.elements[m] in ev]
                if len(hit) == 2:
                    doubles.add(tuple(sorted(hit)))
            want = [(i, j) for i, j in combinations(range(c.n), 2)
                    if (i, j) not in miss and (i, j) not in doubles and not any(i in r and j in r for r in own)]
            self.assertEqual(S.unexplained_squares(c), want, c.name)
            for i, j in want:
                self.assertTrue(is_sq(c.elements[i] * c.elements[j] + 1), c.name)
        # the double-extension pair of Gibbs-6 + {e1, e2}: b2, b4 = e+-(b1, b3, e1, e2), explained by G = square
        self.assertEqual(S.unexplained_squares(BY_NAME["Gibbs-6 + {e1, e2}"]), [])

    def test_hub_edges_by_group_law(self):
        """On the named hub triple T: x, y are R-neighbours (P' = +-P +- R) as claimed."""
        claims = {  # name: (hub labels, [(u, v)] with u, v labels or '0' for S)
            "seed 1": (("a1", "a2", "a4"), [("y", "0"), ("a3", "x")]),
            "seed 2": (("a1", "a3", "a4"), [("a2", "y"), ("a5", "x")]),
            "seed 3": (("a1", "a3", "a5"), [("x", "0"), ("a4", "y")]),
            "DKP a": (("b1", "b2", "b3"), [("b4", "x"), ("e3", "y")]),
            "DKP b": (("b2", "b3", "e2"), [("b1", "x"), ("b4", "y")]),
        }
        for name, (hub, edges) in claims.items():
            c = BY_NAME[name]
            val = dict(zip(c.labels, c.elements))
            E = R.InducedCurve(*(val[h] for h in hub))
            a, b, cc = (val[h] for h in hub)
            Rp = (1 / (a * b * cc), sqrt_or_none(a * b + 1) * sqrt_or_none(a * cc + 1)
                  * sqrt_or_none(b * cc + 1) / (a * b * cc))
            self.assertTrue(E.contains(Rp))
            for u, v in edges:
                Pu = E.S if u == "0" else E.point(val[u])
                Pv = E.S if v == "0" else E.point(val[v])
                xs = {P[0] for P in (E.add(Pu, Rp), E.add(Pu, E.neg(Rp))) if P is not None}
                self.assertIn(Pv[0], xs, (name, u, v))
            got = [h for h in S.hub_analysis(c, list(range(5)), (5, 6)) if h["hub"] == ",".join(hub)]
            self.assertEqual(sorted(got[0]["edges"]), sorted(edges), name)


class TestSymmetricForms(unittest.TestCase):
    def test_forms_on_random_objects(self):
        rng = random.Random(RNG_SEED)
        for _ in range(60):
            a = Fr(rng.randint(-40, 40) or 1, rng.randint(1, 30))
            r = Fr(rng.randint(-40, 40), rng.randint(1, 30))
            b = (r * r - 1) / a
            if b == 0 or b == a or a * b == -1:
                continue
            t = [a, b, a + b + 2 * r]
            if 0 in t or len(set(t)) < 3:
                continue
            self.assertEqual(S.regularity_form(t), 0)
            self.assertEqual(S.regularity_form(t), split_form(t))
            try:
                q = euler_quintuple(a, r)
            except (ValueError, ZeroDivisionError):
                continue
            if len(set(q)) < 5 or 0 in q:
                continue
            self.assertEqual(S.regularity_form(q[:4]), 0)
            self.assertEqual(S.regularity_form(q), 0)
            for perm in (q, q[::-1], q[2:] + q[:2]):
                self.assertEqual(split_form(perm), 0)
            # a non-regular quadruple / quintuple: the forms still agree numerically
            w = [a, b, Fr(rng.randint(1, 50), rng.randint(1, 50)), Fr(rng.randint(1, 50), 7)]
            self.assertEqual(S.regularity_form(w), split_form(w))
            w5 = w + [Fr(rng.randint(-50, 50), 11)]
            self.assertEqual(S.regularity_form(w5), split_form(w5))

    def test_split_form_s5_symmetric_as_polynomial_values(self):
        rng = random.Random(RNG_SEED + 1)
        for _ in range(30):
            v = [Fr(rng.randint(-30, 30), rng.randint(1, 20)) for _ in range(5)]
            vals = {split_form([v[i] for i in p]) for p in permutations(range(5))}
            self.assertEqual(len(vals), 1)
            v4 = v[:4]
            self.assertEqual(len({split_form([v4[i] for i in p]) for p in permutations(range(4))}), 1)

    def test_square_class_ranks(self):
        # regular quadruple: 2 free classes; regular quintuple: 5 free classes
        self.assertEqual(6 - S.f2_rank(S.square_identities((0, 1, 2, 3))), 2)
        self.assertEqual(10 - S.f2_rank(S.square_identities((0, 1, 2, 3, 4))), 5)
        self.assertEqual(S.f2_rank(S.square_identities((0, 1, 2))), 3)


class TestGroupLaw(unittest.TestCase):
    def test_d_and_e_on_random_triples(self):
        rng = random.Random(RNG_SEED + 2)
        done = 0
        while done < 25:
            a = Fr(rng.randint(-30, 30) or 1, rng.randint(1, 25))
            r = Fr(rng.randint(-30, 30), rng.randint(1, 25))
            b = (r * r - 1) / a
            m = Fr(rng.randint(-20, 20), rng.randint(1, 20))
            den = b * m * m - a
            if b == 0 or den == 0:
                continue
            k = (2 * a - 2 * b * m) / den
            c = ((1 + m * k) ** 2 - 1) / a
            T = (a, b, c)
            if 0 in T or len(set(T)) < 3 or not dioph(T) or any(u * w == -1 for u, w in combinations(T, 2)):
                continue
            E = R.InducedCurve(*T)
            Rp = S.r_point(*T)
            self.assertTrue(E.contains(Rp))
            self.assertEqual({E.add(Rp, E.S)[0], E.add(Rp, E.neg(E.S))[0]}, d_pm(*T))
            for dv in d_pm(*T):
                if dv == 0 or dv in T or a * b * c * dv == 1:
                    continue
                P = E.point(dv)
                got = {Q[0] for Q in (E.add(P, Rp), E.add(P, E.neg(Rp))) if Q is not None}
                self.assertEqual(got, e_pm(a, b, c, dv))
            # R in 2E: X - e_i are squares in the monic model (up to D^2): bc(a/abc + 1) = bc + 1
            for u, v, w in ((a, b, c), (b, a, c), (c, a, b)):
                self.assertTrue(is_sq(v * w * (u * Rp[0] + 1)))
            # order-4 identity x(2R) + 1/a = w^2 / (4abc(ab+1)(ac+1)(bc+1))
            R2 = E.add(Rp, Rp)
            wv = a * a * b * c - a * b * b * c - a * b * c * c - 2 * b * c - 1
            self.assertEqual(R2[0] + 1 / a, wv * wv / (4 * a * b * c * (a * b + 1) * (a * c + 1) * (b * c + 1)))
            done += 1

    def test_order3_on_family(self):
        for t in list(K.FAMILY_GENERATORS) + list(K.FAMILY_RANK0_EXAMPLES):
            a, b, c = K.family_triple(t)
            E = R.InducedCurve(a, b, c)
            self.assertEqual(S.point_order(E, S.r_point(a, b, c)), 3)
            A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
            self.assertEqual((C + 3 * A) ** 2 - (A * A + 1) * (C * C - 4 * B - 3), 0)
            self.assertIn(S.r_point(a, b, c), (E.mul(2, E.S), E.mul(-2, E.S)))   # R = +-2S (regular triple)

    def test_seed_hubs_have_infinite_order_r(self):
        for name in ("seed 1", "seed 2", "DKP a"):
            c = BY_NAME[name]
            T = c.elements[:3]
            self.assertIsNone(S.point_order(R.InducedCurve(*T), S.r_point(*T)))


class TestTypes(unittest.TestCase):
    def test_digests_and_groups(self):
        groups = {}
        for c in ALL:
            ts = S.type_signature(c)
            want = "22bf6550" if c.name.startswith("T(") else EXPECTED[c.name][1]
            self.assertEqual(ts.digest, want, c.name)
            groups.setdefault(ts.digest, set()).add(c.name)
        fam = {c.name for c in OBJS["sextuple"] if c.name.startswith("T(")}
        self.assertEqual(groups["22bf6550"], fam)
        multi = [g for g in groups.values() if len(g) > 1 and g != fam]
        self.assertEqual(sorted(map(sorted, multi)), sorted(map(sorted, EXPECTED_GROUPS)))
        self.assertEqual(len(groups), 15)

    def test_type_invariant_under_permutation(self):
        rng = random.Random(RNG_SEED + 3)
        for c in ALL:
            if c.n > 7 and c.name != "DKP-5":
                continue
            idx = list(range(c.n))
            rng.shuffle(idx)
            c2 = S.census([c.elements[i] for i in idx], [c.labels[i] for i in idx])
            self.assertEqual(S.type_signature(c2).digest, S.type_signature(c).digest, c.name)
            as_sets = lambda cc: {frozenset(cc.labels[i] for i in r) for r in cc.relations}  # noqa: E731
            self.assertEqual(as_sets(c2), as_sets(c), c.name)

    def test_dkp_a_and_b_differ(self):
        self.assertNotEqual(S.type_signature(BY_NAME["DKP a"]).digest, S.type_signature(BY_NAME["DKP b"]).digest)


class TestDimensions(unittest.TestCase):
    def test_jacobian_rank_rederived(self):
        for c in ALL:
            if c.name.startswith("T(") and len(S.fmt(c.elements[3])) > 40:
                continue
            want = 4 if c.name.startswith("T(") else EXPECTED[c.name][2]
            self.assertEqual(S.jacobian_rank(c.elements, c.relations), want, c.name)
            self.assertEqual(dual_rank(list(c.elements), c.relations), want, c.name)
            self.assertEqual(want, len(c.relations), c.name)          # all relations independent

    def test_costs_match_tables_and_brute_force(self):
        for c in ALL:
            if c.name.startswith("T("):
                continue
            base = list(range(5)) if c.kind == "almost_septuple" else None
            d = S.heuristic_dimension(c, base=base)
            _, _, rank, cost_opt, cost_q = EXPECTED[c.name]
            self.assertEqual((d["rank"], d["cost_opt"]), (rank, cost_opt), c.name)
            if base is not None:
                self.assertEqual(d["cost_Q"], cost_q, c.name)
            if c.n <= 7:
                req = [p for p in combinations(range(c.n), 2) if p not in set(c.missing)]
                self.assertEqual(brute_cost(c.n, c.relations, req), cost_opt, c.name)
                if base is not None:
                    self.assertEqual(brute_cost(c.n, c.relations, req, first=base), cost_q, c.name)

    def test_generic_calibration(self):
        for m in range(3, 8):
            req = list(combinations(range(m), 2))
            cost, _ = S.min_accidental_squares(m, [], req)
            self.assertEqual(m - cost, S.generic_delta(m))
        self.assertEqual([S.generic_delta(m) for m in (4, 5, 6, 7)], [4, 4, 3, 1])
        req = [p for p in combinations(range(7), 2) if p != (5, 6)]
        self.assertEqual(7 - S.min_accidental_squares(7, [], req)[0], 2)
        self.assertEqual(7 - S.min_accidental_squares(7, [], req, first=range(5))[0], 2)

    def test_almost_septuple_deltas(self):
        want = {"seed 1": (1, 1, 0), "seed 2": (2, 1, 0), "seed 3": (3, 2, 1), "DKP a": (2, 2, 1), "DKP b": (2, 2, 1)}
        for name, (dimv, dopt, dq) in want.items():
            d = S.heuristic_dimension(BY_NAME[name], base=list(range(5)))
            self.assertEqual((d["dimV"], d["delta_opt"], d["delta_Q"]), (dimv, dopt, dq), name)
        self.assertEqual(S.heuristic_dimension(BY_NAME["DKP-5"])["dimV"], 0)   # rigid

    def test_explanatory_cores(self):
        want = {"seed 1": (0, 4, 2, 3), "seed 2": (1, 4, 1, 2), "seed 3": (1, 4, 0, 2),
                "DKP a": (0, 4, 1, 3), "DKP b": (0, 4, 1, 3)}
        for name, (cost, size, extra, dopt) in want.items():
            co = S.explanatory_cores(BY_NAME[name], list(range(5)))
            self.assertEqual((co["full_cost_opt"], co["core_size"], co["extra_coincidences"]),
                             (cost, size, extra), name)
            self.assertEqual({r["delta_opt"] for r in co["cores"]}, {dopt}, name)
        s1 = S.explanatory_cores(BY_NAME["seed 1"], list(range(5)))["cores"]
        self.assertIn(["R4{a1,a2,a4,y}", "R4{a1,a3,a5,x}", "R4{a2,a3,a5,y}", "R4{a2,a4,a5,x}"],
                      [r["relations"] for r in s1])

    def test_hypothetical_mechanisms(self):
        req = [p for p in combinations(range(7), 2) if p != (5, 6)]

        def dq(pat):
            cq, _ = S.min_accidental_squares(7, pat, req, first=range(5))
            co, _ = S.min_accidental_squares(7, pat, req)
            return 7 - len(pat) - cq, 7 - len(pat) - co

        self.assertEqual(dq([(0, 1, 2, 4, 5), (0, 1, 2, 3, 6)]), (2, 3))              # type A minimal
        self.assertEqual(dq([(0, 1, 2, 3, 5), (0, 1, 2, 6)]), (1, 2))                 # type B minimal
        self.assertEqual(dq([(0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 6)]), (2, 2))   # R-path
        self.assertEqual(dq([(0, 1, 2), (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5)]), (1, 1))  # DKMS + y
        self.assertEqual(dq([(0, 2, 4, 5), (1, 3, 4, 5), (0, 1, 3, 6), (1, 2, 4, 6)]), (2, 3))   # double E4E4


def own_identities(rel):
    """Square-class identities of section 1.1, written independently of structure.square_identities."""
    rel = sorted(rel)
    pairs = lambda vs: [tuple(sorted(p)) for p in combinations(vs, 2)]  # noqa: E731
    if len(rel) == 3:
        return [[p] for p in pairs(rel)]
    if len(rel) == 4:
        a, b, c, d = rel
        return [pairs(T) for T in combinations(rel, 3)] + [[(a, b), (c, d)], [(a, c), (b, d)], [(a, d), (b, c)]]
    return [pairs(T) + [tuple(sorted(set(rel) - set(T)))] for T in combinations(rel, 3)]


def own_free_classes(c):
    required = [p for p in combinations(range(c.n), 2) if p not in set(c.missing)]
    index = {p: i for i, p in enumerate(required)}
    rows = []
    for r in c.relations:
        for idn in own_identities(r):
            v = [0] * len(required)
            for p in idn:
                v[index[p]] ^= 1
            rows.append(v)
    rank, col = 0, 0
    for col in range(len(required)):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i][col]:
                rows[i] = [x ^ y for x, y in zip(rows[i], rows[rank])]
        rank += 1
    return len(required) - rank


class TestSquareClasses(unittest.TestCase):
    """k = number of free square classes on the relation variety (section 1.1)."""

    WANT = {"seed 1": 0, "seed 2": 1, "seed 3": 4, "DKP a": 0, "DKP b": 0, "DKP-5": 0, "Gibbs-6": 7,
            "Gibbs 1999": 3, "seed 1 + x (196/45)": 1, "seed 1 + y (38269/6480)": 7, "seed 2 + x (13/105)": 1,
            "seed 2 + y (43953/39605)": 6, "seed 3 + x (100/333)": 8, "seed 3 + y (166600/37)": 6,
            "Gibbs-6 + {e1, e2}": 3, "DKP + {e3, e4}": 3, "DKP + {e2, e3}": 6, "DKP + {e1, e2}": 3}

    def test_free_classes(self):
        for c in ALL:
            want = 2 if c.name.startswith("T(") else self.WANT[c.name]
            self.assertEqual(S.free_square_classes(c), want, c.name)
            self.assertEqual(own_free_classes(c), want, c.name)

    def test_identities_hold_on_objects(self):
        """Each identity is a product of values uv+1 that is a rational square at the object."""
        for c in ALL:
            for r in c.relations:
                for idn in own_identities(r):
                    prod = Fr(1)
                    for i, j in idn:
                        prod *= c.elements[i] * c.elements[j] + 1
                    self.assertTrue(is_sq(prod), (c.name, r))

    def test_twin_d_and_double_extensions(self):
        want = {"seed 1": [("a1 a5 x", "a3", "a2"), ("a2 a5 x", "a4", "a1")],
                "seed 2": [("a1 a2 a3", "a5", "x"), ("a2 a3 x", "a1", "a4")],
                "seed 3": [("a1 a5 x", "a2", "a3")],
                "DKP a": [("b1 e3 x", "b2", "b3")],
                "DKP b": [("b1 b4 y", "e2", "b3")]}
        for name, tw in want.items():
            c = BY_NAME[name]
            got = [(" ".join(c.labels[i] for i in T), c.labels[p], c.labels[m]) for T, p, m in c.twin_d_triples]
            self.assertEqual(got, tw, name)
            for T, p, m in c.twin_d_triples:          # re-derive: both d's are elements, d+ d- + 1 a square
                self.assertEqual(d_pm(*(c.elements[i] for i in T)), {c.elements[p], c.elements[m]})
                self.assertTrue(is_sq(c.elements[p] * c.elements[m] + 1))
        g6 = BY_NAME["Gibbs-6 + {e1, e2}"]
        self.assertEqual([(g6.lab(Q), g6.labels[p], g6.labels[m]) for Q, p, m in g6.double_extensions],
                         [("b1,b3,e1,e2", "b4", "b2")])
        for c in OBJS["sextuple"]:
            if c.name.startswith("T("):
                self.assertEqual(len(c.double_extensions), 3, c.name)       # the 3-cycle

    def test_self_squaring_enumeration(self):
        pats = S.enumerate_patterns(5)
        min_free = {}
        for d in pats.values():
            min_free[d["relations"]] = min(min_free.get(d["relations"], 99), d["free"])
        self.assertEqual(min_free, {0: 20, 1: 15, 2: 10, 3: 6, 4: 2, 5: 0})
        ss = [p for p, d in pats.items() if d["free"] == 0]
        self.assertEqual(len(ss), 54)
        known = S.known_patterns(OBJS["almost_septuple"])
        self.assertEqual(sorted(n for p in ss for n in known.get(p, [])), ["DKP a (full)", "DKP b (full)"])


class TestPatterns(unittest.TestCase):
    def test_enumeration_counts_and_completeness(self):
        pats = S.enumerate_patterns(3)
        self.assertEqual(len(pats), 1 + 4 + 20 + 92)
        cands = S.pattern_candidates()
        brute = {()}
        for k in (1, 2, 3):
            for sub in combinations(cands, k):
                if S.pattern_consistent(sub):
                    brute.add(S.pattern_canonical(sub))
        self.assertEqual(set(pats), brute)

    def test_delta_bounds_and_optimal_classes(self):
        pats = S.enumerate_patterns(4)
        self.assertEqual(len(pats), 1 + 4 + 20 + 92 + 454)
        self.assertLessEqual(max(d["delta_Q"] for d in pats.values()), 2)
        self.assertLessEqual(max(d["delta_opt"] for d in pats.values()), 3)
        known = S.known_patterns(OBJS["almost_septuple"])
        summ = S.summarize_patterns(pats, known)
        opt = summ["optimal"]
        self.assertEqual(len(opt), 15)
        seen = [r for r in opt if r["seen"]]
        self.assertEqual(len(seen), 4)
        self.assertEqual(sorted({n.split(" (")[0] for r in seen for n in r["seen"]}), ["DKP a", "DKP b", "seed 1"])

    def test_canonical_is_invariant(self):
        rng = random.Random(RNG_SEED + 4)
        cands = S.pattern_candidates()
        perms = S._pattern_perms()
        for _ in range(40):
            pat = rng.sample(cands, rng.randint(1, 4))
            p = rng.choice(perms)
            img = [tuple(sorted(p[v] for v in h)) for h in pat]
            self.assertEqual(S.pattern_canonical(pat), S.pattern_canonical(img))


def old_style_canonical(pattern):
    """Independent canonical form: min over S5 x S2 of the sorted relabelled hyperedges."""
    best = None
    for p in permutations(range(5)):
        for sw in (False, True):
            perm = tuple(p) + ((6, 5) if sw else (5, 6))
            enc = tuple(sorted(tuple(sorted(perm[v] for v in h)) for h in pattern))
            if best is None or enc < best:
                best = enc
    return best if best is not None else ()


class TestPatternsR3(unittest.TestCase):
    """Patterns with regular triples (R3) as well as R4 and R5 (research note section 6.2)."""

    def test_canonical_matches_independent_implementation(self):
        rng = random.Random(RNG_SEED + 5)
        cands = S.pattern_candidates((3, 4, 5))
        self.assertEqual(len(cands), 30 + 25 + 11)
        for _ in range(150):
            pat = rng.sample(cands, rng.randint(1, 5))
            self.assertEqual(S.pattern_canonical(pat), old_style_canonical(pat))
        self.assertEqual(S.pattern_canonical([]), ())

    def test_r3_consistency_clauses(self):
        self.assertTrue(S.pattern_consistent([(0, 1, 2), (0, 1, 2, 3)]))
        self.assertFalse(S.pattern_consistent([(0, 1, 2), (0, 1, 2, 3), (0, 1, 2, 4)]))   # d- = 0
        self.assertTrue(S.pattern_consistent([(0, 1, 2, 3), (0, 1, 2, 4)]))
        self.assertFalse(S.pattern_consistent([(0, 1, 2, 3), (0, 1, 2, 4), (0, 1, 2, 5)]))
        self.assertTrue(S.pattern_consistent([(0, 1, 2), (0, 1, 3)]))
        self.assertFalse(S.pattern_consistent([(0, 1, 2), (0, 1, 3), (0, 1, 4)]))         # u + v +- 2r
        # the regular-triple fact behind the d_- = 0 clause, on Euler's triple {1, 3, 8}
        self.assertIn(Fr(0), d_pm(Fr(1), Fr(3), Fr(8)))

    def test_r3_enumeration_complete_to_three_relations(self):
        pats = S.enumerate_patterns(3, sizes=(3, 4, 5))
        self.assertEqual(sorted({len(p) for p in pats}), [0, 1, 2, 3])
        cands = S.pattern_candidates((3, 4, 5))
        brute = {()}
        for k in (1, 2, 3):
            for sub in combinations(cands, k):
                if S.pattern_consistent(sub):
                    brute.add(S.pattern_canonical(sub))
        self.assertEqual(set(pats), brute)
        self.assertEqual(len(brute), 1 + 6 + 51 + 468)

    def test_r3_optimal_classes(self):
        pats = S.enumerate_patterns(4, sizes=(3, 4, 5))
        levels = {}
        for p in pats:
            levels[len(p)] = levels.get(len(p), 0) + 1
        self.assertEqual(levels, {0: 1, 1: 6, 2: 51, 3: 468, 4: 4630})
        self.assertEqual(max(d["delta_Q"] for d in pats.values()), 2)      # the bound of section 5
        self.assertEqual(max(d["delta_opt"] for d in pats.values()), 3)
        known = S.known_patterns(OBJS["almost_septuple"], (3, 4, 5))
        summ = S.summarize_patterns(pats, known)
        self.assertEqual(len(summ["optimal"]), 33)
        self.assertEqual(sum(1 for r in summ["optimal"] if r["r3"]), 18)
        self.assertEqual(sum(1 for r in summ["optimal"] if r["seen"]), 4)
        # without R3 the optimal classes are the 15 of the R4/R5 enumeration
        base = S.summarize_patterns(S.enumerate_patterns(4), S.known_patterns(OBJS["almost_septuple"]))
        self.assertEqual(sorted(r["pattern"] for r in base["optimal"]),
                         sorted(r["pattern"] for r in summ["optimal"] if not r["r3"]))
        # every optimal class: 4 relations, x and y each explained on all of Q
        for pat, d in pats.items():
            if (d["delta_Q"], d["delta_opt"]) == (2, 3) and d["cover_x"] == 5 and d["cover_y"] == 5:
                self.assertEqual(len(pat), 4)
        self.assertEqual(min(d["free"] for p, d in pats.items() if len(p) == 4), 2)   # k = 0 needs 5 relations

    @unittest.skipUnless(os.environ.get("P02_SLOW"), "set P02_SLOW=1 (about 2 minutes)")
    def test_r3_self_squaring_classes_slow(self):
        pats = S.enumerate_patterns(5, sizes=(3, 4, 5))
        self.assertEqual(sum(1 for p in pats if len(p) == 5), 43247)
        ss = [(p, d) for p, d in pats.items() if d["free"] == 0]
        self.assertEqual(len(ss), 181)
        self.assertTrue(all(len(p) == 5 for p, _ in ss))
        self.assertEqual(sum(1 for _, d in ss if d["r3"]), 127)
        hub = [p for p, d in ss if any(len(h) == 3 and any(len(g) == 5 and set(h) <= set(g) for g in p) for h in p)]
        hub_q = [p for p in hub if any(len(h) == 3 and max(h) < 5 and any(len(g) == 5 and set(h) <= set(g)
                                                                           for g in p) for h in p)]
        self.assertEqual((len(hub), len(hub_q)), (75, 29))
        levels = {}
        for p in pats:
            levels[len(p)] = levels.get(len(p), 0) + 1
        self.assertEqual(levels, {0: 1, 1: 6, 2: 51, 3: 468, 4: 4630, 5: 43247})


def order_by_group_law(E, P, bound=20):
    Q = P
    for n in range(1, bound + 1):
        if Q is None:
            return n
        Q = E.add(Q, P)
    return None


class TestOrder4(unittest.TestCase):
    """Regular triples with R of order 4 (research note sections 1.2, 1.3 and 6.3)."""

    def test_family_members(self):
        fam = S.order4_family(8)
        self.assertEqual([rec["n"] for rec in fam], [2, 3, 4, 5, 6, 7, 8])
        for rec in fam:
            T = rec["triple"]
            a, b, c = T
            self.assertTrue(dioph(T) and 0 not in T and len(set(T)) == 3)
            self.assertFalse(any(u * v == -1 for u, v in combinations(T, 2)))
            r = sqrt_or_none(a * b + 1)
            self.assertTrue(c in (a + b + 2 * r, a + b - 2 * r) or a in (b + c + 2 * sqrt_or_none(b * c + 1),
                                                                        b + c - 2 * sqrt_or_none(b * c + 1)))
            E = R.InducedCurve(*T)
            Rp = (1 / (a * b * c), sqrt_or_none(a * b + 1) * sqrt_or_none(a * c + 1) * sqrt_or_none(b * c + 1)
                  / (a * b * c))
            self.assertEqual(order_by_group_law(E, Rp), 4)
            self.assertEqual(order_by_group_law(E, E.S), 8)
            twoR = E.add(Rp, Rp)
            self.assertEqual(twoR[1], 0)                                   # 2R is 2-torsion
            self.assertIn(twoR[0], (-1 / a, -1 / b, -1 / c))
            self.assertIn(Rp, (E.mul(2, E.S), E.mul(-2, E.S)))             # R = +-2S (regular triple)
        got = [frozenset(rec["triple"]) for rec in fam[:4]]
        self.assertEqual(got, [frozenset(Fr(v) for v in T) for T in S.ORDER4_TRIPLES])
        # the first member is the Z/2 x Z/8 triple of tests/p02/test_known.py (T_Z2Z8 there)
        self.assertEqual(got[0], frozenset(Fr(v) for v in ("-85/84", "49/60", "-36/35")))

    def test_quadratic_in_a_independently(self):
        """a w_c = 2r(r^2-1)a^2 + (4r^4-6r^2+1)a + 2r(r^2-1)^2 at random rationals; its
        discriminant is -4r^4+4r^2+1; and the C8 points from nG satisfy s^2 = -4r^4+4r^2+1."""
        rng = random.Random(RNG_SEED + 6)
        for _ in range(40):
            a = Fr(rng.randint(-30, 30) or 1, rng.randint(1, 20))
            r = Fr(rng.randint(-30, 30), rng.randint(1, 20))
            b = (r * r - 1) / a
            c = a + b + 2 * r
            w_c = c * c * a * b - c * a * b * b - c * a * a * b - 2 * a * b - 1
            quad = 2 * r * (r * r - 1) * a * a + (4 * r ** 4 - 6 * r * r + 1) * a + 2 * r * (r * r - 1) ** 2
            self.assertEqual(a * w_c, quad)
            A2, A1, A0 = 2 * r * (r * r - 1), 4 * r ** 4 - 6 * r * r + 1, 2 * r * (r * r - 1) ** 2
            self.assertEqual(A1 * A1 - 4 * A2 * A0, -4 * r ** 4 + 4 * r * r + 1)
        for rec in S.order4_family(6):
            X, Y = rec["X"], rec["Y"]
            self.assertEqual(Y * Y, X ** 3 + X ** 2 + X + 1)
            r = Y / (1 + X * X)
            self.assertTrue(is_sq(-4 * r ** 4 + 4 * r * r + 1))

    def test_triple_from_points_roundtrip(self):
        rng = random.Random(RNG_SEED + 7)
        done = 0
        while done < 20:
            a = Fr(rng.randint(-20, 20) or 1, rng.randint(1, 9))
            r = Fr(rng.randint(-30, 30), rng.randint(1, 9))
            b = (r * r - 1) / a
            m = Fr(rng.randint(-9, 9), rng.randint(1, 9))
            den = b * m * m - a
            if b == 0 or den == 0:
                continue
            k = (2 * a - 2 * b * m) / den
            c = ((1 + m * k) ** 2 - 1) / a
            T = (a, b, c)
            if 0 in T or len(set(T)) < 3 or not dioph(T) or any(u * w == -1 for u, w in combinations(T, 2)):
                continue
            # an isomorphic model X' = mu^2 X + v of Y^2 = (X + bc)(X + ac)(X + ab)
            v = Fr(rng.randint(-9, 9), rng.randint(1, 9))
            mu = Fr(rng.randint(1, 9), rng.randint(1, 9))
            e = [-b * c * mu * mu + v, -a * c * mu * mu + v, -a * b * mu * mu + v]
            Sp = (v, a * b * c * mu ** 3)
            Rx = a * b * c * (1 / (a * b * c)) * mu * mu + v            # X(R) = abc * x(R) = 1 before scaling
            got = S.triple_from_points(e, Sp, (Rx, None))
            self.assertIn(frozenset(got), (frozenset(T), frozenset(-u for u in T)))
            self.assertTrue(dioph(got))
            done += 1
        with self.assertRaises(ValueError):                              # X(R) - X(S) not a square
            S.triple_from_points([Fr(-3), Fr(-8), Fr(-24)], (Fr(0), Fr(24)), (Fr(2), None))

    def test_order4_other_torsion_candidates_fail(self):
        """On the curves n = 2..5 of C8 the order-4 points S' = +-R + T (T 2-torsion, T != 2R)
        have X(R) - X(S') = 2 r^2 (r the C8 parameter; X = abc x), never a square: they give no triple."""
        for rec in S.order4_family(5):
            T = rec["triple"]
            a, b, c = T
            r = rec["Y"] / (1 + rec["X"] ** 2)
            E = R.InducedCurve(*T)
            Rp = S.r_point(*T)
            twoR = E.add(Rp, Rp)
            for t2 in [(-1 / v, Fr(0)) for v in T]:
                if t2 == twoR:
                    continue
                for Sp in (E.add(Rp, t2), E.add(E.neg(Rp), t2)):
                    self.assertEqual(order_by_group_law(E, Sp), 4)
                    diff = a * b * c * (Rp[0] - Sp[0])
                    self.assertEqual(diff, 2 * r * r)
                    self.assertFalse(is_sq(diff))

    def test_r_orbits(self):
        # DKMS: on T(t) the R-orbit of P_d is the 3-cycle {d, e+, e-}
        for c in OBJS["sextuple"]:
            if not c.name.startswith("T(") or len(S.fmt(c.elements[3])) > 30:
                continue
            T = c.elements[:3]
            P = R.InducedCurve(*T).point(c.elements[3])
            orb = S.r_orbit(T, P)
            self.assertEqual(len(orb), 3, c.name)
            self.assertEqual(set(orb), set(c.elements[3:]), c.name)
        # order 4: on the rank-0 member (R = 2S or -2S) the orbit of S is S, 3S, 5S, 7S or
        # S, -S, -3S, -5S: the x-values are 0, 0, d, d in cyclic order, with d = x(3S) = 20/21
        for T in (tuple(Fr(v) for v in S.ORDER4_TRIPLES[0]), tuple(-Fr(v) for v in S.ORDER4_TRIPLES[0])):
            E = R.InducedCurve(*T)
            orb = S.r_orbit(T, E.S)
            self.assertEqual(len(orb), 4)
            self.assertEqual(orb.count(0), 2)
            (dv,) = set(orb) - {0}
            self.assertIn(dv, d_pm(*T))
            self.assertEqual(abs(dv), Fr(20, 21))
            self.assertTrue(any(orb[i] == orb[(i + 1) % 4] == 0 for i in range(4)))
        # the diagonal of a 4-cycle: translation by the 2-torsion point (-1/a, 0) sends x to
        # -1/a + (a-b)(a-c)/(abc(ax+1)), so x x' + 1 = (bc + (abc+a-b-c)x - bc x^2)/(bc(ax+1))
        for T in [tuple(Fr(v) for v in S.ORDER4_TRIPLES[0]), (Fr(1), Fr(3), Fr(8)),
                  tuple(BY_NAME["seed 1"].elements[:3])]:
            a, b, cc = T
            E = R.InducedCurve(*T)
            P = E.add(E.S, S.r_point(*T))
            for Q in (P, E.add(P, P), E.add(P, E.S)):
                if Q is None or Q[1] == 0:
                    continue
                Q2 = E.add(Q, (-1 / a, Fr(0)))
                x0 = Q[0]
                self.assertEqual(Q2[0], -1 / a + (a - b) * (a - cc) / (a * b * cc * (a * x0 + 1)))
                self.assertEqual(x0 * Q2[0] + 1, (b * cc + (a * b * cc + a - b - cc) * x0 - b * cc * x0 * x0)
                                 / (b * cc * (a * x0 + 1)))
        # on a regular order-4 triple 2R is one of the 2-torsion points, so the diagonal
        # d_0 d_2 + 1 of a 4-cycle is this quantity for v = the element with 2R = (-1/v, 0)
        T = tuple(Fr(v) for v in S.ORDER4_TRIPLES[0])
        E = R.InducedCurve(*T)
        twoR = E.add(S.r_point(*T), S.r_point(*T))
        self.assertEqual(twoR[1], 0)
        self.assertIn(twoR[0], [-1 / v for v in T])
        # a hub of infinite-order R: no finite orbit
        c = BY_NAME["seed 1"]
        T = c.elements[:3]
        self.assertIsNone(S.r_orbit(T, R.InducedCurve(*T).point(c.elements[3])))


class TestNonRegularSquareQuadruples(unittest.TestCase):
    def test_only_double_extensions(self):
        """A non-regular sub-quadruple with e+ e- + 1 a square occurs only where both e+- are
        elements and compatible (DKMS-type double extensions), and in no almost-septuple.
        (Gibbs-6's base quadruple has both e+- = e4, e5 as elements, but e4 e5 + 1 is not a square.)"""
        for c in ALL:
            regq = set(c.regular_quadruples)
            nonreg = sorted(Q for Q in c.dkms_quadruples if Q not in regq)
            compatible_doubles = sorted(Q for Q, p, m in c.double_extensions
                                        if Q not in regq and (min(p, m), max(p, m)) not in set(c.missing))
            self.assertEqual(nonreg, compatible_doubles, c.name)
            for Q in c.dkms_quadruples:                          # independent: G = p^2 + sum a^2 - ...
                v = [c.elements[i] for i in Q]
                p = v[0] * v[1] * v[2] * v[3]
                G = p * p + sum(u * u for u in v) - 2 * sum(u * w for u, w in combinations(v, 2)) - 6 * p - 3
                self.assertTrue(is_sq(G))
            if c.kind == "almost_septuple":
                self.assertEqual(nonreg, [], c.name)
            for Q in regq:                                       # regular: G = (p - 1)^2
                v = [c.elements[i] for i in Q]
                p = v[0] * v[1] * v[2] * v[3]
                self.assertEqual(R.sextuple_discriminant(*v), (p - 1) ** 2)


class TestCurveSummary(unittest.TestCase):
    def test_min_rank_logic_on_synthetic_data(self):
        c = BY_NAME["Gibbs 1999"]
        reqs = S.object_curve_requests(c)
        self.assertEqual(len(reqs), 20)
        self.assertTrue(all(len(zs) == 3 for _, zs in reqs))
        key = lambda T: ",".join(S.fmt(c.elements[i]) for i in T)  # noqa: E731
        data = {key(T): {"rank": [4, 4], "heights": {}} for T, _ in reqs}
        data[key(reqs[0][0])] = {"rank": [2, 2], "heights": {}}
        data[key(reqs[1][0])] = {"infinite_order_point": True, "heights": {}, "error": "timeout"}   # >= 1
        summ = S.object_curve_summary(c, data)
        self.assertEqual((summ["min_rank"], summ["min_rank_determined"]), (2, False))
        self.assertEqual(summ["argmin_undecided"], [c.lab(reqs[1][0])])
        data[key(reqs[1][0])] = {"rank": [2, 5], "heights": {}}                                  # >= 2
        summ = S.object_curve_summary(c, data)
        self.assertEqual((summ["min_rank"], summ["min_rank_determined"]), (2, True))
        self.assertEqual(summ["argmin"], [c.lab(reqs[0][0])])
        self.assertEqual(summ["rank_histogram"], {"2": 1, "4": 18, "[2,5]": 1})
        # the minimum is determined, but a [2,5] row may attain it as well: "attained only at argmin"
        # is not established (the situation of four family rows of section 3.3, referee item S20)
        self.assertEqual((summ["argmin_complete"], summ["argmin_undecided"]), (False, [c.lab(reqs[1][0])]))
        data[key(reqs[1][0])] = {"rank": [3, 5], "heights": {}}                                  # >= 3
        summ = S.object_curve_summary(c, data)
        self.assertEqual((summ["min_rank"], summ["argmin_complete"], summ["argmin_undecided"]), (2, True, []))
        a = BY_NAME["seed 1"]
        reqs = S.object_curve_requests(a)
        self.assertEqual(len(reqs), 30)                              # triples not containing both x and y
        self.assertTrue(all(set(zs) <= {5, 6} for _, zs in reqs))
        self.assertEqual(len(S.object_curve_requests(BY_NAME["DKP-5"])), 4)


class TestResearchNote(unittest.TestCase):
    def test_appendix_is_the_generated_census(self):
        text = (REPO / "research" / "P02_STRUCTURE.md").read_text()
        i, j = text.find(S.MARKDOWN_BEGIN), text.find(S.MARKDOWN_END)
        self.assertTrue(i >= 0 and j > i, "generated block missing")
        self.assertEqual(text[i:j + len(S.MARKDOWN_END)] + "\n", S.markdown_appendix())


def _have(module):
    import importlib.util as u
    return u.find_spec(module) is not None


@unittest.skipUnless(_have("sympy"), "sympy missing")
class TestSymbolic(unittest.TestCase):
    def test_symbolic_identities(self):
        res = S.symbolic_checks()
        self.assertTrue(all(res.values()), [k for k, v in res.items() if not v])
        self.assertEqual(len(res), 16)


@unittest.skipUnless(_have("cypari2"), "cypari2 missing")
class TestPari(unittest.TestCase):
    def test_hub_and_min_ranks(self):
        from src.p02.mw import TripleMW, new_pari
        pari = new_pari()
        # (object, triple labels, rank): the minimum over the 10 triples of Q is 4 for every object
        cases = [("seed 1", "a1 a2 a4", 4), ("seed 1", "a1 a4 a5", 6), ("seed 2", "a1 a3 a4", 4),
                 ("seed 3", "a1 a3 a5", 5), ("seed 3", "a1 a2 a3", 4), ("DKP a", "b1 b2 b3", 4),
                 ("DKP b", "b2 b3 e2", 4)]
        for name, labs, rank in cases:
            c = BY_NAME[name]
            val = dict(zip(c.labels, c.elements))
            mw = TripleMW(*(val[v] for v in labs.split()), pari=pari, saturation_bound=100)
            self.assertEqual((mw.rank_lower, mw.rank_upper), (rank, rank), (name, labs))
            self.assertEqual(mw.torsion_structure, [2, 2])
        c = BY_NAME["seed 1"]
        ranks = []
        for T in combinations(range(5), 3):
            mw = TripleMW(*(c.elements[i] for i in T), pari=pari, saturation_bound=100)
            ranks.append(mw.rank_upper)
            if T == (0, 1, 3):
                self.assertAlmostEqual(mw.height(mw.point_from_x(c.elements[5])), 9.945, places=2)
                self.assertAlmostEqual(mw.height(mw.point_from_x(c.elements[6])), 15.628, places=2)
        self.assertEqual(sorted(ranks), [4, 4, 4, 5, 5, 5, 5, 5, 5, 6])

    def test_order_r_search_small_grid(self):
        res = S.order_r_search(12, extra_pairs=[(Fr(-7, 6), Fr(3, 2)), (Fr(-23, 24), Fr(4, 3))])
        self.assertEqual(res["order4"], [])
        self.assertTrue(res["order3"])
        self.assertTrue(all(h[3] for h in res["order3"]))            # every order-3 hit is regular
        fams = {frozenset(K.family_triple(t)) for t in (Fr(3, 2), Fr(4, 3))}
        self.assertTrue(fams <= {frozenset(h[:3]) for h in res["order3"]})
        # the grid misses the order-4 family only because of its range: given the pair
        # (a, r) = (49/60, 2/5) of the first member, the same search finds it
        res4 = S.order_r_search(0, extra_pairs=[(Fr(49, 60), Fr(2, 5))])
        self.assertEqual([frozenset(h[:3]) for h in res4["order4"]],
                         [frozenset(Fr(v) for v in ("49/60", "-36/35", "-85/84"))])
        self.assertTrue(res4["order4"][0][3])                        # regular

    def test_curve_worker_modes_agree_with_triplemw(self):
        from src.p02.mw import TripleMW, new_pari
        pari = new_pari()
        c = BY_NAME["seed 1"]
        cases = [((Fr(1), Fr(3), Fr(8)), [Fr(120)], 1),
                 ((c.elements[0], c.elements[4], c.elements[5]), [c.elements[1], c.elements[2]], 3)]
        for T, pts, rank in cases:
            light = S._curve_worker(*(S.fmt(v) for v in T), [S.fmt(v) for v in pts], 100, "light")
            only = S._curve_worker(*(S.fmt(v) for v in T), [S.fmt(v) for v in pts], 100, "points")
            mw = TripleMW(*T, pari=pari, saturation_bound=100)
            self.assertEqual(light["rank"], [rank, rank])
            self.assertEqual((mw.rank_lower, mw.rank_upper), (rank, rank))
            self.assertNotIn("rank", only)
            self.assertTrue(light["infinite_order_point"] and only["infinite_order_point"])
            for v in pts:
                h = mw.height(mw.point_from_x(v))
                self.assertAlmostEqual(light["heights"][S.fmt(v)], h, places=9)
                self.assertAlmostEqual(only["heights"][S.fmt(v)], h, places=9)

    def test_min_rank_spot_checks(self):
        """Ranks quoted in sections 2.1 and 3.3 of the research note (ellrank, one call each)."""
        from src.p02.mw import new_pari, triple_model
        pari = new_pari()
        cases = [("seed 1", "a1 a5 x", 3), ("seed 1", "a2 a5 x", 3), ("seed 2", "a2 a3 x", 3),
                 ("seed 3", "a1 a5 x", 4), ("DKP a", "b1 e3 x", 3), ("DKP b", "b1 b4 y", 3),
                 ("Gibbs 1999", "a1 a2 a4", 3), ("Gibbs 1999", "a3 a5 a6", 3),
                 ("Gibbs-6", "b1 b2 b3", 5), ("Gibbs-6", "b2 b3 b4", 7), ("DKP-5", "b1 b2 b3", 4),
                 ("T(3/2), d=1680/3481", "t1 t2 t3", 1)]
        for name, labs, rank in cases:
            c = BY_NAME[name]
            val = dict(zip(c.labels, c.elements))
            E = pari.ellinit(triple_model(*(val[v] for v in labs.split()))[0])
            pari.setrand(1)
            rk = pari.ellrank(E, 1)
            self.assertEqual((int(rk[0]), int(rk[1])), (rank, rank), (name, labs))

    def test_order4_family_ranks(self):
        """C8 has rank 1 (so the regular order-4 family is infinite); E_T for n = 2..5.  For n = 4, 5 the
        bounds are [1, 1] but no point of infinite order is known: the lower bound rests on PARI's
        parity step, so "rank 1" is conditional there (referee item S15)."""
        from src.p02.mw import TripleMW, new_pari
        pari = new_pari()
        EC = pari.ellinit(S.ORDER4_FAMILY_AINVS)
        rk = pari.ellrank(EC)
        self.assertEqual((int(rk[0]), int(rk[1])), (1, 1))
        self.assertEqual([int(v) for v in pari.elltors(EC)[1]], [2])
        self.assertEqual(int(pari.ellglobalred(EC)[0]), 128)
        self.assertTrue(pari.ellisoncurve(EC, pari([0, 1])))
        self.assertEqual(int(pari.ellorder(EC, pari([0, 1]))), 0)        # (0, 1) has infinite order
        want = [(0, 0), (0, 2), (1, 1), (1, 1)]
        for T, (lo, hi) in zip(S.ORDER4_TRIPLES, want):
            mw = TripleMW(*(Fr(v) for v in T), pari=pari, saturation_bound=100, isogeny_search=False)
            self.assertEqual((mw.rank_lower, mw.rank_upper), (lo, hi), T)
            self.assertEqual(mw.torsion_structure, [8, 2], T)


def _compile_c_verifier(tmpdir):
    if not VERIFIER_B_SRC.exists() or shutil.which("gcc") is None:
        return None
    out = Path(tmpdir) / "p02_verify"
    proc = subprocess.run(["gcc", "-O2", "-std=c99", "-o", str(out), str(VERIFIER_B_SRC), "-lgmp"],
                          capture_output=True)
    return out if proc.returncode == 0 else None


@unittest.skipUnless(VERIFIER_A.exists(), "verifiers/p02_verify.py not present")
class TestVerifiers(unittest.TestCase):
    """Every object of the census through verifier A (Python) and verifier B (C+GMP)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p02_test_structure_")
        cls.commands = {"A": [sys.executable, str(VERIFIER_A)]}
        b = _compile_c_verifier(cls.tmp)
        if b is not None:
            cls.commands["B"] = [str(b)]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_verifier(self, name, certs, size, extra=()):
        lines = "".join(json.dumps({"elements": c["elements"]}) + "\n" for c in certs)
        proc = subprocess.run(self.commands[name] + ["--stream", "--quiet", "--size", str(size), *extra, "-"],
                              input=lines.encode(), capture_output=True, cwd=str(REPO), timeout=600)
        out = proc.stdout.decode()
        summ = [json.loads(ln.split(" ", 1)[1]) for ln in out.splitlines() if ln.startswith("P02_SUMMARY ")]
        self.assertEqual(len(summ), len(certs), out[-2000:] + proc.stderr.decode())
        return proc.returncode, summ

    def test_both_verifiers_available(self):
        if "B" not in self.commands:
            self.skipTest("C verifier did not compile")
        self.assertEqual(sorted(self.commands), ["A", "B"])

    def test_every_certificate(self):
        certs = S.certificates()
        self.assertEqual(len(certs), 21 + 5 + 6 + 5 + 7)
        for size in (3, 5, 6, 7):
            group = [c for c in certs if c["size"] == size]
            for name in self.commands:
                strict = ("--strict",) if size != 7 else ()
                code, summ = self.run_verifier(name, group, size, strict)
                for cert, s in zip(group, summ):
                    self.assertEqual(s["verdict"], cert["expect"], (name, cert["note"]))
                    if cert["expect"] == "REJECT":
                        self.assertEqual(s["nonsquare_list"], [[6, 7]], (name, cert["note"]))
                    else:
                        self.assertEqual(s["zero_square_pairs"], 0)
                self.assertEqual(code, 1 if size == 7 else 0, name)


if __name__ == "__main__":
    unittest.main()
