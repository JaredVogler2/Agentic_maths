#!/usr/bin/env python3
"""Quick tests for the P01 BPSW verifiers.  Run:  python3 test_bpsw.py [--long]
(no pytest needed; about 10 s default, about 1 min with --long).

Reference data:
  * A001262 (strong base-2 pseudoprimes), first 16 terms; the first 5 are in
    research/P01_BAILLIE_PSW/README.md.  Counts below 10^5, 10^6, 10^7 are 16, 46,
    162 (Pomerance-Selfridge-Wagstaff 1980 table; recalled, then reproduced by
    bpsw_c scan).
  * A217255 (strong Lucas pseudoprimes, Selfridge Method A), first 10 terms: the
    first 6 are in the dossier, and terms 7-10 were confirmed by a web-search
    snippet (2026-09-24).
"""
import json
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpsw_a as A  # noqa: E402
import bpsw_b as B  # noqa: E402
import verify_certificate as VC  # noqa: E402

A001262 = [2047, 3277, 4033, 4681, 8321, 15841, 29341, 42799, 49141, 52633,
           65281, 74665, 80581, 85489, 88357, 90751]
A217255 = [5459, 5777, 10877, 16109, 18971, 22499, 24569, 25199, 40309, 58519]


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


def test_jacobi():
    import gmpy2
    rng = random.Random(1)
    for _ in range(3000):
        n = rng.randrange(1, 10 ** 30) | 1
        a = rng.randrange(-10 ** 6, 10 ** 30)
        ja, jb = A.jacobi(a, n), B.jacobi_binary(a, n)
        assert ja == jb == int(gmpy2.jacobi(a, n)), (a, n, ja, jb)


def test_lucas_sequences_against_recurrence():
    rng = random.Random(2)
    for D in (5, -7, 13, -11, 17, -15, 21):
        P, Q = 1, (1 - D) // 4
        U, V = [0, 1], [2, P]
        for k in range(2, 200):
            U.append(P * U[-1] - Q * U[-2])
            V.append(P * V[-1] - Q * V[-2])
        for _ in range(60):
            n = rng.randrange(3, 10 ** 12) | 1
            k = rng.randrange(0, 200)
            ua, va, qa = A.lucas_uv(k, P, Q % n, D % n, n) if n > 2 else (0, 0, 0)
            ub, vb = B.lucas_U_V(k, P, Q, n)
            assert (ua, va) == (U[k] % n, V[k] % n) == (ub, vb), (D, n, k)
            assert qa == pow(Q, k, n)


def test_known_strong_base2_pseudoprimes():
    for n in A001262:
        assert A.is_strong_prp_base2(n) and B.strong_base2(n), n
        assert not A.is_strong_lucas_selfridge(n) and not B.strong_lucas(n), n
        assert not A.is_bpsw_prp(n) and not B.bpsw(n), n


def test_known_strong_lucas_pseudoprimes():
    for n in A217255:
        assert A.is_strong_lucas_selfridge(n) and B.strong_lucas(n), n
        assert not A.is_strong_prp_base2(n) and not B.strong_base2(n), n
        assert not A.is_bpsw_prp(n) and not B.bpsw(n), n


def test_exhaustive_lists(limit):
    """Recompute both pseudoprime lists from scratch below `limit` in A and B
    and in the gmpy2 library; they must agree and start with the OEIS terms."""
    import gmpy2
    pr = set(primes_upto(limit))
    la_s, la_l, lb_s, lb_l, lg_s, lg_l = [], [], [], [], [], []
    for n in range(9, limit, 2):
        if n in pr:
            continue
        if A.is_strong_prp_base2(n): la_s.append(n)
        if A.is_strong_lucas_selfridge(n): la_l.append(n)
        if B.strong_base2(n): lb_s.append(n)
        if B.strong_lucas(n): lb_l.append(n)
        if gmpy2.is_strong_prp(n, 2): lg_s.append(n)
        if gmpy2.is_strong_selfridge_prp(n): lg_l.append(n)
    assert la_s == lb_s == lg_s, "spsp(2) lists disagree"
    assert la_l == lb_l == lg_l, "strong Lucas lists disagree"
    assert la_s[:len(A001262)] == [x for x in A001262 if x < limit]
    assert la_l[:len(A217255)] == [x for x in A217255 if x < limit]
    assert not set(la_s) & set(la_l), "a composite passed both tests!"
    return len(la_s), len(la_l)


def test_primes_pass():
    for p in primes_upto(20000):
        assert A.is_bpsw_prp(p) and B.bpsw(p), p
    big = [2 ** 61 - 1, 2 ** 89 - 1, 2 ** 127 - 1, 2 ** 521 - 1, 2 ** 255 - 19,
           10 ** 9 + 7, 2 ** 63 - 25]
    for p in big:
        assert A.is_bpsw_prp(p) and B.bpsw(p), p


def test_composite_edge_cases():
    # perfect squares, including the spsp(2) squares of the Wieferich primes
    for n in (9, 25, 49, 1093 ** 2, 3511 ** 2, (2 ** 61 - 1) ** 2, 10007 ** 2):
        assert A.selfridge_params(n) is None and B.selfridge_D(n) is None, n
        assert not A.is_bpsw_prp(n) and not B.bpsw(n), n
    assert A.is_strong_prp_base2(1093 ** 2) and B.strong_base2(3511 ** 2)
    # Carmichael numbers and strong pseudoprimes to many bases
    for n in (561, 1105, 1729, 2465, 2821, 6601, 8911, 3215031751,
              3825123056546413051, 318665857834031151167461):
        assert not A.is_bpsw_prp(n) and not B.bpsw(n), n
    # random semiprimes of large primes
    import gmpy2
    rng = random.Random(3)
    for _ in range(40):
        p = int(gmpy2.next_prime(rng.getrandbits(80)))
        q = int(gmpy2.next_prime(rng.getrandbits(90)))
        assert not A.is_bpsw_prp(p * q) and not B.bpsw(p * q)


def test_random_agreement_with_gmpy2():
    import gmpy2
    rng = random.Random(4)
    for _ in range(400):
        n = rng.getrandbits(rng.choice([20, 64, 130, 300])) | 1
        if n < 64:
            continue
        a = A.is_bpsw_prp(n)
        assert a == B.bpsw(n) == bool(gmpy2.is_bpsw_prp(n)), n


def test_c_implementation():
    exe = os.path.join(tempfile.gettempdir(), "p01_bpsw_c_test")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(HERE, "bpsw_c.c"), "-lm"], check=True)
    nums = A001262 + A217255 + [1000000007, 2 ** 61 - 1, 2 ** 63 - 25, 1093 ** 2, 3215031751,
                                3825123056546413051]
    out = subprocess.run([exe, "test"] + [str(x) for x in nums], capture_output=True, text=True, check=True).stdout
    for line in out.strip().splitlines():
        n, s, l, b = line.split()
        n = int(n)
        assert (s, l) == (str(int(A.is_strong_prp_base2(n))), str(int(A.is_strong_lucas_selfridge(n)))), line
    lst = subprocess.run([exe, "scan", "100000"], capture_output=True, text=True, check=True).stdout.split("\n")
    S = [int(x.split()[1]) for x in lst if x.startswith("S ")]
    L = [int(x.split()[1]) for x in lst if x.startswith("L ")]
    assert S == A001262 and L[:10] == A217255 and not any(x.startswith("B ") for x in lst)


def test_certificate_logic():
    good_fmt = {"problem": "P01", "n": "5459", "factor1": "53", "factor2": "103"}
    r = VC.check(good_fmt)
    assert r["verdict"] == "REJECT" and "fails strong probable-prime test to base 2" in r["reasons"]
    r = VC.check({"n": "2047", "factor1": "23", "factor2": "89"})
    assert r["verdict"] == "REJECT" and r["reasons"] == ["fails strong Lucas test (Selfridge Method A)"]
    # mutations
    for bad in ({"n": "5459", "factor1": "1", "factor2": "5459"},
                {"n": "5459", "factor1": "53", "factor2": "104"},
                {"n": "5460", "factor1": "52", "factor2": "105"}):
        assert VC.check(bad)["verdict"] == "REJECT", bad
    for bad in ({"n": 5459, "factor1": "53", "factor2": "103"},
                {"n": "05459", "factor1": "53", "factor2": "103"},
                {"n": "-5459", "factor1": "-53", "factor2": "103"}):
        try:
            VC.check(bad)
            raise AssertionError("malformed certificate accepted")
        except ValueError:
            pass
    # accept-path logic (no real BPSW pseudoprime is known, so inject stubs)
    yes = lambda n: (True, True)  # noqa: E731
    assert VC.check(good_fmt, yes, yes)["verdict"] == "ACCEPT"
    assert VC.check(good_fmt, yes, lambda n: (True, False))["verdict"] == "ERROR"
    # CLI round trip
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(good_fmt, fh)
    rc = subprocess.run([sys.executable, os.path.join(HERE, "verify_certificate.py"), fh.name],
                        capture_output=True, text=True).returncode
    assert rc == 1


if __name__ == "__main__":
    long = "--long" in sys.argv
    test_jacobi()
    test_lucas_sequences_against_recurrence()
    test_known_strong_base2_pseudoprimes()
    test_known_strong_lucas_pseudoprimes()
    cs, cl = test_exhaustive_lists(10 ** 6 if long else 10 ** 5)
    print(f"exhaustive lists: spsp(2)={cs}, strong-Lucas(Selfridge A)={cl}, both=0")
    if long:
        assert (cs, cl) == (46, 58), (cs, cl)
    else:
        assert (cs, cl) == (16, 12), (cs, cl)
    test_primes_pass()
    test_composite_edge_cases()
    test_random_agreement_with_gmpy2()
    test_c_implementation()
    test_certificate_logic()
    print("ALL P01 TESTS PASSED")
