#!/usr/bin/env python3
"""Tests for src/p02/hub.py and src/p02/hubsieve.c (plain unittest; no pytest needed).

    python3 tests/p02/test_hub.py          # full run (~2 min on a loaded 4-CPU VM)
    python3 tests/p02/test_hub.py -v

Everything needs PARI (cypari2), gmpy2, numpy and gcc (+ GMP for verifier B); the tests are
skipped if cypari2 is missing.  Checks:
  * the sieve never drops a true pair:
      - hubsieve --selftest (bitset sieve = direct per-pair rule on random residues, with the
        special classes 0 and infinity over-represented, 1 and 2 threads, two block sizes);
      - brute force on N = 2000 random coset points of two curves (rank 4 and rank 6): every
        pair with uv+1 a rational square, decided exactly with this file's own checker, is
        among the C sieve's survivors; the exact confirmation of the survivors gives exactly
        the brute-force edge set; the numpy reference sieve gives the same survivors;
      - planted true pairs whose residues hit the special cases (a sieve prime dividing
        q_u q_v, dividing the numerator p_u p_v + q_u q_v, uv + 1 = 0): all survive, while
        the mutant rule "infinity rejects" would drop some of them (the test has teeth);
      - the C sieve equals the numpy reference on random residue tables;
  * known objects: every sub-triple T of the Gibbs 1999 sextuple sees the other three
    elements as a K3; every sub-triple T of each Gibbs 2016 seed quintuple Q (Q = T + {u, v},
    extensions x, y) sees {u, v, x, y} as a K4 minus exactly the edge {x, y}; every
    sub-triple of the DKP quadruple sees the three known compatible pairs, the three
    sextuples and the two almost-septuples; the DKMS family sextuples appear on T(3/2)
    (torsion Z/2 x Z/6); the rank-0 Z/2 x Z/8 hub has the single extension 20/21;
  * run-time checks: all R-pairs are confirmed edges on every hub above;
  * coverage metadata (the semantics of extend.py): uncertified rank -> no claim (radius
    None, "NO COVERAGE CLAIM"); incomplete enumeration -> no claim; certified rank 0 ->
    radius inf; point-budget truncation keeps exactly the points below the claimed radius;
    strict JSON;
  * the resumable driver: checkpoint per hub, resume skips done hubs, a timed-out hub is
    recorded and retried with --retry-failed, a missing per-hub file is redone;
  * corpus append into a temporary root (provenance source "hub", both verifiers, dedupe),
    and a fake K4 that the verifiers reject is never reported as a septuple.
Regression tests of the review findings (F1-F12, see HUB_README.md section 9):
  * F1: an unsaturated basis (G_0 -> 3 G_0, an index-3 sublattice that the phi-rank cannot
    see) makes R a rational point outside <G, E_tors>; the hub records the (A2) violation and
    makes NO coverage claim (before the fix: "skipped" and a false certified statement).  The
    R-check is skipped only for a zero square inside T, and says so;
  * F2: kill -9 of the driver kills its hub process (parent-death signal); without that
    signal the orphan keeps the per-hub lock and a resumed driver waits for it instead of
    running the same hub next to it; a lock that stays held stops the driver;
  * F5/F6/F8: novelty and appends use process_hub's corpus_root; objects appended by an
    earlier attempt of the same hub run (same run id) still count as new; K4 are saved as
    septuple candidates under --no-corpus too;
  * F7: --strict never loses a septuple with a zero square (hub_graphs; the K4 expectation
    accepts ACCEPT_ZERO_SQUARE); zero-square points are kept;
  * F9: the sieve binary is built without -march=native, keyed by source + flags + machine;
  * F10: collect_points never reports a radius it did not enumerate;
  * F11/F3: analyze_runs.py counts edges and distinct quintuples separately and reports
    truncated non-R edge lists.
"""
import fcntl
import hashlib
import json
import os
import platform
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from fractions import Fraction as Fr
from itertools import combinations
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import importlib.util

HAVE_PARI = all(importlib.util.find_spec(m) is not None for m in ("cypari2", "gmpy2", "numpy"))

if HAVE_PARI:
    import numpy as np  # noqa: E402

    from src.p02 import hub as H  # noqa: E402
    from src.p02 import known as K  # noqa: E402


# ---------------------------------------------------------------- independent checker
def is_sq(q) -> bool:
    q = Fr(q)
    if q < 0:
        return False
    n, d = q.numerator, q.denominator
    return isqrt(n) ** 2 == n and isqrt(d) ** 2 == d


def is_dioph(xs) -> bool:
    xs = [Fr(x) for x in xs]
    return (all(x != 0 for x in xs) and len(set(xs)) == len(xs)
            and all(is_sq(u * w + 1) for u, w in combinations(xs, 2)))


def Q(*ss):
    return [Fr(s) for s in ss]


# quick nonresidue filters for the brute force (own code): squares modulo 64, 63, 65, 11
_SQM = {m: {(k * k) % m for k in range(m)} for m in (64, 63, 65, 11)}


def is_square_int(z: int) -> bool:
    if z < 0:
        return False
    for m, sq in _SQM.items():
        if z % m not in sq:
            return False
    r = isqrt(z)
    return r * r == z


def run_quiet(T, **kw):
    kw.setdefault("log", None)
    return H.run_hub(T, **kw)


GIBBS99 = Q("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16")
SEED1 = (Q("243/560", "1147/5040", "1100/63", "7820/567", "95/112"), Q("196/45", "38269/6480"))
SEED2 = (Q("7657/420", "480/91", "441/260", "425/1092", "191840/273"), Q("13/105", "43953/39605"))
SEED3 = (Q("518/45", "7344/185", "4004/1665", "25900/690561", "216/185"), Q("100/333", "166600/37"))
DKP4 = Q("11825/2016", "51200/693", "9163/92160", "497/990")
DKP_EXT = Q("19035/9856", "10989/280", "551/3080", "17577/1760", "40014926235/38308421536")
DKP_PAIRS = [(Fr(17577, 1760), Fr(551, 3080)), (Fr(551, 3080), Fr(10989, 280)),
             (Fr(19035, 9856), Fr(10989, 280))]


def xset(res):
    return {res.pts.x(i) for i in range(len(res.pts))}


def proc_state(pid):
    """(state letter, cmdline) of a pid from /proc, or (None, b"") if there is no such process."""
    try:
        with open("/proc/%d/stat" % pid) as fh:
            state = fh.read().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return None, b""
    try:
        with open("/proc/%d/cmdline" % pid, "rb") as fh:
            cmd = fh.read()
    except OSError:
        cmd = b""
    return state, cmd


def hub_process_alive(pid) -> bool:
    """True iff pid is a running (not exiting, not zombie) `python3 -m src.p02.hub ...` process."""
    state, cmd = proc_state(pid)
    return state not in (None, "Z", "X") and b"src.p02.hub" in cmd


def process_gone(pid) -> bool:
    """True iff pid has exited: no such process, or a zombie (its files, so its locks, are closed)."""
    return proc_state(pid)[0] in (None, "Z", "X")


def edge_values(res):
    return {frozenset((res.pts.x(i), res.pts.x(j))) for i, j, _ in res.edges}


# ============================================================================ sieve soundness
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestSieve(unittest.TestCase):
    def test_c_selftest(self):
        p = subprocess.run([H.sieve_binary(), "--selftest"], capture_output=True, text=True, timeout=300)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn('"failures": 0', p.stdout)

    @unittest.skipIf(os.environ.get("P02_HUBSIEVE"), "P02_HUBSIEVE overrides the build")
    def test_binary_portable_and_keyed(self):
        """F9: no -march=native (a cached binary must run on any CPU of the architecture), and
        the cache name is keyed by the source, the flags and the machine."""
        self.assertNotIn("-march=native", H.SIEVE_CFLAGS)
        path = H.sieve_binary()
        tag = hashlib.sha256(H.SIEVE_SRC.read_bytes() + b"\0" + " ".join(H.SIEVE_CFLAGS).encode()
                             + b"\0" + platform.machine().encode()).hexdigest()[:16]
        self.assertEqual(os.path.basename(path), "p02_hubsieve_" + tag)
        if platform.machine() in ("x86_64", "AMD64") and shutil.which("objdump"):
            dis = subprocess.run(["objdump", "-d", path], capture_output=True, text=True, timeout=120).stdout
            self.assertNotIn("%zmm", dis)             # no AVX-512 (the old cached build had 27 uses)
            self.assertNotIn("%ymm", dis)             # no AVX either: baseline x86-64

    def _sample_points(self, T, B, n, seed):
        """n random coset points of E_T (heights <= B), with many R-neighbours included."""
        mw = H.build_mw(T)
        self.assertTrue(mw.rank_certified)
        pts, info = H.enumerate_points(mw, B)
        self.assertTrue(info["complete"])
        self.assertGreater(len(pts), n)
        rset, _ = H.r_pairs(mw, pts)
        rng = random.Random(seed)
        chosen = set()
        for i, j in rng.sample(sorted(rset), min(len(rset), n // 3)):
            chosen.update((i, j))
        while len(chosen) < n:
            chosen.add(rng.randrange(len(pts)))
        keep = sorted(chosen)[:n]
        return mw, pts.subset(keep)

    def _check_curve(self, T, B, n=2000, seed=1):
        mw, pts = self._sample_points(T, B, n, seed)
        N = len(pts)
        self.assertEqual(N, n)
        xs = [Fr(int(pts.p[i]), int(pts.q[i])) for i in range(N)]
        # brute force, this file's checker, all N(N-1)/2 pairs (integer form for speed:
        # uv + 1 = (p_u p_v + q_u q_v)/(q_u q_v) is a square iff n*q_u*q_v is a square)
        P = [x.numerator for x in xs]
        D = [x.denominator for x in xs]
        truth = set()
        for i in range(N):
            pi, di = P[i], D[i]
            for j in range(i + 1, N):
                num = pi * P[j] + di * D[j]
                if num < 0:
                    continue
                if is_square_int(num * di * D[j]):
                    truth.add((i, j))
        self.assertGreater(len(truth), n // 4)          # the R-pairs make it non-trivial
        for i, j in list(truth)[:50]:
            self.assertTrue(is_sq(xs[i] * xs[j] + 1))
        res = H.residue_table(pts.p, pts.q, H.PRIME_POOL)
        primes, _ = H.choose_primes(res, H.PRIME_POOL, nprimes=48)
        cols = [H.PRIME_POOL.index(l) for l in primes]
        r48 = np.ascontiguousarray(res[:, cols])
        pairs, summ = H.run_sieve(r48, primes)
        got = {(int(i), int(j)) for i, j in pairs.tolist()}
        self.assertTrue(truth <= got, "sieve dropped %d true pairs" % len(truth - got))
        conf = {(i, j) for i, j, _ in H.confirm_pairs(pairs, pts)}
        self.assertEqual(conf, truth)
        # the numpy reference implements the same rule
        ref = {(int(i), int(j)) for i, j in H.sieve_python(r48, primes).tolist()}
        self.assertEqual(ref, got)
        # two threads give the same output
        pairs2, _ = H.run_sieve(r48, primes, threads=2, block_words=7)
        self.assertEqual({(int(i), int(j)) for i, j in pairs2.tolist()}, got)
        return truth, got

    def test_brute_force_rank4_curve(self):
        # seed 1 hub {a1, a2, a4}: rank 4, torsion Z/2 x Z/2
        self._check_curve(Q("243/560", "1147/5040", "7820/567"), B=450.0, seed=11)

    def test_brute_force_rank6_curve(self):
        # seed 1 triple {a1, a4, a5}: rank 6
        self._check_curve(Q("243/560", "7820/567", "95/112"), B=130.0, seed=12)

    def test_special_classes_planted(self):
        """True pairs whose residues are the special cases must all survive."""
        rng = random.Random(5)
        primes = list(H.PRIME_POOL[:48])
        vals = []
        planted = []

        def add_pair(u, v):
            assert is_sq(u * v + 1)
            vals.append(u)
            vals.append(v)
            planted.append((len(vals) - 2, len(vals) - 1))

        prod_small = 1
        for l in primes[:12]:
            prod_small *= l
        for t in range(120):
            kind = t % 4
            if kind == 0:      # many sieve primes divide q_u (infinity class)
                u = Fr(rng.randrange(1, 10 ** 6) * rng.choice([1, -1]), prod_small * rng.randrange(1, 50))
            elif kind == 1:    # many sieve primes divide p_u (class 0)
                u = Fr(prod_small * rng.randrange(1, 50) * rng.choice([1, -1]), rng.randrange(1, 10 ** 6))
            else:
                u = Fr(rng.randrange(1, 10 ** 8) * rng.choice([1, -1]), rng.randrange(1, 10 ** 8))
            if u == 0:
                continue
            if kind == 3:      # zero square: uv + 1 = 0 (every prime divides the numerator 0)
                v = -1 / u
            else:              # v = (w^2 - 1)/u; w chosen so that w^2 - 1 has many sieve primes
                w = Fr(rng.randrange(1, 10 ** 5), rng.randrange(1, 10 ** 5))
                if kind == 2:
                    w = Fr(prod_small + 1, rng.randrange(1, 100))
                v = (w * w - 1) / u
                if v == 0:
                    continue
            add_pair(u, v)
        # random filler points
        for _ in range(300):
            vals.append(Fr(rng.randrange(1, 10 ** 9) * rng.choice([1, -1]), rng.randrange(1, 10 ** 9)))
        import gmpy2
        pts = H.HubPoints()
        seen = set()
        remap = {}
        for i, x in enumerate(vals):
            key = (gmpy2.mpz(x.numerator), gmpy2.mpz(x.denominator))
            if key in seen:
                remap[i] = pts.index[key]
                continue
            seen.add(key)
            remap[i] = len(pts)
            pts.append(key[0], key[1], (0,), 0, 0.0)
        res = H.residue_table(pts.p, pts.q, primes)
        pairs, _ = H.run_sieve(res, primes)
        got = {(int(i), int(j)) for i, j in pairs.tolist()}
        teeth = 0
        for a, b in planted:
            i, j = sorted((remap[a], remap[b]))
            if i == j:
                continue
            self.assertIn((i, j), got)
            # The mutant rule "Z = 0 mod l rejects" (l | q_u q_v, or l | p_u p_v + q_u q_v,
            # counted as a nonresidue) would drop this pair iff some sieve prime has Z = 0:
            for k, l in enumerate(primes):
                ru, rv = int(res[i, k]), int(res[j, k])
                if ru == l or rv == l or (ru * rv + 1) % l == 0:
                    teeth += 1
                    break
        self.assertGreater(teeth, 40, "too few planted pairs exercise the Z = 0 (mod l) rule")
        # every confirmed pair is a true pair, and every planted pair is confirmed
        conf = {(i, j) for i, j, _ in H.confirm_pairs(pairs, pts)}
        for a, b in planted:
            i, j = sorted((remap[a], remap[b]))
            if i != j:
                self.assertIn((i, j), conf)
        for i, j in conf:
            self.assertTrue(is_sq(pts.x(i) * pts.x(j) + 1))
        zs = [e for e in H.confirm_pairs(pairs, pts) if e[2]]
        self.assertGreater(len(zs), 0)                     # the uv = -1 pairs are flagged

    def test_c_equals_reference_on_random_tables(self):
        rng = np.random.default_rng(7)
        for N, K_ in ((1, 3), (2, 5), (65, 7), (300, 12), (700, 48)):
            primes = list(H.PRIME_POOL[:K_])
            res = np.zeros((N, K_), dtype=np.uint8)
            for k, l in enumerate(primes):
                col = rng.integers(0, l + 1, size=N)
                special = rng.random(N)
                col[special < 0.1] = l
                col[(special >= 0.1) & (special < 0.2)] = 0
                res[:, k] = col
            a, _ = H.run_sieve(res, primes)
            b = H.sieve_python(res, primes)
            self.assertEqual(a.tolist(), b.tolist())

    def test_residue_table_exact(self):
        rng = random.Random(3)
        import gmpy2
        ps, qs, xs = [], [], []
        for _ in range(200):
            x = Fr(rng.randrange(-10 ** 30, 10 ** 30) or 1, rng.randrange(1, 10 ** 30))
            if rng.random() < 0.2:
                x = Fr(x.numerator, x.denominator * 3 * 227)
            xs.append(x)
            ps.append(gmpy2.mpz(x.numerator))
            qs.append(gmpy2.mpz(x.denominator))
        res = H.residue_table(ps, qs, H.PRIME_POOL)
        for i, x in enumerate(xs):
            for k, l in enumerate(H.PRIME_POOL):
                if x.denominator % l == 0:
                    self.assertEqual(res[i, k], l)
                else:
                    self.assertEqual(int(res[i, k]), x.numerator * pow(x.denominator, -1, l) % l)


# ============================================================================ known objects
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestKnownObjects(unittest.TestCase):
    def assert_r_check(self, res):
        rp = res.checks["R_pairs"]
        self.assertEqual(rp["confirmed"], rp["predicted"])
        self.assertEqual(rp["missing"], [])

    def test_gibbs1999_every_subtriple_k3(self):
        for idx in combinations(range(6), 3):
            T = [GIBBS99[i] for i in idx]
            rest = {GIBBS99[i] for i in range(6) if i not in idx}
            res = run_quiet(T, height=19.0)
            self.assertTrue(res.certified)
            self.assertTrue(rest <= xset(res), idx)
            tri = [set(Fr(v["x"]) for v in o["vertices"]) for o in res.objects["sextuples"]]
            self.assertIn(rest, tri, idx)
            o = [o for o in res.objects["sextuples"] if set(Fr(v["x"]) for v in o["vertices"]) == rest][0]
            self.assertEqual(o["known_as"], "Gibbs 1999 sextuple")
            self.assertTrue(o["verification"]["ok"])
            self.assertTrue(is_dioph(C_fracs(o["elements"])))
            self.assert_r_check(res)

    def _seed(self, Qs, exts):
        x, y = exts
        for idx in combinations(range(5), 3):
            T = [Qs[i] for i in idx]
            u, v = [Qs[i] for i in range(5) if i not in idx]
            res = run_quiet(T, height=21.5)
            self.assertTrue(res.certified)
            want = {u, v, x, y}
            self.assertTrue(want <= xset(res), idx)
            hits = [o for o in res.objects["almost_septuples"]
                    if {Fr(z["x"]) for z in o["vertices"]} == want]
            self.assertEqual(len(hits), 1, idx)
            o = hits[0]
            self.assertEqual({Fr(o["x"]), Fr(o["y"])}, {x, y})        # missing edge = {x, y}
            self.assertEqual(set(C_fracs(o["quintuple"])), set(T) | {u, v})
            self.assertTrue(o["verification"]["ok"])
            self.assertIsNotNone(o["known_as"])
            # the five other pairs are edges, {x, y} is not
            ev = edge_values(res)
            for a, b in combinations(want, 2):
                self.assertEqual(frozenset((a, b)) in ev, {a, b} != {x, y})
            self.assertEqual(res.objects["septuples"], [])
            self.assert_r_check(res)

    def test_seed1_k4_minus_xy(self):
        self._seed(*SEED1)

    def test_seed2_k4_minus_xy(self):
        self._seed(*SEED2)

    def test_seed3_k4_minus_xy(self):
        self._seed(*SEED3)

    def test_dkp_quadruple(self):
        for idx in combinations(range(4), 3):
            T = [DKP4[i] for i in idx]
            b4 = [DKP4[i] for i in range(4) if i not in idx][0]
            res = run_quiet(T, height=31.0)
            self.assertTrue(res.certified)
            xs = xset(res)
            self.assertTrue(set(DKP_EXT) | {b4} <= xs)
            ev = edge_values(res)
            for a, b in DKP_PAIRS:
                self.assertIn(frozenset((a, b)), ev)
            for e in DKP_EXT:
                self.assertIn(frozenset((b4, e)), ev)
            # no other compatible pair among the five extensions
            for a, b in combinations(DKP_EXT, 2):
                self.assertEqual(frozenset((a, b)) in ev, (a, b) in DKP_PAIRS or (b, a) in DKP_PAIRS)
            tri = [{Fr(v["x"]) for v in o["vertices"]} for o in res.objects["sextuples"]]
            for a, b in DKP_PAIRS:
                self.assertIn({b4, a, b}, tri)
            k4e = [({Fr(v["x"]) for v in o["vertices"]}, {Fr(o["x"]), Fr(o["y"])})
                   for o in res.objects["almost_septuples"]]
            self.assertIn(({b4, Fr(551, 3080), Fr(17577, 1760), Fr(10989, 280)},
                           {Fr(17577, 1760), Fr(10989, 280)}), k4e)          # DKP a
            self.assertIn(({b4, Fr(10989, 280), Fr(551, 3080), Fr(19035, 9856)},
                           {Fr(551, 3080), Fr(19035, 9856)}), k4e)          # DKP b
            self.assert_r_check(res)

    def test_family_T32_z2z6(self):
        T = K.family_triple(Fr(3, 2))
        res = run_quiet(T, height=120.0)
        self.assertEqual(res.mw.torsion_structure, [6, 2])
        self.assertEqual(len(res.mw.coset_torsion), 3)
        self.assertTrue(res.certified)
        tri = [set(C_fracs(o["elements"])) for o in res.objects["sextuples"]]
        for s in K.family_sextuples():
            if tuple(s[:3]) == tuple(T):
                self.assertIn(set(s), tri)
        # the DKMS 3-cycles are triangles of R-edges
        self.assertTrue(all(o["R_edges"] == 3 for o in res.objects["sextuples"]))
        self.assert_r_check(res)

    def test_rank0_z2z8(self):
        res = run_quiet(Q("-36/35", "49/60", "-85/84"), height=5.0)
        self.assertEqual(res.mw.torsion_structure, [8, 2])
        self.assertTrue(res.certified)
        self.assertEqual(res.radius, float("inf"))
        self.assertEqual(xset(res), {Fr(20, 21)})
        st = res.coverage_statement()
        self.assertIn("rank", st)
        # F4: the scope is stated exactly (an almost-septuple meeting T in x or y is no K4-e)
        self.assertIn("every almost-septuple (Q; x, y) with T inside Q", st)
        self.assertNotIn("every sextuple, almost-septuple and septuple containing T", st)


def C_fracs(ss):
    return [Fr(s) for s in ss]


def index3_basis(mw, j=0):
    """Fault injection: replace G_j by 3 G_j, an index-3 sublattice of E(Q) that saturation
    missed (as an index prime >= Bsat would be).  Everything derived from the generators is
    recomputed as TripleMW does.  The phi-rank (2-saturation) cannot see an odd index.  P must
    stay in the sublattice (p_j = 0 mod 3), else TripleMW itself would have failed."""
    from src.p02.mw import HEIGHT_BITS
    pari, E, r = mw.pari, mw.E, mw.r
    mw.gens = list(mw.gens)
    mw.gens[j] = pari.ellmul(E, mw.gens[j], 3)
    Hp = pari.ellheightmatrix(E, mw.gens, precision=HEIGHT_BITS)
    mw._Hpari = Hp
    mw.H = [[float(Hp[i, j]) for j in range(r)] for i in range(r)]
    Hinv = Hp ** -1
    mw.Hinv_diag = [float(Hinv[i, i]) for i in range(r)]
    eig = pari.qfjacobi(Hp, precision=HEIGHT_BITS)[0]
    mw.lambda_min = float(min(eig[i] for i in range(r)))
    mw.regulator = float(pari.matdet(Hp))
    mw._gauss = mw._fincke_pohst_form(Hp, r)
    mw._mult_cache = {}
    mw.p_coords, mw.tP_index = mw.coords(mw.P)
    tP = mw.torsion[mw.tP_index]
    mw.coset_torsion = sorted({mw._tkey[mw._key(pari.elladd(E, tP, pari.ellmul(E, s, 2)))]
                               for s in mw.torsion})
    mw.phi_rank = mw.phi_rank_of(mw.gens)
    return mw


# ============================================================================ R-check / (A2)  (F1)
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestRCheck(unittest.TestCase):
    SEED1_HUB = Q("243/560", "1147/5040", "7820/567")      # PARI 2.15: p = (0,1,0,-1), R = -2 G_0

    def test_unsaturated_basis_is_an_a2_violation(self):
        T = self.SEED1_HUB
        good = H.build_mw(T)
        rg = run_quiet(T, height=60.0, mw=good, verify=False)
        self.assertTrue(rg.certified)
        self.assertIsNone(rg.a2_violation)
        self.assertTrue(rg.checks["R_pairs"]["R_in_lattice"])
        self.assertNotIn("skipped", rg.checks["R_pairs"])
        self.assertTrue(any("consistency witness" in a for a in rg.assumptions()))
        # a generator whose tripling keeps P but loses R
        rho = rg.checks["R_pairs"]["R_coords"]
        js = [j for j in range(good.r) if good.p_coords[j] % 3 == 0 and rho[j] % 3 != 0]
        if not js:                                           # pragma: no cover - other PARI basis
            self.skipTest("no generator with p_j = 0, rho_j != 0 (mod 3) in this basis")

        bad = index3_basis(H.build_mw(T), js[0])
        self.assertTrue(bad.rank_certified)
        self.assertEqual(bad.phi_rank, bad.phi_rank_expected)      # 2-saturation cannot see index 3
        with self.assertRaises(H.A2Violation):
            H.r_pairs(bad, rg.pts)
        rb = run_quiet(T, height=60.0, mw=bad, verify=False)
        self.assertLess(len(rb.pts), len(rg.pts))                   # only a sub-coset was visited
        self.assertIsNotNone(rb.a2_violation)
        self.assertFalse(rb.certified)
        self.assertIsNone(rb.radius)
        st = rb.coverage_statement()
        self.assertTrue(st.startswith("NO COVERAGE CLAIM"), st)
        self.assertIn("(A2) violated", st)
        self.assertNotIn("skipped", rb.checks["R_pairs"])
        self.assertIn("A2_violation", rb.checks["R_pairs"])
        self.assertTrue(any(a.startswith("(A2) VIOLATED") for a in rb.assumptions()))
        rec = json.loads(json.dumps(rb.as_json(), allow_nan=False))
        self.assertFalse(rec["certified"])
        self.assertIsNone(rec["coverage_radius"])
        self.assertTrue(rec["a2_violation"])

    def test_zero_square_hub_skips_r_check_explicitly(self):
        T = Q("1", "-1", "24/25")          # 1 * (-1) + 1 = 0: a zero square inside T
        mw = H.build_mw(T)
        self.assertIsNone(H.r_point(mw))
        res = run_quiet(T, height=20.0, mw=mw)
        self.assertEqual(res.checks["R_pairs"]["skipped"], H.R_SKIP_ZERO_SQUARE)
        self.assertIsNone(res.a2_violation)
        self.assertEqual(res.certified, bool(mw.rank_certified))


# ============================================================================ coverage metadata
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestCoverage(unittest.TestCase):
    T223 = Q("521/92", "-2100/11983", "11799/2084")      # T(2/23): rank 1, generator via isogeny only

    def test_uncertified_rank_makes_no_claim(self):
        res = run_quiet(self.T223, height=50.0, max_effort=0, isogeny_search=False)
        self.assertFalse(res.mw.rank_certified)
        self.assertFalse(res.certified)
        self.assertIsNone(res.radius)
        self.assertTrue(res.coverage_statement().startswith("NO COVERAGE CLAIM"))
        self.assertTrue(any(a.startswith("RANK UNCERTIFIED") for a in res.assumptions()))
        rec = res.as_json()
        self.assertIsNone(rec["coverage_radius"])
        self.assertFalse(rec["certified"])
        json.dumps(rec, allow_nan=False)

    def test_isogeny_search_certifies(self):
        res = run_quiet(self.T223, height=5.0)
        self.assertTrue(res.mw.rank_certified)
        self.assertEqual(res.radius, 5.0)

    def test_incomplete_enumeration_makes_no_claim(self):
        T = Q("243/560", "1147/5040", "7820/567")
        res = run_quiet(T, height=400.0, max_points=50)
        self.assertFalse(res.complete)
        self.assertFalse(res.certified)
        self.assertIsNone(res.radius)
        self.assertIn("enumeration incomplete", res.coverage_statement())
        self.assertTrue(any("ENUMERATION INCOMPLETE" in a for a in res.assumptions()))
        # F10: an incomplete enumeration covers no radius, not even in the metadata
        self.assertIsNone(res.enum["radius_region"])
        self.assertEqual(res.enum["B_enumerated"], 400.0)
        rec = json.loads(json.dumps(res.as_json(), allow_nan=False))
        self.assertIsNone(rec["region_radius"])
        self.assertIsNone(rec["estimated_count_at_radius"])

    def test_point_budget_cap_below_budget(self):
        """F10: max_points < overshoot * N: B must never grow, and the reported radius is one
        that was enumerated completely."""
        mw = H.build_mw(Q("243/560", "1147/5040", "7820/567"))
        pts, info = H.collect_points(mw, points=1000, max_points=500)
        Bs = [a["B"] for a in info["attempts"]]
        self.assertEqual(Bs, sorted(Bs, reverse=True))
        self.assertEqual(info["B_enumerated"], Bs[-1])
        self.assertTrue(info["complete"])
        self.assertLessEqual(len(pts), 500)
        self.assertLessEqual(info["radius_region"], info["B_enumerated"])
        with self.assertRaises(ValueError):
            H.collect_points(mw, points=10, max_points=0)

    def test_point_budget_never_complete(self):
        """F10: after 4 incomplete enumerations the metadata names the last B enumerated and
        claims no radius (fault injection: every enumeration reports the cap as hit)."""
        mw = H.build_mw(Q("243/560", "1147/5040", "7820/567"))
        real = H.enumerate_points

        def capped(*a, **kw):
            pts, info = real(*a, **kw)
            info["complete"] = False
            return pts, info
        H.enumerate_points = capped
        try:
            pts, info = H.collect_points(mw, points=200)
        finally:
            H.enumerate_points = real
        Bs = [a["B"] for a in info["attempts"]]
        self.assertEqual(len(Bs), 4)
        self.assertTrue(all(b2 < b1 for b1, b2 in zip(Bs, Bs[1:])))
        self.assertEqual(info["B_enumerated"], Bs[-1])
        self.assertFalse(info["complete"])
        self.assertIsNone(info["radius_region"])

    def test_point_budget_truncation(self):
        T = Q("243/560", "1147/5040", "7820/567")
        mw = H.build_mw(T)
        pts, info = H.collect_points(mw, points=300)
        self.assertLessEqual(len(pts), 300)
        B = info["radius_region"]
        self.assertTrue(info["complete"])
        full, finfo = H.enumerate_points(mw, B * 1.5)
        inside = {(full.p[i], full.q[i]) for i in range(len(full)) if full.h[i] <= B}
        got = {(pts.p[i], pts.q[i]) for i in range(len(pts))}
        self.assertTrue(inside <= got)
        self.assertTrue(all(h < B / (1 - 1e-9) * (1 + 1e-12) + 1e-9 for h in pts.h))
        res = run_quiet(T, points=300, mw=mw)
        self.assertTrue(res.certified)
        self.assertAlmostEqual(res.radius, B)
        self.assertLessEqual(len(res.pts), 300)

    def test_count_estimate_and_heights(self):
        T = Q("243/560", "1147/5040", "7820/567")
        mw = H.build_mw(T)
        B = H.radius_for_count(mw.r, mw.regulator, len(mw.coset_torsion), 2000)
        self.assertAlmostEqual(H.estimated_count(mw, B), 2000, delta=1e-6 * 2000)
        pts, info = H.enumerate_points(mw, B)
        self.assertLess(abs(len(pts) - 2000), 250)
        rng = random.Random(1)
        for i in rng.sample(range(len(pts)), 20):     # v^T H v agrees with PARI's ellheight
            P = mw.point_of(pts.v[i], pts.t[i])
            self.assertAlmostEqual(mw.height(P), pts.h[i], delta=1e-6 * max(1, pts.h[i]))
            self.assertEqual(mw.x_of(P), pts.x(i))

    def test_certified_json_strict(self):
        res = run_quiet(Q("243/560", "1147/5040", "7820/567"), height=16.0)
        rec = res.as_json()
        s = json.dumps(rec, allow_nan=False)
        rec2 = json.loads(s)
        self.assertEqual(rec2["coverage_radius"], 16.0)
        self.assertEqual(rec2["counts"], {"K3": 2, "K4_minus_edge": 1, "K4": 0, "quintuple_multi": 0})
        self.assertIn("(A4)", " ".join(rec2["assumptions"]))


# ============================================================================ --strict  (F7)
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestStrict(unittest.TestCase):
    K4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]

    def graphs(self, zs_edges=(), zs_points=(), extra=()):
        edges = [(i, j, (i, j) in zs_edges) for i, j in self.K4 + list(extra)]
        return (H.hub_graphs(6, edges, zs_points, strict=False),
                H.hub_graphs(6, edges, zs_points, strict=True))

    def test_zero_square_edge_k4_is_a_septuple_in_strict_mode(self):
        # the review's case: a K4 whose one zero-square edge --strict removes used to become a
        # K4-e (REJECT expected, ACCEPT_ZERO_SQUARE found: silently not stored)
        d, s = self.graphs(zs_edges={(2, 3)})
        self.assertEqual(d["k4"], [(0, 1, 2, 3)])
        self.assertEqual(s["k4"], [(0, 1, 2, 3)])
        self.assertEqual(s["k4_minus_edge"], [])
        self.assertEqual(s["strict"]["K4_minus_edge_that_are_zero_square_K4"], 1)
        self.assertEqual(s["strict"]["K4_strict_graph"], 0)
        # sextuples with the zero-square edge are not strict sextuples
        self.assertEqual(sorted(s["triangles"]), [(0, 1, 2), (0, 1, 3)])

    def test_zero_square_point_and_two_zero_square_edges(self):
        d, s = self.graphs(zs_points={3})              # t * x_3 = -1 for some t in T
        self.assertEqual(s["k4"], [(0, 1, 2, 3)])
        self.assertEqual(s["triangles"], [(0, 1, 2)])
        self.assertEqual(s["k4_minus_edge"], [])
        d, s = self.graphs(zs_edges={(0, 1), (2, 3)})  # K4 minus a matching of zero squares
        self.assertEqual(s["k4"], [(0, 1, 2, 3)])
        self.assertEqual(s["k4_minus_edge"], [])

    def test_genuine_almost_septuple_kept(self):
        edges = [(i, j, False) for i, j in self.K4 if (i, j) != (2, 3)]
        for strict in (False, True):
            g = H.hub_graphs(4, edges, (), strict=strict)
            self.assertEqual(g["k4_minus_edge"], [{"spine": (0, 1), "missing": (2, 3)}])
            self.assertEqual(g["k4"], [])

    def test_zero_square_septuple_expectation(self):
        # the smallest analogue: a literal Diophantine triple whose last pair is a zero square;
        # both verifiers accept it (ACCEPT_ZERO_SQUARE), which meets the K4 expectation "accept"
        from src.p02 import corpus as C
        S = Q("3/2", "2", "-1/2")
        sa, sb = C.verify_py(S), C.verify_c_batch([S])[0]
        for s in (sa, sb):
            self.assertEqual(s["verdict"], "ACCEPT_ZERO_SQUARE")
            self.assertTrue(C.meets(s, H._expect_accept(3)))
            self.assertFalse(C.meets(s, H._expect_reject(3, [[2, 3]])))

    def test_strict_mode_keeps_zero_square_points(self):
        T = K.family_triple(Fr(3, 2))                  # 3S = (-1/a, 0): x = -1/a is a coset point
        rd = run_quiet(T, height=40.0)
        rs = run_quiet(T, height=40.0, strict=True)
        self.assertEqual(xset(rd), xset(rs))
        self.assertEqual(len({x for x in xset(rs) if any(x * t == -1 for t in T)}), 1)
        self.assertEqual(rs.enum["zero_square_points"], 1)
        rec = rs.as_json()
        self.assertEqual(rec["strict_search"]["zero_square_points"], 1)
        self.assertEqual(rec["counts"], rd.as_json()["counts"])
        self.assertTrue(rs.certified)
        self.assertIn("--strict", rs.coverage_statement())


# ============================================================================ driver
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestDriver(unittest.TestCase):
    HUBS = [Q("243/560", "1147/5040", "7820/567"), Q("243/560", "1100/63", "95/112"),
            Q("11825/2016", "51200/693", "9163/92160")]

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="p02hubtest_"))
        self.hubfile = self.tmp / "hubs.jsonl"
        with open(self.hubfile, "w") as fh:
            fh.write(json.dumps({"type": "hub_list_meta"}) + "\n")
            for T in self.HUBS:
                fh.write(json.dumps({"hub": [str(x) for x in T], "hub_id": H.hub_id(T)}) + "\n")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def params(self, **kw):
        p = {"points": None, "height": 16.0, "height_cap": None, "hub_seconds": 300.0, "threads": 1,
             "strict": False, "nprimes": 48, "saturation_bound": 1000, "max_effort": 3,
             "isogeny_search": True, "corpus_append": False}
        p.update(kw)
        return p

    def test_checkpoint_and_resume(self):
        d = H.Driver("t1", root=self.tmp)
        d.create(self.hubfile, self.params())
        self.assertEqual(d.run(max_hubs=1, install_signals=False), 0)
        st = json.loads((d.dir / "state.json").read_text())
        done = [k for k, v in st["status"].items() if v["status"] == "done"]
        self.assertEqual(len(done), 1)
        first = d.hubs_dir / ("%s.json" % done[0])
        mtime = first.stat().st_mtime_ns
        # a new Driver object = a restarted process
        d2 = H.Driver("t1", root=self.tmp)
        with self.assertRaises(FileExistsError):
            d2.create(self.hubfile, self.params())
        d2.load()
        self.assertEqual(d2.run(install_signals=False), 0)
        st = d2.status()
        self.assertEqual(st["by_status"], {"done": 3})
        self.assertEqual(st["pending"], 0)
        self.assertEqual(first.stat().st_mtime_ns, mtime)          # not redone
        for T in self.HUBS:
            rec = json.loads((d2.hubs_dir / ("%s.json" % H.hub_id(T))).read_text())
            self.assertTrue(rec["certified"])
            self.assertEqual(rec["coverage_radius"], 16.0)
            self.assertEqual(rec["corpus"].get("disabled"), True)
        # seed-1 hubs {a1,a2,a4} and {a1,a3,a5}: one K4-e each; DKP hub: DKP a and b
        self.assertEqual(st["objects"]["K4_minus_edge"], 4)
        self.assertEqual(st["objects"]["K4"], 0)
        # a done hub whose file disappeared is redone on resume
        os.unlink(first)
        d3 = H.Driver("t1", root=self.tmp)
        d3.load()
        d3.run(install_signals=False)
        self.assertTrue(first.exists())
        self.assertEqual(len(json.loads((d3.dir / "state.json").read_text())["sessions"]), 3)

    def test_lock_one_driver_per_run(self):
        import fcntl
        d = H.Driver("t3", root=self.tmp)
        d.create(self.hubfile, self.params())
        fh = open(d.dir / "lock", "w")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)      # another process holds the run
        try:
            with self.assertRaises(RuntimeError):
                d.run(install_signals=False)
        finally:
            fh.close()
        self.assertEqual(d.run(max_hubs=1, install_signals=False), 0)

    def test_timeout_and_retry(self):
        d = H.Driver("t2", root=self.tmp)
        d.create(self.hubfile, self.params(hub_seconds=0.05))
        d.run(max_hubs=1, install_signals=False)
        st = d.status()
        self.assertEqual(st["by_status"], {"timeout": 1})
        # a timed-out hub is skipped on resume unless --retry-failed
        d.state["params"]["hub_seconds"] = 300.0
        d.run(install_signals=False)
        self.assertEqual(d.status()["by_status"], {"timeout": 1, "done": 2})
        d.run(retry_failed=True, install_signals=False)
        self.assertEqual(d.status()["by_status"], {"done": 3})

    # ---------------------------------------------------------------- F2: kill -9 of the driver
    DRIVER_CODE = r'''
import sys
sys.path.insert(0, %(repo)r)
from pathlib import Path
from src.p02 import hub as H
if %(no_pdeathsig)r:
    H.die_with_parent_preexec = lambda: None     # as on a platform without parent-death signals
d = H.Driver(%(run)r, root=Path(%(root)r))
d.load()
d.run(install_signals=True)
'''

    def start_driver(self, run, no_pdeathsig=False):
        code = self.DRIVER_CODE % {"repo": str(REPO), "run": run, "root": str(self.tmp),
                                   "no_pdeathsig": no_pdeathsig}
        return subprocess.Popen([sys.executable, "-c", code], cwd=str(REPO),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def wait_running(self, d, timeout=180):
        t_end = time.time() + timeout
        while time.time() < t_end:
            try:
                run = json.loads(d.state_path.read_text()).get("running")
            except (OSError, ValueError):
                run = None
            if run:
                return run
            time.sleep(0.05)
        self.fail("the driver started no hub process")

    @staticmethod
    def cleanup(drv, pid):
        """Kill what this test started (the driver subprocess, and its hub process group)."""
        if drv.poll() is None:
            drv.kill()
            drv.wait()
        if pid is not None and hub_process_alive(pid):
            try:
                os.killpg(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    @unittest.skipUnless(sys.platform.startswith("linux"), "prctl(PR_SET_PDEATHSIG) is Linux-only")
    def test_kill9_driver_kills_its_hub_process(self):
        d = H.Driver("k9", root=self.tmp)
        d.create(self.hubfile, self.params(height=None, points=8000))
        drv, pid = self.start_driver("k9"), None
        try:
            run = self.wait_running(d)
            pid = run["pid"]
            time.sleep(0.3)
            self.assertTrue(hub_process_alive(pid))
            os.kill(drv.pid, signal.SIGKILL)                 # kill -9 of the driver only
            drv.wait()
            t_end = time.time() + 20
            while not process_gone(pid) and time.time() < t_end:
                time.sleep(0.02)
            self.assertTrue(process_gone(pid), "the hub process outlived its driver")
            # the leader is a zombie once its own thread has exited; the lock goes with the
            # last thread (OpenBLAS workers), a few ms later
            with open(d.hubs_dir / ("%s.lock" % run["hub_id"]), "a") as fh:
                t_end = time.time() + 10
                while True:
                    try:
                        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except OSError:
                        self.assertLess(time.time(), t_end, "the hub lock outlived the hub process")
                        time.sleep(0.02)
            # killed, not finished: a hub process that ran on would have written its record
            self.assertFalse((d.hubs_dir / ("%s.json" % run["hub_id"])).exists())
        finally:
            self.cleanup(drv, pid)
        # the resumed driver repeats the interrupted hub, alone: the hub lock is free at once
        d2 = H.Driver("k9", root=self.tmp)
        d2.load()
        self.assertEqual(d2.run(max_hubs=1, install_signals=False), 0)
        self.assertEqual(d2.status()["by_status"], {"done": 1})
        log = (d2.dir / "driver.log").read_text()
        self.assertIn("previous session ended while hub %s was running" % run["hub_id"], log)
        self.assertNotIn("locked by another process", log)
        self.assertNotIn("running", json.loads(d2.state_path.read_text()))

    @unittest.skipUnless(sys.platform.startswith("linux"), "uses /proc")
    def test_orphaned_hub_process_keeps_the_hub_lock(self):
        """Without parent-death signals the hub process outlives a kill -9 of its driver; it
        still holds the per-hub lock (inherited), so the resumed driver waits for it instead
        of running the same hub next to it (the review's reproduction: two processes)."""
        d = H.Driver("orph", root=self.tmp)
        d.create(self.hubfile, self.params(height=None, points=8000))
        drv, pid = self.start_driver("orph", no_pdeathsig=True), None
        try:
            run = self.wait_running(d)
            pid, hid = run["pid"], run["hub_id"]
            time.sleep(0.3)
            os.kill(drv.pid, signal.SIGKILL)
            drv.wait()
            time.sleep(0.2)
            self.assertTrue(hub_process_alive(pid))          # an orphan
            with open(d.hubs_dir / ("%s.lock" % hid), "a") as fh:
                with self.assertRaises(OSError):
                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            d2 = H.Driver("orph", root=self.tmp)
            d2.load()
            self.assertEqual(d2.run(max_hubs=1, install_signals=False), 0)
            self.assertFalse(hub_process_alive(pid))
        finally:
            self.cleanup(drv, pid)
        log = (d2.dir / "driver.log").read_text()
        i_wait = log.index("hub %s: locked by another process" % hid)
        i_free = log.index("hub %s: lock free after" % hid)
        i_start = log.rindex("hub %s ['" % hid)             # the resumed driver's start line
        self.assertLess(i_wait, i_free)
        self.assertLess(i_free, i_start)
        self.assertEqual(d2.status()["by_status"], {"done": 1})

    def test_hub_lock_held_stops_driver(self):
        d = H.Driver("busy", root=self.tmp)
        d.create(self.hubfile, self.params(hub_seconds=2.0))
        hid = H.hub_id(self.HUBS[0])
        d.hubs_dir.mkdir(parents=True, exist_ok=True)
        with open(d.hubs_dir / ("%s.lock" % hid), "a") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)                   # another process holds the hub
            t0 = time.time()
            rc = d.run(install_signals=False)
            self.assertGreaterEqual(time.time() - t0, 1.5)
        self.assertEqual(rc, H.EXIT_ERROR)
        self.assertEqual(d.state["status"], {})              # the hub stays pending
        self.assertFalse((d.dir / "hub_logs" / ("%s.log" % hid)).exists())
        self.assertIn("still held by another process", (d.dir / "driver.log").read_text())

    def test_cli_one_json_and_graph(self):
        out = self.tmp / "one.json"
        p = subprocess.run([sys.executable, "-m", "src.p02.hub", "one", "-243/560", "-1147/5040", "-7820/567",
                            "--height", "40", "--json", str(out), "--save-graph", "--no-corpus", "--quiet"],
                           cwd=str(REPO), capture_output=True, text=True, timeout=300)
        self.assertEqual(p.returncode, 0, p.stderr[-2000:])
        rec = json.loads(out.read_text())
        self.assertEqual(rec["hub"], ["-243/560", "-1147/5040", "-7820/567"])
        self.assertTrue(rec["certified"])
        self.assertEqual(rec["counts"]["K4_minus_edge"], 1)
        import gzip
        g = json.loads(gzip.decompress((self.tmp / rec["graph_file"]).read_bytes()))
        self.assertEqual(len(g["points"]), rec["n_points"])
        self.assertEqual(len(g["edges"]), rec["edges"]["n"])
        self.assertEqual(sum(1 for e in g["edges"] if not e[3]), rec["edges"]["other"])

    def test_cli_status_and_select(self):
        p = subprocess.run([sys.executable, "-m", "src.p02.hub", "status", "--run-id", "nope"],
                           cwd=str(REPO), capture_output=True, text=True, timeout=120)
        self.assertEqual(p.returncode, 3)
        # usage errors are decided on the input alone (not a Diophantine triple; negative height)
        for args in (["1", "2", "3", "--height", "5"], ["243/560", "1147/5040", "7820/567", "--height", "-1"]):
            p = subprocess.run([sys.executable, "-m", "src.p02.hub", "one", *args, "--no-corpus", "--quiet"],
                               cwd=str(REPO), capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 3, p.stderr[-500:])
            self.assertIn("usage error", p.stderr)
        out = self.tmp / "sel.jsonl"
        rows = H.select_hubs(out, sources=("almost",), compute_budget=15, log=lambda s: None)
        self.assertGreater(len(rows), 100)
        lst = H.read_hub_list(out)
        self.assertEqual(len(lst), len(rows))
        # every listed hub is a Diophantine triple; certified ranks in the window come first
        inwin = [r["rank_window"] for r in lst]
        self.assertEqual(inwin, sorted(inwin, reverse=True))
        for r in lst[:20]:
            self.assertTrue(is_dioph(C_fracs(r["hub"])))
        seed1_hub = H.hub_key(Q("243/560", "1147/5040", "7820/567"))
        self.assertIn(seed1_hub, {r["key"] for r in lst})


# ============================================================================ corpus append
@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestCorpusAppend(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="p02hubcorpus_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_append_dedupe_provenance(self):
        T = Q("243/560", "1147/5040", "7820/567")
        res = run_quiet(T, height=16.0)
        # against an empty corpus every object is "not in corpus"
        H.novelty_annotate(res, root=self.tmp)
        self.assertTrue(all(not o["in_corpus"] for v in res.objects.values() for o in v))
        out = H.append_to_corpus(res, "test-run", "unit", root=self.tmp)
        self.assertEqual(out["appended"], 3)                    # 2 sextuples + 1 almost-septuple
        self.assertEqual(out["anomalies"], 0)
        recs = [json.loads(l) for l in (self.tmp / "corpus" / "sextuples.jsonl").read_text().splitlines()]
        self.assertEqual(len(recs), 2)
        for r in recs:
            self.assertEqual(r["provenance"]["source"], "hub")
            self.assertEqual(r["provenance"]["shape"], "K3")
            self.assertTrue(r["verification"]["ok"])
            self.assertFalse(r["novel"])                        # both are in known.py
        alm = [json.loads(l) for l in (self.tmp / "corpus" / "almost_septuples.jsonl").read_text().splitlines()]
        self.assertEqual(len(alm), 1)
        self.assertEqual(alm[0]["known_as"], "Gibbs 2016 almost-septuple (seed 1)")
        # second hub run: everything is already stored
        res2 = run_quiet(T, height=16.0)
        H.novelty_annotate(res2, root=self.tmp)
        self.assertTrue(all(o["in_corpus"] for k in ("sextuples", "almost_septuples")
                            for o in res2.objects[k]))
        out2 = H.append_to_corpus(res2, "test-run-2", "unit", root=self.tmp)
        self.assertEqual(out2["appended"], 0)
        self.assertIsNone(out2["corpus_run_id"])                # no Corpus was even created

    def test_fake_k4_rejected_is_not_a_septuple(self):
        T = Q("243/560", "1147/5040", "7820/567")
        res = run_quiet(T, height=16.0, verify=False)
        xs = [res.pts.x(i) for i in range(4)]
        elems = list(T) + xs
        fake = {"elements": [str(e) for e in elems], "key": "fake", "vertices": [], "zero_square": False,
                "_certs": [(elems, H._expect_accept(7))]}
        res.objects["septuples"].append(fake)
        H.verify_objects(res.objects["septuples"])
        self.assertFalse(fake["verification"]["ok"])
        self.assertFalse(H.septuple_found(res))
        out = H.append_to_corpus(res, "test-run-3", "unit", root=self.tmp)
        self.assertEqual(len(out["septuple_candidates"]), 1)
        self.assertFalse(out["septuple_candidates"][0]["accepted_by_both"])
        files = os.listdir(self.tmp / "candidates")
        self.assertTrue(any(f.startswith("FLAGGED_REJECTED_") for f in files))
        self.assertFalse(any(f.startswith("SEPTUPLE_CANDIDATE_") for f in files))

    SEED1_HUB = Q("243/560", "1147/5040", "7820/567")       # at B = 16: 2 sextuples + 1 almost-septuple

    def objs(self, rec):
        return [o for k in ("sextuples", "almost_septuples") for o in rec["objects"][k]]

    def test_process_hub_uses_its_corpus_root(self):
        """F5: novelty and appends against the same root (they used to read the default root,
        where these objects exist, and so appended nothing to the root given)."""
        res, rec = H.process_hub(self.SEED1_HUB, out_json=self.tmp / "one.json", corpus_root=self.tmp,
                                 log=lambda s: None, height=16.0)
        self.assertEqual(len(self.objs(rec)), 3)
        self.assertTrue(all(o["in_corpus"] is False for o in self.objs(rec)))
        self.assertEqual(rec["corpus"]["appended"], 3)
        self.assertEqual(rec["corpus"]["written"], 3)
        self.assertEqual(rec["novelty"]["corpus_root"], str(self.tmp))
        n = [len((self.tmp / "corpus" / f).read_text().splitlines())
             for f in ("sextuples.jsonl", "almost_septuples.jsonl")]
        self.assertEqual(n, [2, 1])

    def test_restart_after_corpus_append_counts_objects_as_new(self):
        """F6: an attempt killed after its corpus append and before its per-hub JSON; the
        repeated attempt (same run id) must still report the objects as new and appended."""
        T = self.SEED1_HUB
        run_id = "tier01:%s" % H.hub_id(T)
        r1 = run_quiet(T, height=16.0, corpus_root=self.tmp, own_run_id=run_id)
        o1 = H.append_to_corpus(r1, run_id, "tier01", root=self.tmp)
        self.assertEqual(o1["written"], 3)                   # ... then killed: no per-hub JSON
        res, rec = H.process_hub(T, run_id=run_id, search_id="tier01", corpus_root=self.tmp,
                                 log=lambda s: None, height=16.0)
        self.assertTrue(all(o["in_corpus"] is False and o["appended_earlier_attempt"] for o in self.objs(rec)))
        self.assertEqual((rec["corpus"]["appended"], rec["corpus"]["written"],
                          rec["corpus"]["appended_earlier_attempt"]), (3, 0, 3))
        recs = [json.loads(l) for f in ("sextuples.jsonl", "almost_septuples.jsonl")
                for l in (self.tmp / "corpus" / f).read_text().splitlines()]
        self.assertEqual(len(recs), 3)                       # stored once
        self.assertTrue(all(r["provenance"]["run_id"] == run_id for r in recs))
        # another hub run finds them in the corpus
        res3, rec3 = H.process_hub(T, run_id="other:%s" % H.hub_id(T), corpus_root=self.tmp,
                                   log=lambda s: None, height=16.0)
        self.assertTrue(all(o["in_corpus"] is True for o in self.objs(rec3)))
        self.assertEqual(rec3["corpus"]["appended"], 0)

    def test_no_corpus_still_saves_septuple_candidates(self):
        """F8: a K4 is saved to <root>/candidates/ with both verifiers' output under --no-corpus
        too (fault injection: a fake K4; the verifiers reject it, so FLAGGED_REJECTED_)."""
        real = H.run_hub

        def with_fake_k4(*a, **kw):
            res = real(*a, **kw)
            elems = list(res.T) + [res.pts.x(i) for i in range(4)]
            res.objects["septuples"].append({"elements": [str(e) for e in elems], "key": "fake",
                                             "vertices": [], "zero_square": False,
                                             "_certs": [(elems, H._expect_accept(7))]})
            H.verify_objects(res.objects["septuples"])
            return res
        H.run_hub = with_fake_k4
        try:
            res, rec = H.process_hub(self.SEED1_HUB, corpus_append=False, corpus_root=self.tmp,
                                     log=lambda s: None, height=16.0)
        finally:
            H.run_hub = real
        self.assertTrue(rec["corpus"]["disabled"])
        cands = rec["corpus"]["septuple_candidates"]
        self.assertEqual(len(cands), 1)
        self.assertFalse(cands[0]["accepted_by_both"])
        files = os.listdir(self.tmp / "candidates")
        self.assertTrue(any(f.startswith("FLAGGED_REJECTED_") for f in files))
        self.assertFalse((self.tmp / "corpus" / "sextuples.jsonl").exists())   # no corpus append


# ============================================================================ analyze_runs.py  (F3, F11)
def _load_analyze():
    import importlib.util as ilu
    spec = ilu.spec_from_file_location("p02_hub_analyze_runs", str(REPO / "results" / "P02" / "hub" / "analyze_runs.py"))
    mod = ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@unittest.skipUnless(HAVE_PARI, "needs cypari2, gmpy2, numpy")
class TestAnalyzeRuns(unittest.TestCase):
    W = ["2/3", "5/7", "11/13", "17/19", "23/29"]           # a made-up quintuple (records only)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="p02hubanalyze_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def record(hub, other, truncated=False):
        pj = lambda x: {"x": x, "height": 1.0}                # noqa: E731
        return {"hub_id": H.hub_id(C_fracs(hub)), "hub": hub, "certified": True, "rank": 4, "n_points": 10,
                "coverage_radius": 16.0, "sieve": {"pairs_total": 45, "survivors": 5},
                "edges": {"n": 5, "R_edges": 5 - len(other), "other": len(other) + (7 if truncated else 0),
                          "zero_square": 0, "other_list_truncated": truncated,
                          "other_list": [{"i": 0, "j": 1, "zero_square": False, "u": pj(u), "v": pj(v)}
                                         for u, v in other]},
                "counts": {"K3": 0, "K4_minus_edge": 0, "K4": 0, "quintuple_multi": 0},
                "checks": {"R_pairs": {"predicted": 3, "confirmed": 3},
                           "random_sample": {"pairs": 10, "true": 0, "dropped_by_sieve": 0}},
                "timing": {"total_seconds": 1.0}, "degree_histogram": {"0": 5, "1": 5},
                "objects": {"sextuples": [], "almost_septuples": [], "septuples": [], "quintuples_multi": []}}

    def test_edges_vs_distinct_quintuples_and_truncation(self):
        w = self.W
        d = self.tmp / "hub" / "runs" / "r"
        (d / "hubs").mkdir(parents=True)
        (d / "state.json").write_text(json.dumps({"status": {}, "params": {}}))
        # one quintuple W seen from two of its sub-triples (2 edges, 1 quintuple); the second
        # record lists only part of its non-R edges
        for rec in (self.record(w[:3], [(w[3], w[4])]), self.record([w[0], w[1], w[3]], [(w[2], w[4])], True)):
            (d / "hubs" / ("%s.json" % rec["hub_id"])).write_text(json.dumps(rec))
        # a corpus quadruple graph that holds W as Q4 + [x]
        croot = self.tmp / "corpus_root"
        (croot / "corpus").mkdir(parents=True)
        (croot / "corpus" / "quadruple_graphs.jsonl").write_text(json.dumps(
            {"type": "quadruple_graph", "key": "k", "quadruple": w[:4], "extensions": [w[4]],
             "verification": {"ok": True}}) + "\n")
        mod = _load_analyze()
        logs = []
        out = mod.analyze(self.tmp / "hub", ["r"], corpus_root=croot, log=logs.append)
        r = out["runs"]["r"]
        self.assertEqual((r["other_edges"], r["other_edges_distinct_quintuples"]), (2, 1))
        self.assertEqual(r["other_edges_isolated_distinct_quintuples"], 1)
        self.assertFalse(r["other_edges_analysis_complete"])
        self.assertEqual(len(r["other_list_truncated_hubs"]), 1)
        a = out["all_runs"]
        self.assertEqual(a["other_edges_isolated"], {"edges": 2, "distinct_quintuples": 1})
        self.assertEqual(a["isolated_in_a_corpus_store"], {"edges": 2, "distinct_quintuples": 1})
        self.assertEqual(a["isolated_distinct_quintuples_by_store"], {"quadruple_graphs": 1})
        self.assertEqual(a["isolated_stored_nowhere_else"], {"edges": 0, "distinct_quintuples": 0})
        self.assertFalse(a["other_edges_analysis_complete"])
        self.assertTrue(any(l.startswith("WARNING") for l in logs))
        # without the corpus record the quintuple is stored nowhere else
        out = mod.analyze(self.tmp / "hub", ["r"], corpus_root=self.tmp / "empty", log=lambda s: None)
        self.assertEqual(out["all_runs"]["isolated_stored_nowhere_else"], {"edges": 2, "distinct_quintuples": 1})
        self.assertEqual(out["all_runs"]["isolated_stored_nowhere_else_keys"],
                         [H.hub_key(C_fracs(w))])


if __name__ == "__main__":
    unittest.main()
