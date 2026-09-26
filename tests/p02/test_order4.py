#!/usr/bin/env python3
"""Tests for src/p02/order4.py (plain unittest; no pytest needed).

    python3 tests/p02/test_order4.py          # 23 tests, about 4 s (3.5-4.6 s measured on the shared VM)
    python3 tests/p02/test_order4.py -v

Everything needs PARI (cypari2) and gmpy2, and gcc + GMP for verifier B; the tests are skipped if
cypari2 is missing.  The arithmetic checks use this file's own code (square test, group law on
y^2 = (ax+1)(bx+1)(cx+1), point counting over F_p), not the module's.  Checks:
  * (L5) Kubert's family: 8t^2 - 8t + 1 is a square exactly for t = t(m); those curves have torsion
    Z/2 x Z/8 and random other t do not; the invariant n and the model E_n (R of order 4, 2R = (-nA^2, 0),
    isomorphic to Kubert's curve); isomorphic m give one key; the m order is a stable prefix order;
  * triples: the four probe triples of the orchestrator are rediscovered on their curves, by the reduced
    genus-2 search and by the lattice search; the regular C8 triple {-36/35, 49/60, -85/84} comes from a
    torsion point S of order 8; T(W) satisfies ab+1 = (n_c/W)^2 etc.; the isomorphism E_n -> E_T maps
    generators and torsion to points of E_T; on a curve with rank E''_n = 0 the list is complete;
  * (L1) the order-4 criterion agrees with the group law on order-4 triples and on other triples;
  * (L2)/(L3) on random coset points (own group law): 19 of 21 squares, exactly the non-square diagonals
    missing; T u {d_i, d_i+1} regular quintuples; the closed form of d0 d2 + 1 and of x(P + 2R);
  * the cycle search: coverage metadata, cycle counts, the translate = R-cycle check, rank 0;
  * (L4) the models of C_T and D_T (points map to the defining equations), and
    #X_T(F_p) = p + 1 - (a_p(E_T) + a_p(C_T) + a_p(D_T)) by direct point counting on the fibre product;
    the finite determination when a rank bound is 0, whose D-route candidate list contains x = -1/B, the
    image of O of the cubic model (regression for review finding F2);
  * (L6) stage 1b: the curve data of a triple and the m-orbit (own inversion of m = 4 mu/(1 - mu)); a
    mu-box run re-finds the probe triples with the Pythagorean relations (own check), is idempotent and
    resumable, and the m-box treats its curves as done; importing a triple onto an already recorded curve
    appends only that triple; the import CLI skips present triples and rejects non-order-4 ones;
  * hits: a fake diagonal hit is rejected by both verifiers and not stored; a genuine almost-septuple
    (a known seed arranged as a 4-cycle) passes both verifiers and is stored in a temporary corpus; a fake
    septuple goes to FLAGGED_REJECTED;
  * the drivers: stage 1 and stage 2 checkpoint/resume give the same result as one uninterrupted run;
    the hub list is readable by hub.read_hub_list.
"""
import json
import os
import random
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction as Fr
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import importlib.util

HAVE_PARI = all(importlib.util.find_spec(m) is not None for m in ("cypari2", "gmpy2"))

if HAVE_PARI:
    from src.p02 import corpus as C  # noqa: E402
    from src.p02 import hub as H  # noqa: E402
    from src.p02 import known as K  # noqa: E402
    from src.p02 import order4 as O  # noqa: E402
    from src.p02.mw import default_pari, gen_to_fraction  # noqa: E402

PROBE = {  # m -> the triples of the orchestrator's probe (up to sign)
    Fr(-16, 5): [("-64/255", "119/120", "225/136")],                                   # t = -5/7
    Fr(3): [("-1189/280", "-567/290", "-3200/1827")],                                   # t = -14
    Fr(-13, 4): [("-2560/1157", "-10591/9360", "1053/7120"),                            # t = -24/41
                 ("-12800/38181", "-979/3120", "16731/7120")],
}
C8 = ("-36/35", "49/60", "-85/84")
T1 = ("-64/255", "119/120", "225/136")          # rank 1
T2 = ("-2560/1157", "-10591/9360", "1053/7120")  # rank 2


# ---------------------------------------------------------------------------- own exact code
def jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def sq(q) -> bool:
    q = Fr(q)
    if q < 0:
        return False
    n, d = q.numerator, q.denominator
    return isqrt(n) ** 2 == n and isqrt(d) ** 2 == d


def qsqrt(q):
    q = Fr(q)
    return Fr(isqrt(q.numerator), isqrt(q.denominator))


class Curve:
    """y^2 = (ax+1)(bx+1)(cx+1) with the chord-tangent law (None = O); own code."""

    def __init__(self, a, b, c):
        self.a, self.b, self.c = Fr(a), Fr(b), Fr(c)
        self.A3 = self.a * self.b * self.c
        self.A2 = self.a * self.b + self.a * self.c + self.b * self.c
        self.A1 = self.a + self.b + self.c

    def f(self, x):
        return (self.a * x + 1) * (self.b * x + 1) * (self.c * x + 1)

    def on(self, P):
        return P is None or P[1] ** 2 == self.f(P[0])

    def add(self, P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2:
            if y1 + y2 == 0:
                return None
            lam = (3 * self.A3 * x1 * x1 + 2 * self.A2 * x1 + self.A1) / (2 * y1)
        else:
            lam = (y2 - y1) / (x2 - x1)
        x3 = (lam * lam - self.A2) / self.A3 - x1 - x2
        return (x3, -(y1 + lam * (x3 - x1)))

    def neg(self, P):
        return None if P is None else (P[0], -P[1])

    def mul(self, n, P):
        if n < 0:
            n, P = -n, self.neg(P)
        out = None
        while n:
            if n & 1:
                out = self.add(out, P)
            P = self.add(P, P)
            n >>= 1
        return out

    def point(self, x):
        v = self.f(Fr(x))
        return (Fr(x), qsqrt(v)) if sq(v) else None


def R_of(T):
    a, b, c = (Fr(v) for v in T)
    r, s, t = qsqrt(a * b + 1), qsqrt(a * c + 1), qsqrt(b * c + 1)
    return (1 / (a * b * c), r * s * t / (a * b * c))


def regular5(xs):
    """Dujella's regular-quintuple relation for (a, b, c; d, e) with {a,b,c} the first three."""
    a, b, c, d, e = xs
    return (a * b * c * d * e + 2 * a * b * c + a + b + c - d - e) ** 2 == \
        4 * (a * b + 1) * (a * c + 1) * (b * c + 1) * (d * e + 1)


def chi(v, p):
    v %= p
    if v == 0:
        return 0
    return 1 if pow(v, (p - 1) // 2, p) == 1 else -1


def modp(q, p):
    q = Fr(q)
    return q.numerator * pow(q.denominator, -1, p) % p


def count_XT(A, B, Cc, p):
    """#X_T(F_p) for the smooth model of {y^2 = (Ax+1)(Bx+1)(Cx+1), w^2 = BC(Ax+1)N(x)}: generic fibres
    (1+chi(f1))(1+chi(f2)); over a root of only one of f1, f2 the other square class; over x = -1/A (both
    vanish) and over infinity (both of odd degree) the points of the unramified quotient D_T."""
    a, b, c = modp(A, p), modp(B, p), modp(Cc, p)
    bc = b * c % p
    k = (a * b * c + a - b - c) % p
    tot = 0
    for x in range(p):
        f1 = (a * x + 1) * (b * x + 1) * (c * x + 1) % p
        N = (bc + k * x - bc * x * x) % p
        f2 = bc * (a * x + 1) * N % p
        if f1 == 0 and f2 == 0:
            tot += 1 + chi(bc * (b * x + 1) * (c * x + 1) * N, p)
        elif f1 == 0:
            tot += 1 + chi(f2, p)
        elif f2 == 0:
            tot += 1 + chi(f1, p)
        else:
            tot += (1 + chi(f1, p)) * (1 + chi(f2, p))
    return tot + 1 + chi(-bc, p)


def good_prime(A, B, Cc, p):
    """All of A, B, C, A-B, A-C, B-C, BC units mod p, and the five branch values -1/A, -1/B, -1/C and
    the roots of N pairwise distinct over F_p-bar."""
    vals = [A, B, Cc, A - B, A - Cc, B - Cc]
    if any(Fr(v).numerator % p == 0 or Fr(v).denominator % p == 0 for v in vals):
        return False
    a, b, c = modp(A, p), modp(B, p), modp(Cc, p)
    bc = b * c % p
    k = (a * b * c + a - b - c) % p
    if (k * k + 4 * bc * bc) % p == 0:
        return False
    for z in (a, b, c):
        x = (-pow(z, -1, p)) % p
        if (bc + k * x - bc * x * x) % p == 0:
            return False
    return True


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestKubert(unittest.TestCase):
    def test_full_two_torsion_parametrisation(self):
        pari = default_pari()
        rnd = random.Random(5)
        ms = [Fr(rnd.randint(-30, 30), rnd.randint(1, 20)) for _ in range(25)]
        for m in ms:
            t = O.t_of_m(m)
            if t is None:
                continue
            self.assertEqual(8 * t * t - 8 * t + 1, ((m * m + 8 * m + 8) / (8 - m * m)) ** 2)
            if t in (0, 1, Fr(1, 2)):
                continue
            E = O.ellinit_q(pari, O.kubert_ainvs(t))
            self.assertEqual([int(v) for v in pari.elltors(E)[1]], [8, 2], m)
        # converse: small t with 8t^2 - 8t + 1 a square are t(m) for m = (s - 1)/t (the line through (0, 1)),
        # and small t without the square condition have torsion Z/8 only
        full = cyc = 0
        for p in range(-9, 10):
            for q in range(1, 10):
                if gcd(p, q) != 1:
                    continue
                t = Fr(p, q)
                if t in (0, 1, Fr(1, 2)):
                    continue
                v = 8 * t * t - 8 * t + 1
                E = O.ellinit_q(pari, O.kubert_ainvs(t))
                if E[11] == 0:
                    continue
                st = [int(u) for u in pari.elltors(E)[1]]
                if sq(v):
                    full += 1
                    m = (qsqrt(v) - 1) / t
                    self.assertEqual(O.t_of_m(m), t)
                    self.assertEqual(st, [8, 2])
                else:
                    cyc += 1
                    self.assertEqual(st, [8], t)
        self.assertGreater(full, 3)
        self.assertGreater(cyc, 50)

    def test_m_values_order(self):
        a, b = O.m_values(7), O.m_values(9)
        self.assertEqual(b[:len(a)], a)
        self.assertEqual(len(set(b)), len(b))
        self.assertTrue(all(max(abs(m.numerator), m.denominator) <= 9 for m in b))
        hs = [max(abs(m.numerator), m.denominator) for m in b]
        self.assertEqual(hs, sorted(hs))
        # every rational of height <= 9 is listed
        allq = {Fr(p, q) for p in range(-9, 10) for q in range(1, 10)}
        self.assertEqual(set(b), allq)

    def test_invariant_n_and_model(self):
        pari = default_pari()
        for m in (Fr(-16, 5), Fr(3), Fr(-13, 4), Fr(-1, 2), Fr(7, 3)):
            d, why = O.kubert_to_n(m, pari)
            self.assertIsNone(why)
            n, iA = d["n"], d["iA"]
            self.assertTrue(d["kappa"] > 0)
            self.assertEqual(gcd(*n), 1)
            cv = O.Order4Curve(n, iA, pari)
            # E_n is isomorphic to Kubert's curve: equal minimal models
            Ek = O.ellinit_q(pari, d["kubert_ainvs"])
            mk = pari.ellminimalmodel(Ek)
            mn = pari.ellminimalmodel(cv.E)
            self.assertEqual([str(mk[i]) for i in range(5)], [str(mn[i]) for i in range(5)])
            # R = (0, n1 n2 n3) has order 4 and 2R = (-nA^2, 0), with own arithmetic on the monic cubic
            e = [-v * v for v in n]
            X = Fr(0)
            Y = Fr(n[0] * n[1] * n[2])
            fp = sum((X - e[i]) * (X - e[j]) for i, j in ((0, 1), (0, 2), (1, 2)))
            lam = fp / (2 * Y)
            X2 = lam * lam - sum(-v for v in e) - 2 * X
            self.assertEqual(X2, e[iA])
            # the m' with the same t gives the same key
            t = d["t"]
            m2 = (8 - 8 * t) / (t * m)
            d2, _ = O.kubert_to_n(m2, pari)
            self.assertEqual(O.t_of_m(m2), t)
            self.assertEqual(O.curve_key(d2["n"]), O.curve_key(n))


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestTriples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = {m: O.process_curve(m) for m in list(PROBE) + [Fr(-1, 2)]}

    def test_probe_triples_rediscovered(self):
        for m, expect in PROBE.items():
            got = {tr["key"] for tr in self.res[m]["triples"]}
            self.assertEqual(got, {C.key_of([Fr(z) for z in T]) for T in expect}, m)
            for tr in self.res[m]["triples"]:
                self.assertIn("D_reduced_height", tr["sources"])
                self.assertIn("lattice_S", tr["sources"])
                self.assertTrue(tr["checks"]["ok"])
                self.assertFalse(tr["S_torsion"])

    def test_c8_triple_from_torsion(self):
        trs = self.res[Fr(-1, 2)]["triples"]
        keys = {tr["key"]: tr for tr in trs}
        k8 = C.key_of([Fr(z) for z in C8])
        self.assertIn(k8, keys)
        tr = keys[k8]
        self.assertIn("torsion_S", tr["sources"])
        self.assertEqual(tr["S_order"], 8)
        self.assertTrue(tr["regular"])
        self.assertEqual(self.res[Fr(-1, 2)]["curve"]["rank"]["upper"], 0)
        self.assertTrue(self.res[Fr(-1, 2)]["curve"]["triples_complete"])

    def test_triple_formula_and_isomorphism(self):
        pari = default_pari()
        for m in PROBE:
            cur = self.res[m]["curve"]
            cv = O.Order4Curve(cur["n"], cur["iA"], pari)
            cv.compute_rank()
            for tr in self.res[m]["triples"]:
                W = Fr(tr["W"])
                t = cv.triple_from_W(W)
                a = t["T_raw"]
                n = cv.n
                # ab + 1 = (n_c / W)^2 for {a, b, c} indexed like n
                for i, j, kk in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
                    self.assertEqual(a[i] * a[j] + 1, Fr(n[kk], 1) ** 2 / W ** 2)
                # E_n -> E_T: generators and torsion go to points of y^2 = prod(a_i x + 1)
                s = t["sign"]
                Tc = [Fr(z) for z in tr["triple"]]
                E = Curve(*Tc)
                for P in list(cv.gens) + list(cv.torsion):
                    x = cv.x_on_triple(W, t["Y"], s, P)
                    if x is None:
                        continue
                    self.assertTrue(sq(E.f(x)), (m, P))
                self.assertEqual(tr["extra_x"], [C.fmt(cv.x_on_triple(W, t["Y"], s, G)) for G in cv.gens])

    def test_complete_when_E2_rank_zero(self):
        cur = self.res[Fr(-16, 5)]["curve"]
        self.assertEqual(cur["rank_E2"]["upper"], 0)
        self.assertTrue(cur["triples_complete"])
        self.assertIn("2040/13", cur["rank_E2"]["torsion_W"])
        self.assertEqual(cur["n_triples"], 1)

    def test_order4_criterion(self):
        rnd = random.Random(11)
        cases = [[Fr(z) for z in T] for T in list(PROBE[Fr(-13, 4)]) + [T1, C8]]
        order4 = len(cases)
        # other triples: regular triples {a, b, a+b+2r} and Euler-type triples
        while len(cases) < order4 + 40:
            a = Fr(rnd.randint(-20, 20), rnd.randint(1, 9))
            r = Fr(rnd.randint(-20, 20), rnd.randint(1, 9))
            if a == 0 or r * r == 1:
                continue
            b = (r * r - 1) / a
            c = a + b + 2 * r
            T = [a, b, c]
            if 0 in T or len(set(T)) < 3 or not all(sq(u * v + 1) for u, v in combinations(T, 2)):
                continue
            cases.append(T)
        cases.append([Fr(1), Fr(3), Fr(8)])
        for i, T in enumerate(cases):
            E = Curve(*T)
            R = R_of(T)
            Q, n = R, 1
            while Q is not None and n <= 12:
                Q = E.add(Q, R)
                n += 1
            is4 = Q is None and n == 4
            lab = O.order4_labelling(T)
            self.assertEqual(lab is not None, is4, T)
            if i < order4:
                self.assertTrue(is4)
                A = lab[0]
                self.assertEqual(E.add(R, R), (-1 / A, Fr(0)))
            chk = O.check_order4_triple(T)
            self.assertEqual(chk.get("ok", False), is4)


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestCycles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pts = {}
        for T in (T1, T2):
            res = O.process_curve({T1: Fr(-16, 5), T2: Fr(-13, 4)}[T])
            tr = [x for x in res["triples"] if x["key"] == C.key_of([Fr(z) for z in T])][0]
            cls.pts[T] = ([Fr(z) for z in tr["triple"]], [Fr(x) for x in tr["extra_x"]])

    def random_cycles(self, T, xs, n, rnd):
        """Random coset points P = S + 2Q, Q = sum k_i G_i + k0 S (own group law), with their R-cycles."""
        E = Curve(*T)
        R = R_of(T)
        S = (Fr(0), Fr(1))
        gens = [E.point(x) for x in xs] + [S]
        out = []
        while len(out) < n:
            ks = [rnd.randint(-2, 2) for _ in gens]
            Q = None
            for k, G in zip(ks, gens):
                Q = E.add(Q, E.mul(k, G))
            P = E.add(S, E.mul(2, Q))
            if P is None:
                continue
            cyc = [P]
            for _ in range(4):
                cyc.append(E.add(cyc[-1], R) if cyc[-1] is not None else None)
            if any(c is None for c in cyc[:4]):
                continue
            self.assertEqual(cyc[4], P)          # 4R = O
            d = [c[0] for c in cyc[:4]]
            if 0 in d or len(set(d)) < 4 or set(d) & set(T):
                continue
            out.append((P, d))
        return out

    def test_four_cycle_lemma_and_closed_form(self):
        rnd = random.Random(3)
        for T, (Tq, xs) in self.pts.items():
            lab = O.order4_labelling(Tq)
            A, B, Cc = lab
            for P, d in self.random_cycles(Tq, xs, 12, rnd):
                seven = Tq + d
                fails = [(i, j) for i, j in combinations(range(7), 2) if not sq(seven[i] * seven[j] + 1)]
                expect = ([] if sq(d[0] * d[2] + 1) else [(3, 5)]) + ([] if sq(d[1] * d[3] + 1) else [(4, 6)])
                self.assertEqual(sorted(fails), sorted(expect))
                for i in range(4):
                    self.assertTrue(regular5(Tq + [d[i], d[(i + 1) % 4]]))
                    self.assertTrue(all(sq(t * d[i] + 1) for t in Tq))
                self.assertEqual(O.diagonal_closed_form(A, B, Cc, d[0]), d[0] * d[2] + 1)
                self.assertEqual(O.translate_2R(A, B, Cc, d[0]), d[2])
                self.assertEqual(O.diagonal_closed_form(A, B, Cc, d[1]), d[1] * d[3] + 1)

    def test_quotient_models_and_point_counts(self):
        pari = default_pari()
        rnd = random.Random(8)
        for T, (Tq, xs) in self.pts.items():
            A, B, Cc = O.order4_labelling(Tq)
            mods = O.diagonal_curve_ainvs(A, B, Cc)
            BC = B * Cc
            k = A * BC + A - B - Cc

            def N(x):
                return BC + k * x - BC * x * x
            # points of the Weierstrass models map to the defining equations
            for name in ("C", "D"):
                cub = mods[name]["cubic"]
                E = O.ellinit_q(pari, mods[name]["ainvs"])
                pari.setrand(1)
                gens = list(pari.ellrank(E, 1)[3])
                self.assertTrue(gens)
                for G in gens:
                    for mult in (1, 2, 3):
                        P = pari.ellmul(E, G, mult)
                        X, Y = gen_to_fraction(P[0]), gen_to_fraction(P[1])
                        s, z = X / cub[0], Y / cub[0]
                        if name == "C":
                            self.assertEqual(z * z, BC * (A * s + 1) * N(s))
                        elif s != 0:
                            x, v = -1 / B + 1 / s, z / (s * s)
                            self.assertEqual(v * v, BC * (B * x + 1) * (Cc * x + 1) * N(x))
            # at coset points: diagonal square <=> x on C_T <=> x on D_T (both sides computed exactly)
            E = Curve(*Tq)
            for P, d in self.random_cycles(Tq, xs, 6, rnd):
                x = d[0]
                s1 = sq(d[0] * d[2] + 1)
                self.assertEqual(s1, sq(BC * (A * x + 1) * N(x)))
                self.assertEqual(s1, sq(BC * (B * x + 1) * (Cc * x + 1) * N(x)))
            # a_p(X_T) = a_p(E_T) + a_p(C_T) + a_p(D_T)
            ET = O.ellinit_q(pari, [0, A * B + A * Cc + B * Cc, 0, (A * B) * (A * Cc) + (A * B) * (B * Cc)
                                    + (A * Cc) * (B * Cc), (A * B) * (A * Cc) * (B * Cc)])
            curves = [pari.ellminimalmodel(ET)] + [pari.ellminimalmodel(O.ellinit_q(pari, mods[nm]["ainvs"]))
                                                   for nm in ("C", "D")]
            checked = 0
            for p in (101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157):
                if not good_prime(A, B, Cc, p):
                    continue
                if any(int(pari.ellglobalred(Ec)[0]) % p == 0 for Ec in curves):
                    continue
                aps = [int(pari.ellap(Ec, p)) for Ec in curves]
                self.assertEqual(count_XT(A, B, Cc, p), p + 1 - sum(aps), (T, p))
                checked += 1
            self.assertGreaterEqual(checked, 4)

    def test_cycle_search_rank1(self):
        res = O.cycle_search(list(T1), {"height1": 3000.0}, extra_x=self.pts[T1][1])
        self.assertEqual(res["status"], "done")
        self.assertTrue(res["mw"]["rank_certified"])
        self.assertEqual(res["mw"]["rank_upper"], 1)
        self.assertAlmostEqual(res["coverage_radius"], 3000.0, places=3)
        st = res["stats"]
        # rank 1, generator G (height h), coset v = p (mod 2): one cycle per v >= 0 with v^2 h <= B
        h = res["mw"]["generator_heights"][0]
        p0 = res["mw"]["P_coords"][0] % 2
        nv = len([v for v in range(0, 200) if v % 2 == p0 and v * v * h <= 3000.0])
        self.assertEqual(st["cycles"], nv)
        self.assertEqual(st["translate_set_checks"], nv)
        self.assertEqual(st["tested"] + sum(st["degenerate"].values()), nv)
        self.assertEqual(st["degenerate"], {"zero": 1})        # the cycle of S
        self.assertEqual(st["sample_full_checked"], st["tested"])
        self.assertEqual(st["diagonals_tested"], 2 * st["tested"])
        self.assertEqual(res["hits"], [])
        self.assertIsNotNone(res["s_cycle"])
        self.assertIn("C", res["quotients"])
        self.assertEqual(res["quotients"]["C"]["S_image_order"], 0)

    def test_cycle_search_rank0_and_non_order4(self):
        res = O.cycle_search(list(C8), {})
        self.assertEqual(res["status"], "done")
        self.assertEqual(res["mw"]["rank_upper"], 0)
        self.assertEqual(res["coverage_radius"], "inf")
        self.assertEqual(res["stats"]["cycles"], 1)
        self.assertEqual(res["stats"]["tested"], 0)
        res2 = O.cycle_search([Fr(1), Fr(3), Fr(8)], {})
        self.assertEqual(res2["status"], "not an order-4 triple")

    def test_rigorous_from_quotients(self):
        Tq, xs = self.pts[T1]
        lab = O.order4_labelling(Tq)
        E = Curve(*Tq)
        P = (Fr(0), Fr(1))
        for _ in range(3):
            P = E.add(P, E.mul(2, E.point(xs[0])))
        x0 = P[0]
        quot = {"C": {"status": "ok", "upper": 0, "torsion_x": [C.fmt(x0), C.fmt(-1 / lab[0])]},
                "D": {"status": "ok", "upper": 2}}
        rig = O.rigorous_from_quotients(Tq, lab, quot)
        self.assertEqual(rig["curve"], "C")
        c0, c1 = rig["candidates"]
        self.assertTrue(c0["in_coset"])
        self.assertEqual(Fr(c0["cycle"][0]), x0)
        self.assertEqual(c0["diag02"], sq(x0 * Fr(c0["cycle"][2]) + 1))
        self.assertFalse(c1["in_coset"])                     # -1/A: 2-torsion, zero square
        self.assertIsNone(O.rigorous_from_quotients(Tq, lab, {"C": {"status": "ok", "upper": 1},
                                                              "D": {"status": "ok", "upper": 3}}))

    def test_quotient_torsion_x_complete(self):
        """Regression for review finding F2: the D-route candidate list must contain x = -1/B, the image of
        O of the cubic model (x = -1/B + 1/s, s = infinity).  Every listed x is on the defining equation
        (own square test); the cycle through T_B is degenerate (d1 = d3), so no hit can come from it."""
        pari = default_pari()
        for T, (Tq, xs) in self.pts.items():
            lab = O.order4_labelling(Tq)
            A, B, Cc = lab
            BC = B * Cc
            k = A * BC + A - B - Cc

            def N(x):
                return BC + k * x - BC * x * x
            mods = O.diagonal_curve_ainvs(A, B, Cc)
            lists = {}
            for name in ("C", "D"):
                E = O.ellinit_q(pari, mods[name]["ainvs"])
                tors = pari.elltors(E)
                lists[name] = O.quotient_torsion_x(pari, E, tors, name, B, mods[name]["cubic"][0])
            self.assertIn(-1 / B, lists["D"], T)
            self.assertIn(-1 / A, lists["C"], T)             # the 2-torsion point (-1/A, 0) of C_T
            for x in lists["C"]:
                self.assertTrue(sq(BC * (A * x + 1) * N(x)), (T, x))
            for x in lists["D"]:
                self.assertTrue(sq(BC * (B * x + 1) * (Cc * x + 1) * N(x)), (T, x))
            # T_B = (-1/B, 0): its R-cycle has d1 = d3 (degenerate)
            E = Curve(*Tq)
            R = R_of(Tq)
            TB = (-1 / B, Fr(0))
            self.assertEqual(E.add(TB, R)[0], E.add(TB, E.neg(R))[0])
            rig = O.rigorous_from_quotients(Tq, lab, {"C": {"status": "ok", "upper": 2},
                                                      "D": {"status": "ok", "upper": 0,
                                                            "torsion_x": [C.fmt(x) for x in lists["D"]]}})
            self.assertEqual(rig["curve"], "D")
            cand = {Fr(c["x"]): c for c in rig["candidates"]}
            self.assertIn(-1 / B, cand)
            self.assertFalse(cand[-1 / B]["in_coset"])       # B x + 1 = 0: a zero square with T
            self.assertEqual(rig["hits"], [])


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestStage1b(unittest.TestCase):
    """(L6) the mu-box and the import path: curve data of a triple, the Pythagorean formula, idempotent
    resumable runs, and consistency with the m-box (same keys; the box treats imported curves as done)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="order4_1b_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def lines(path):
        return jsonl(path) if path.exists() else []

    def test_curve_data_and_m_orbit(self):
        pari = default_pari()
        cases = {Fr(-16, 5): T1, Fr(3): PROBE[Fr(3)][0], Fr(-13, 4): T2, Fr(-1, 2): C8}
        for m0, T in cases.items():
            Tq = [Fr(z) for z in T]
            cd = O.curve_data_of_triple(Tq, pari)
            self.assertEqual(cd["key"], O.process_curve(m0)["curve"]["key"], T)
            cv = O.Order4Curve(cd["n"], cd["iA"], pari)
            self.assertEqual(cv.triple_from_W(cd["W"])["key"], C.key_of(Tq))
            A, B, Cc = O.order4_labelling(Tq)
            ratios = sorted([(1 + B * Cc) / (1 + A * Cc), (1 + B * Cc) / (1 + A * B)])
            orbit = O.m_orbit_of_triple(Tq)
            self.assertGreaterEqual(len(orbit), 4)
            for m in orbit:
                mu = m / (m + 4)                                  # own inversion of m = 4 mu/(1 - mu)
                c, s = (1 - mu * mu) / (1 + mu * mu), 2 * mu / (1 + mu * mu)
                self.assertEqual(sorted([c * c, s * s]), ratios, (T, m))
                d, _ = O.kubert_to_n(m, pari)
                if d is not None:
                    self.assertEqual(O.curve_key(d["n"]), cd["key"], (T, m))
            # the recorded m is the first of the orbit in m_values order
            self.assertEqual(cd["info"]["m"], C.fmt(orbit[0]))
            hs = [max(abs(m.numerator), m.denominator) for m in orbit]
            self.assertEqual(hs, sorted(hs))

    def test_mubox_resume_and_box_consistency(self):
        root = self.tmp / "o4"
        res = O.run_mubox(2, 5, 2000, root)
        self.assertEqual(res["p_done"], 5)
        st = O.Store(root)
        got = {tr["key"]: tr for tr in st.triple_records()}
        want = {C.key_of([Fr(z) for z in T]) for T in (T1, C8, PROBE[Fr(3)][0])}
        self.assertEqual(set(got), want)
        for tr in got.values():
            o = tr["origin"]
            self.assertEqual(o["kind"], "mubox")
            p, q, n = o["p"], o["q"], Fr(o["n"])
            X1, X2, H = p * p - q * q, 2 * p * q, p * p + q * q
            Tq = [Fr(z) for z in tr["triple"]]
            A, B, Cc = O.order4_labelling(Tq)
            # own check of the Pythagorean form (up to the sign of T and the order of X1, X2)
            self.assertEqual(1 + B * Cc, (n / H) ** 2)
            self.assertEqual(sorted([1 + A * Cc, 1 + A * B]), sorted([(n / X1) ** 2, (n / X2) ** 2]))
            self.assertTrue(all(sq(u * v + 1) for u, v in combinations(Tq, 2)))
            self.assertIsNone(tr["curve_index"])
        curves = self.lines(st.curves)
        self.assertEqual(len(curves), 3)
        self.assertTrue(all("index" not in r and r["origin"]["kind"] == "mubox" for r in curves))
        n_c, n_t = len(curves), len(self.lines(st.triples))
        O.run_mubox(2, 5, 2000, root)                              # nothing left to do
        self.assertEqual((len(self.lines(st.curves)), len(self.lines(st.triples))), (n_c, n_t))
        O.run_mubox(2, 8, 2000, root)                              # resume to p = 8: the t = -24/41 pair
        keys = {tr["key"] for tr in st.triple_records()}
        self.assertTrue({C.key_of([Fr(z) for z in T]) for T in PROBE[Fr(-13, 4)]} <= keys)
        with open(root / "mubox_state.json") as fh:
            box = json.load(fh)["boxes"]["2000:2"]
        self.assertEqual(box["p_done"], 8)
        # the m-box treats the imported curves as done (dup / dup_t), and adds no duplicate triple
        n_t = len(self.lines(st.triples))
        O.run_curves(3, root, {"d_height": 2000, "s_height": 30.0})
        box_recs = [r for r in self.lines(st.curves) if "index" in r]
        self.assertEqual(sorted(r["index"] for r in box_recs), list(range(len(O.m_values(3)))))
        imported_keys = {r["key"] for r in self.lines(st.curves) if "index" not in r}
        self.assertFalse([r for r in box_recs if r["type"] == "curve" and r["key"] in imported_keys])
        self.assertTrue([r for r in box_recs if r.get("first_index") == "import"])
        trs = self.lines(st.triples)
        self.assertEqual(len(trs), len({r["key"] for r in trs}))
        self.assertEqual(len(trs), n_t)
        summ = O.summarize(root)
        self.assertEqual(summ["curves_imported_stage1b"]["curves"], len(imported_keys))
        self.assertEqual(summ["triples_by_origin"].get("mubox"), n_t)

    def test_import_on_known_curve_and_cli(self):
        root = self.tmp / "o4"
        O.run_curves(4, root, {"d_height": 2000, "s_height": 30.0})
        st = O.Store(root)
        k2 = C.key_of([Fr(z) for z in T2])
        trs = self.lines(st.triples)
        box_index = [r for r in trs if r["key"] == k2][0]["curve_index"]
        # simulate a triple the m-box missed on a recorded curve: drop it, then import it
        with open(st.triples, "w") as fh:
            for r in trs:
                if r["key"] != k2:
                    fh.write(json.dumps(r) + "\n")
        n_c = len(self.lines(st.curves))
        src = self.tmp / "in.jsonl"
        with open(src, "w") as fh:
            fh.write(json.dumps({"elements": list(T2)}) + "\n")
            fh.write(json.dumps({"labelled": list(T1)}) + "\n")      # already present: skipped
            fh.write(json.dumps({"key": ["1", "3", "8"]}) + "\n")    # R of order != 4: rejected
        self.assertEqual(O.main(["import", str(src), "--root", str(root), "--kind", "theory"]), 0)
        self.assertEqual(len(self.lines(st.curves)), n_c)          # the curve record is kept
        new = [r for r in self.lines(st.triples) if r["key"] == k2]
        self.assertEqual(len(new), 1)
        self.assertEqual(new[0]["curve_index"], box_index)
        self.assertEqual(new[0]["curve_origin"], "m-box")
        self.assertIn("import:theory", new[0]["sources"])
        self.assertEqual(new[0]["origin"]["kind"], "theory")
        again = O.import_triples([([Fr(z) for z in T2], {"kind": "theory"})], root)
        self.assertEqual((again["new_triples"], again["already_present"]), ([], 1))


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestHits(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="order4_test_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def a_cycle(self):
        T = [Fr(z) for z in T1]
        E = Curve(*T)
        res = O.process_curve(Fr(-16, 5))
        G = E.point(Fr(res["triples"][0]["extra_x"][0]))
        P = E.add((Fr(0), Fr(1)), E.mul(2, G))
        R = R_of(T)
        d = [P[0]]
        Q = P
        for _ in range(3):
            Q = E.add(Q, R)
            d.append(Q[0])
        return T, d

    def test_fake_diagonal_hit_rejected(self):
        T, d = self.a_cycle()
        self.assertFalse(sq(d[1] * d[3] + 1))
        sink = O.HitSink(root=self.tmp / "o4", corpus_root=self.tmp / "P02")
        rec = sink.handle("almost13", T, d, {"test": True})
        self.assertEqual(rec["status"], "rejected_by_verifiers")
        v = rec["verification"]
        self.assertFalse(v["A_ok"])
        self.assertFalse(v["B_ok"])
        self.assertEqual(v["A"]["verdict"], "REJECT")
        self.assertEqual(v["B"]["verdict"], "REJECT")
        self.assertEqual(v["A"]["nonsquare_list"], v["B"]["nonsquare_list"])
        self.assertIn([4, 5], v["A"]["nonsquare_list"])      # d1 d3 + 1 (positions 4, 5 of Q + [x, y])
        self.assertFalse((self.tmp / "P02" / "corpus" / "almost_septuples.jsonl").exists())
        hits = jsonl(self.tmp / "o4" / "hits.jsonl")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["status"], "rejected_by_verifiers")

    def test_genuine_almost_septuple_path(self):
        a = K.known_almost_septuples()[0]
        q = list(a.quintuple)
        T, d = q[:3], [a.x, q[3], a.y, q[4]]         # Q = T u {d1, d3}, x = d0, y = d2
        sink = O.HitSink(root=self.tmp / "o4", corpus_root=self.tmp / "P02")
        rec = sink.handle("almost13", T, d, {"test": True})
        self.assertEqual(rec["status"], "almost_septuple")
        self.assertTrue(rec["verification"]["A_ok"] and rec["verification"]["B_ok"])
        self.assertIsNotNone(rec["known_as"])
        self.assertTrue(rec["corpus"]["new"])
        stored = jsonl(self.tmp / "P02" / "corpus" / "almost_septuples.jsonl")
        self.assertEqual(len(stored), 1)
        self.assertFalse(stored[0]["novel"])
        self.assertTrue(stored[0]["verification"]["ok"])
        # the rotated form (Q = T u {d0, d2}) of the same object
        rec2 = sink.handle("almost02", T, [q[3], a.x, q[4], a.y], {"test": True})
        self.assertEqual(rec2["status"], "almost_septuple")
        self.assertFalse(rec2["corpus"]["new"])              # same canonical key: deduplicated

    def test_fake_septuple_flagged(self):
        T, d = self.a_cycle()
        sink = O.HitSink(root=self.tmp / "o4", corpus_root=self.tmp / "P02")
        rec = sink.handle("septuple", T, d, {"test": True})
        self.assertEqual(rec["status"], "rejected_by_verifiers")
        files = os.listdir(self.tmp / "P02" / "candidates")
        self.assertTrue(any(f.startswith("FLAGGED_REJECTED_") for f in files))
        self.assertFalse(any(f.startswith("SEPTUPLE_CANDIDATE_") for f in files))


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestDriver(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="order4_drv_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def lines(path):
        return jsonl(path) if path.exists() else []

    def test_checkpoint_resume(self):
        params = {"d_height": 2000, "s_height": 30.0}
        a, b = self.tmp / "a", self.tmp / "b"
        O.run_curves(4, a, params, max_m=7)
        n1 = len(self.lines(a / "curves.jsonl"))
        self.assertEqual(n1, 7)
        O.run_curves(4, a, params)                        # resume
        O.run_curves(4, b, params)                        # one uninterrupted run
        ca = sorted((r["index"], r["type"], r.get("key")) for r in self.lines(a / "curves.jsonl"))
        cb = sorted((r["index"], r["type"], r.get("key")) for r in self.lines(b / "curves.jsonl"))
        self.assertEqual(ca, cb)
        self.assertEqual([r["index"] for r in self.lines(a / "curves.jsonl")], list(range(len(O.m_values(4)))))
        ta = sorted(r["key"] for r in self.lines(a / "triples.jsonl"))
        tb = sorted(r["key"] for r in self.lines(b / "triples.jsonl"))
        self.assertEqual(ta, tb)
        O.run_curves(4, a, params)                        # nothing left: no new lines
        self.assertEqual(len(self.lines(a / "curves.jsonl")), len(ca))
        # stage 2 resume: one triple, then the rest; the first file is not redone
        st = O.Store(a)
        trs = st.triple_records()
        self.assertTrue(trs)
        sp = {"height1": 500.0, "points": 400, "height_cap": 2000.0}
        O.run_search(a, sp, corpus_root=None, max_triples=1)
        done = [tr for tr in trs if st.search_path(tr["id"]).exists()]
        self.assertEqual(len(done), 1)
        mt = st.search_path(done[0]["id"]).stat().st_mtime_ns
        O.run_search(a, sp, corpus_root=None)
        self.assertTrue(all(st.search_path(tr["id"]).exists() for tr in trs))
        self.assertEqual(st.search_path(done[0]["id"]).stat().st_mtime_ns, mt)
        for tr in trs:
            with open(st.search_path(tr["id"])) as fh:
                s = json.load(fh)
            self.assertEqual(s["status"], "done", s.get("error"))
        summ = O.summarize(a)
        self.assertEqual(summ["searched"], len(trs))
        self.assertEqual(summ["m_height_complete"], 4)
        rep = O.verify_triples(a)                           # both verifiers on every triple
        self.assertEqual(rep["accepted_by_both"], len(trs))
        self.assertEqual(rep["failures"], [])

    def test_hub_list_format(self):
        st = O.Store(self.tmp)
        tr = {"type": "triple", "key": C.key_of([Fr(z) for z in T2]), "id": C.short_id(C.key_of([Fr(z) for z in T2])),
              "triple": list(C.canonical([Fr(z) for z in T2])), "n": [1, 2, 3], "m": "x", "W": "w",
              "rank_bounds": [2, 2], "rank_certified": True, "max_naive_height": 1.0}
        tr["triple"] = [C.fmt(z) for z in tr["triple"]]
        tr1 = dict(tr, key="k1", id="id1", rank_bounds=[1, 1])
        st.append(st.triples, [tr, tr1])
        O._atomic_json(st.search_path(tr["id"]), {"mw": {"rank_upper": 2, "rank_certified": True,
                                                         "regulator": 16.1, "generators": [1, 2]}})
        hubs = O.write_hub_list(self.tmp)
        self.assertEqual(len(hubs), 1)
        got = H.read_hub_list(self.tmp / "hubs_order4k.jsonl")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["hub"], tr["triple"])
        self.assertEqual(got[0]["rank"], 2)
        first = jsonl(self.tmp / "hubs_order4k.jsonl")[0]
        self.assertEqual(first["type"], "hub_list_meta")


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestHelpers(unittest.TestCase):
    def test_squares(self):
        import gmpy2
        for q in (Fr(0), Fr(49, 64), Fr(2), Fr(-4), Fr(9, 2)):
            self.assertEqual(O.mpq_is_square(gmpy2.mpq(q.numerator, q.denominator)), sq(q))
        self.assertEqual(O.local_square_depth(gmpy2.mpq(10 ** 40 + 1) ** 2), len(O.SMALL_PRIMES))
        self.assertEqual(O.local_square_depth(gmpy2.mpq(-1)), 0)
        self.assertEqual(O.local_square_depth(gmpy2.mpq(2)), 0)       # 2 is a non-residue mod 3
        self.assertEqual(O.local_square_depth(gmpy2.mpq(3)), 0)       # odd 3-adic valuation
        self.assertEqual(O.local_square_depth(gmpy2.mpq(4, 27)), 0)   # odd 3-adic valuation
        self.assertEqual(O.local_square_depth(gmpy2.mpq(9, 7)), 1)    # 3: ok; 5: 9/7 = 2 mod 5, non-residue
        # agreement with a direct l-adic test on random rationals
        rnd = random.Random(2)
        for _ in range(200):
            q = Fr(rnd.randint(1, 10 ** 6), rnd.randint(1, 10 ** 6))
            k = 0
            for l in O.SMALL_PRIMES:
                n, d, e = q.numerator, q.denominator, 0
                while n % l == 0:
                    n //= l
                    e += 1
                while d % l == 0:
                    d //= l
                    e -= 1
                if e % 2 or pow(n * d % l, (l - 1) // 2, l) != 1:
                    break
                k += 1
            self.assertEqual(O.local_square_depth(gmpy2.mpq(q.numerator, q.denominator)), k)


if __name__ == "__main__":
    unittest.main()
