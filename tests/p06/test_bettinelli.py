#!/usr/bin/env python3
"""Tests for src/p06/bettinelli.py (Bettinelli's (n,2) Gog-Magog bijection, P06).

Run from the repository root (plain unittest; pytest also collects it):

    python3 tests/p06/test_bettinelli.py            # default, about 1 minute
    python3 tests/p06/test_bettinelli.py --quick    # smaller ranges
    python3 tests/p06/test_bettinelli.py --slow     # larger exhaustive ranges (n <= 9)

What is tested
  1. The paper's own examples: Figure 1 (both trapezoids valid, 3 is the only bug) and
     Figures 2-3 (the three cases of Phi_8 and Psi_8), read from the PDF's character positions
     and cross-checked against the SLC TeX source (psfrag values); the n = 3 table and the two
     n = 4 case-1 examples of research/P06_FROZEN_STATEMENT.md sec. 5.
  2. The dictionary: Bettinelli's Definitions 1-2 (coded literally) and the validators of
     src/p06/gogmagog.py agree on every array of a brute-force grid (n = 3, 4).
  3. Enumerators: Bettinelli-coordinate DFS = gogmagog sets (n <= 7); (1,n,2) counts =
     A006947(n+1); brute-force completeness for small (l, n).
  4. Exhaustive bijection (verify_n) for n <= 7 (n <= 9 with --slow): images valid for both
     validators, Psi o Phi = id, Phi o Psi = id, counts = both DPs = OEIS A006947.
  5. The erratum (third case of Psi) and the Sec. 6 gap for l >= 1 (k := 1 repair); the repaired
     l = 1 map equals the (0, n+1) map conjugated by the (1,n) = (0,n+1) identification.
  6. The reformulations R1 (uniform virtual-cell form), R2 (local moves rho_j), R3 (largest valid
     candidate) agree with the literal maps.
  7. Certificates: streaming writer = gm.write_certificate byte for byte; accepted by the
     Python checker (hooks, both orders, set enumeration) and by verifiers/p06 (plain and
     --reference bettinelli) when the Rust binary is built; corrupted certificates rejected.
  8. Mutation tests: every single-constant / single-rule mutant of Phi or Psi fails the
     exhaustive check at some n <= 7.
  9. Statistics: the Krattenthaler (s,t) / (s',t') values of the frozen n = 3 table.
 10. The C streaming verifier (results/P06/bettinelli/bettinelli_stream.c), if gcc is present:
     counts, cases and digests equal the Python ones (n <= 8, and a prefix subtree at n = 10).
"""

import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))

from p06 import bettinelli as B  # noqa: E402
from p06 import gogmagog as gm  # noqa: E402

SLOW = os.environ.get("P06_SLOW") == "1"
QUICK = os.environ.get("P06_QUICK") == "1"
NMAX = 5 if QUICK else (9 if SLOW else 7)
C_SOURCE = os.path.join(ROOT, "results", "P06", "bettinelli", "bettinelli_stream.c")
C_SOURCE_LM = os.path.join(ROOT, "results", "P06", "bettinelli", "bettinelli_stream_lm.c")
R2_F1 = os.path.join(ROOT, "src", "p06", "synth", "r2", "f1.py")

# Bettinelli's figures (n = 8), Bettinelli coordinates: (m1, m2) and (g1, g2).
FIG1_MAGOG = ((1, 1, 2, 4, 4, 5, 7), (1, 2, 2, 4, 4, 6, 7, 7))
FIG1_GOG = ((1, 1, 2, 4, 4, 5, 7, 7), (2, 2, 4, 5, 6, 7, 8))
FIG2 = [  # (Magog, Gog, case, k): Figure 2 (Phi_8) and, read backwards, Figure 3 (Psi_8)
    (((1, 1, 2, 4, 4, 6, 7), (1, 2, 2, 4, 4, 6, 7, 7)), ((1, 1, 2, 2, 2, 2, 4, 5), (2, 3, 4, 4, 6, 7, 7)), 1, 3),
    (((1, 1, 2, 3, 4, 4, 5), (1, 2, 2, 4, 4, 6, 6, 8)), ((1, 1, 2, 3, 4, 4, 5, 6), (2, 3, 3, 5, 5, 7, 8)), 2, 7),
    (((1, 1, 2, 3, 4, 4, 5), (1, 2, 2, 4, 4, 6, 6, 6)), ((1, 1, 2, 3, 4, 4, 5, 7), (2, 3, 3, 5, 5, 7, 7)), 3, 7),
]
# research/P06_FROZEN_STATEMENT.md sec. 5 (canonical encoding; Magog -> Gog, case)
FROZEN_N3 = [
    ("1 1 1 / 1 1", "1 2 / 1 2 / 2", 3), ("1 1 2 / 1 1", "1 2 / 1 2 / 1", 2),
    ("1 1 3 / 1 1", "1 2 / 1 3 / 1", 2), ("1 2 2 / 1 1", "1 2 / 1 3 / 3", 3),
    ("1 2 2 / 1 2", "1 2 / 2 3 / 3", 3), ("1 2 3 / 1 1", "1 2 / 1 3 / 2", 2),
    ("1 2 3 / 1 2", "1 2 / 2 3 / 2", 2),
]
FROZEN_N4_CASE1 = [("1 1 3 3 / 1 1 3", "1 2 / 1 3 / 1 3 / 1"), ("1 1 3 4 / 1 1 3", "1 2 / 1 3 / 1 4 / 1")]
# research/P06_FROZEN_STATEMENT.md sec. 7, (3,2): canonical Gog -> (s,t), Magog -> (s',t')
FROZEN_KR_N3_GOG = {"1 2 / 1 2 / 1": (1, 3), "1 2 / 1 2 / 2": (1, 2), "1 2 / 1 3 / 1": (2, 3),
                    "1 2 / 1 3 / 2": (2, 2), "1 2 / 1 3 / 3": (2, 2), "1 2 / 2 3 / 2": (2, 1),
                    "1 2 / 2 3 / 3": (2, 1)}
FROZEN_KR_N3_MAGOG = {"1 1 1 / 1 1": (2, 1), "1 1 2 / 1 1": (2, 1), "1 1 3 / 1 1": (2, 2),
                      "1 2 2 / 1 1": (2, 2), "1 2 2 / 1 2": (1, 2), "1 2 3 / 1 1": (2, 3),
                      "1 2 3 / 1 2": (1, 3)}


def parse(s):
    return tuple(tuple(int(v) for v in row.split()) for row in s.split("/"))


# ---------------------------------------------------------------------------------------
# parameterised copies of Phi / Psi for the mutation tests (defaults = the paper)
# ---------------------------------------------------------------------------------------

PHI_DEFAULT = dict(head=1, tail=-2, thr=1, pick="min", pivot_src="m2k", c2="lt", c3add=1, bug_lo=1, bug_hi=-2)
PSI_DEFAULT = dict(head=-1, tail=2, thr=1, pick="max", k_lo=2, k_hi=-1, c2="lt", c3="eq", c3sub=1)


def phi_param(M, p):
    m1, m2 = M
    n = len(m2)
    a1, a2 = (None,) + tuple(m1), (None,) + tuple(m2)
    g1, g2 = [None] * (n + 1), [None] * n
    bl = [j for j in range(p["bug_lo"], n + p["bug_hi"] + 1) if 1 <= j <= n - 2 and a1[j + 1] > a2[j] + p["thr"]]
    if bl:
        k = min(bl) if p["pick"] == "min" else max(bl)
        for j in range(1, k):
            g2[j] = a2[j] + p["head"]
        for j in range(k, n):
            g2[j] = a2[j + 1]
        for j in range(1, k + 1):
            g1[j] = a1[j]
        g1[k + 1] = a2[k] if p["pivot_src"] == "m2k" else a2[k] + 1
        for j in range(k + 2, n + 1):
            g1[j] = a1[j - 1] + p["tail"]
    elif (a2[n - 1] < a2[n]) if p["c2"] == "lt" else (a2[n - 1] <= a2[n] - 2):
        for j in range(1, n - 1):
            g2[j] = a2[j] + p["head"]
        for j in range(1, n):
            g1[j] = a1[j]
        g2[n - 1] = a2[n]
        g1[n] = a2[n - 1]
    else:
        for j in range(1, n):
            g2[j] = a2[j] + p["head"]
        for j in range(1, n):
            g1[j] = a1[j]
        g1[n] = a2[n] + p["c3add"]
    return (tuple(g1[1:]), tuple(g2[1:]))


def psi_param(G, q):
    g1, g2 = G
    n = len(g1)
    b1, b2 = (None,) + tuple(g1), (None,) + tuple(g2)
    ks = [j for j in range(q["k_lo"], n + q["k_hi"] + 1) if 2 <= j <= n - 1 and b2[j - 1] <= b1[j + 1] + q["thr"]]
    if not ks:
        raise B.PsiUndefined("mutant: empty set")
    k = max(ks) if q["pick"] == "max" else min(ks)
    m1, m2 = [None] * n, [None] * (n + 1)
    if k <= n - 2:
        for j in range(1, k):
            m2[j] = b2[j] + q["head"]
        m2[k] = b1[k + 1]
        for j in range(k + 1, n + 1):
            m2[j] = b2[j - 1]
        for j in range(1, k + 1):
            m1[j] = b1[j]
        for j in range(k + 1, n):
            m1[j] = b1[j + 1] + q["tail"]
    elif (b1[n] < b2[n - 1]) if q["c2"] == "lt" else (b1[n] <= b2[n - 1]):
        for j in range(1, n - 1):
            m2[j] = b2[j] + q["head"]
        m2[n - 1] = b1[n]
        m2[n] = b2[n - 1]
        for j in range(1, n):
            m1[j] = b1[j]
    elif (b1[n] == b2[n - 1]) if q["c3"] == "eq" else (b1[n] == b2[n - 1] - 1):
        for j in range(1, n):
            m2[j] = b2[j] + q["head"]
        m2[n] = b1[n] - q["c3sub"]
        for j in range(1, n):
            m1[j] = b1[j]
    else:
        raise ValueError("mutant: no case applies")
    return (tuple(m1[1:]), tuple(m2[1:]))


def pair_is_bijection(n, phi_f, psi_f):
    """Exhaustive check at (n,2) of an arbitrary pair of maps; returns None or a failure note."""
    for c in gm.iter_magog_trapezoids(n, 2):
        M = B.magog_to_bet(c)
        try:
            G = phi_f(M)
            if not gm.is_gog_trapezoid(B.bet_to_gog(G), n, 2):
                return f"Phi image invalid at {M}"
            if psi_f(G) != M:
                return f"Psi(Phi(M)) != M at {M}"
        except Exception as e:  # noqa: BLE001
            return f"{type(e).__name__} at {M}"
    for d in gm.iter_gog_trapezoids(n, 2):
        G = B.gog_to_bet(d)
        try:
            M = psi_f(G)
            if not gm.is_magog_trapezoid(B.bet_to_magog(M), n, 2) or phi_f(M) != G:
                return f"Gog side fails at {G}"
        except Exception as e:  # noqa: BLE001
            return f"{type(e).__name__} at {G}"
    return None


# ---------------------------------------------------------------------------------------

class TestPaperExamples(unittest.TestCase):
    def test_figure1(self):
        self.assertEqual(B.bet_magog_errors(FIG1_MAGOG), [])
        self.assertEqual(B.bet_gog_errors(FIG1_GOG), [])
        self.assertEqual(B.bugs(FIG1_MAGOG), [3])          # "3 is the only bug"
        self.assertTrue(gm.is_magog_trapezoid(B.bet_to_magog(FIG1_MAGOG), 8, 2))
        self.assertTrue(gm.is_gog_trapezoid(B.bet_to_gog(FIG1_GOG), 8, 2))

    def test_figures_2_and_3(self):
        for M, G, case, k in FIG2:
            self.assertEqual(B.phi_bet(M), (G, case, k))
            self.assertEqual(B.psi_bet(G), (M, case, k))

    def test_frozen_n3_table(self):
        for mag, gog, case in FROZEN_N3:
            c, d = parse(mag), parse(gog)
            self.assertEqual(B.phi(3, c), d)
            self.assertEqual(B.psi(3, d), c)
            self.assertEqual(B.phi_bet(B.magog_to_bet(c))[1], case)

    def test_frozen_n4_case1(self):
        for mag, gog in FROZEN_N4_CASE1:
            c, d = parse(mag), parse(gog)
            self.assertEqual(B.phi(4, c), d)
            self.assertEqual(B.phi_bet(B.magog_to_bet(c))[1], 1)


class TestDictionary(unittest.TestCase):
    def test_validators_agree_on_grid(self):
        for n in (3, 4):
            hi = n + 1 if n == 3 else n
            lo = 0 if n == 3 else 1
            for flat in itertools.product(range(lo, hi + 1), repeat=2 * n - 1):
                M = (tuple(flat[:n - 1]), tuple(flat[n - 1:]))
                self.assertEqual(B.is_bet_magog(M), gm.is_magog_trapezoid(B.bet_to_magog(M), n, 2), M)
                G = (tuple(flat[:n]), tuple(flat[n:]))
                self.assertEqual(B.is_bet_gog(G), gm.is_gog_trapezoid(B.bet_to_gog(G), n, 2), G)

    def test_round_trips(self):
        for n in range(3, 7):
            for c in gm.iter_magog_trapezoids(n, 2):
                self.assertEqual(B.bet_to_magog(B.magog_to_bet(c)), c)
            for d in gm.iter_gog_trapezoids(n, 2):
                self.assertEqual(B.bet_to_gog(B.gog_to_bet(d)), d)

    def test_malformed_inputs(self):
        self.assertTrue(B.bet_magog_errors(((1, 1), (1, 2))))                # wrong lengths
        self.assertTrue(B.bet_gog_errors(((1, 1, 1), (2, True))))            # bool entry
        self.assertTrue(B.bet_magog_errors(((0, 1), (1, 2, 3))))             # positivity
        self.assertTrue(B.bet_gog_errors(((1, 2, 1), (2, 3))))               # (i)
        self.assertTrue(B.bet_gog_errors(((1, 1, 1), (2, 4))))               # (ii) bound
        self.assertTrue(B.bet_gog_errors(((1, 1, 3), (2, 2))))               # (iii)
        with self.assertRaises(ValueError):
            B.phi_bet(((1, 1), (1, 2, 1)))                                   # m_{2,n-1} > m_{2,n}
        with self.assertRaises(ValueError):
            B.psi_bet(((1, 1, 3), (2, 2)))                                   # g_{1,n} > g_{2,n-1}


class TestEnumerators(unittest.TestCase):
    def test_equal_to_gogmagog(self):
        for n in range(3, min(NMAX, 7) + 1):
            self.assertEqual({B.bet_to_magog(M) for M in B.iter_bet_magog(n)},
                             set(gm.iter_magog_trapezoids(n, 2)))
            self.assertEqual({B.bet_to_gog(G) for G in B.iter_bet_gog(n)}, set(gm.iter_gog_trapezoids(n, 2)))

    def test_ell1_counts_are_shifted_A006947(self):
        for n in range(3, 7):
            self.assertEqual(B.count_bet("magog", n, 1), gm.a006947_n2(n + 1))
            self.assertEqual(B.count_bet("gog", n, 1), gm.a006947_n2(n + 1))

    def test_bruteforce_completeness(self):
        for ell, n in ((0, 3), (1, 3), (2, 3), (0, 4)):
            top = n + ell + 1
            for fam in ("magog", "gog"):
                enum = set(B.iter_bet_magog(n, ell) if fam == "magog" else B.iter_bet_gog(n, ell))
                brute = set()
                for flat in itertools.product(range(1, top + 1), repeat=2 * n - 1):
                    if fam == "magog":
                        X = (tuple(flat[:n - 1]), tuple(flat[n - 1:]))
                        ok = B.is_bet_magog(X, ell)
                    else:
                        X = (tuple(flat[:n]), tuple(flat[n:]))
                        ok = B.is_bet_gog(X, ell)
                    if ok:
                        brute.add(X)
                self.assertEqual(enum, brute, (ell, n, fam))


class TestExhaustive(unittest.TestCase):
    def test_verify_n(self):
        for n in range(3, NMAX + 1):
            r = B.verify_n(n)
            self.assertTrue(r["ok"], (n, r["errors"][:3]))
            self.assertEqual(r["magog_count"], gm.count_magog_dp(n, 2))
            self.assertEqual(r["gog_count"], gm.count_gog_dp(n, 2))
            self.assertEqual(r["digest_magog_side"], r["digest_gog_side"])

    def test_known_case_sizes(self):
        # case sizes quoted in research/P06_FROZEN_STATEMENT.md sec. 5 and verifiers/P06_VERIFIERS.md
        if SLOW:
            r = B.verify_n(9, digest=False)
            self.assertEqual(r["cases"], {"1": 242862, "2": 544322, "3": 283140})
        r = B.verify_n(4)
        self.assertEqual(r["cases"], {"1": 2, "2": 20, "3": 13})


class TestErratumAndEll(unittest.TestCase):
    def test_third_case_is_complement_of_second(self):
        # Def. 2 (iii) at j = n-1 gives g_{1,n} <= g_{2,n-1}, so "=" is the complement of "<".
        for n in range(3, 7):
            for G in B.iter_bet_gog(n):
                self.assertLessEqual(G[0][-1], G[1][-1])
                _, case, _ = B.psi_bet(G)
                self.assertEqual(case == 3, G[0][-1] == G[1][-1])

    def test_printed_third_case_names_a_nonexistent_entry(self):
        # m1 has entries m_{1,1..n-1}: the printed condition "m_{1,n} = m_{2,n-1}" cannot be read
        # literally, even as a condition on the output.
        M, _, _ = B.psi_bet(FIG2[2][1])
        self.assertEqual(len(M[0]), 8 - 1)

    def test_section6_gap_and_repair(self):
        G = ((1, 1, 1), (3, 3))
        self.assertEqual(B.bet_gog_errors(G, ell=1), [])
        self.assertEqual(B.psi_k_set(G), [])
        with self.assertRaises(B.PsiUndefined):
            B.psi_bet(G)
        M, case, k = B.psi_bet(G, k_default=1)
        self.assertEqual((M, case, k), (((1, 3), (1, 3, 3)), 1, 1))
        self.assertEqual(B.bet_magog_errors(M, ell=1), [])
        self.assertEqual(B.bugs(M), [1])
        self.assertEqual(B.phi_bet(M)[0], G)
        for ell in (1, 2):
            for n in range(3, 6 if QUICK else 7):
                r = B.verify_ell(n, ell)
                self.assertTrue(r["ok"], r["errors"][:3])
                self.assertEqual(r["literal_psi_undefined"], r["bug_at_1"])
                self.assertGreater(r["bug_at_1"], 0)

    def test_ell1_is_conjugated_ell0(self):
        # (1,n,2) = (0,n+1,2): Magog prepend a column of 1s; Gog prepend the column (1, 2).
        for n in range(3, 7):
            for M in B.iter_bet_magog(n, 1):
                Mp = ((1,) + M[0], (1,) + M[1])
                Gp, _, _ = B.phi_bet(Mp)
                G, _, _ = B.phi_bet(M)
                self.assertEqual(Gp, ((1,) + G[0], (2,) + G[1]))


class TestReformulations(unittest.TestCase):
    def test_R1_R2_R3(self):
        r = B.check_structure(min(NMAX, 7), ellmax=1)
        self.assertTrue(r["all_ok"], [x for x in r["per_n"] if not x["all_ok"]][:1])

    def test_local_moves_on_figure2(self):
        M, G, _, _ = FIG2[0]
        Gl, used = B.phi_local_moves(M)
        self.assertEqual(Gl, G)
        self.assertEqual(used, [7, 6, 5, 4, 3])        # rho_{n-1}, ..., rho_kappa with kappa = 3
        self.assertEqual(B.phi_local_moves(FIG2[1][0])[1], [7])   # case 2: one move
        self.assertEqual(B.phi_local_moves(FIG2[2][0])[1], [])    # case 3: crossed identity

    def test_only_double_is_n_minus_1_and_n(self):
        for n in range(3, 7):
            for M in B.iter_bet_magog(n):
                _, valid = B.phi_by_candidates(M)
                self.assertIn(len(valid), (1, 2))
                if len(valid) == 2:
                    self.assertEqual(valid, [n - 1, n])
                    self.assertEqual(B.phi_bet(M)[1], 3)


class TestCertificates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="p06_bett_test_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_writer_matches_gm_and_checkers_accept(self):
        for n in range(3, 7):
            p1 = os.path.join(self.tmp, f"b{n}.jsonl")
            info = B.write_certificate_stream(p1, n)
            with open(p1) as f:
                hdr = json.loads(f.readline())
            pairs = [(d, B.cert_forward(n, 2, d)) for d in gm.iter_gog_trapezoids(n, 2)]
            p2 = os.path.join(self.tmp, f"g{n}.jsonl")
            meta = {k: hdr[k] for k in ("source", "source_sha256", "map_source_sha256", "paper_pdf_sha256")}
            gm.write_certificate(p2, n, 2, pairs, hdr["map"], meta)
            with open(p1, "rb") as f1, open(p2, "rb") as f2:
                self.assertEqual(f1.read(), f2.read())
            rep = gm.check_certificate(p1, forward=B.cert_forward, inverse=B.cert_inverse, enumerate_sets=True)
            self.assertTrue(rep["ok"], rep["errors"][:3])
            self.assertEqual(rep["sha256"], info["sha256"])
            if os.path.exists(B.RUST_VERIFIER):
                self.assertEqual(B.rust_check(p1)["exit"], 0)
                self.assertEqual(B.rust_check(p1, ["--reference", "bettinelli"])["exit"], 0)

    def test_corrupted_certificates_rejected(self):
        n = 5
        p = os.path.join(self.tmp, "b5.jsonl")
        B.write_certificate_stream(p, n)
        with open(p) as f:
            lines = f.read().splitlines(keepends=True)
        a, b = 3, len(lines) - 4
        ra, rb = json.loads(lines[a]), json.loads(lines[b])
        swapped = list(lines)
        swapped[a] = json.dumps({"gog": ra["gog"], "magog": rb["magog"]}, separators=(",", ":")) + "\n"
        swapped[b] = json.dumps({"gog": rb["gog"], "magog": ra["magog"]}, separators=(",", ":")) + "\n"
        q = os.path.join(self.tmp, "swapped.jsonl")
        with open(q, "w") as f:
            f.writelines(swapped)
        # a swap of two images is still a bijection: the plain check accepts, the hooks reject
        self.assertTrue(gm.check_certificate(q)["ok"])
        self.assertFalse(gm.check_certificate(q, forward=B.cert_forward, inverse=B.cert_inverse)["ok"])
        dropped = os.path.join(self.tmp, "dropped.jsonl")
        with open(dropped, "w") as f:
            f.writelines(lines[:a] + lines[a + 1:])
        self.assertFalse(gm.check_certificate(dropped)["ok"])
        if os.path.exists(B.RUST_VERIFIER):
            self.assertEqual(B.rust_check(q)["exit"], 0)
            self.assertEqual(B.rust_check(q, ["--reference", "bettinelli"])["exit"], 1)
            self.assertNotEqual(B.rust_check(dropped)["exit"], 0)

    def test_hooks_reject_other_k(self):
        with self.assertRaises(ValueError):
            B.cert_forward(5, 3, ())


class TestMutations(unittest.TestCase):
    def test_parameterised_copy_is_the_paper(self):
        for n in range(3, 7):
            for M in B.iter_bet_magog(n):
                self.assertEqual(phi_param(M, PHI_DEFAULT), B.phi_bet(M)[0])
            for G in B.iter_bet_gog(n):
                self.assertEqual(psi_param(G, PSI_DEFAULT), B.psi_bet(G)[0])

    def test_every_mutant_is_caught(self):
        phi_mut = [("head", 0), ("head", 2), ("tail", -1), ("tail", -3), ("thr", 0), ("thr", 2),
                   ("pick", "max"), ("pivot_src", "m2k+1"), ("c2", "le-2"), ("c3add", 0), ("c3add", 2),
                   ("bug_hi", -3)]
        psi_mut = [("head", 0), ("head", -2), ("tail", 1), ("tail", 3), ("thr", 0), ("thr", 2),
                   ("pick", "min"), ("k_lo", 3), ("k_hi", -2), ("c2", "le"), ("c3", "eq-1"),
                   ("c3sub", 0), ("c3sub", 2)]
        phi0 = (lambda M: phi_param(M, PHI_DEFAULT))
        psi0 = (lambda G: psi_param(G, PSI_DEFAULT))
        self.assertIsNone(pair_is_bijection(6, phi0, psi0))
        for key, val in phi_mut:
            p = dict(PHI_DEFAULT, **{key: val})
            caught = [n for n in range(3, 8) if pair_is_bijection(n, lambda M: phi_param(M, p), psi0)]
            self.assertTrue(caught, f"Phi mutant {key}={val} not caught for n <= 7")
        for key, val in psi_mut:
            q = dict(PSI_DEFAULT, **{key: val})
            caught = [n for n in range(3, 8) if pair_is_bijection(n, phi0, lambda G: psi_param(G, q))]
            self.assertTrue(caught, f"Psi mutant {key}={val} not caught for n <= 7")


    def test_bug_at_1_mutant_is_equivalent_only_for_ell0(self):
        # Ignoring bugs at j = 1 changes nothing when l = 0 (m_{1,2} <= m_{2,2} <= 2 = m_{2,1} + 1 at
        # most), but it breaks the l = 1 extension, where bugs at 1 exist (Sec. 6 gap).
        p = dict(PHI_DEFAULT, bug_lo=2)
        for n in range(3, 8):
            for M in B.iter_bet_magog(n):
                self.assertEqual(phi_param(M, p), B.phi_bet(M)[0])
        broken = False
        for M in B.iter_bet_magog(4, 1):
            G = phi_param(M, p)
            if not B.is_bet_gog(G, 1) or B.psi_bet(G, k_default=1)[0] != M:
                broken = True
                break
        self.assertTrue(broken)


class TestStatistics(unittest.TestCase):
    def test_frozen_krattenthaler_n3(self):
        for s, st in FROZEN_KR_N3_GOG.items():
            self.assertEqual(B.kr_gog(parse(s)), st)
        for s, st in FROZEN_KR_N3_MAGOG.items():
            self.assertEqual(B.kr_magog(parse(s)), st)

    def test_kr_transfer_formula(self):
        # (s,t)(Phi(M)) = (t' - delta, s' + eps) with the closed forms of the notes (sec. 5)
        r = B.kr_transfer_formula(3, min(NMAX, 8))
        self.assertTrue(r["all_ok"], r["per_n"])

    def test_size_shift(self):
        r = B.size_shift_check(3, min(NMAX, 8))
        self.assertTrue(r["all_ok"], r["per_n"])

    def test_stat_transfer_one_sided(self):
        for row in B.stat_transfer(3, min(NMAX, 7))["per_n"]:
            self.assertTrue(row["t >= s' always"] and row["s <= t' always"])
            self.assertEqual(row["swap_exact_by_case"]["3"][0], row["swap_exact_by_case"]["3"][1])

    def test_extreme_fibres(self):
        for row in B.analysis_n1(3, min(NMAX, 7))["per_n"]:
            self.assertEqual(row["phi_iotaM_lands_in_iotaG"], 3)
            self.assertTrue(row["image_equals_{x_1..x_{n-1}=1, g2_{n-2} <= g1_n + 1}"])
            self.assertTrue(row["row1_max_fibre_all_case2"])
            self.assertTrue(row["row1_max_fibre_image_is_{col2 max, x_n = n-1, x_{<n} = row 2}"])
            self.assertEqual(row["distinct_(Magog_row1, Gog_col1)_pairs"], row["total"])

    def test_beta_definitions(self):
        # BC statistic: equidistributed on (n,2) (CB12 proved it; research/P06_FROZEN_STATEMENT.md 4.3)
        from collections import Counter
        for n in range(3, 7):
            self.assertEqual(Counter(B.beta_magog(c) for c in gm.iter_magog_trapezoids(n, 2)),
                             Counter(B.beta_gog(d) for d in gm.iter_gog_trapezoids(n, 2)))


class TestK3Probes(unittest.TestCase):
    def test_pair_move_is_phi_in_f1(self):
        for n in range(3, min(NMAX, 7) + 1):
            for c in gm.iter_magog_trapezoids(n, 2):
                kap = B.kappa_magog(B.magog_to_bet(c))
                x, y = B.pair_move(c[0], c[1], kap)
                d = tuple((x[i],) + ((y[i] + 1,) if i < n - 1 else ()) for i in range(n))
                self.assertEqual(d, B.phi(n, c))

    def test_matching_routine(self):
        try:
            import networkx as nx
        except ImportError:
            self.skipTest("networkx missing")
        import random
        rng = random.Random(20260926)
        for _ in range(100):
            L, R, p = rng.randint(1, 25), rng.randint(1, 25), rng.random() * 0.3
            adj = {("L", i): sorted({("R", j) for j in range(R) if rng.random() < p}) for i in range(L)}
            G = nx.Graph()
            G.add_nodes_from(adj)
            G.add_nodes_from(("R", j) for j in range(R))
            G.add_edges_from((u, v) for u, vs in adj.items() for v in vs)
            m = nx.bipartite.hopcroft_karp_matching(G, top_nodes=list(adj))
            self.assertEqual(B._max_bipartite_matching(adj), sum(1 for k in m if k[0] == "L"))

    def test_routes_fail_at_n4(self):
        # composing k = 2 box moves (any pivots, either route) cannot give a bijection at n = 4
        rows = {(r["route"], r["n"]): r for r in B.analysis_k3_routes(4, 4)["per_route_n"]}
        self.assertEqual(rows[("A", 4)]["magog_without_valid_candidate"], 8)
        self.assertEqual(rows[("A", 4)]["max_matching"], 32)
        self.assertEqual(rows[("B", 4)]["magog_without_valid_candidate"], 8)
        self.assertEqual(rows[("B", 4)]["max_matching"], 27)
        self.assertEqual(rows[("A+B", 4)]["gog_reached"], 40)          # even the union misses 2 Gogs
        self.assertEqual(rows[("A+B", 4)]["max_matching"], 37)

    def test_core_obstruction(self):
        # crossed identity on the first p columns of doubly bug-free Magogs: impossible for p >= n-3
        for row in B.analysis_k3_core(5, 6 if QUICK else 7)["per_n"]:
            self.assertEqual(row["largest_unobstructed_p"], row["n"] - 4)


@unittest.skipUnless(os.path.exists(R2_F1), "R2's module is missing")
class TestCompareR2(unittest.TestCase):
    def test_agree(self):
        r = B.compare_r2(3, min(NMAX, 7))
        self.assertTrue(r["all_agree"], [x for x in r["per_n"] if not x["all_agree"]][:1])


@unittest.skipUnless(shutil.which("gcc") and os.path.exists(C_SOURCE), "gcc or the C source is missing")
class TestCStreamVerifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p06_bett_c_")
        cls.exe = os.path.join(cls.tmp, "bettinelli_stream")
        subprocess.run(["gcc", "-O2", "-o", cls.exe, C_SOURCE], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_c(self, *args):
        r = subprocess.run([self.exe, *map(str, args)], capture_output=True, text=True)
        return r.returncode, [json.loads(ln) for ln in r.stdout.splitlines() if ln.strip()]

    def test_counts_cases_digests(self):
        for n in range(3, min(NMAX, 8) + 1):
            code, out = self.run_c(n, "--text-digest")
            self.assertEqual(code, 0)
            py = B.verify_n(n)
            for side in out[:2]:
                self.assertEqual(side["count"], gm.count_gog_dp(n, 2))
                self.assertEqual(side["errors"], 0)
                self.assertEqual(side["cases"], [py["cases"][str(i)] for i in (1, 2, 3)])
                self.assertEqual({"count": side["count"], "fnv_sum": side["fnv_sum"], "fnv_xor": side["fnv_xor"]},
                                 py["digest_magog_side"])

    def test_prefix_subtree_matches_python(self):
        n, pre = 10, ((1, 1, 1), (1, 2, 3))
        code, out = self.run_c(n, "--prefix", "1,1,1/1,2,3", "--text-digest")
        self.assertEqual(code, 0)
        py = B.verify_n(n, prefix=pre)
        self.assertTrue(py["ok"])
        self.assertEqual(out[0]["count"], py["magog_count"])
        self.assertEqual(out[0]["cases"], [py["cases"][str(i)] for i in (1, 2, 3)])
        self.assertEqual(out[0]["fnv_sum"], py["digest_magog_side"]["fnv_sum"])

    def test_c_catches_a_planted_bug(self):
        with open(C_SOURCE) as f:
            orig = f.read()
        src = orig.replace("g1[j] = m1[j - 1] - 2;", "g1[j] = m1[j - 1] - 1;", 1)
        self.assertNotEqual(src, orig)
        bad = os.path.join(self.tmp, "bad.c")
        with open(bad, "w") as f:
            f.write(src)
        exe = os.path.join(self.tmp, "bad")
        subprocess.run(["gcc", "-O2", "-o", exe, bad], check=True)
        r = subprocess.run([exe, "6"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


@unittest.skipUnless(shutil.which("gcc") and os.path.exists(C_SOURCE) and os.path.exists(C_SOURCE_LM),
                     "gcc or a C source is missing")
class TestCStreamVerifierLM(unittest.TestCase):
    """The second streaming verifier (local-move form, F1 validity, row-by-row enumeration)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p06_bett_lm_")
        cls.exe = os.path.join(cls.tmp, "lm")
        cls.exe1 = os.path.join(cls.tmp, "s1")
        subprocess.run(["gcc", "-O2", "-o", cls.exe, C_SOURCE_LM], check=True)
        subprocess.run(["gcc", "-O2", "-o", cls.exe1, C_SOURCE], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @staticmethod
    def run_exe(exe, *args):
        r = subprocess.run([exe, *map(str, args)], capture_output=True, text=True)
        return r.returncode, [json.loads(ln) for ln in r.stdout.splitlines() if ln.strip()]

    def test_same_digests_as_first_verifier(self):
        for n in range(3, min(NMAX, 9) + 1):
            c2, out2 = self.run_exe(self.exe, n)
            c1, out1 = self.run_exe(self.exe1, n)
            self.assertEqual((c1, c2), (0, 0))
            for s1, s2 in zip(out1[:2], out2[:2]):
                self.assertEqual(s2["count"], gm.count_gog_dp(n, 2))
                self.assertEqual(s2["errors"], 0)
                for key in ("side", "count", "cases", "kappa", "raw_fnv_sum", "raw_fnv_xor"):
                    self.assertEqual(s1[key], s2[key], (n, key))

    def test_splits_add_up(self):
        n = 8
        _, full = self.run_exe(self.exe, n)
        parts = [self.run_exe(self.exe, n, "--split", f"{r}/3")[1] for r in range(3)]
        for side in (0, 1):
            self.assertEqual(sum(p[side]["count"] for p in parts), full[side]["count"])
            ssum = sum(int(p[side]["raw_fnv_sum"], 16) for p in parts) % (1 << 64)
            self.assertEqual(f"{ssum:016x}", full[side]["raw_fnv_sum"])

    def test_lm_catches_planted_bugs(self):
        with open(C_SOURCE_LM) as f:
            orig = f.read()
        for old, new in (("x[j + 2] = p - 2;", "x[j + 2] = p - 1;"),
                         ("x[N] = m2[N] + 1;", "x[N] = m2[N] + 2;"),
                         ("if (g2[j - 1] <= next + 1) return j;", "if (g2[j - 1] <= next) return j;")):
            src = orig.replace(old, new, 1)
            self.assertNotEqual(src, orig, old)
            bad = os.path.join(self.tmp, "bad.c")
            with open(bad, "w") as f:
                f.write(src)
            exe = os.path.join(self.tmp, "bad")
            subprocess.run(["gcc", "-O2", "-o", exe, bad], check=True)
            r = subprocess.run([exe, "6"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, old)


class TestStreamSummary(unittest.TestCase):
    def test_detects_mismatch(self):
        tmp = tempfile.mkdtemp(prefix="p06_bett_sum_")
        try:
            def log(name, impl, side, digest, count=35):
                p = os.path.join(tmp, name)
                with open(p, "w") as f:
                    f.write(json.dumps({"header": True, "impl": impl, "source_sha256": "x", "command": "c"}) + "\n")
                    f.write(json.dumps({"side": side, "n": 4, "count": count, "errors": 0, "cases": [2, 20, 13],
                                        "kappa": {"2": 2, "3": 20, "4": 13}, "raw_fnv_sum": digest,
                                        "raw_fnv_xor": "0", "split": "0/1"}) + "\n")
                    f.write(json.dumps({"exit": 0, "wall_seconds": 0.1}) + "\n")
                return p
            good = [log("a.jsonl", "i1", "magog", "5"), log("b.jsonl", "i1", "gog", "5")]
            self.assertTrue(B.stream_summary(good)["all_ok"])
            self.assertFalse(B.stream_summary(good + [log("c.jsonl", "i2", "magog", "6")])["all_ok"])
            self.assertFalse(B.stream_summary([log("d.jsonl", "i1", "magog", "5", count=34)])["all_ok"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if "--quick" in sys.argv:
        sys.argv.remove("--quick")
        QUICK = True
        NMAX = 5
    if "--slow" in sys.argv:
        sys.argv.remove("--slow")
        SLOW = True
        NMAX = 9
    unittest.main()
