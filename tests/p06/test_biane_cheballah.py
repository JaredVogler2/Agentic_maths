#!/usr/bin/env python3
"""Tests for src/p06/biane_cheballah.py (the Biane-Cheballah constructions, reimplemented).

Run from the repository root (plain unittest; pytest also collects it):

    python3 tests/p06/test_biane_cheballah.py            # default, about 1-3 minutes
    python3 tests/p06/test_biane_cheballah.py --quick    # smaller ranges
    python3 tests/p06/test_biane_cheballah.py --slow     # larger exhaustive ranges

What is tested
  1. Every worked example quoted from the papers ([CB12], [BC13], [BC14], [BC16], [Bia18]).
  2. The Schutzenberger involution: Berenstein-Kirillov toggles == RSK evacuation (independent
     implementation), involution, top row preserved, [CB12] Lemma 1 and Prop 1 (brute force over
     all bounded GT triangles), X_11(S(X)) = top-row difference.
  3. The standard procedure: exact admissibility counts ([BC16]: 41 of 42 at n = 4), SP^-1 o SP = id
     on arbitrary integer arrays, "GT image => GOGAm", permutation matrices admissible.
  4. [CB12] (n,2) bijection: bijective, inverse, statistics X_11 and [BC16] beta preserved, rule
     usage, certificate accepted by the P06 checker.
  5. [BC13] left (n,2) bijection: bijective onto the S-based left GOGAm set and onto the (9.1)-(9.2)
     set; the literally printed inverse ranges fail (typo) from n = 4.
  6. (3,3,3,n) pentagon table: bijection, explicit inverse, the printed characterisations.
  7. Conjectures: left trapezoids, pentagons (refined by x), (alpha, beta) on triangles/trapezoids;
     [BC14] alpha fails at n = 6 (recorded, not a test failure).
  8. Inversions/coinversions: Thm 11.3, Prop 11.2 determinant, Mahonian antidiagonal, Prop 11.5
     ([Bia18] 'at most' version), the MRR relation inv = mu + #(-1).
  9. k = 3 structure: the x + beta + pentagon incompatibility, and the consistent partial maps.
 10. Mutation tests: single-rule textual mutations of the implementations are caught.
 11. The C pentagon counter agrees with the Python computation; the standard procedure on right
     (n,k) trapezoids (independent reproduction of the R1 defect counts); CB12 certificates accepted
     by the independent Rust checker (skipped if its binary is absent) and equal, object by object,
     to synthesis agent R1's certificates (skipped if absent); provenance hash taken at import.
"""

import inspect
import shutil
import os
import random
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))

from p06 import gogmagog as gm  # noqa: E402
from p06 import biane_cheballah as bc  # noqa: E402

SLOW = os.environ.get("P06_SLOW") == "1"
QUICK = os.environ.get("P06_QUICK") == "1"
NMAX = 5 if QUICK else (7 if SLOW else 6)       # triangles / general checks
N2MAX = 6 if QUICK else (9 if SLOW else 7)      # (n,2) bijections


def quiet(*a, **k):
    pass


def mutate(func, old, new):
    """Return a copy of func whose source has `old` replaced (once) by `new`."""
    src = textwrap.dedent(inspect.getsource(func))
    if old not in src:
        raise AssertionError("mutation anchor not found: %r" % old)
    src = src.replace(old, new, 1)
    ns = dict(bc.__dict__)
    exec(compile(src, "<mutant>", "exec"), ns)
    return ns[func.__name__]


class TestPaperExamples(unittest.TestCase):
    def test_all_examples(self):
        res = bc.run_examples(log=quiet)
        bad = [k for k, v in res.items() if not v]
        self.assertEqual(bad, [])
        self.assertGreaterEqual(len(res), 15)

    def test_bc16_n8_table_reference_is_symmetric(self):
        t = bc.PAPER_EXAMPLES["bc16_n8_table_rows_8_to_1"]
        self.assertEqual(sum(map(sum, t)), 10850216)
        self.assertTrue(all(t[i][j] == t[j][i] for i in range(8) for j in range(8)))


class TestCoordinates(unittest.TestCase):
    def test_gog_roundtrip_and_rho(self):
        for n in range(1, NMAX + 1):
            for a in gm.iter_gog_triangles(n):
                T = bc.gt_from_gog(a)
                self.assertTrue(bc.is_gog_gt(T))
                self.assertEqual(bc.gog_from_gt(T), a)
                self.assertEqual(bc.rho(T), bc.gt_from_gog(gm.gog_left_to_right(a, n)))
                self.assertTrue(bc.is_gog_gt(bc.rho(T)))

    def test_magog_roundtrip_matches_gogmagog(self):
        for n in range(1, NMAX + 1):
            for k in range(1, n + 1):
                for c in gm.iter_magog_trapezoids(n, k):
                    T = bc.gt_from_magog(c, n, k)
                    self.assertTrue(bc.is_magog_gt(T))
                    self.assertEqual(bc.magog_from_gt(T, k), c)
                    d = gm.magog_to_gt(c, n, k)
                    self.assertTrue(all(T[i - 1][j - 1] == v for (i, j), v in d.items()))

    def test_independent_gog_enumerator(self):
        for n in range(1, NMAX + 1):
            self.assertEqual(set(bc.iter_gog_gt_bruteforce(n)), set(bc.iter_gog_gt(n)))

    def test_left_gog_completion_matches_gogmagog(self):
        for n in range(2, NMAX + 1):
            for k in range(1, n + 1):
                for d in gm.iter_gog_trapezoids(n, k):
                    self.assertEqual(bc.complete_left_gog(bc.gt_from_gog(d), k),
                                     bc.gt_from_gog(gm.gog_min_completion(d, n, k)))


class TestSchutzenberger(unittest.TestCase):
    def test_bk_equals_rsk_on_random_gt(self):
        rng = random.Random(20260926)
        for _ in range(400):
            n = rng.randint(1, 6)
            top = sorted(rng.randint(0, 9) for _ in range(n))
            rows = [tuple(top)]
            for m in range(n - 1, 0, -1):
                up = rows[-1]
                rows.append(tuple(rng.randint(up[j], up[j + 1]) for j in range(m)))
            T = tuple(reversed(rows))
            self.assertTrue(bc.is_gt(T))
            Y = bc.schutzenberger(T)
            self.assertEqual(Y, bc.schutzenberger_rsk(T))
            self.assertEqual(bc.schutzenberger(Y), T)
            self.assertEqual(Y[-1], T[-1])
            if all(v >= 1 for r in T for v in r) or True:
                self.assertEqual(bc.lemma1_right_diagonal(T), [Y[k - 1][k - 1] for k in range(1, n + 1)])

    def test_magog_gogam(self):
        for n in range(2, NMAX + 1):
            r = bc.check_schutzenberger(n, log=quiet)
            for key in ("S_involution", "S_preserves_top_row", "lemma1", "prop1_on_images",
                        "x11_of_S_equals_top_diff"):
                self.assertTrue(r[key], (n, key))
            if n <= 6:
                self.assertTrue(r["S_equals_rsk_evacuation"])
            self.assertEqual(r["gogam_distinct"], gm.a005130(n))

    def test_prop1_bruteforce(self):
        for n in range(2, 5 if not SLOW else 6):
            r = bc.check_gogam_characterisation(n, log=quiet)
            self.assertTrue(r["prop1_equals_S_test"])
            self.assertTrue(r["prop1_set_equals_S_of_magog"])

    def test_ones_region_preserved(self):
        # [BC14] Section 5: S keeps X_ij = 1 for i-j >= k; right GOGAm (n,k) = S(completed Magog)
        for n in range(2, NMAX + 1):
            for k in range(1, n + 1):
                for c in gm.iter_magog_trapezoids(n, k):
                    Y = bc.schutzenberger(bc.gt_from_magog(c, n, k))
                    self.assertTrue(all(Y[i - 1][j - 1] == 1 for i in range(1, n + 1)
                                        for j in range(1, i + 1) if i - j >= k))


class TestStandardProcedure(unittest.TestCase):
    def test_counts(self):
        expected_admissible = {2: 2, 3: 7, 4: 41, 5: 392}
        for n in range(2, NMAX + 1):
            r = bc.check_standard_procedure(n, log=quiet)
            g = r["gog_side"]
            if n in expected_admissible:
                self.assertEqual(g["admissible"], expected_admissible[n])
            # [BC14] Prop 9.3 (no admissibility hypothesis) fails from n = 4: some SP outputs are not GT
            self.assertEqual(g["result_GT"], {2: 2, 3: 7, 4: 41, 5: 395, 6: 6214}.get(n, g["result_GT"]))
            self.assertEqual(g["result_GT_and_not_GOGAm"], 0)          # GT image => GOGAm
            self.assertEqual(g["admissible_and_not_GOGAm"], 0)         # [BC16] Prop 5.5
            self.assertEqual(g["permutation_admissible"], g["permutation"])   # Prop 5.6
            self.assertTrue(r["SP_injective_on_admissible"])
            self.assertTrue(r["admissible_images_are_reverse_admissible_gogam"])
            self.assertEqual(r["gogam_side"]["reverse_admissible"], g["admissible"])
            self.assertEqual(r["gogam_side"]["inverse_is_gog"], g["result_GOGAm"])

    def test_inverse_on_arbitrary_arrays(self):
        rng = random.Random(7)
        for _ in range(500):
            n = rng.randint(1, 7)
            T = tuple(tuple(rng.randint(-2, 4) for _ in range(i)) for i in range(1, n + 1))
            Y = bc.standard_procedure(T)[0]
            self.assertEqual(bc.standard_procedure_inverse(Y)[0], T)
            self.assertEqual(bc.standard_procedure(bc.standard_procedure_inverse(T)[0])[0], T)

    def test_sp_equals_covering_counts(self):
        for n in range(2, NMAX + 1):
            for T in bc.iter_gog_gt(n):
                Y = bc.standard_procedure(T)[0]
                c = bc.covering_counts(T)
                self.assertEqual(Y, tuple(tuple(T[i][j] - c[i][j] for j in range(i + 1)) for i in range(n)))


class TestCB12(unittest.TestCase):
    RULES_N7 = {"i": 3522, "ii": 12934, "iiia": 6276, "iiib": 1372, "iva": 11778, "ivb": 58}

    def test_bijection_and_statistics(self):
        for n in range(2, N2MAX + 1):
            r = bc.check_cb12(n, log=quiet)
            self.assertTrue(r["images_valid_magog"] and r["injective"] and r["onto"] and r["inverse_recovers"], n)
            self.assertEqual(r["count"], gm.count_gog_dp(n, 2))
            self.assertEqual(r["preserves_both"], r["count"])
            if n == 7:
                self.assertEqual(r["objects_using_rule"], self.RULES_N7)

    def test_restrictions(self):
        for n in range(3, NMAX + 1):
            r = bc.check_cb12_restrictions(n, log=quiet)
            self.assertTrue(r["cb12_image_is_right_gogam_set"])
            self.assertTrue(r["n1_only_rules_i_ii"] and r["n1_equals_standard_procedure"] and r["n1_onto_gogam_n1"])
            self.assertTrue(r["pentagons_2lmn_all_ok"])
            self.assertTrue(all(v["bijection"] and v["size_is_#(n-k,2)"] for v in r["n2k_variant_gogam"].values()))
            # the (n,2,k) statement as printed: families are not even equinumerous
            printed = r["n2k_subtrapezoids_as_printed"]
            if n >= 4:
                self.assertTrue(any(v["gog"] != v["magog"] for v in printed.values()))

    def test_certificate(self):
        with tempfile.TemporaryDirectory() as td:
            for n in (3, 4, 5):
                path = os.path.join(td, "cb12_%d.jsonl" % n)
                bc.write_cb12_certificate(path, n)
                rep = gm.check_certificate(path, forward=bc.cert_forward_cb12, inverse=bc.cert_inverse_cb12,
                                           enumerate_sets=True)
                self.assertTrue(rep["ok"], rep.get("errors"))


class TestLeft2(unittest.TestCase):
    def test_bijection(self):
        for n in range(2, min(N2MAX, 7) + 1):
            r = bc.check_left2(n, log=quiet)
            self.assertTrue(r["inverse_recovers"] and r["preserves_X11"] and r["onto_left_GOGAm"])
            self.assertTrue(r["images_satisfy_(9.1)-(9.2)"] and r["number_of_diag1_inversions_preserved"])
            self.assertEqual(r["printed_inverse_literal_recovers"], n <= 3)

    def test_inequality_set(self):
        for n in range(2, N2MAX + 1):
            r = bc.check_left2_large(n, log=quiet)
            self.assertTrue(r["injective"] and r["onto_ineq_set"] and r["inverse_recovers"])
        for n in range(2, NMAX + 1):
            self.assertTrue(bc.check_left2_ineq_characterisation(n, log=quiet)["equal"])

    def test_restrictions_and_rectangle(self):
        for n in range(3, NMAX + 1):
            r = bc.check_left2_restrictions(n, log=quiet)
            self.assertTrue(r["left_image_is_left_gogam_set"] and r["pentagons_k2mn_all_ok"])
            self.assertTrue(r["rectangle_n22"]["maps_equal"])


class TestPentagon333(unittest.TestCase):
    def test_table(self):
        r = bc.check_pent3(10 if not QUICK else 7, log=quiet)
        for row in r["rows"]:
            self.assertTrue(row["injective"] and row["onto"] and row["inverse_ok"], row["n"])
            # 7 of the 8 patterns are the standard procedure; pattern 011 never is
            pv = row["pattern_vs_standard"]
            self.assertNotIn("011=SP", pv)
            self.assertFalse(any(k.endswith("!=SP") and not k.startswith("011") for k in pv))

    def test_characterisation(self):
        for n in range(3, NMAX + 1):
            r = bc.check_pent3_characterisation(n, log=quiet)
            self.assertTrue(r["gog_equal"] and r["gogam_equal"])


class TestConjectures(unittest.TestCase):
    def test_left_trapezoids(self):
        for n in range(2, NMAX + 1):
            for row in bc.check_left_conjectures(n, log=quiet)["rows"]:
                self.assertTrue(row["equal"] and row["refined_by_X11_equal"] and row["gogam_completion_is_gogam"])
                self.assertEqual(row["left_gog"], gm.count_gog_dp(n, row["k"]))

    def test_pentagons(self):
        for n in range(2, NMAX + 1):
            r = bc.check_pentagons(n, log=quiet)
            self.assertTrue(r["all_equal_by_x"], r["failures"])

    def test_bc16_sample_5477(self):
        if NMAX < 7:
            self.skipTest("needs n = 7 (run with --slow)")
        r = bc.check_pentagons(7, log=quiet, params=[(5, 4, 7)])
        self.assertEqual(r["table"][0]["by_x"], bc.PAPER_EXAMPLES["bc16_pentagon_counts"][(5, 4, 7, 7)])

    def test_statistics(self):
        for n in range(2, NMAX + 1):
            r = bc.check_statistics_triangles(n, log=quiet)
            self.assertTrue(r["equal_b"] and r["equal_g"] and r["equal_bg"])      # [BC16] Conj 3.3
            self.assertTrue(r["gogam_equals_magog_triple"])
            self.assertEqual(r["equal_abg"], n <= 5)       # [BC14] Conj 8.1 alpha fails at n = 6
            t = bc.check_statistics_trapezoids(n, log=quiet)
            self.assertTrue(all(x["joint_equal"] for x in t["rows"]))              # [BC16] Conj 3.4

    def test_bc14_alpha_counterexample_n6(self):
        # [BC14] Conj 8.1, alpha part, as printed: Gog gives the refined ASM numbers, GOGAm does not
        r = bc.check_statistics_fast(6, log=quiet)
        self.assertEqual(r["alpha_bc14_gog"], {"1": 429, "2": 1287, "3": 2002, "4": 2002, "5": 1287, "6": 429})
        self.assertEqual(r["alpha_bc14_magog"], {"1": 429, "2": 1277, "3": 2012, "4": 2002, "5": 1287, "6": 429})

    def test_fast_statistics_agree(self):
        for n in range(2, min(NMAX, 6) + 1):
            f = bc.check_statistics_fast(n, log=quiet)
            s = bc.check_statistics_triangles(n, log=quiet)
            for key in ("a", "b", "g", "ab", "ag", "bg", "abg"):
                self.assertEqual(f["tri_equal_" + key], s["equal_" + key])
            self.assertTrue(all(x["joint_equal"] for x in f["trapezoids"]))
            for c in gm.iter_magog_triangles(n):
                T = bc.gt_from_magog(c, n, n)
                self.assertEqual(bc.fast_top_diff(c, n), bc.stat_magog_top_diff(T))
                self.assertEqual(bc.fast_path_stat(c, n), bc.stat_magog_path(T))


class TestInversions(unittest.TestCase):
    def test_all(self):
        for n in range(2, NMAX + 1):
            r = bc.check_inversions_coinversions(n, log=quiet)
            self.assertTrue(r["thm11_3_set_equal"] and r["antidiagonal_mahonian"])
            self.assertTrue(r["distribution_symmetric"] and r["MRR_inv_equals_mu_plus_minus_ones"])
            if n in (3, 4):
                self.assertTrue(r["table1_equal"])
            if n <= 6:
                self.assertTrue(r["prop11_2_determinant"])
            self.assertTrue(r["gog_to_asm_valid"] and r["minus_ones_formula"])
            self.assertTrue(r["L_is_gog"] and r["R_is_gog"])
            self.assertTrue(r["prop11_5_bia18_atmost_L"] and r["prop11_5_bia18_atmost_R"])
            if n >= 3:
                self.assertFalse(r["prop11_5_arxiv_exact_L"])
            for k, u in r["unique_extremal"].items():
                self.assertEqual(u["count"], 1)
                self.assertTrue(u["diamond_is_gog"] and u["diamond_mu_nu"] and u["bottom_is_n_minus_k"])

    def test_mrr_relation(self):
        for n in range(2, NMAX + 1):
            for T in bc.iter_gog_gt(n):
                M = bc.gog_to_asm(T)
                minus = sum(v == -1 for r in M for v in r)
                self.assertEqual(bc.asm_mrr_inversions(M), len(bc.inversions(T)) + minus)


class TestK3(unittest.TestCase):
    def test_constraints(self):
        for n in range(4, min(NMAX, 6) + 1):
            r = bc.check_k_constraints(n, 3, log=quiet)["comparisons"]
            self.assertTrue(r["x+e+v+p"]["equal"] and r["x+b+e+v"]["equal"])
            self.assertEqual(r["x+b+p"]["equal"], n <= 5)
            if n == 6:
                self.assertEqual(r["x+b+p"]["misplaced"], 12)
        for n in range(3, min(NMAX, 6) + 1):
            r = bc.check_k_constraints(n, 2, log=quiet)["comparisons"]
            self.assertTrue(all(v["equal"] for v in r.values()))

    def test_partial_maps(self):
        for n in range(4, min(NMAX, 6) + 1):
            r = bc.check_k3_partial_maps(n, log=quiet)
            self.assertTrue(r["agree_on_overlap"] and r["union_injective"])
            for v in r["partial_maps"].values():
                self.assertTrue(all(v["feature_preserved"].values()))
            self.assertEqual([(c["l"], c["m"]) for c in r["beta_conflicts_single_pentagon_family"]],
                             [] if n <= 5 else [(3, 5)])


class TestMutations(unittest.TestCase):
    """Each single-rule mutation must be caught by an exhaustive check at some n <= 6."""

    @staticmethod
    def _cb12_ok(fwd, nmax=6):
        for n in range(3, nmax + 1):
            target = set()
            for c in gm.iter_magog_trapezoids(n, 2):
                target.add(bc.right_rows(bc.schutzenberger(bc.gt_from_magog(c, n, 2)), 2))
            images = set()
            for d in gm.iter_gog_trapezoids(n, 2):
                R = bc.rho_rows(bc.gt_from_gog(d), n)
                try:
                    u, v = bc.right2_uv_from_rows(R)
                    al, be = fwd(u, v, n)
                    images.add(bc.right2_rows_from_uv(al, be, n))
                except Exception:
                    return False
            if images != target:
                return False
        return True

    def test_cb12_reference_passes(self):
        self.assertTrue(self._cb12_ok(bc.cb12_forward_uv))

    def test_cb12_mutants(self):
        mutants = [
            ("vv[k - l] = vk - l", "vv[k - l] = vk - l + 1"),            # (ivb) value
            ("for i in range(k - l + 1, k + 1):", "for i in range(k - l + 2, k + 1):"),   # (ivb) range
            ("                vv[k] = f\n        elif f < vk < uk:", "                pass\n        elif f < vk < uk:"),  # (iiib) reset
            ("            for i in range(0, k):\n                uu[i] -= 1\n            for i in range(1, k):\n                vv[i] -= 1\n        elif vk == f < uk:",
             "            for i in range(1, k):\n                uu[i] -= 1\n            for i in range(1, k):\n                vv[i] -= 1\n        elif vk == f < uk:"),  # (i) u_0
            ("            if vk <= vv[k - 1]:", "            if vk < vv[k - 1]:"),   # (iva) condition
        ]
        for old, new in mutants:
            fwd = mutate(bc.cb12_forward_uv, old, new)
            self.assertFalse(self._cb12_ok(fwd), "mutant survived: %r" % new)

    def test_left2_mutants(self):
        def ok(fwd):
            for n in range(3, 7):
                target = set(bc.iter_left2_gogam_ineq(n))
                try:
                    images = set(fwd(bc.gt_from_gog(d)) for d in gm.iter_gog_trapezoids(n, 2))
                except Exception:
                    return False
                if images != target:
                    return False
            return True
        self.assertTrue(ok(bc.left2_forward))
        for old, new in [("m = max(", "m = min("), ("for i in range(il + 1, m + 1):\n            c2[i] -= 1",
                                                     "for i in range(il + 1, m):\n            c2[i] -= 1"),
                         ("new1[i] = c1[i + 1]", "new1[i] = c1[i]")]:
            self.assertFalse(ok(mutate(bc.left2_forward, old, new)), new)

    def test_pent3_mutant(self):
        # replacing the exceptional case by the standard procedure breaks the bijection
        saved = bc._PENT3_TABLE[(0, 1, 1)]
        try:
            bc._PENT3_TABLE[(0, 1, 1)] = lambda a, b, c, d, e, f: (a, b, b, d, d - 1, f - 2)
            r = bc.check_pent3(6, log=quiet)
            self.assertFalse(all(row["onto"] for row in r["rows"]))
        finally:
            bc._PENT3_TABLE[(0, 1, 1)] = saved
        self.assertTrue(all(row["onto"] for row in bc.check_pent3(6, log=quiet)["rows"]))

    def test_toggle_mutants(self):
        T = bc.PAPER_EXAMPLES["bc16_S_example"]["X"]
        # sanity of the harness: an equivalent rewrite survives
        same = mutate(bc.bk_toggle_inplace, "row[j - 1] = a + b - row[j - 1]", "row[j - 1] = (a + b) - row[j - 1]")
        A = bc.mutable(T)
        same(A, 1)
        self.assertEqual(bc.to_tri(A), bc.bk_toggle(T, 1))
        # reversing the order of the toggles inside omega_j is caught
        bad = mutate(bc.schutzenberger, "for k in range(1, j + 1):", "for k in range(j, 0, -1):")
        img = set(bad(bc.gt_from_magog(c, 5, 5)) for c in gm.iter_magog_triangles(5))
        self.assertNotEqual(img, set(bc.iter_gogam_gt(5)))
        # swapping max and min in the toggle is caught
        bad2 = mutate(bc.bk_toggle_inplace, "if lo is not None and j >= 2 and lo[j - 2] > a:",
                      "if lo is not None and j >= 2 and lo[j - 2] < a:")
        ns = dict(bc.__dict__)
        ns["bk_toggle_inplace"] = bad2
        src = textwrap.dedent(inspect.getsource(bc.schutzenberger))
        exec(compile(src, "<mutant>", "exec"), ns)
        img2 = set(ns["schutzenberger"](bc.gt_from_magog(c, 5, 5)) for c in gm.iter_magog_triangles(5))
        self.assertNotEqual(img2, set(bc.iter_gogam_gt(5)))


class TestProvenance(unittest.TestCase):
    def test_module_hash_at_import(self):
        env = bc._env()
        self.assertEqual(env["module_sha256"], bc.MODULE_SHA256)
        self.assertEqual(len(bc.MODULE_SHA256), 64)
        self.assertIn(env["module_file_changed_since_import"], (False, True))


class TestCPentagons(unittest.TestCase):
    def test_c_equals_python(self):
        if shutil.which("gcc") is None:
            self.skipTest("gcc not available")
        with tempfile.TemporaryDirectory() as td:
            exe = bc.build_c_pentagon(td)
            for n in range(2, (5 if QUICK else 6) + 1):
                res = bc.run_c_pentagons(exe, n, "store", log=quiet)
                py = bc.check_pentagons(n, log=quiet)
                self.assertEqual(set(res), set(bc.pentagon_params(n)))
                for r in py["table"]:
                    g, q = res[(r["k"], r["l"], r["m"])]
                    self.assertEqual(g, r["by_x"], (n, r["k"], r["l"], r["m"]))
                    self.assertEqual(q, r["by_x"], (n, r["k"], r["l"], r["m"]))
            # stream mode agrees with store mode on one parameter set
            st = bc.run_c_pentagons(exe, 5, "stream", (3, 2, 4), log=quiet, log2cap=12)
            self.assertEqual(st[(3, 2, 4)], bc.run_c_pentagons(exe, 5, "store", (3, 2, 4), log=quiet)[(3, 2, 4)])


class TestSPRight(unittest.TestCase):
    def test_counts(self):
        # k = 3: GT outputs 354, 4187 and admissible 351, 4041 at n = 5, 6 (research/P06_TECHNIQUES.md
        # section 2.2); defects = holes = 33, 675 (research/P06_SYNTH_R1.md section 4.1)
        exp3 = {4: (41, 41, 1), 5: (354, 351, 33), 6: (4187, 4041, 675)}
        for n in range(2, NMAX + 1):
            r = bc.check_sp_right(n, log=quiet)
            for row in r["rows"]:
                self.assertTrue(row["ones_region_to_1_always"] and row["injective_on_GT_outputs"])
                self.assertEqual(row["GT_and_not_GOGAm"], 0)
                self.assertEqual(row["output_in_right_GOGAm"], row["output_GT"])
                self.assertEqual(row["holes_(GOGAm_not_hit)"], row["defects_(not_GT)"])
                if row["k"] == 1:
                    self.assertEqual(row["output_GT"], row["count"])
                if row["k"] == 2:
                    self.assertTrue(row["standard_rules_only_==_admissible"] and row["admissible_subset_of_GT_output"])
                    # CB12 = SP exactly on the admissible objects; where SP's output is GT without
                    # admissibility (2 objects at n = 5, 32 at n = 6), CB12 does something else
                    self.assertTrue(row["cb12_equals_SP_on_all_admissible"])
                    self.assertEqual(row["GT_output_but_cb12_differs"], row["GT_output_not_admissible"])
                    self.assertEqual(row["GT_output_not_admissible"], {5: 2, 6: 32}.get(n, row["GT_output_not_admissible"]))
                if row["k"] == 3 and n in exp3:
                    self.assertEqual((row["output_GT"], row["admissible"], row["defects_(not_GT)"]), exp3[n])


class TestCertificatesCrossChecks(unittest.TestCase):
    def test_rust_checker(self):
        if not os.path.exists(bc.RUST_VERIFIER):
            self.skipTest("Rust verifier binary absent (cargo build --release in verifiers/p06)")
        with tempfile.TemporaryDirectory() as td:
            for n in (3, 4, 5):
                path = os.path.join(td, "cb12_%d.jsonl" % n)
                bc.write_cb12_certificate(path, n)
                r = bc.rust_check(path)
                self.assertEqual(r["exit"], 0, r)
                self.assertEqual(r["result"], "RESULT: ACCEPT")
            # a corrupted certificate (two images swapped) is still a bijection, but --compare
            # against the true map rejects it
            with open(os.path.join(td, "cb12_5.jsonl")) as fh:
                lines = fh.read().splitlines()
            a, b = 1, 2
            ga, ma = lines[a].split(',"magog":')
            gb, mb = lines[b].split(',"magog":')
            lines[a], lines[b] = ga + ',"magog":' + mb, gb + ',"magog":' + ma
            bad = os.path.join(td, "swapped.jsonl")
            with open(bad, "w") as fh:
                fh.write("\n".join(lines) + "\n")
            self.assertEqual(bc.rust_check(bad)["exit"], 0)
            self.assertNotEqual(bc.rust_check(bad, compare=os.path.join(td, "cb12_5.jsonl"))["exit"], 0)

    def test_r1_agreement(self):
        found = False
        with tempfile.TemporaryDirectory() as td:
            for n in range(3, 7):
                r1 = os.path.join(bc.R1_CERT_DIR, "cb12_n%d_k2.jsonl" % n)
                if not os.path.exists(r1):
                    continue
                found = True
                path = os.path.join(td, "cb12_%d.jsonl" % n)
                bc.write_cb12_certificate(path, n)
                _, ours = bc.read_cert_map(path)
                _, theirs = bc.read_cert_map(r1)
                self.assertEqual(ours, theirs, n)
        if not found:
            self.skipTest("R1 certificates absent")


if __name__ == "__main__":
    if "--quick" in sys.argv:
        sys.argv.remove("--quick")
        os.environ["P06_QUICK"] = "1"
    if "--slow" in sys.argv:
        sys.argv.remove("--slow")
        os.environ["P06_SLOW"] = "1"
    # re-read the flags (the module-level constants were computed at import time)
    SLOW = os.environ.get("P06_SLOW") == "1"
    QUICK = os.environ.get("P06_QUICK") == "1"
    NMAX = 5 if QUICK else (7 if SLOW else 6)
    N2MAX = 6 if QUICK else (9 if SLOW else 7)
    unittest.main()
