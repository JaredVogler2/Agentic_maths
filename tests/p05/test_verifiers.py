#!/usr/bin/env python3
"""Tests for the two P05 certificate verifiers.

    verifiers/p05_verify.py   Python: definition-only loop, plus --fast (step through classes)
    verifiers/p05_verify.c    C: own strict JSON parser, bitset walk, --stream mode

plus a third tiny set-based check written inline here (`reference`), the P04
verifier's verify() with min_hits=2, min_modulus=3, a brute-force enumerator
of covers (`enumerate_covers`) and a CP-SAT enumeration (`cpsat_count`).
Nothing under src/p05/ or results/P05/ is read.

Run (plain unittest, no pytest needed):

    python3 tests/p05/test_verifiers.py               # full run, about 1-2 min
    python3 tests/p05/test_verifiers.py --quick       # smaller random samples
    python3 tests/p05/test_verifiers.py --big         # also Python --fast at n = 10^8
    python3 tests/p05/test_verifiers.py --slow        # also brute-force counts n = 22..24
    python3 tests/p05/test_verifiers.py --regenerate  # rebuild tests/p05/data/ (deterministic)
    python3 tests/p05/test_verifiers.py -v TestCorpus # usual unittest arguments

Definition checked: a cover of length n is a set of congruences x == a_i
(mod m_i), pairwise distinct moduli, every x in 1..n satisfies exactly one,
every congruence has >= H hits in 1..n (H = 2), every modulus >= M (M = 3 for
P05).
"""

import hashlib
import importlib.util
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(HERE, "data")
MANIFEST = os.path.join(DATA, "manifest.json")
# P05_VERIFY_PY / P05_VERIFY_C point the suite at other copies (used for bug injection)
PY_SRC = os.environ.get("P05_VERIFY_PY") or os.path.join(REPO, "verifiers", "p05_verify.py")
C_SRC = os.environ.get("P05_VERIFY_C") or os.path.join(REPO, "verifiers", "p05_verify.c")
P04_PY = os.path.join(REPO, "verifiers", "p04_verify.py")


class Opts:
    quick = False
    big = False
    slow = False
    seed = 20260923


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pv = _load("p05_verify", PY_SRC)
p04 = _load("p04_verify_for_p05_crosscheck", P04_PY)

# parameter sets: name -> (cli args, min_hits H, min_modulus M)
PARAMS = {
    "default": ([], 2, 3),
    "M2": (["--min-modulus", "2"], 2, 2),
    "H3": (["--min-hits", "3"], 3, 3),
    "H1M1": (["--min-hits", "1", "--min-modulus", "1"], 1, 1),
}
CAT_OF_EXIT = {0: "ACCEPT", 1: "REJECT", 2: "MALFORMED_OR_CANNOT"}

# The cover of length 17 quoted in the task.  Checked by hand below.
TASK_N17 = [[3, 4], [4, 5], [6, 7], [8, 8], [1, 9], [2, 10], [5, 12]]
# Its classes' points in [1, 17], written out by hand:
TASK_N17_POINTS = {
    (3, 4): [3, 7, 11, 15],
    (4, 5): [4, 9, 14],
    (6, 7): [6, 13],
    (8, 8): [8, 16],
    (1, 9): [1, 10],
    (2, 10): [2, 12],
    (5, 12): [5, 17],
}

# Number of covers (as sets of classes) of [1, n], H = 2.  Computed by
# enumerate_covers() below and, independently, by cpsat_count().  The M = 2
# row agrees with the published P04 table (verifiers/README.md).
COUNTS_M2 = {11: 2, 17: 4, 18: 6, 19: 18, 20: 14, 21: 26, 22: 84, 23: 88, 24: 46}
COUNTS_M3 = {11: 2, 17: 4, 18: 6, 19: 18, 20: 14, 21: 24, 22: 80, 23: 86, 24: 46}


# ----------------------------------------------------------------- oracles --

def reference(n, classes, H=2, M=3):
    """Third, set-based check straight from the definition (well-formed input)."""
    if n < 1 or not classes:
        return False
    if any(m < M for _, m in classes):
        return False
    ms = [m for _, m in classes]
    if len(set(ms)) != len(ms):
        return False
    union, total = set(), 0
    for a, m in classes:
        pts = {x for x in range(1, n + 1) if x % m == a % m}
        if len(pts) < H:
            return False
        union |= pts
        total += len(pts)
    return total == n and union == set(range(1, n + 1))


def enumerate_covers(n, M=3, H=2, limit=None, forbidden=frozenset()):
    """All covers of [1, n] with moduli >= M and >= H >= 2 hits per class.

    Branch on the smallest uncovered x.  The class containing x has x as its
    least member in [1, n] (otherwise x - m >= 1 is already covered), so its
    modulus m satisfies m >= x; its points are x, x + m, ...; it needs >= H of
    them.  Each cover is found exactly once (as a set).  Returns lists of
    (least member, modulus)."""
    assert H >= 2
    covered = bytearray(n + 2)
    used = set()
    chosen = []
    out = []

    def rec(x):
        while x <= n and covered[x]:
            x += 1
        if x > n:
            out.append(sorted(chosen, key=lambda c: c[1]))
            return limit is not None and len(out) >= limit
        for m in range(max(M, x), n + 1):
            if x + (H - 1) * m > n:
                break
            if m in used or m in forbidden:
                continue
            pts = range(x, n + 1, m)
            if any(covered[p] for p in pts):
                continue
            for p in pts:
                covered[p] = 1
            used.add(m)
            chosen.append((x, m))
            stop = rec(x + 1)
            chosen.pop()
            used.discard(m)
            for p in pts:
                covered[p] = 0
            if stop:
                return True
        return False

    rec(1)
    return out


_ENUM = {}


def all_covers(n, M):
    if (n, M) not in _ENUM:
        _ENUM[(n, M)] = enumerate_covers(n, M=M)
    return _ENUM[(n, M)]


def cpsat_count(n, M=3, H=2):
    """Count covers with OR-tools CP-SAT: one Boolean per (least member t, m)."""
    from ortools.sat.python import cp_model
    model = cp_model.CpModel()
    by_x = {x: [] for x in range(1, n + 1)}
    by_m = {}
    for m in range(M, n):
        for t in range(1, m + 1):
            pts = range(t, n + 1, m)
            if len(pts) < H:
                continue
            v = model.new_bool_var(f"c_{t}_{m}")
            for p in pts:
                by_x[p].append(v)
            by_m.setdefault(m, []).append(v)
    if any(not vs for vs in by_x.values()):
        return 0
    for vs in by_x.values():
        model.add_exactly_one(vs)
    for vs in by_m.values():
        model.add_at_most_one(vs)

    class Counter(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.count = 0

        def on_solution_callback(self):
            self.count += 1

    solver = cp_model.CpSolver()
    solver.parameters.enumerate_all_solutions = True
    solver.parameters.num_workers = 1
    cb = Counter()
    status = solver.solve(model, cb)
    assert status in (cp_model.OPTIMAL, cp_model.INFEASIBLE), status
    return cb.count


def doubling_cover(n, bases):
    """A cover of [1, n] with H = 2 and M = 2 (it uses modulus 2).

    For n <= 34 take bases[n] (17 <= n <= 34).  Otherwise the odd x are the
    class (1, 2) (ceil(n/2) >= 2 hits) and the even x = 2y, y in [1, n//2],
    are the classes (2a, 2m) for a cover (a, m) of [1, n//2]: x == 2a (mod 2m)
    iff x is even and x/2 == a (mod m).  The new moduli 2m >= 4 are distinct
    and differ from 2; hits are unchanged."""
    if n <= 34:
        return [tuple(c) for c in bases[str(n)]]
    return [(1, 2)] + [(2 * a, 2 * m) for a, m in doubling_cover(n // 2, bases)]


# ----------------------------------------------------------------- runners --

BUILD = None
C_BIN = None


def setUpModule():
    global BUILD, C_BIN
    BUILD = tempfile.mkdtemp(prefix="p05_verify_build_")
    C_BIN = os.path.join(BUILD, "p05_verify")
    r = subprocess.run(["gcc", "-O2", "-Wall", "-Wextra", "-Werror", "-o", C_BIN, C_SRC],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("C build failed:\n" + r.stderr)


def tearDownModule():
    if BUILD:
        shutil.rmtree(BUILD, ignore_errors=True)


def run_c(args, data=None, binary=None):
    r = subprocess.run([binary or C_BIN, *args], input=data, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def run_py_subprocess(args, data=None):
    r = subprocess.run([sys.executable, PY_SRC, *args], input=data, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def run_py_inprocess(args):
    buf = io.StringIO()
    code = pv.main(list(args), out=buf)
    return code, buf.getvalue()


def c_stream(lines, args=(), binary=None):
    """Verify many one-line certificates in one C process; category per line."""
    data = b"\n".join(lines) + b"\n"
    code, out, err = run_c(["--stream", *args, "-"], data, binary)
    cats = {}
    summary = None
    for line in out.splitlines():
        if line.startswith("line "):
            k, rest = line[5:].split(": ", 1)
            cats[int(k)] = rest.split(":")[0].split(" ")[0]
        elif line.startswith("SUMMARY"):
            summary = line
    return [cats.get(i + 1) for i in range(len(lines))], code, summary, err


def py_line_category(line, H=2, M=3, fast=True):
    if not line.strip(b" \t\r"):
        return None
    return pv.check_bytes(line, min_hits=H, min_modulus=M, fast=fast)[0]


def cert_bytes(n, classes, **extra):
    obj = {"n": n, "classes": [list(c) for c in classes]}
    obj.update(extra)
    return json.dumps(obj, separators=(",", ":")).encode()


def mismatches(got, want, items=None, limit=5):
    """First few positions where two long lists differ (unittest's list diff is quadratic)."""
    out = [i for i in range(max(len(got), len(want)))
           if i >= len(got) or i >= len(want) or got[i] != want[i]]
    return [(i, items[i] if items else None, got[i] if i < len(got) else None,
             want[i] if i < len(want) else None) for i in out[:limit]] + (
        [f"... {len(out)} mismatches in total"] if len(out) > limit else [])


def py_cat(n, classes, H, M, fast):
    return pv.check(n, classes, min_hits=H, min_modulus=M, fast=fast)[0]


# ---------------------------------------------------------------- fixtures --

def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load_manifest():
    with open(MANIFEST) as fh:
        return json.load(fh)


def positive_fixtures():
    """(name, n, classes) for every P05 positive stored in data/."""
    out = []
    for name, info in sorted(load_manifest()["files"].items()):
        if name.startswith("pos_p05_n"):
            with open(os.path.join(DATA, name), "rb") as fh:
                n, classes = pv.parse_certificate(fh.read())
            out.append((name, n, classes))
    return out


def regenerate():
    """Rebuild tests/p05/data/ deterministically (about 1 min, single thread)."""
    os.makedirs(DATA, exist_ok=True)
    files = {}          # name -> bytes
    expect = {}         # name -> {param: category}   (explicit overrides)
    rng = random.Random(Opts.seed)

    def add(name, data, **exp):
        files[name] = data if isinstance(data, bytes) else data.encode()
        if exp:
            expect[name] = exp

    # --- P05 positives: the task's n = 17 cover, and my own brute force
    add("pos_p05_n17_task.json", cert_bytes(17, TASK_N17, note="cover quoted in the task, checked by hand"))
    first = {11: None}
    first.update({n: None for n in range(18, 57)})
    for n in sorted(first):
        c = enumerate_covers(n, M=3, limit=1)
        assert c, n
        add(f"pos_p05_n{n}.json", cert_bytes(n, c[0], source="tests/p05 enumerate_covers, first cover found"))
    # same n = 17 cover, other representations
    k = [-5, 10 ** 30, -(2 ** 64), 7, 0, -1, 2 ** 63]
    rep = [[a + kk * m, m] for (a, m), kk in zip(TASK_N17, k)]
    rng.shuffle(rep)
    add("pos_p05_n17_repr.json", json.dumps(
        {"meta": {"nested": [1, 2.5, -1e-3, True, None, {"k": "v"}], "s": "café é \\ \" \n"},
         "classes": rep, "note": "residues a + k*m, shuffled", "n": 17}, ensure_ascii=False))
    add("pos_p05_n17_whitespace.json",
        "\r\n\t {\n\t\"n\" :\t17 ,\r\n \"classes\" : [ [3 , 4] ,\n[4,5],[6,7],[-0,8],[1,9],[2,10],[5,12] ]\n}\r\n\t ")
    add("pos_p05_n17_huge_residue.json",
        '{"n":17,"classes":[[%d,4],[4,5],[6,7],[8,8],[1,9],[%d,10],[5,12]]}' % (3 + 4 * 10 ** 400, 2 - 10 * 7 ** 300))
    add("pos_p05_n17_depth128.json",
        '{"n":17,"classes":%s,"x":%s}' % (json.dumps(TASK_N17), "[" * 127 + "]" * 127))
    add("pos_p05_n17_escaped_keys.json",
        '{"\\u006e":17,"cl\\u0061sses":%s,"\\ud800":1,"\\udc00\\ud800":2,"\\ud83d\\ude00":3,"\\/":4,"a/b":5}'
        % json.dumps(TASK_N17))
    add("pos_p05_n17_int64_extremes.json",
        '{"n":17,"classes":[[%d,4],[4,5],[6,7],[%d,8],[1,9],[2,10],[5,12]]}' % (2 ** 63 - 1, -(2 ** 63)))
    # --- other positives (not P05): modulus 2 or 1
    add("pos_irdcs_n22_mod2.json", cert_bytes(22, [(1, 2), (6, 6), (8, 8), (10, 10), (2, 12), (4, 18)]))
    add("pos_trivial_m1.json", cert_bytes(5, [(0, 1)]))
    # --- negatives
    add("neg_n17_overlap_only.json", cert_bytes(17, TASK_N17 + [[1, 16]]))
    add("neg_n17_gap_only.json", cert_bytes(17, TASK_N17[:-1]))
    add("neg_n6_duplicate_modulus_only.json", cert_bytes(6, [(1, 3), (2, 3), (0, 3)]))
    add("neg_n17_extended_n18.json", cert_bytes(18, TASK_N17))            # gap at x = n only
    # n = 18 cover with (1, 6) = {1, 7, 13} replaced by {7}, {13}: with H = 1 the only defect is x = 1
    add("neg_gap_only_at_1.json", cert_bytes(18, [(4, 4), (5, 5), (7, 100), (13, 101), (3, 8), (9, 9),
                                                  (6, 11), (2, 12)]))
    add("neg_n17_shrunk_n16.json", cert_bytes(16, TASK_N17))
    add("neg_modulus1.json", cert_bytes(17, TASK_N17 + [[0, 1]]))
    add("neg_modulus0.json", cert_bytes(17, TASK_N17 + [[0, 0]]))
    add("neg_modulus_negative.json", cert_bytes(17, [[3, -4]] + TASK_N17[1:]))
    add("neg_modulus_int64min.json", cert_bytes(17, TASK_N17 + [[1, -(2 ** 63)]]))
    add("neg_modulus_below_int64.json", cert_bytes(17, TASK_N17 + [[1, -(2 ** 70)]]))
    add("neg_empty_classes.json", cert_bytes(17, []))
    add("neg_n0.json", cert_bytes(0, TASK_N17))
    add("neg_n_negative.json", cert_bytes(-17, TASK_N17))
    add("neg_n_int64min.json", cert_bytes(-(2 ** 63), TASK_N17))
    add("neg_n_below_int64.json", cert_bytes(-(10 ** 30), TASK_N17))
    add("neg_one_hit_classes.json", cert_bytes(17, TASK_N17[:-1] + [[5, 100], [17, 101]]))
    add("neg_zero_hit_class.json", cert_bytes(17, TASK_N17 + [[50, 100]]))
    add("neg_huge_modulus.json", cert_bytes(17, TASK_N17[:-1] + [[5, 2 ** 70], [17, 2 ** 70 + 1]]),
        default="REJECT", M2="REJECT", H3="REJECT", H1M1="ACCEPT")
    add("neg_huge_modulus_duplicate.json", cert_bytes(17, TASK_N17[:-1] + [[5, 2 ** 70], [17, 2 ** 70]]))
    add("neg_multi_violation.json", cert_bytes(17, [[3, 4], [4, 4], [6, 7], [1, 9], [2, 10], [5, 12], [0, 2]]))
    add("neg_n11_mod3_variant.json", cert_bytes(11, [(3, 3), (4, 4), (5, 5), (1, 6), (2, 10)]))
    add("neg_n_huge_duplicate.json", cert_bytes(10 ** 30, [[1, 5], [2, 5]]),
        default="REJECT", M2="REJECT", H3="REJECT", H1M1="REJECT")
    # --- cannot verify (exit 2): n beyond --max-n
    for name, n in [("cannot_n_huge.json", 10 ** 30), ("cannot_n_over_max.json", 2 * 10 ** 9),
                    ("cannot_n_int64max.json", 2 ** 63 - 1), ("cannot_n_2pow63.json", 2 ** 63)]:
        add(name, cert_bytes(n, TASK_N17), **{p: "CANNOT_VERIFY" for p in PARAMS})
    # --- malformed (exit 2)
    good = cert_bytes(17, TASK_N17).decode()
    bad = {
        "bad_empty_file.json": "",
        "bad_whitespace_only.json": " \n\t\r\n",
        "bad_not_json.json": "n=17 classes=...",
        "bad_trailing_comma.json": good[:-2] + "],}",
        "bad_trailing_comma_array.json": good.replace("[5,12]]", "[5,12],]"),
        "bad_single_quotes.json": good.replace('"', "'"),
        "bad_nan.json": good[:-1] + ',"x":NaN}',
        "bad_infinity.json": good[:-1] + ',"x":Infinity}',
        "bad_neg_infinity.json": good[:-1] + ',"x":-Infinity}',
        "bad_float_n.json": good.replace('"n":17', '"n":17.0'),
        "bad_exponent_n.json": good.replace('"n":17', '"n":17e0'),
        "bad_exponent_n_upper.json": good.replace('"n":17', '"n":1.7E1'),
        "bad_float_residue.json": good.replace("[3,4]", "[3.0,4]"),
        "bad_float_modulus.json": good.replace("[3,4]", "[3,4.0]"),
        "bad_exponent_modulus.json": good.replace("[3,4]", "[3,4e0]"),
        "bad_bool_n.json": good.replace('"n":17', '"n":true'),
        "bad_bool_residue.json": good.replace("[3,4]", "[true,4]"),
        "bad_bool_modulus.json": good.replace("[3,4]", "[3,false]"),
        "bad_null_n.json": good.replace('"n":17', '"n":null'),
        "bad_string_n.json": good.replace('"n":17', '"n":"17"'),
        "bad_string_modulus.json": good.replace("[3,4]", '[3,"4"]'),
        "bad_missing_n.json": '{"classes":%s}' % json.dumps(TASK_N17),
        "bad_missing_classes.json": '{"n":17}',
        "bad_classes_object.json": '{"n":17,"classes":{"a":[3,4]}}',
        "bad_classes_null.json": '{"n":17,"classes":null}',
        "bad_class_object.json": good.replace("[3,4]", '{"a":3,"m":4}'),
        "bad_class_triple.json": good.replace("[3,4]", "[3,4,5]"),
        "bad_class_single.json": good.replace("[3,4]", "[3]"),
        "bad_class_empty.json": good.replace("[3,4]", "[]"),
        "bad_class_nested.json": good.replace("[3,4]", "[3,[4]]"),
        "bad_class_scalar.json": good.replace("[3,4]", "7"),
        "bad_top_array.json": "[%s]" % good,
        "bad_top_number.json": "17",
        "bad_duplicate_key.json": good[:-1] + ',"n":17}',
        "bad_duplicate_key_escaped.json": good[:-1] + ',"\\u006e":17}',
        "bad_duplicate_key_nested.json": good[:-1] + ',"x":{"k":1,"k":2}}',
        "bad_duplicate_key_surrogate_pair.json": good[:-1] + ',"\\ud83d\\ude00":1,"\U0001F600":2}',
        "bad_duplicate_key_classes.json": good[:-1] + ',"classes":[]}',
        "bad_duplicate_key_solidus.json": good[:-1] + ',"\\/":1,"/":2}',
        "bad_leading_zero.json": good.replace('"n":17', '"n":017'),
        "bad_plus_sign.json": good.replace('"n":17', '"n":+17'),
        "bad_minus_alone.json": good.replace("[3,4]", "[-,4]"),
        "bad_dot_number.json": good.replace("[3,4]", "[.5,4]"),
        "bad_hex.json": good.replace('"n":17', '"n":0x11'),
        "bad_depth129.json": '{"n":17,"classes":%s,"x":%s}' % (json.dumps(TASK_N17), "[" * 128 + "]" * 128),
        "bad_depth_huge.json": '{"n":17,"classes":%s,"x":%s}' % (json.dumps(TASK_N17), "[" * 5000 + "]" * 5000),
        "bad_control_char_in_string.json": good[:-1] + ',"x":"a\tb"}',
        "bad_invalid_escape.json": good[:-1] + ',"x":"\\x41"}',
        "bad_short_unicode_escape.json": good[:-1] + ',"x":"\\u12"}',
        "bad_extra_data.json": good + "x",
        "bad_two_objects.json": good + good,
        "bad_comment.json": good + " // comment",
        "bad_unterminated_string.json": good[:-1] + ',"x":"abc}',
        "bad_truncated.json": good[:-3],
        "bad_true_prefix.json": good[:-1] + ',"x":tru}',
        "bad_nul_byte.json": good[:-1] + ',"x":1}\x00',
    }
    for name, text in bad.items():
        add(name, text)
    add("bad_bom.json", b"\xef\xbb\xbf" + good.encode())
    add("bad_invalid_utf8.json", good[:-1].encode() + b',"x":"\xff"}')
    add("bad_overlong_utf8.json", good[:-1].encode() + b',"x":"\xc0\xaf"}')
    add("bad_utf8_surrogate.json", good[:-1].encode() + b',"x":"\xed\xa0\x80"}')
    add("bad_utf8_truncated.json", good[:-1].encode() + b',"x":"\xe2\x82"}')
    add("bad_utf8_above_10ffff.json", good[:-1].encode() + b',"x":"\xf4\x90\x80\x80"}')

    # base covers (M = 2) for the doubling construction used by TestLargeN
    bases = {str(L): enumerate_covers(L, M=2, limit=1)[0] for L in range(17, 35)}
    add("irdcs_bases_17_34.json", json.dumps({"note": "first cover (H=2, M=2) found by enumerate_covers for each n",
                                              "bases": bases}, separators=(",", ":")))

    # stream sample: one certificate per line, with blank lines
    lines = [cert_bytes(17, TASK_N17), b"", cert_bytes(18, TASK_N17), b"  \t",
             b'{"n":17,"classes":[[3,4]', cert_bytes(22, [(1, 2), (6, 6), (8, 8), (10, 10), (2, 12), (4, 18)]),
             files["pos_p05_n30.json"], b'{"n":1000000000000,"classes":[[1,3]]}\r']
    add("stream_sample.jsonl", b"\n".join(lines) + b"\n")

    # expected categories
    manifest = {"note": "sha256 and expected category per parameter set; regenerate with "
                        "python3 tests/p05/test_verifiers.py --regenerate",
                "params": {k: v[0] for k, v in PARAMS.items()},
                "files": {}, "known_differences": []}
    for old in os.listdir(DATA):
        if old.endswith(".json") or old.endswith(".jsonl"):
            os.remove(os.path.join(DATA, old))
    for name, data in sorted(files.items()):
        path = os.path.join(DATA, name)
        with open(path, "wb") as fh:
            fh.write(data)
        entry = {"sha256": hashlib.sha256(data).hexdigest()}
        if name.startswith("bad_"):
            entry["expect"] = {p: "MALFORMED" for p in PARAMS}
        elif name.endswith(".jsonl") or name.startswith("irdcs_bases"):
            entry["expect"] = None
        elif name in expect:
            entry["expect"] = expect[name]
        else:
            n, classes = pv.parse_certificate(data)
            entry["expect"] = {p: ("ACCEPT" if reference(n, classes, H, M) else "REJECT")
                               for p, (_, H, M) in PARAMS.items()}
        manifest["files"][name] = entry
    manifest["known_differences"].append({
        "file": "neg_huge_modulus.json", "params": "H1M1",
        "python": "ACCEPT", "c": "CANNOT_VERIFY",
        "why": "modulus 2^70 does not fit in 64 bits; with --min-hits < 2 the C verifier cannot "
               "place its single hit and says CANNOT_VERIFY (exit 2); Python computes it exactly. "
               "With --min-hits >= 2 both reject exactly (a modulus > n has at most one hit)."})
    manifest["stream_sample_expect"] = {"1": "ACCEPT", "3": "REJECT", "5": "MALFORMED", "6": "REJECT",
                                        "7": "ACCEPT", "8": "CANNOT_VERIFY"}
    with open(MANIFEST, "w") as fh:
        json.dump(manifest, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {len(files)} files to {DATA}")


# ------------------------------------------------------------------- tests --

class TestBuild(unittest.TestCase):
    def test_warning_free_builds(self):
        for cmd in (["gcc", "-O2", "-Wall", "-Wextra"],
                    ["gcc", "-O2", "-std=c99", "-pedantic", "-Wall", "-Wextra"],
                    ["clang", "-O2", "-Wall", "-Wextra"]):
            if not shutil.which(cmd[0]):
                continue
            out = os.path.join(BUILD, "w_" + cmd[0])
            r = subprocess.run(cmd + ["-o", out, C_SRC], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stderr.strip(), "", f"{' '.join(cmd)} warned:\n{r.stderr}")


class TestHandChecked(unittest.TestCase):
    def test_task_n17_by_hand(self):
        # the point lists were written out by hand; check them against the definition
        allpts = []
        for (a, m), pts in TASK_N17_POINTS.items():
            self.assertEqual(pts, [x for x in range(1, 18) if (x - a) % m == 0])
            self.assertGreaterEqual(len(pts), 2)
            self.assertGreaterEqual(m, 3)
            allpts += pts
        self.assertEqual(sorted(allpts), list(range(1, 18)))       # exact cover
        self.assertEqual(len({m for _, m in TASK_N17}), len(TASK_N17))
        self.assertEqual(sorted(TASK_N17_POINTS), sorted(tuple(c) for c in TASK_N17))
        # all verifiers accept it
        self.assertTrue(reference(17, TASK_N17))
        self.assertTrue(pv.verify(17, TASK_N17)[0])
        self.assertTrue(pv.verify(17, TASK_N17, fast=True)[0])
        self.assertTrue(p04.verify(17, TASK_N17, min_hits=2, min_modulus=3)[0])
        self.assertEqual(run_c(["-"], cert_bytes(17, TASK_N17))[0], 0)
        # and it is the unique-up-to-listing first cover my enumerator finds
        self.assertEqual(enumerate_covers(17, M=3, limit=1)[0],
                         sorted([tuple(c) for c in TASK_N17], key=lambda c: c[1]))

    def test_small_hand_cases(self):
        cases = [
            (6, [(1, 3), (2, 3), (0, 3)], False),       # duplicate modulus only
            (5, [(0, 1)], False),                       # modulus 1
            (1, [(1, 3)], False),                       # one hit
            (2, [(1, 3), (2, 4)], False),               # one hit each
            (11, [(3, 3), (4, 4), (5, 5), (1, 6), (2, 9)], True),
            (11, [(0, 3), (4, 4), (5, 5), (1, 6), (2, 9)], True),     # (0, 3) is (3, 3)
            (11, [(1, 3), (4, 4), (5, 5), (1, 6), (2, 9)], False),
        ]
        for n, cl, want in cases:
            self.assertEqual(reference(n, cl), want, (n, cl))
            self.assertEqual(pv.verify(n, cl)[0], want, (n, cl))
            self.assertEqual(pv.verify(n, cl, fast=True)[0], want, (n, cl))
            self.assertEqual(run_c(["-"], cert_bytes(n, cl))[0], 0 if want else 1, (n, cl))


class TestCorpus(unittest.TestCase):
    def test_sha256_pinned(self):
        man = load_manifest()
        on_disk = {f for f in os.listdir(DATA) if f != "manifest.json"}
        self.assertEqual(on_disk, set(man["files"]))
        for name, info in man["files"].items():
            self.assertEqual(_sha(os.path.join(DATA, name)), info["sha256"], name)

    def test_corpus_all_params(self):
        man = load_manifest()
        known = {(d["file"], d["params"]): d for d in man["known_differences"]}
        exit_of = {"ACCEPT": 0, "REJECT": 1, "MALFORMED": 2, "CANNOT_VERIFY": 2}
        checked = 0
        for name, info in sorted(man["files"].items()):
            if not info["expect"]:
                continue
            path = os.path.join(DATA, name)
            for pname, (args, H, M) in PARAMS.items():
                want = info["expect"][pname]
                if (name, pname) in known:
                    d = known[(name, pname)]
                    self.assertEqual(run_c(args + [path])[0], exit_of[d["c"]], name)
                    self.assertTrue(run_c(args + [path])[1].startswith(d["c"]), name)
                    for fast in ([], ["--fast"]):
                        self.assertEqual(run_py_inprocess(args + fast + [path])[0], exit_of[d["python"]], name)
                    continue
                code, out, err = run_c(args + [path])
                self.assertEqual(code, exit_of[want], f"C {name} {pname}: {out}")
                self.assertTrue(out.startswith(want), f"C {name} {pname}: {out}")
                self.assertEqual(err, "")
                for fast in ([], ["--fast"]):
                    code, out = run_py_inprocess(args + fast + [path])
                    self.assertEqual(code, exit_of[want], f"py{fast} {name} {pname}: {out}")
                    self.assertTrue(out.startswith(want), f"py{fast} {name} {pname}: {out}")
                checked += 1
        self.assertGreater(checked, 400)

    def test_python_cli_black_box(self):
        man = load_manifest()
        exit_of = {"ACCEPT": 0, "REJECT": 1, "MALFORMED": 2, "CANNOT_VERIFY": 2}
        names = sorted(n for n, i in man["files"].items() if i["expect"])
        if Opts.quick:
            names = names[::4]
        for name in names:
            want = man["files"][name]["expect"]["default"]
            code, out, err = run_py_subprocess([os.path.join(DATA, name)])
            self.assertEqual(code, exit_of[want], f"{name}: {out}{err}")
            self.assertEqual(err, "", name)

    def test_stream_sample(self):
        man = load_manifest()
        path = os.path.join(DATA, "stream_sample.jsonl")
        want = {int(k): v for k, v in man["stream_sample_expect"].items()}
        with open(path, "rb") as fh:
            lines = fh.read().split(b"\n")
        for runner in ("c", "py"):
            if runner == "c":
                code, out, err = run_c(["--stream", path])
            else:
                code, out = run_py_inprocess(["--stream", path])
            got = {}
            for line in out.splitlines():
                if line.startswith("line "):
                    k, rest = line[5:].split(": ", 1)
                    got[int(k)] = rest.split(":")[0].split(" ")[0]
            self.assertEqual(sorted(got.items()), sorted(want.items()), runner)
            self.assertEqual(code, 2, runner)
            self.assertIn("certificates=6 accept=2 reject=2 malformed=1 cannot_verify=1", out)
        self.assertEqual(len(lines), 9)


class TestCounts(unittest.TestCase):
    def test_bruteforce_counts(self):
        top = 24 if Opts.slow else 21
        for M, table in ((2, COUNTS_M2), (3, COUNTS_M3)):
            for n in range(3, top + 1):
                covers = all_covers(n, M)
                self.assertEqual(len(covers), table.get(n, 0), (M, n))
                for c in covers:
                    self.assertTrue(reference(n, c, 2, M), (n, c))

    def test_p05_covers_are_the_irdcs_covers_without_modulus_2(self):
        for n in range(17, 22):
            a = {tuple(c) for c in all_covers(n, 3)}
            b = {tuple(c) for c in all_covers(n, 2) if all(m != 2 for _, m in c)}
            self.assertEqual(a, b, n)

    def test_cpsat_counts(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("ortools not installed")
        for M, table in ((2, COUNTS_M2), (3, COUNTS_M3)):
            for n in range(3, 25):
                self.assertEqual(cpsat_count(n, M=M), table.get(n, 0), (M, n))

    def test_every_enumerated_cover_is_accepted(self):
        rng = random.Random(Opts.seed + 1)
        lines, want = [], []
        for n in range(11, 22):
            for M in (2, 3):
                for c in all_covers(n, M):
                    cl = [(a + rng.randint(-3, 3) * m, m) for a, m in c]
                    rng.shuffle(cl)
                    has2 = any(m == 2 for _, m in c)
                    self.assertEqual(pv.verify(n, cl)[0], not has2)
                    self.assertEqual(pv.verify(n, cl, fast=True)[0], not has2)
                    self.assertTrue(pv.verify(n, cl, min_modulus=2)[0])
                    self.assertEqual(p04.verify(n, [list(x) for x in cl], min_hits=2, min_modulus=3)[0], not has2)
                    lines.append(cert_bytes(n, cl))
                    want.append("REJECT" if has2 else "ACCEPT")
        cats, code, summary, err = c_stream(lines)
        self.assertEqual(mismatches(cats, want, lines), [])
        cats, code, summary, err = c_stream(lines, ["--min-modulus", "2"])
        self.assertEqual(set(cats), {"ACCEPT"})
        self.assertEqual(code, 0)


def mutants(n, classes, rng):
    """(kind, n', classes', must_reject) for a valid P05 cover."""
    cl = [tuple(c) for c in classes]
    r = len(cl)
    out = []

    def repl(i, c):
        x = list(cl)
        x[i] = c
        return x

    for i, (a, m) in enumerate(cl):
        out.append(("residue+1", n, repl(i, (a + 1, m)), True))
        out.append(("residue+k", n, repl(i, (a + rng.randrange(1, m) + m * rng.randint(-9, 9), m)), True))
        out.append(("drop", n, cl[:i] + cl[i + 1:], True))
        out.append(("modulus->2", n, repl(i, (a, 2)), True))
        out.append(("modulus+1", n, repl(i, (a, m + 1)), False))
        out.append(("modulus-1", n, repl(i, (a, m - 1)), False))
        out.append(("modulus random", n, repl(i, (a, rng.randint(-2, 2 * n))), False))
        j = rng.choice([k for k in range(r) if k != i])
        out.append(("duplicate modulus", n, repl(i, (a, cl[j][1])), True))
        out.append(("duplicate class", n, cl + [cl[i]], True))
        out.append(("residue swap", n, repl(i, (cl[j][0], m)), False))
    out.append(("n+1", n + 1, cl, False))
    out.append(("n-1", n - 1, cl, False))
    out.append(("n+random", n + rng.randint(2, 30), cl, False))
    out.append(("add class", n, cl + [(rng.randint(-50, 50), rng.randint(3, 2 * n))], False))
    out.append(("empty", n, [], True))
    return out


def representations(n, classes, rng):
    """Certificates that denote the same cover (must stay valid)."""
    cl = [tuple(c) for c in classes]
    out = []
    for _ in range(3):
        x = [(a + rng.choice([-1, 1]) * rng.randint(0, 10 ** rng.randint(1, 40)) * m, m) for a, m in cl]
        rng.shuffle(x)
        out.append(x)
    out.append([(n + 1 - a, m) for a, m in cl])            # reflection x -> n + 1 - x
    return out


class TestMutations(unittest.TestCase):
    def test_mutants_all_verifiers_agree(self):
        rng = random.Random(Opts.seed + 2)
        pos = positive_fixtures()
        if Opts.quick:
            pos = pos[::5]
        self.assertGreater(len(pos), 5)
        cases = []
        for name, n, cl in pos:
            for rep in representations(n, cl, rng):
                cases.append(("repr", n, rep, None, True))
            for kind, n2, cl2, must_reject in mutants(n, cl, rng):
                cases.append((kind, n2, cl2, must_reject, None))
        rejected_kinds = set()
        for pname in ("default", "M2", "H3"):
            args, H, M = PARAMS[pname]
            lines, want = [], []
            for kind, n2, cl2, must_reject, must_accept in cases:
                ref = reference(n2, cl2, H, M) if n2 >= 1 else False
                if pname == "default":
                    if must_reject:
                        self.assertFalse(ref, kind)
                        rejected_kinds.add(kind)
                    if must_accept:
                        self.assertTrue(ref, kind)
                cat = "ACCEPT" if ref else "REJECT"
                self.assertEqual(py_cat(n2, cl2, H, M, False), cat, (kind, n2, cl2, pname))
                self.assertEqual(py_cat(n2, cl2, H, M, True), cat, (kind, n2, cl2, pname))
                self.assertEqual(p04.verify(n2, [list(c) for c in cl2], min_hits=H, min_modulus=M)[0],
                                 ref, (kind, n2, cl2, pname))
                lines.append(cert_bytes(n2, cl2))
                want.append(cat)
            cats, code, summary, err = c_stream(lines, args)
            self.assertEqual(err, "")
            self.assertEqual(mismatches(cats, want, [c[:3] for c in cases]), [], f"C disagrees ({pname})")
        self.assertGreaterEqual(rejected_kinds, {"residue+1", "drop", "modulus->2", "duplicate modulus"})

    def test_random_inputs_vs_p04(self):
        rng = random.Random(Opts.seed + 3)
        count = 1500 if Opts.quick else 6000
        pos = positive_fixtures()
        lines, want = [], []
        n_acc = 0
        for i in range(count):
            if i % 3 == 0:        # a known cover, re-represented
                _, n, cl = rng.choice(pos)
                cl = rng.choice(representations(n, cl, rng))
            elif i % 3 == 1:      # near-cover: a mutant of a known cover
                _, n, cl = rng.choice(pos)
                kind, n, cl, _ = rng.choice(mutants(n, cl, rng))
            else:                 # unstructured
                n = rng.randint(1, 40)
                cl = [(rng.randint(-60, 60), rng.randint(-2, 45)) for _ in range(rng.randint(0, 9))]
            ok4 = p04.verify(n, [list(c) for c in cl], min_hits=2, min_modulus=3)[0] if n >= 1 else False
            ok5 = pv.verify(n, cl)[0]
            self.assertEqual(ok5, ok4, (n, cl))
            self.assertEqual(pv.verify(n, cl, fast=True)[0], ok4, (n, cl))
            self.assertEqual(reference(n, cl), ok4, (n, cl))
            n_acc += ok4
            lines.append(cert_bytes(n, cl))
            want.append("ACCEPT" if ok4 else "REJECT")
        cats, code, summary, err = c_stream(lines)
        self.assertEqual(mismatches(cats, want, lines), [])
        self.assertGreater(n_acc, count // 4)


class TestResidues(unittest.TestCase):
    def test_residues_any_sign_and_size(self):
        rng = random.Random(Opts.seed + 4)
        lines = []
        for k in [0, 1, -1, 2 ** 61, -(2 ** 61), 10 ** 18, -(10 ** 19), 2 ** 64, -(2 ** 64) - 1, 10 ** 50, -(10 ** 200)]:
            for i in range(len(TASK_N17)):
                cl = [tuple(c) for c in TASK_N17]
                a, m = cl[i]
                cl[i] = (a + k * m, m)
                self.assertTrue(pv.verify(17, cl)[0])
                lines.append(cert_bytes(17, cl))
                cl[i] = (a + k * m + rng.randrange(1, m), m)     # a different residue class
                self.assertFalse(pv.verify(17, cl)[0])
                lines.append(cert_bytes(17, cl))
        cats, code, summary, err = c_stream(lines)
        self.assertEqual(mismatches(cats, ["ACCEPT", "REJECT"] * (len(lines) // 2), lines), [])

    def test_int64_boundaries(self):
        # moduli near 2^63 are > n (at most one hit); residues at the int64 extremes
        big = 2 ** 63 - 1
        cases = [   # certificate, (py default, C default, py H1M1, C H1M1)
            (cert_bytes(3, [(1, big), (2, big - 1), (3, big - 2)]),
             ("REJECT", "REJECT", "ACCEPT", "ACCEPT")),
            (cert_bytes(3, [(1 - big, big), (2 + big, big - 1), (-(2 ** 63), 2 ** 63)]),
             ("REJECT", "REJECT", "REJECT", "CANNOT_VERIFY")),    # 2^63 does not fit: known difference
            (cert_bytes(2, [(-(2 ** 63) + 2, big), (2, 3)]),
             ("REJECT", "REJECT", "ACCEPT", "ACCEPT")),
            (cert_bytes(4, [(big, 4), (-(2 ** 63), 3), (2, 5)]),
             ("REJECT", "REJECT", "ACCEPT", "ACCEPT")),
            (cert_bytes(3, [(1, 2 ** 64), (2, 2 ** 64 + 1), (3, 3)]),
             ("REJECT", "REJECT", "ACCEPT", "CANNOT_VERIFY")),
            (cert_bytes(3, [(1, 2 ** 64), (2, 2 ** 64), (3, 3)]),
             ("REJECT", "REJECT", "REJECT", "REJECT")),           # duplicate huge moduli
        ]
        for data, (pyd, cd, py1, c1) in cases:
            for pname, pw, cw in (("default", pyd, cd), ("H1M1", py1, c1)):
                args, H, M = PARAMS[pname]
                self.assertEqual(py_line_category(data, H, M), pw, (data, pname))
                self.assertEqual(py_line_category(data, H, M, fast=False), pw, (data, pname))
                self.assertEqual(run_c(args + ["-"], data)[1].split(":")[0].split(" ")[0], cw, (data, pname))


def known_c_difference(line, H, c_cat, py_cat):
    """The one documented difference: a modulus >= 2^63 with --min-hits <= 1."""
    if H > 1 or c_cat != "CANNOT_VERIFY" or py_cat not in ("ACCEPT", "REJECT"):
        return False
    n, classes = pv.parse_certificate(line)
    return any(m >= 2 ** 63 for _, m in classes)


class TestJsonFuzz(unittest.TestCase):
    ALPHABET = (b'{}[],:"\\ -+.eE0123456789ntrufalsNI\t\r\x00\x01\x1f\x7f'
                b'\x80\xbf\xc0\xc2\xe0\xed\xef\xf0\xf4\xf5\xff')
    TOKENS = [b'"n":1,', b'"n":17', b',"classes":[]', b'[', b']', b'{', b'}', b',', b'-', b'0', b'1e5',
              b'.5', b'true', b'null', b'\\u00', b'\\ud800', b'\\ud83d\\ude00', "é".encode(),
              b'\xed\xa0\x80', b'\xef\xbb\xbf', b'NaN', b'"', b'\\', b'9223372036854775808',
              b'-9223372036854775809', b'[3,4]', b'[[5,12]]', b'"\\u006e"', b'  ']

    def mutate(self, data, rng):
        data = bytearray(data)
        for _ in range(rng.choice([1, 1, 1, 2, 3])):
            op = rng.randrange(5)
            pos = rng.randint(0, len(data))
            if op == 0 and data:
                data[min(pos, len(data) - 1)] = rng.choice(self.ALPHABET)
            elif op == 1:
                data[pos:pos] = bytes([rng.choice(self.ALPHABET)])
            elif op == 2:
                data[pos:pos] = rng.choice(self.TOKENS)
            elif op == 3 and data:
                del data[pos:pos + rng.randint(1, 4)]
            elif data:
                j = rng.randint(0, len(data))
                data[pos:pos] = data[min(pos, j):max(pos, j)][:12]
        return bytes(data)

    def corpus(self):
        out = []
        for name in sorted(load_manifest()["files"]):
            if name.endswith(".jsonl") or name.startswith("irdcs") or name == "bad_depth_huge.json":
                continue
            with open(os.path.join(DATA, name), "rb") as fh:
                data = fh.read()
            if len(data) < 3000:
                out.append(data.replace(b"\n", b" "))
        return out

    def test_stream_fuzz_c_matches_python(self):
        rng = random.Random(Opts.seed + 5)
        base = self.corpus()
        count = 4000 if Opts.quick else 30000
        lines = []
        while len(lines) < count:
            m = self.mutate(rng.choice(base), rng)
            if b"\n" not in m:
                lines.append(m)
        for pname in ("default", "H1M1"):
            args, H, M = PARAMS[pname]
            want = [py_line_category(x, H, M) for x in lines]
            cats, code, summary, err = c_stream(lines, args)
            self.assertEqual(err, "")
            bad = [(lines[i], cats[i], want[i]) for i in range(len(lines))
                   if cats[i] != want[i] and not known_c_difference(lines[i], H, cats[i], want[i])]
            self.assertEqual(bad[:5], [], f"{len(bad)} disagreements ({pname})")
        self.assertGreater(want.count("MALFORMED"), count // 10)
        self.assertGreater(want.count("ACCEPT") + want.count("REJECT"), count // 20)

    def test_file_mode_fuzz(self):
        rng = random.Random(Opts.seed + 6)
        base = self.corpus()
        count = 60 if Opts.quick else 250
        for _ in range(count):
            data = self.mutate(rng.choice(base), rng)
            want = pv.check_bytes(data)[0]
            code, out, err = run_c(["-"], data)
            self.assertEqual(err, "")
            self.assertTrue(out.startswith(want), (data, out, want))


class TestStream(unittest.TestCase):
    def test_100k_certificates_one_process(self):
        rng = random.Random(Opts.seed + 7)
        total = 20000 if Opts.quick else 100000
        pos = positive_fixtures()
        pool = []
        for name, n, cl in pos:
            for rep in representations(n, cl, rng):
                pool.append(cert_bytes(n, rep))
            for kind, n2, cl2, _ in mutants(n, cl, rng):
                pool.append(cert_bytes(n2, cl2))
            pool.append(cert_bytes(n, cl)[:-5])                    # truncated
            pool.append(cert_bytes(n, cl).replace(b"]]", b"],]"))  # trailing comma
        lines = [rng.choice(pool) for _ in range(total)]
        t = time.time()
        cats, code, summary, err = c_stream(lines, ["--quiet"])
        c_time = time.time() - t
        self.assertEqual(err, "")
        # --quiet prints only non-ACCEPT lines
        cats = [c or "ACCEPT" for c in cats]
        cache = {}
        want = []
        for x in lines:
            if x not in cache:
                cache[x] = py_line_category(x, fast=True)
            want.append(cache[x])
        self.assertEqual(mismatches(cats, want, lines), [])
        n_acc = want.count("ACCEPT")
        self.assertIn(f"certificates={total} accept={n_acc} ", summary)
        self.assertGreater(n_acc, total // 50)
        self.assertLess(c_time, 60, f"C stream took {c_time:.1f}s")
        print(f"\n  [stream] {total} certificates verified by one C process in {c_time:.2f}s "
              f"({n_acc} accepted)", file=sys.stderr)

    def test_empty_stream_and_cli(self):
        for runner in ("c", "py"):
            def run(args, data=None):
                if runner == "c":
                    return run_c(args, data)[0]
                return run_py_subprocess(args, data)[0]
            self.assertEqual(run(["--stream", "-"], b""), 2)
            self.assertEqual(run(["--stream", "-"], b"\n \n\t\n"), 2)
            self.assertEqual(run(["--stream", "-"], cert_bytes(17, TASK_N17) + b"\n"), 0)
            self.assertEqual(run(["--stream", "--quiet", "-"], cert_bytes(17, TASK_N17)), 0)
            self.assertEqual(run(["--min-hits=2", "--min-modulus=3", "-"], cert_bytes(17, TASK_N17)), 0)
            self.assertEqual(run(["--min-hits", "3", "-"], cert_bytes(17, TASK_N17)), 1)
            self.assertEqual(run(["--max-n", "16", "-"], cert_bytes(17, TASK_N17)), 2)
            self.assertEqual(run(["--max-n", "17", "-"], cert_bytes(17, TASK_N17)), 0)
            self.assertEqual(run(["--min-modulus", "0", "-"], cert_bytes(17, TASK_N17)), 2)
            self.assertEqual(run(["--min-hits", "x", "-"], cert_bytes(17, TASK_N17)), 2)
            self.assertEqual(run(["--bogus", "-"], cert_bytes(17, TASK_N17)), 2)
            self.assertEqual(run([os.path.join(DATA, "does_not_exist.json")]), 2)
            self.assertEqual(run([]), 2)


class TestLargeN(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(DATA, "irdcs_bases_17_34.json")) as fh:
            cls.bases = json.load(fh)["bases"]
        cls.tmp = tempfile.mkdtemp(prefix="p05_large_", dir=BUILD)

    def write(self, n, cl):
        path = os.path.join(self.tmp, f"c{n}_{len(cl)}.json")
        with open(path, "wb") as fh:
            fh.write(cert_bytes(n, cl))
        return path

    def test_bases_and_doubling(self):
        for L, c in self.bases.items():
            self.assertTrue(reference(int(L), c, 2, 2), L)
        for n in list(range(17, 400)) + [1000, 4097, 65535]:
            cl = doubling_cover(n, self.bases)
            self.assertTrue(pv.verify(n, cl, min_modulus=2, fast=True)[0], n)
            if n < 120:
                self.assertTrue(reference(n, cl, 2, 2), n)

    def test_large_doubling_covers(self):
        sizes = [10 ** 5, 10 ** 6, 10 ** 7 + 3, 10 ** 8]
        for n in sizes:
            cl = doubling_cover(n, self.bases)
            path = self.write(n, cl)
            t = time.time()
            code, out, err = run_c(["--min-modulus", "2", path])
            ct = time.time() - t
            self.assertEqual(code, 0, out)
            self.assertEqual(run_c([path])[0], 1)                      # modulus 2 < 3
            self.assertIn("modulus < 3", run_c([path])[1])
            if n <= 10 ** 7 or Opts.big:
                self.assertTrue(pv.verify(n, cl, min_modulus=2, fast=True)[0], n)
            if n <= 10 ** 5:
                self.assertTrue(pv.verify(n, cl, min_modulus=2)[0], n)   # definition-only
            print(f"\n  [large] n={n}: r={len(cl)} C accepted (M=2) in {ct:.2f}s", file=sys.stderr)

    def test_large_mutations_exact_counts(self):
        for n in [10 ** 6 + 1, 10 ** 8] if not Opts.quick else [10 ** 6 + 1]:
            cl = doubling_cover(n, self.bases)
            # odd class moved to the evens: every odd x uncovered, every even x covered twice
            bad = [(0, 2)] + cl[1:]
            code, out, err = run_c(["--min-modulus", "2", self.write(n, bad)])
            self.assertEqual(code, 1)
            self.assertIn(f"{(n + 1) // 2} integers of [1, {n}] are uncovered", out)
            self.assertIn(f"{n // 2} integers of [1, {n}] are covered more than once", out)
            self.assertIn("x = 1 satisfies no congruence", out)
            if n <= 10 ** 7 or Opts.big:
                reasons = pv.verify(n, bad, min_modulus=2, fast=True)[1]
                self.assertIn(f"{(n + 1) // 2} integers of [1, {n}] are uncovered", reasons)
                self.assertIn(f"{n // 2} integers of [1, {n}] are covered more than once", reasons)
            # extend n by one: both verifiers must agree
            ext = self.write(n + 1, cl)
            c_code = run_c(["--min-modulus", "2", ext])[0]
            if n <= 10 ** 7 or Opts.big:
                self.assertEqual(c_code, 0 if pv.verify(n + 1, cl, min_modulus=2, fast=True)[0] else 1)
            # a deep class shifted by one residue: its hits become uncovered, the new ones doubled
            i = max(range(len(cl)), key=lambda k: cl[k][1] if (n - (cl[k][0] - 1) % cl[k][1] - 1) // cl[k][1] >= 1 else 0)
            a, m = cl[i]
            h_old = len(range((a - 1) % m + 1, n + 1, m))
            h_new = len(range(a % m + 1, n + 1, m))
            shifted = list(cl)
            shifted[i] = (a + 1, m)
            code, out, err = run_c(["--min-modulus", "2", self.write(n, shifted)])
            self.assertEqual(code, 1)
            self.assertIn(f"{h_old} integers of [1, {n}] are uncovered", out)
            if h_new:
                self.assertIn(f"{h_new} integers of [1, {n}] are covered more than once", out)


class TestAsan(unittest.TestCase):
    def test_sanitizers(self):
        exe = os.path.join(BUILD, "p05_verify_asan")
        r = subprocess.run(["gcc", "-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                            "-fno-omit-frame-pointer", "-Wall", "-Wextra", "-o", exe, C_SRC],
                           capture_output=True, text=True)
        if r.returncode != 0:
            self.skipTest("sanitizer build unavailable: " + r.stderr[:200])
        man = load_manifest()
        for name in sorted(man["files"]):
            for args in ([], ["--min-hits", "1", "--min-modulus", "1"], ["--stream"]):
                code, out, err = run_c(args + [os.path.join(DATA, name)], binary=exe)
                self.assertIn(code, (0, 1, 2), name)
                self.assertEqual(err, "", f"{name}: {err[:2000]}")
        fz = TestJsonFuzz()
        rng = random.Random(Opts.seed + 8)
        base = fz.corpus()
        lines = []
        while len(lines) < (2000 if Opts.quick else 10000):
            m = fz.mutate(rng.choice(base), rng)
            if b"\n" not in m:
                lines.append(m)
        cats, code, summary, err = c_stream(lines, binary=exe)
        self.assertEqual(err, "")
        self.assertEqual(mismatches(cats, [py_line_category(x) for x in lines], lines), [])


# -------------------------------------------------------------------- main --

def main():
    argv = [sys.argv[0]]
    regen = False
    for a in sys.argv[1:]:
        if a == "--quick":
            Opts.quick = True
        elif a == "--big":
            Opts.big = True
        elif a == "--slow":
            Opts.slow = True
        elif a == "--regenerate":
            regen = True
        elif a.startswith("--seed="):
            Opts.seed = int(a.split("=", 1)[1])
        else:
            argv.append(a)
    if regen:
        regenerate()
        return 0
    prog = unittest.main(argv=argv, exit=False, verbosity=2)
    return 0 if prog.result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
