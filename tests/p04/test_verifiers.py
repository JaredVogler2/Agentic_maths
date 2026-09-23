#!/usr/bin/env python3
"""Cross-check the two P04 certificate verifiers.

    verifiers/p04_verify.py   (definition-only, Python)
    verifiers/p04_verify.c    (independent C99 re-implementation)

plus a third tiny reference check written inline here (`reference_accepts`).

Run (no pytest needed):

    python3 tests/p04/test_verifiers.py                 # full run (~1 min)
    python3 tests/p04/test_verifiers.py --quick         # fewer random cases
    python3 tests/p04/test_verifiers.py --seed 7 --mutants 40 --random 2000
    python3 tests/p04/test_verifiers.py --regenerate    # rebuild tests/p04/data/

It is also pytest-compatible (`pytest tests/p04/test_verifiers.py`), if pytest
is installed: every `test_*` function takes no arguments.

What is tested
  1. corpus: every file listed in tests/p04/data/manifest.json is run through
     both verifiers (as real subprocesses, for H = 1, 2, 3).  The C verifier
     must give exactly the expected category (ACCEPT / REJECT / MALFORMED ->
     exit 0 / 1 / 2); the Python verifier must ACCEPT (exit 0) exactly when the
     expected category is ACCEPT (it reports malformed input with a non-zero
     exit, possibly with a traceback).  SHA-256 of every file is pinned.
     Documented, intentional differences between the two verifiers are listed
     separately in the manifest ("known_differences") and asserted as such.
  2. mutation tests: every positive certificate is perturbed (residue shift,
     modulus change, drop / add / duplicate a class, swap moduli, change n) and
     re-represented (residue + k*m, shuffled order, reflection x -> n+1-x);
     all three checks must agree on every mutant, for H = 2 and H = 3.
  3. property tests: random class lists, and every H=2 cover enumerated by
     tests/p04/bruteforce_count.py for several n, with random H in 1..4.
"""

import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import random
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(HERE, "data")
MANIFEST = os.path.join(DATA, "manifest.json")
PY_VERIFIER = os.path.join(REPO, "verifiers", "p04_verify.py")
C_SOURCE = os.path.join(REPO, "verifiers", "p04_verify.c")
C_BINARY = os.path.join(REPO, "verifiers", "p04_verify")
SCRATCH = "/tmp/p04_verifier"

sys.path.insert(0, HERE)
import bruteforce_count  # noqa: E402  (independent enumerator, same directory)

INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1

CATEGORY_BY_EXIT = {0: "ACCEPT", 1: "REJECT", 2: "MALFORMED"}

# Q3 certificate (research/P04_SOLVED_NEIGHBOR_Q3.md): n = 344, moduli in
# decoding order; every modulus divisible by 4; every class has >= 2 hits.
Q3_N = 344
Q3_MODULI = [4, 8, 12, 340, 16, 24, 20, 176, 84, 288,
             208, 48, 200, 36, 228, 32, 120, 72, 156, 40,
             240, 80, 160, 168, 132, 248, 252, 76, 164, 92,
             100, 96, 108, 88, 136, 104, 112, 140, 128, 124,
             116, 144, 204, 196, 148, 192, 188, 152, 180, 184]

# The two H=2 examples quoted in the task statement.
N11_EXAMPLE = [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]
N17_EXAMPLE = [[3, 4], [4, 5], [6, 7], [8, 8], [1, 9], [2, 10], [5, 12]]


# --------------------------------------------------------------------------
# third, inline reference check (sets and a Counter; exact Python integers)
# --------------------------------------------------------------------------

def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def reference_accepts(cert, H):
    """True iff the parsed certificate satisfies the P04 definition with H."""
    if not isinstance(cert, dict):
        return False
    n = cert.get("n")
    classes = cert.get("classes")
    if not _is_int(n) or n < 1 or not isinstance(classes, list) or not classes:
        return False
    seen_moduli = set()
    multiplicity = {}
    for c in classes:
        if not isinstance(c, list) or len(c) != 2 or not all(_is_int(v) for v in c):
            return False
        a, m = c
        if m < 2 or m in seen_moduli:
            return False
        seen_moduli.add(m)
        first = a % m or m                      # least positive member
        members = range(first, n + 1, m)
        if len(members) < H:
            return False
        for x in members:
            multiplicity[x] = multiplicity.get(x, 0) + 1
    return all(multiplicity.get(x, 0) == 1 for x in range(1, n + 1))


def fits_int64(cert):
    try:
        vals = [cert["n"]] + [v for c in cert["classes"] for v in c]
        return all(_is_int(v) and INT64_MIN <= v <= INT64_MAX for v in vals)
    except (KeyError, TypeError):
        return False


# --------------------------------------------------------------------------
# running the verifiers
# --------------------------------------------------------------------------

def build_c(force=False):
    """Compile the C verifier if the binary is missing or older than the source."""
    if (not force and os.path.exists(C_BINARY)
            and os.path.getmtime(C_BINARY) >= os.path.getmtime(C_SOURCE)):
        return C_BINARY
    cmd = ["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", "-o", C_BINARY, C_SOURCE]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, "C build failed:\n" + res.stderr
    assert "warning" not in res.stderr, "C build produced warnings:\n" + res.stderr
    return C_BINARY


C_RUN = [C_BINARY]      # replaced by the sanitizer build with --asan


def build_c_asan():
    """Address/UB-sanitizer build in the scratch directory (for --asan)."""
    os.makedirs(SCRATCH, exist_ok=True)
    out = os.path.join(SCRATCH, "p04_verify_asan")
    cmd = ["gcc", "-O1", "-g", "-std=c99", "-Wall", "-Wextra", "-fsanitize=address,undefined",
           "-fno-sanitize-recover=all", "-o", out, C_SOURCE]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, "sanitizer build failed:\n" + res.stderr
    os.environ["ASAN_OPTIONS"] = "detect_leaks=0:exitcode=99"
    os.environ["UBSAN_OPTIONS"] = "halt_on_error=1:exitcode=98"
    return out


def run_c(path, H, stdin_bytes=None):
    """Returns (exit code, stdout). path may be '-' with stdin_bytes."""
    res = subprocess.run(C_RUN + ["--min-hits", str(H), path], input=stdin_bytes,
                         capture_output=True, timeout=120)
    return res.returncode, res.stdout.decode("utf-8", "replace")


def run_py_subprocess(path, H):
    res = subprocess.run([sys.executable, PY_VERIFIER, "--min-hits", str(H), path],
                         capture_output=True, timeout=600)
    return res.returncode, (res.stdout + res.stderr).decode("utf-8", "replace")


_PY_MODULE = None


def _py_module():
    global _PY_MODULE
    if _PY_MODULE is None:
        spec = importlib.util.spec_from_file_location("p04_verify_py_under_test", PY_VERIFIER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _PY_MODULE = mod
    return _PY_MODULE


def run_py_inprocess(path, H):
    """Calls the Python verifier's main(argv) in-process (fast path for the
    randomized tests).  Any exception counts as 'not accepted'."""
    mod = _py_module()
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = mod.main(["--min-hits", str(H), path])
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else 1
    except Exception as e:  # malformed input may raise
        return 1, "EXCEPTION %r" % (e,)
    return (rc if isinstance(rc, int) else 1), out.getvalue()


class Checker:
    """Runs all three checks on in-memory certificates."""

    def __init__(self, py_subprocess=False):
        os.makedirs(SCRATCH, exist_ok=True)
        self.tmpdir = tempfile.mkdtemp(prefix="tv_", dir=SCRATCH)
        self.path = os.path.join(self.tmpdir, "cert.json")
        self.py_subprocess = py_subprocess
        self.calls = 0

    def verdicts(self, cert, H):
        text = json.dumps(cert)
        with open(self.path, "w") as fh:
            fh.write(text)
        self.calls += 1
        c_rc, c_out = run_c(self.path, H)
        if self.py_subprocess:
            p_rc, p_out = run_py_subprocess(self.path, H)
        else:
            p_rc, p_out = run_py_inprocess(self.path, H)
        ref = reference_accepts(cert, H)
        return ref, c_rc, p_rc, c_out, p_out

    def check_agree(self, cert, H, label, failures):
        ref, c_rc, p_rc, c_out, p_out = self.verdicts(cert, H)
        c_acc = c_rc == 0
        p_acc = p_rc == 0
        ok = (c_acc == ref) and (p_acc == ref) and c_rc in (0, 1)
        if not ok:
            failures.append({"label": label, "H": H, "cert": cert, "reference": ref,
                             "c_exit": c_rc, "py_exit": p_rc,
                             "c_out": c_out[:400], "py_out": p_out[:400]})
        return ref


# --------------------------------------------------------------------------
# corpus generation (--regenerate)
# --------------------------------------------------------------------------

def decode_q3():
    """Decode the compact Q3 certificate: for each modulus in order, the least
    uncovered integer of [1,344] fixes the residue."""
    n = Q3_N
    covered = [False] * (n + 1)
    classes = []
    for m in Q3_MODULI:
        x = next(i for i in range(1, n + 1) if not covered[i])
        classes.append([x, m])
        for y in range((x - 1) % m + 1, n + 1, m):
            if covered[y]:
                raise AssertionError(f"Q3 decode overlap at {y} (m={m})")
            covered[y] = True
    assert all(covered[1:]), "Q3 decode leaves integers uncovered"
    assert all(m % 4 == 0 for m in Q3_MODULI) and len(set(Q3_MODULI)) == 50
    return {"n": n, "classes": classes}


def _classes_for(n, size_ok):
    """candidates[x] = [(m, mask, size)] for the class of x mod m, m = 2..n."""
    cands = [None] * (n + 1)
    for x in range(1, n + 1):
        lst = []
        for m in range(2, n + 1):
            mask, size = bruteforce_count.class_mask(n, x, m)
            if size_ok(size):
                lst.append((m, mask, size))
        cands[x] = lst
    return cands


def near_miss(n, H, kind, deadline):
    """Find a 'near-miss' family member for H.

    Returns (status, cover): status "FOUND" (cover is a list of [a, m]),
    "NONE" (exhaustive search, no such configuration), or "TIMEOUT".

    kind = 'short'     : exact cover, distinct moduli, all classes >= H hits
                         except exactly one class with exactly H-1 hits
    kind = 'dup'       : exact cover, all classes >= H hits, exactly one modulus
                         used twice (the only violation)
    kind = 'uncovered' : disjoint classes, distinct moduli, all >= H hits,
                         covering [1,n] except exactly one integer
    kind = 'double'    : distinct moduli, all >= H hits, every integer covered,
                         exactly one integer covered twice
    """
    full = (1 << (n + 1)) - 2
    cands = _classes_for(n, lambda s: s >= H - 1 if kind == "short" else s >= H)

    class Timeout(Exception):
        pass

    counter = [0]

    def rec(covered, used, budget_short, budget_dup, chosen):
        counter[0] += 1
        if (counter[0] & 0x3FFF) == 0 and time.monotonic() > deadline:
            raise Timeout()
        if covered == full:
            if budget_short == 0 and budget_dup == 0:
                return list(chosen)
            return None
        free = full & ~covered
        x = (free & -free).bit_length() - 1
        for m, mask, size in cands[x]:
            if mask & covered:
                continue
            bs, bd = budget_short, budget_dup
            if size < H:
                if bs == 0:
                    continue
                bs -= 1
            if (used >> m) & 1:
                if bd == 0:
                    continue
                bd -= 1
            chosen.append([(x - 1) % m + 1, m])
            got = rec(covered | mask, used | (1 << m), bs, bd, chosen)
            chosen.pop()
            if got:
                return got
        return None

    def wrap(got):
        return ("FOUND", got) if got else ("NONE", None)

    try:
        if kind == "short":
            return wrap(rec(0, 0, 1, 0, []))
        if kind == "dup":
            return wrap(rec(0, 0, 0, 1, []))
        if kind == "uncovered":
            for y in range(1, n + 1):
                got = rec(1 << y, 0, 0, 0, [])
                if got:
                    return wrap(got)
            return wrap(None)
        if kind == "double":
            # choose the two classes that share exactly one point first
            pairs = []
            for x in range(1, n + 1):
                for m, mask, _ in cands[x]:
                    if (x - 1) % m + 1 != x:
                        continue          # enumerate each class once (x = least member)
                    pairs.append((x, m, mask))
            for i, (x1, m1, k1) in enumerate(pairs):
                for (x2, m2, k2) in pairs[i + 1:]:
                    if m1 == m2 or bin(k1 & k2).count("1") != 1:
                        continue
                    got = rec(k1 | k2, (1 << m1) | (1 << m2), 0, 0, [[x1, m1], [x2, m2]])
                    if got:
                        return wrap(got)
            return wrap(None)
    except Timeout:
        return ("TIMEOUT", None)
    raise ValueError(kind)


def regenerate_corpus(seed=20260923):
    rng = random.Random(seed)
    os.makedirs(DATA, exist_ok=True)
    entries = []
    diffs = []

    def put(name, content, expect, note, raw=False, table=None):
        path = os.path.join(DATA, name)
        data = content if raw else (json.dumps(content, separators=(", ", ": ")) + "\n")
        if isinstance(data, str):
            data = data.encode("utf-8")
        with open(path, "wb") as fh:
            fh.write(data)
        rec = {"file": name, "expect": expect, "note": note,
               "sha256": hashlib.sha256(data).hexdigest()}
        (entries if table is None else table).append(rec)

    def by_min_hits(cert):
        """Expected categories for H = 1, 2, 3 of a well-formed certificate."""
        return {str(H): ("ACCEPT" if reference_accepts(cert, H) else "REJECT")
                for H in (1, 2, 3)}

    # ---------------- positives (H = 2) ----------------
    c = {"n": 11, "classes": N11_EXAMPLE, "min_hits": 2,
         "note": "H=2 cover quoted in the P04 task statement"}
    assert reference_accepts(c, 2)
    put("pos_h2_n011.json", c, by_min_hits(c), c["note"])

    # same cover, residues re-represented (negative / >= m), shuffled, extra keys
    cls = [[a + m * rng.choice([-7, -3, -1, 1, 2, 5]), m] for a, m in N11_EXAMPLE]
    rng.shuffle(cls)
    c = {"note": "n=11 cover with residues written as a+k*m and shuffled order",
         "classes": cls, "extra": {"nested": [1, 2.5, None, True, "é"]}, "n": 11}
    assert reference_accepts(c, 2)
    put("pos_h2_n011_rewritten.json", c, by_min_hits(c), c["note"])

    c = {"n": 17, "classes": N17_EXAMPLE, "note": "H=2 cover quoted in the task"}
    assert reference_accepts(c, 2)
    put("pos_h2_n017_task.json", c, by_min_hits(c), c["note"])

    for n in range(17, 31):
        cover = bruteforce_count.find_one(n, 2, time_limit=120)
        assert cover is not None, n
        c = {"n": n, "classes": cover, "min_hits": 2,
             "note": "first H=2 cover found by tests/p04/bruteforce_count.py"}
        assert reference_accepts(c, 2)
        put(f"pos_h2_n{n:03d}.json", c, by_min_hits(c), c["note"])

    q3 = decode_q3()
    q3["min_hits"] = 2
    q3["note"] = ("Q3 certificate (every modulus divisible by 4), decoded per "
                  "research/P04_SOLVED_NEIGHBOR_Q3.md; H=2 positive, H=3 negative")
    assert reference_accepts(q3, 2) and not reference_accepts(q3, 3)
    put("pos_h2_q3_n344.json", q3, by_min_hits(q3), q3["note"])

    # ---------------- negatives: definition failures ----------------
    c = {"n": 11, "classes": N11_EXAMPLE + [[1, 10]],
         "note": "overlap only: [1,10] hits {1,11}, already covered by [1,9] and [5,6]"}
    put("neg_overlap.json", c, by_min_hits(c), c["note"])

    c = {"n": 11, "classes": N11_EXAMPLE[:-1],
         "note": "uncovered only: class [1,9] dropped, so 1 and 10 are uncovered"}
    put("neg_uncovered.json", c, by_min_hits(c), c["note"])

    c = {"n": 4, "classes": [[1, 2], [2, 2]],
         "note": "duplicate modulus only: exact cover of [1,4], 2 hits each"}
    put("neg_dup_modulus.json", c, by_min_hits(c), c["note"])

    c = {"n": 6, "classes": [[1, 2], [0, 2]],
         "note": "duplicate modulus only (residue 0 form): exact cover of [1,6], 3 hits each"}
    put("neg_dup_modulus_h3.json", c, by_min_hits(c), c["note"])

    c = {"n": 3, "classes": [[1, 1]],
         "note": "modulus 1 only: the trivial one-class system, 3 hits, excluded by m>=2"}
    put("neg_m1.json", c, by_min_hits(c), c["note"])

    c = {"n": 5, "classes": [[0, 1]], "note": "modulus 1 with residue 0"}
    put("neg_m1_residue0.json", c, by_min_hits(c), c["note"])

    c = {"n": 11, "classes": [[3, 0]] + N11_EXAMPLE[1:], "note": "modulus 0"}
    put("neg_m0.json", c, by_min_hits(c), c["note"])

    c = {"n": 11, "classes": [[3, -3]] + N11_EXAMPLE[1:], "note": "negative modulus -3"}
    put("neg_negative_modulus.json", c, by_min_hits(c), c["note"])

    c = {"n": 11, "classes": [], "note": "empty class list"}
    put("neg_empty_classes.json", c, by_min_hits(c), c["note"])

    c = {"n": 0, "classes": [], "note": "n = 0"}
    put("neg_n0.json", c, by_min_hits(c), c["note"])

    c = {"n": -5, "classes": [[1, 2]], "note": "negative n"}
    put("neg_n_negative.json", c, by_min_hits(c), c["note"])

    c = {"n": 11, "classes": N11_EXAMPLE[:-1] + [[1, INT64_MAX]],
         "note": "huge modulus 2^63-1: one hit, and 10 uncovered"}
    put("neg_huge_modulus.json", c, by_min_hits(c), c["note"])

    c = {"n": 11, "classes": [[INT64_MIN, 3]] + N11_EXAMPLE[1:],
         "note": "residue -2^63 == 1 (mod 3): overlaps and uncovered"}
    put("neg_int64_min_residue.json", c, by_min_hits(c), c["note"])

    # H=3 negatives.  Every H=2 positive above is also an H=3 negative (it has
    # classes with exactly 2 hits).  Single-violation H=3 "near misses" of the
    # kinds in near_miss() were searched for and NOT found for small n (see
    # `--near-miss`), except the trivial duplicate-modulus one, so the corpus
    # uses the following instead.
    best = None
    for n in range(11, 25):
        _, covers, _, _ = bruteforce_count.count_covers(n, 2, max_examples=10 ** 6)
        for cover in covers:
            k = sum(1 for a, m in cover if len(range(a, n + 1, m)) == 2)
            if best is None or k < best[0]:
                best = (k, n, cover)
    k, n, cover = best
    c = {"n": n, "classes": cover,
         "note": f"H=2 cover of [1,{n}] with the fewest exactly-2-hit classes ({k}) among "
                 f"all H=2 covers with n<=24; H=3 negative for that reason only"}
    assert reference_accepts(c, 2) and not reference_accepts(c, 3)
    put(f"neg_h3_two_hit_classes_n{n:03d}.json", c, by_min_hits(c), c["note"])

    c = {"n": 7, "classes": [[1, 2]],
         "note": "single class with 4 hits: only violation is uncovered 2,4,6"}
    put("neg_h3_uncovered_only.json", c, by_min_hits(c), c["note"])

    c = {"n": 9, "classes": [[1, 2], [2, 4], [0, 4], [2, 3]],
         "note": "overlap + duplicate modulus + 2-hit classes (several violations at once)"}
    put("neg_multiple_violations.json", c, by_min_hits(c), c["note"])

    # ---------------- malformed ----------------
    mal = {str(H): "MALFORMED" for H in (1, 2, 3)}
    put("bad_truncated.json", '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5]', mal,
        "truncated JSON", raw=True)
    put("bad_trailing_comma.json", '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9],]}\n',
        mal, "trailing comma in array", raw=True)
    put("bad_empty_file.json", "", mal, "empty file", raw=True)
    put("bad_not_json.json", "n=11 classes=(3,3),(4,4)\n", mal, "not JSON at all", raw=True)
    put("bad_trailing_garbage.json",
        '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]} x\n', mal,
        "valid certificate followed by garbage", raw=True)
    put("bad_top_array.json", "[[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]\n", mal,
        "top-level array instead of object", raw=True)
    put("bad_missing_n.json", {"classes": N11_EXAMPLE}, mal, "missing n")
    put("bad_missing_classes.json", {"n": 11}, mal, "missing classes")
    put("bad_float_n.json", '{"n": 11.0, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        mal, "n written as 11.0 (non-integer syntax)", raw=True)
    put("bad_exponent_n.json", '{"n": 1.1e1, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        mal, "n written with an exponent", raw=True)
    put("bad_float_residue.json", '{"n": 11, "classes": [[3.5, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        mal, "non-integer residue", raw=True)
    put("bad_float_modulus.json", '{"n": 11, "classes": [[3, 3.0], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        mal, "modulus written as 3.0", raw=True)
    put("bad_string_modulus.json", {"n": 11, "classes": [[3, "3"], [4, 4], [2, 5], [5, 6], [1, 9]]},
        mal, "modulus as a string")
    put("bad_bool_modulus.json", {"n": 2, "classes": [[1, True]]}, mal,
        "modulus true (booleans are not integers)")
    put("bad_bool_n.json", {"n": True, "classes": [[1, 2]]}, mal, "n = true")
    put("bad_null_n.json", {"n": None, "classes": [[1, 2]]}, mal, "n = null")
    put("bad_string_n.json", {"n": "11", "classes": N11_EXAMPLE}, mal, "n as a string")
    put("bad_triple.json", {"n": 11, "classes": [[3, 3, 7]] + N11_EXAMPLE[1:]}, mal,
        "class with three entries")
    put("bad_single.json", {"n": 11, "classes": [[3]] + N11_EXAMPLE[1:]}, mal,
        "class with one entry")
    put("bad_class_object.json", {"n": 11, "classes": [{"a": 3, "m": 3}] + N11_EXAMPLE[1:]},
        mal, "class given as an object")
    put("bad_classes_object.json", {"n": 11, "classes": {"0": [3, 3]}}, mal,
        "classes is an object, not an array")
    put("bad_modulus_overflow.json",
        '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 99999999999999999999999]]}\n',
        {"1": "MALFORMED", "2": "MALFORMED", "3": "MALFORMED"},
        "modulus beyond 64 bits (C: cannot represent; Python: rejects, 1 hit)", raw=True)
    put("bad_n_overflow.json",
        '{"n": 18446744073709551627, "classes": [[1, 2]]}\n', mal,
        "n beyond 64 bits (C: malformed; the Python verifier is NOT run on this "
        "file: it would try to loop to 2^64)", raw=True)
    put("bad_duplicate_key.json",
        '{"n": 11, "n": 12, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n', mal,
        "duplicate key n (C: malformed; Python keeps the last value, 12 -> REJECT)", raw=True)
    put("bad_nan.json", '{"n": NaN, "classes": [[1, 2]]}\n', mal, "NaN is not JSON", raw=True)
    put("bad_bom.json", b'\xef\xbb\xbf{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        mal, "UTF-8 byte order mark", raw=True)
    put("bad_invalid_utf8.json",
        b'{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]], "note": "\xff"}\n',
        mal, "invalid UTF-8 inside an ignored string", raw=True)
    put("bad_leading_zero.json", '{"n": 011, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        mal, "leading zero in a number", raw=True)
    put("bad_single_quotes.json", "{'n': 11, 'classes': [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n",
        mal, "single-quoted keys", raw=True)

    # ------------- documented differences (not agreement tests) -------------
    put("diff_nan_in_extra_field.json",
        '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]], "extra": NaN}\n',
        {"c": "MALFORMED", "py": "ACCEPT", "H": 2},
        "NaN is not valid JSON; Python's json module accepts it in an ignored field",
        raw=True, table=diffs)
    put("diff_duplicate_key_last_valid.json",
        '{"n": 12, "n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n',
        {"c": "MALFORMED", "py": "ACCEPT", "H": 2},
        "duplicate key: C rejects the ambiguous certificate, Python uses the last value",
        raw=True, table=diffs)
    big = (1 << 64) * 3 + 3        # == 0 (mod 3): same class as [3, 3]
    put("diff_residue_beyond_int64.json",
        '{"n": 11, "classes": [[%d, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}\n' % big,
        {"c": "MALFORMED", "py": "ACCEPT", "H": 2},
        "residue 3*2^64+3 == 0 (mod 3): a valid cover, but C only handles 64-bit "
        "integers and reports 'cannot verify' (exit 2) instead of guessing",
        raw=True, table=diffs)
    put("diff_deep_nesting.json",
        '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]], "x": '
        + "[" * 300 + "]" * 300 + "}\n",
        {"c": "MALFORMED", "py": "ACCEPT", "H": 2},
        "ignored field nested 300 deep: C caps JSON nesting at 256", raw=True, table=diffs)

    manifest = {
        "description": "P04 verifier test corpus. expect[H] is the expected category of "
                       "verifiers/p04_verify.c with --min-hits H (ACCEPT=exit 0, REJECT=1, "
                       "MALFORMED=2). The Python verifier must exit 0 exactly when the "
                       "category is ACCEPT. known_differences lists intentional, documented "
                       "differences (c/py = expected category of each verifier).",
        "generated_by": "python3 tests/p04/test_verifiers.py --regenerate",
        "seed": seed,
        "files": entries,
        "known_differences": diffs,
    }
    with open(MANIFEST, "w") as fh:
        json.dump(manifest, fh, indent=1)
        fh.write("\n")
    # remove stale data files that are no longer produced
    listed = {e["file"] for e in entries + diffs} | {"manifest.json"}
    for name in os.listdir(DATA):
        if name.endswith(".json") and name not in listed:
            os.remove(os.path.join(DATA, name))
    print(f"wrote {len(entries)} corpus files + {len(diffs)} documented-difference files "
          f"to {DATA}")


# --------------------------------------------------------------------------
# tests
# --------------------------------------------------------------------------

def _load_manifest():
    with open(MANIFEST) as fh:
        return json.load(fh)


# files the Python verifier is not run on (it would loop ~2^64 times)
PY_SKIP = {"bad_n_overflow.json"}


def test_corpus(verbose=False):
    build_c()
    man = _load_manifest()
    failures = []
    listed = set()
    n_checks = 0
    for e in man["files"]:
        path = os.path.join(DATA, e["file"])
        listed.add(e["file"])
        with open(path, "rb") as fh:
            data = fh.read()
        if hashlib.sha256(data).hexdigest() != e["sha256"]:
            failures.append(f"{e['file']}: sha256 mismatch (file changed; regenerate?)")
            continue
        # the inline reference must agree with the manifest on parseable files
        try:
            cert = json.loads(data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            cert = None
        for H, want in sorted(e["expect"].items()):
            H = int(H)
            c_rc, c_out = run_c(path, H)
            got = CATEGORY_BY_EXIT.get(c_rc, f"exit{c_rc}")
            if got != want:
                failures.append(f"{e['file']} H={H}: C verifier says {got}, expected {want}\n{c_out}")
            if e["file"] not in PY_SKIP:
                p_rc, p_out = run_py_subprocess(path, H)
                if (p_rc == 0) != (want == "ACCEPT"):
                    failures.append(f"{e['file']} H={H}: Python verifier exit {p_rc}, "
                                    f"expected {'ACCEPT' if want == 'ACCEPT' else 'non-accept'}\n{p_out[-400:]}")
                if (p_rc == 0) != (c_rc == 0):
                    failures.append(f"{e['file']} H={H}: verifiers DISAGREE (C {c_rc}, Py {p_rc})")
            if want != "MALFORMED" and cert is not None:
                if reference_accepts(cert, H) != (want == "ACCEPT"):
                    failures.append(f"{e['file']} H={H}: inline reference disagrees with manifest")
            n_checks += 1
            if verbose:
                print(f"  {e['file']:45s} H={H} C={got:9s} ok")
    for e in man["known_differences"]:
        path = os.path.join(DATA, e["file"])
        listed.add(e["file"])
        with open(path, "rb") as fh:
            data = fh.read()
        if hashlib.sha256(data).hexdigest() != e["sha256"]:
            failures.append(f"{e['file']}: sha256 mismatch")
            continue
        H = e["expect"]["H"]
        c_rc, c_out = run_c(path, H)
        p_rc, p_out = run_py_subprocess(path, H)
        if CATEGORY_BY_EXIT.get(c_rc) != e["expect"]["c"]:
            failures.append(f"{e['file']}: C gives {c_rc}, documented {e['expect']['c']}")
        if (p_rc == 0) != (e["expect"]["py"] == "ACCEPT"):
            failures.append(f"{e['file']}: Python gives {p_rc}, documented {e['expect']['py']}")
        n_checks += 1
    stray = sorted(f for f in os.listdir(DATA)
                   if f.endswith(".json") and f != "manifest.json" and f not in listed)
    if stray:
        failures.append(f"unlisted corpus files: {stray}")
    # every positive in the corpus must be accepted at H=2 and the Q3 one must exist
    assert any(e["file"] == "pos_h2_q3_n344.json" for e in man["files"])
    assert failures == [], "\n".join(failures)
    return n_checks


def _positives():
    man = _load_manifest()
    out = []
    for e in man["files"]:
        if e["expect"].get("2") == "ACCEPT":
            with open(os.path.join(DATA, e["file"])) as fh:
                out.append((e["file"], json.load(fh)))
    return out


def _reflect(cert):
    n = cert["n"]
    cls = []
    for a, m in cert["classes"]:
        first = a % m or m
        last = first + ((n - first) // m) * m
        cls.append([n + 1 - last, m])
    return {"n": n, "classes": cls}


def mutants(cert, rng, count):
    """Yield (label, mutated certificate, must_accept_if_original_valid)."""
    n = cert["n"]
    base = [list(c) for c in cert["classes"]]
    r = len(base)
    for _ in range(count):
        cls = [list(c) for c in base]
        kind = rng.choice(["residue", "residue_equiv", "modulus", "modulus_random",
                           "drop", "add", "duplicate", "swap_moduli", "n", "shuffle",
                           "reflect", "residue_pair"])
        new_n = n
        preserving = False
        if kind == "residue":
            i = rng.randrange(r)
            m = cls[i][1]
            cls[i][0] += rng.randrange(1, m)
        elif kind == "residue_equiv":
            i = rng.randrange(r)
            cls[i][0] += cls[i][1] * rng.choice([-1000003, -2, -1, 1, 3, 17, 10 ** 12])
            preserving = True
        elif kind == "residue_pair":
            i, j = rng.sample(range(r), 2)
            cls[i][0], cls[j][0] = cls[j][0], cls[i][0]
        elif kind == "modulus":
            i = rng.randrange(r)
            cls[i][1] += rng.choice([-3, -2, -1, 1, 2, 3])
        elif kind == "modulus_random":
            i = rng.randrange(r)
            cls[i][1] = rng.randrange(-1, n + 3)
        elif kind == "drop":
            cls.pop(rng.randrange(r))
        elif kind == "add":
            m = rng.randrange(1, n + 3)
            cls.insert(rng.randrange(r + 1), [rng.randrange(-m, 2 * m + 1), m])
        elif kind == "duplicate":
            cls.append(list(cls[rng.randrange(r)]))
        elif kind == "swap_moduli":
            i, j = rng.sample(range(r), 2)
            cls[i][1], cls[j][1] = cls[j][1], cls[i][1]
        elif kind == "n":
            new_n = max(0, n + rng.choice([-3, -2, -1, 1, 2, 3, n]))
        elif kind == "shuffle":
            rng.shuffle(cls)
            preserving = True
        elif kind == "reflect":
            cls = _reflect({"n": n, "classes": cls})["classes"]
            rng.shuffle(cls)
            preserving = True
        yield kind, {"n": new_n, "classes": cls}, preserving


def test_mutations(seed=12345, per_positive=24, checker=None, report=None):
    build_c()
    rng = random.Random(seed)
    checker = checker or Checker()
    failures = []
    stats = {"mutants": 0, "valid_mutants": 0, "preserving": 0}
    for name, cert in _positives():
        base = {"n": cert["n"], "classes": cert["classes"]}
        for kind, mut, preserving in mutants(base, rng, per_positive):
            if not fits_int64(mut):
                continue
            for H in (2, 3):
                ref = checker.check_agree(mut, H, f"{name}:{kind}", failures)
                stats["mutants"] += 1
                stats["valid_mutants"] += int(ref)
                if preserving and H == 2:
                    stats["preserving"] += 1
                    if not ref:
                        failures.append({"label": f"{name}:{kind} should stay valid",
                                         "cert": mut})
    if report is not None:
        report.update(stats)
    assert failures == [], json.dumps(failures[:5], indent=1)
    return stats


def test_random_class_lists(seed=777, count=1500, checker=None, report=None):
    build_c()
    rng = random.Random(seed)
    checker = checker or Checker()
    failures = []
    accepted = 0
    for _ in range(count):
        n = rng.randrange(1, 25)
        r = rng.randrange(0, 8)
        cls = []
        for _ in range(r):
            m = rng.choice([rng.randrange(-3, 3), rng.randrange(2, n + 3),
                            rng.randrange(2, n + 3), rng.randrange(2, 3 * n + 5)])
            a = rng.randrange(-3 * n - 5, 3 * n + 5)
            cls.append([a, m])
        H = rng.randrange(1, 5)
        accepted += int(checker.check_agree({"n": n, "classes": cls}, H, "random", failures))
    if report is not None:
        report["random_accepted"] = accepted
    assert failures == [], json.dumps(failures[:5], indent=1)
    return accepted


def test_enumerated_covers(seed=4242, ns=(11, 17, 18, 19, 20, 21, 22), checker=None,
                           report=None):
    """Every H=2 cover of [1,n] from the independent enumerator is accepted at
    H <= its minimum class size and rejected above; representation is randomised."""
    build_c()
    rng = random.Random(seed)
    checker = checker or Checker()
    failures = []
    total = 0
    for n in ns:
        cnt, covers, _, finished = bruteforce_count.count_covers(n, 2, max_examples=10 ** 6)
        assert finished and cnt == len(covers)
        for cover in covers:
            cls = [[a + m * rng.randrange(-4, 5), m] for a, m in cover]
            rng.shuffle(cls)
            cert = {"n": n, "classes": cls}
            H = rng.randrange(1, 5)
            min_size = min(len(range(a, n + 1, m)) for a, m in cover)
            ref = checker.check_agree(cert, H, f"enumerated n={n}", failures)
            if ref != (H <= min_size):
                failures.append({"label": "enumerated cover mis-judged by reference",
                                 "cert": cert, "H": H})
            total += 1
    if report is not None:
        report["enumerated_covers_checked"] = total
    assert failures == [], json.dumps(failures[:5], indent=1)
    return total


def test_c_stdin_and_cli():
    """C-specific CLI behaviour: stdin input, option forms, usage errors."""
    build_c()
    cert = json.dumps({"n": 11, "classes": N11_EXAMPLE}).encode()
    assert run_c("-", 2, stdin_bytes=cert)[0] == 0
    assert run_c("-", 3, stdin_bytes=cert)[0] == 1
    res = subprocess.run(C_RUN + ["--min-hits=2", "-"], input=cert, capture_output=True)
    assert res.returncode == 0
    res = subprocess.run(C_RUN + ["-"], input=cert, capture_output=True)
    assert res.returncode == 1, "default --min-hits must be 3"
    for bad in (["--min-hits"], ["--min-hits", "x", "-"], ["--min-hits", "-1", "-"],
                ["--nope", "-"], [], ["-", "-"]):
        res = subprocess.run(C_RUN + bad, input=cert, capture_output=True)
        assert res.returncode == 2, bad
    res = subprocess.run(C_RUN + ["--max-n", "10", "-"], input=cert, capture_output=True)
    assert res.returncode == 2, "n above --max-n must be 'cannot verify'"
    # large n (speed / memory smoke test): multiples of 16 stay uncovered -> REJECT
    big_n = 2 * 10 ** 6
    big = {"n": big_n, "classes": [[1, 2], [2, 4], [4, 8], [8, 16]]}
    res = subprocess.run(C_RUN + ["--min-hits", "2", "-"], input=json.dumps(big).encode(),
                         capture_output=True)
    assert res.returncode == 1 and b"not covered" in res.stdout


# --------------------------------------------------------------------------
# differential fuzzing of the C JSON parser against Python's strict json
# --------------------------------------------------------------------------

_INVALID = object()


def strict_json(data):
    """Parse bytes as strict RFC 8259 JSON with Python's json module: UTF-8
    only, no BOM, no NaN/Infinity, no duplicate keys, no lone surrogates.
    Returns the value or _INVALID."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return _INVALID
    if text.startswith("\ufeff"):
        return _INVALID

    def no_constants(tok):
        raise ValueError(tok)

    def pairs(ps):
        keys = [k for k, _ in ps]
        if len(set(keys)) != len(keys):
            raise ValueError("duplicate key")
        return dict(ps)

    try:
        val = json.loads(text, parse_constant=no_constants, object_pairs_hook=pairs)
    except (ValueError, RecursionError):
        return _INVALID

    def ok_strings(v):
        if isinstance(v, str):
            return not any(0xD800 <= ord(ch) <= 0xDFFF for ch in v)
        if isinstance(v, list):
            return all(ok_strings(x) for x in v)
        if isinstance(v, dict):
            return all(ok_strings(k) and ok_strings(x) for k, x in v.items())
        return True

    return val if ok_strings(val) else _INVALID


def schema_ok(v):
    """Well-formed certificate in the C verifier's sense (64-bit integers)."""
    if not isinstance(v, dict) or "n" not in v or "classes" not in v:
        return False
    if not (_is_int(v["n"]) and INT64_MIN <= v["n"] <= INT64_MAX):
        return False
    if not isinstance(v["classes"], list):
        return False
    for c in v["classes"]:
        if not (isinstance(c, list) and len(c) == 2 and all(_is_int(x) for x in c)):
            return False
        if not all(INT64_MIN <= x <= INT64_MAX for x in c):
            return False
    return True


_FUZZ_ALPHABET = list(b'{}[]",:0123456789-+.eE ntrufalsu\\\n\t') + [0x00, 0x7F, 0xC3, 0xA9, 0xFF]


def _mutate_bytes(data, rng):
    b = bytearray(data)
    for _ in range(rng.randrange(1, 4)):
        op = rng.randrange(6)
        i = rng.randrange(len(b) + 1)
        if op == 0 and b:                       # replace
            b[min(i, len(b) - 1)] = rng.choice(_FUZZ_ALPHABET)
        elif op == 1:                           # insert
            b.insert(i, rng.choice(_FUZZ_ALPHABET))
        elif op == 2 and b:                     # delete
            del b[min(i, len(b) - 1)]
        elif op == 3 and b:                     # duplicate a slice
            j = rng.randrange(len(b) + 1)
            lo, hi = min(i, j), max(i, j)
            b[lo:lo] = b[lo:hi][:64]
        elif op == 4:                           # digit edit inside a number
            digits = [k for k, ch in enumerate(b) if 48 <= ch <= 57]
            if digits:
                b[rng.choice(digits)] = rng.choice(b"0123456789")
        else:                                   # truncate
            del b[i:]
    return bytes(b)


def test_parser_fuzz(seed=2024, count=1500, checker=None, report=None):
    """Random byte-level mutations of corpus files.  The C verifier must never
    crash; it must report MALFORMED exactly when strict JSON parsing or the
    schema fails; otherwise both verifiers must match the inline reference."""
    build_c()
    rng = random.Random(seed)
    man = _load_manifest()
    seeds = []
    for e in man["files"]:
        if e["file"] in PY_SKIP:
            continue
        with open(os.path.join(DATA, e["file"]), "rb") as fh:
            data = fh.read()
        if 0 < len(data) <= 4000:
            seeds.append(data)
    os.makedirs(SCRATCH, exist_ok=True)
    path = os.path.join(tempfile.mkdtemp(prefix="fz_", dir=SCRATCH), "fuzz.json")
    failures = []
    stats = {"fuzz_cases": 0, "fuzz_malformed": 0, "fuzz_wellformed": 0,
             "fuzz_accepted": 0, "fuzz_skipped_large_n": 0}
    for _ in range(count):
        data = _mutate_bytes(rng.choice(seeds), rng)
        with open(path, "wb") as fh:
            fh.write(data)
        H = rng.randrange(1, 4)
        c_rc, c_out = run_c(path, H)
        stats["fuzz_cases"] += 1
        if c_rc not in (0, 1, 2):
            failures.append({"why": f"C crashed / bad exit {c_rc}", "data": data.decode("latin-1"),
                             "out": c_out[:300]})
            continue
        val = strict_json(data)
        if val is _INVALID or not schema_ok(val):
            stats["fuzz_malformed"] += 1
            if c_rc != 2:
                failures.append({"why": f"C exit {c_rc} but input is malformed",
                                 "data": data.decode("latin-1"), "out": c_out[:300]})
            continue
        n = val["n"]
        if n > 10 ** 9:
            if c_rc != 2:
                failures.append({"why": "n above --max-n not reported as cannot-verify",
                                 "data": data.decode("latin-1")})
            continue
        if n > 10 ** 6:
            stats["fuzz_skipped_large_n"] += 1
            continue
        stats["fuzz_wellformed"] += 1
        ref = reference_accepts(val, H)
        stats["fuzz_accepted"] += int(ref)
        if c_rc != (0 if ref else 1):
            failures.append({"why": f"C exit {c_rc}, reference accept={ref}", "H": H,
                             "data": data.decode("latin-1"), "out": c_out[:300]})
        p_rc, p_out = run_py_inprocess(path, H)
        if (p_rc == 0) != ref:
            failures.append({"why": f"Python exit {p_rc}, reference accept={ref}", "H": H,
                             "data": data.decode("latin-1"), "out": p_out[:300]})
    if report is not None:
        report.update(stats)
    assert failures == [], json.dumps(failures[:5], indent=1)
    return stats


# --------------------------------------------------------------------------
# cross-check of data/p04/bruteforce_counts.json with CP-SAT enumeration
# --------------------------------------------------------------------------

COUNTS_JSON = os.path.join(REPO, "data", "p04", "bruteforce_counts.json")


def cpsat_count(n, H, workers=1):
    """Count covers with OR-tools CP-SAT solution enumeration (a different
    library and algorithm from bruteforce_count.py).  Returns (count, status)."""
    from ortools.sat.python import cp_model
    model = cp_model.CpModel()
    by_x = {x: [] for x in range(1, n + 1)}
    by_m = {}
    for m in range(2, n + 1):
        for a in range(1, m + 1):
            members = range(a, n + 1, m)
            if len(members) >= H:
                v = model.NewBoolVar(f"y_{a}_{m}")
                by_m.setdefault(m, []).append(v)
                for x in members:
                    by_x[x].append(v)
    for x in range(1, n + 1):
        model.AddExactlyOne(by_x[x])
    for vs in by_m.values():
        model.AddAtMostOne(vs)
    solver = cp_model.CpSolver()
    solver.parameters.enumerate_all_solutions = True
    solver.parameters.num_workers = workers

    class Counter(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.k = 0

        def on_solution_callback(self):
            self.k += 1

    cb = Counter()
    status = solver.Solve(model, cb)
    return cb.k, solver.StatusName(status)


def test_counts_vs_cpsat(max_n={2: 26, 3: 48}, ledger=False, extra=None, report=None):
    """Brute-force counts (left and mirrored runs) must agree with each other
    and with CP-SAT enumeration.  Skipped if ortools is not importable."""
    try:
        import ortools  # noqa: F401
    except ImportError:
        print("skip test_counts_vs_cpsat (ortools not installed)")
        return None
    with open(COUNTS_JSON) as fh:
        tables = json.load(fh)["tables"]
    ref = {}
    failures = []
    for key, rows in tables.items():
        for row in rows:
            if not row["finished"]:
                continue
            k = (row["H"], row["n"])
            if k in ref and ref[k] != row["count"]:
                failures.append(f"table {key}: H={k[0]} n={k[1]} count {row['count']} != {ref[k]}")
            ref[k] = row["count"]
    checked = 0
    todo = sorted(k for k in ref if k[1] <= max_n.get(k[0], 0))
    todo += [k for k in (extra or []) if k not in todo]
    results = {}
    for H, n in todo:
        t0 = time.monotonic()
        cnt, status = cpsat_count(n, H)
        dt = time.monotonic() - t0
        results[(H, n)] = cnt
        if (H, n) in ref and cnt != ref[(H, n)]:
            failures.append(f"H={H} n={n}: CP-SAT enumeration {cnt} != brute force {ref[(H, n)]}")
        checked += 1
        if ledger:
            bruteforce_count.append_ledger({
                "n": n, "min_hits": H, "solver": "cpsat_enumerate_count (tests/p04/test_verifiers.py)",
                "status": "SAT" if cnt > 0 else ("UNSAT" if status in ("INFEASIBLE", "OPTIMAL") else "UNKNOWN"),
                "seconds": round(dt, 3), "threads": 1,
                "params": {"enumerate_all_solutions": True, "num_workers": 1, "cp_status": status},
                "note": f"CP-SAT solution enumeration count = {cnt}"
                        + (f"; brute-force count = {ref[(H, n)]}" if (H, n) in ref else
                           "; no brute-force count available")})
    if report is not None:
        report["cpsat_counts"] = {f"H{H}_n{n}": c for (H, n), c in sorted(results.items())}
    assert failures == [], "\n".join(failures)
    return checked


ALL_TESTS = [test_c_stdin_and_cli, test_corpus, test_mutations,
             test_random_class_lists, test_enumerated_covers, test_parser_fuzz,
             test_counts_vs_cpsat]


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--regenerate", action="store_true", help="rebuild tests/p04/data/")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--mutants", type=int, default=24, help="mutants per positive")
    ap.add_argument("--random", type=int, default=1500, help="random class lists")
    ap.add_argument("--py-subprocess", action="store_true",
                    help="run the Python verifier as a subprocess in the randomized "
                         "tests too (slower, fully black-box)")
    ap.add_argument("--fuzz", type=int, default=1500, help="parser fuzz cases")
    ap.add_argument("--asan", action="store_true",
                    help="run every C check with an address/UB-sanitizer build")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--cpsat-counts", nargs=2, type=int, metavar=("H2MAX", "H3MAX"),
                    help="only run the CP-SAT count cross-check for H=2 n<=H2MAX and "
                         "H=3 n<=H3MAX (also beyond the brute-force table), then exit")
    ap.add_argument("--ledger", action="store_true",
                    help="with --cpsat-counts: append one line per n to the P04 ledger")
    ap.add_argument("--near-miss", nargs=3, metavar=("KIND", "NMAX", "SECONDS"),
                    help="exploration only: for n = 6..NMAX search H=3 near misses of "
                         "KIND (short|dup|uncovered|double), SECONDS per n, then exit")
    args = ap.parse_args(argv)

    if args.cpsat_counts:
        h2, h3 = args.cpsat_counts
        extra = [(2, n) for n in range(3, h2 + 1)] + [(3, n) for n in range(3, h3 + 1)]
        rep = {}
        k = test_counts_vs_cpsat(max_n={2: h2, 3: h3}, ledger=args.ledger, extra=extra,
                                 report=rep)
        print(json.dumps(rep.get("cpsat_counts", {})))
        print(f"ok  test_counts_vs_cpsat ({k} (H, n) pairs)")
        return 0

    if args.near_miss:
        kind, nmax, secs = args.near_miss[0], int(args.near_miss[1]), float(args.near_miss[2])
        for n in range(6, nmax + 1):
            t = time.monotonic()
            status, cover = near_miss(n, 3, kind, t + secs)
            print(json.dumps({"kind": kind, "H": 3, "n": n, "status": status,
                              "seconds": round(time.monotonic() - t, 2), "cover": cover}),
                  flush=True)
            if status == "TIMEOUT":
                break
        return 0

    if args.regenerate:
        regenerate_corpus()
    if args.quick:
        args.mutants, args.random, args.fuzz = 6, 300, 300

    t0 = time.monotonic()
    build_c()
    if args.asan:
        C_RUN[:] = [build_c_asan()]
        print("using sanitizer build", C_RUN[0])
    checker = Checker(py_subprocess=args.py_subprocess)
    report = {}
    test_c_stdin_and_cli()
    print("ok  test_c_stdin_and_cli")
    k = test_corpus(verbose=args.verbose)
    print(f"ok  test_corpus ({k} file x H checks)")
    s = test_mutations(seed=args.seed, per_positive=args.mutants, checker=checker, report=report)
    print(f"ok  test_mutations ({s['mutants']} mutant checks, {s['valid_mutants']} genuinely "
          f"valid, {s['preserving']} representation-preserving)")
    a = test_random_class_lists(seed=args.seed + 1, count=args.random, checker=checker,
                                report=report)
    print(f"ok  test_random_class_lists ({args.random} lists, {a} accepted)")
    ns = (11, 17, 18, 19, 20) if args.quick else (11, 17, 18, 19, 20, 21, 22)
    e = test_enumerated_covers(seed=args.seed + 2, ns=ns, checker=checker, report=report)
    print(f"ok  test_enumerated_covers ({e} covers)")
    f = test_parser_fuzz(seed=args.seed + 3, count=args.fuzz, report=report)
    print(f"ok  test_parser_fuzz ({f['fuzz_cases']} mutated files: {f['fuzz_malformed']} "
          f"malformed, {f['fuzz_wellformed']} well-formed of which {f['fuzz_accepted']} valid)")
    k = test_counts_vs_cpsat()
    if k is not None:
        print(f"ok  test_counts_vs_cpsat ({k} (H, n) count pairs agree with CP-SAT enumeration)")
    print(f"ALL PASSED in {time.monotonic() - t0:.1f}s "
          f"({checker.calls} randomized certificates through both verifiers)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
