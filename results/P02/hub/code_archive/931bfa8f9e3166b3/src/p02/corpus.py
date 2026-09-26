#!/usr/bin/env python3
"""P02 corpus: canonical forms, verified append-only stores, novelty flags, run ledger.

This module is the storage layer of the P02 production search (``src/p02/miner.py``,
``src/p02/clique.py``; documentation in ``src/p02/MINER_README.md``).  It needs only the
standard library, plus gcc and GMP to build verifier B on first use.

Canonical form
--------------
A rational tuple is a set of reduced Fractions.  {a_i} is a Diophantine tuple iff {-a_i}
is one (the products a_i a_j do not change), so the two are identified:

    canonical(S) = min(sorted(S), sorted(-S))      (lexicographic, comparing values)

``key_of(S)`` is the canonical tuple written as "p/q,p/q,...".  An all-positive set has
an all-negative canonical form (its sorted negation starts lower).  Compound objects use
one common sign for all their parts:
  * almost-septuple (Q; x, y): the 7-set determines Q and {x, y} (the unique pair with
    x*y+1 not a square), so its key is the key of the 7-set, and Q, x, y are stored in the
    orientation of the canonical 7-set;
  * quintuple / quadruple with an extension set X: key = key(base) + "|" + X, with X in the
    orientation of the canonical base (for a base with base = -base, the orientation that
    makes sorted X smaller).
A set of odd size cannot equal its negation (0 is excluded), so only quadruples and
sextuples can be sign-symmetric.

Stores (``<root>/corpus/``; one JSON object per line; append-only; every writer holds an
exclusive ``flock`` while appending, and re-reads lines appended by other processes first,
so the key index deduplicates across processes):

    sextuples.jsonl          type "sextuple"
    almost_septuples.jsonl   type "almost_septuple"
    quintuples_multi.jsonl   type "quintuple_multi"  (a quintuple with >= 3 sextuple extensions)
    quadruple_graphs.jsonl   type "quadruple_graph"  (quadruple, extension set, compatibility edges)
    anomalies.jsonl          records that failed verification (never expected: each is a bug report)

Only records verified by both verifiers go to ``<root>/corpus/``.  A Corpus made with
verify_c=False (testing only) writes to ``<root>/corpus_unverified/`` instead, and a record in
the verified stores without an ok verification is not taken as present (it is verified
and stored again); ``--summary`` counts such records as "unverified".

Septuple candidates go to ``<root>/candidates/``: ``candidates.jsonl`` (one line each) and,
per candidate, ``SEPTUPLE_CANDIDATE_<id>.json`` (the full output of both verifiers, under the
default options and under --strict) with the certificate ``SEPTUPLE_CANDIDATE_<id>.cert.json``.
A 7-set flagged by the search but rejected by the verifiers (possible only with a broken
or mocked extension oracle) is written as ``FLAGGED_REJECTED_<id>.json`` instead.

Verification
------------
Every stored object is checked by BOTH repository verifiers, and the verdicts are
recorded in the object ("verification"):
  * verifier A (verifiers/p02_verify.py) in process, on the exact certificate bytes, when
    the object is added (``verify_bytes``, i.e. the full JSON parser path);
  * verifier B (verifiers/p02_verify.c, C+GMP) in batch with ``--stream --size any --quiet``
    when the pending objects are flushed.  The binary is built on first use from the
    repository source into $TMPDIR/p02_verify_<sha16 of the source> (override with the
    environment variable P02_C_VERIFIER).
The certificates of an object and the verdict each must get:
    sextuple           the 6-set: ACCEPT (or ACCEPT_ZERO_SQUARE, flagged)
    almost_septuple    Q + [x, y]: REJECT, reason NOT_SQUARE, at exactly the pair (6, 7)
    quintuple_multi    Q (accept); Q + [x] for every x (accept); [x, y] for every pair of X:
                       accept iff x*y+1 is a square, else REJECT at exactly (1, 2)
    quadruple_graph    Q4; Q4 + [x]; every pair [x, y] of X, as above (so the edge set is
                       verified in both directions)
An object is stored iff every certificate gets its expected verdict from both verifiers.
Otherwise it goes to anomalies.jsonl with the failing verdicts.

Novelty: ``novel`` is true iff the canonical key is neither among the objects of
``src/p02/known.py`` (21 sextuples, 5 almost-septuples, the classical quadruples and
quintuples, the two multi-extension quadruples) nor in the public third-party lists of
``results/P02/public/`` (``src/p02/public_known.py``: Rathbun's 2001 sextuples, the sextuples,
almost-septuples and multi-extension quadruples of Dujella's ratio.html, and the almost-septuples
they imply).  A stored record is also new to the corpus (the stores deduplicate by key), so
``novel`` = not in known.py, not in the corpus, not public.  ``known_as`` names the known.py
object and ``public_as`` the public source (None if not public).  Records written before
2026-09-26 computed ``novel`` against known.py only; ``--summary`` counts those that are public
("novel_but_public").  "Novel" means only "not known to this repository"; a web-enabled
prior-art check is still required (frozen statement, section 6).

Provenance (field "provenance" of every record): source ("miner:Q5", "miner:Q4",
"known.py", "seedfile", "clique", ...), parent object (type and key), search_id, run_id,
unit_index, git commit, command line, and for engine-derived objects the triple used,
its rank bounds, certified flag and radius (requested and certified).  run_id refers to
a line of ``<root>/runs.jsonl`` with the code hashes, the code files modified since the
commit, library versions (the miner adds PARI's own version), and "code_archive": each
modified code file is copied to ``<root>/code_archive/<sha16>/<path>`` (once per content
hash), so the code of every run stays recoverable.

Ledger (``<root>/ledger.jsonl``): one line per miner work unit; see miner.py.

Usage:
    python3 -m src.p02.corpus --summary            # counts per store (novel / zero-square)
    python3 -m src.p02.corpus --audit              # re-verify every stored record with both verifiers
    python3 -m src.p02.corpus --root DIR --summary
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import hashlib
import importlib.util
import json
import math
import os
import platform
import re
import shlex
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from itertools import combinations
from math import isqrt
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

REPO = Path(__file__).resolve().parents[2]
DEFAULT_ROOT = REPO / "results" / "P02"
PY_VERIFIER = REPO / "verifiers" / "p02_verify.py"
C_VERIFIER_SRC = REPO / "verifiers" / "p02_verify.c"

STORE_FILES = {
    "sextuple": "sextuples.jsonl",
    "almost_septuple": "almost_septuples.jsonl",
    "quintuple_multi": "quintuples_multi.jsonl",
    "quadruple_graph": "quadruple_graphs.jsonl",
}
ANOMALIES_FILE = "anomalies.jsonl"
CORPUS_DIR = "corpus"                  # the verified stores
UNVERIFIED_DIR = "corpus_unverified"   # records written with verifier B skipped (testing only)
CANDIDATES_FILE = "candidates.jsonl"
ACCEPTS = ("ACCEPT", "ACCEPT_ZERO_SQUARE")

# ----------------------------------------------------------------------------
# rationals, canonical forms, keys
# ----------------------------------------------------------------------------
_Q_RE = re.compile(r"([+-]?)([0-9]+)(?:/([+-]?)([0-9]+))?")


def to_fraction(v) -> Fraction:
    """Fraction from an int, a Fraction or a string "p", "p/q" (ASCII digits, optional signs,
    nonzero denominator).  Floats, bools and anything else raise ValueError."""
    if isinstance(v, bool):
        raise ValueError("not a rational: %r" % (v,))
    if isinstance(v, (int, Fraction)):
        return Fraction(v)
    if not isinstance(v, str):
        raise ValueError("not a rational (int, Fraction or str expected): %r" % (v,))
    m = _Q_RE.fullmatch(v.strip())
    if not m:
        raise ValueError("not a rational of the form p or p/q: %r" % (v,))
    s1, n, s2, d = m.groups()
    num = -int(n) if s1 == "-" else int(n)
    den = 1 if d is None else (-int(d) if s2 == "-" else int(d))
    if den == 0:
        raise ValueError("zero denominator: %r" % (v,))
    return Fraction(num, den)


def fmt(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def fracs(elements: Iterable) -> List[Fraction]:
    return [to_fraction(v) for v in elements]


def canonical(elements: Iterable) -> Tuple[Fraction, ...]:
    """min(sorted(S), sorted(-S)), lexicographic by value.  Duplicates are kept (not a set op)."""
    xs = sorted(fracs(elements))
    ns = sorted(-x for x in xs)
    return tuple(ns) if ns < xs else tuple(xs)


def canonical_sign(elements: Iterable) -> int:
    """+1 if canonical(S) = sorted(S), else -1 (sorted(S) = sorted(-S) gives +1)."""
    xs = sorted(fracs(elements))
    return -1 if sorted(-x for x in xs) < xs else 1


def is_sign_symmetric(elements: Iterable) -> bool:
    xs = sorted(fracs(elements))
    return xs == sorted(-x for x in xs)


def key_str(xs: Iterable) -> str:
    return ",".join(fmt(x) for x in xs)


def key_of(elements: Iterable) -> str:
    """The canonical key of a tuple: its canonical form written as "p/q,p/q,..."."""
    return key_str(canonical(elements))


def parse_key(key: str) -> Tuple[Fraction, ...]:
    """Inverse of key_str for a plain tuple key (no "|")."""
    return tuple(to_fraction(s) for s in key.split(",")) if key else ()


def key_hash(key: str) -> int:
    """128-bit integer digest of a key (used for the miner's seen-sets)."""
    return int.from_bytes(hashlib.blake2b(key.encode(), digest_size=16).digest(), "big")


def short_id(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def canonical_almost(quintuple: Sequence, x, y) -> Tuple[Tuple[Fraction, ...], Fraction, Fraction, str]:
    """(Q, x, y, key) of an almost-septuple, in the orientation of the canonical 7-set; x < y."""
    q = fracs(quintuple)
    x, y = to_fraction(x), to_fraction(y)
    s = canonical_sign(q + [x, y])
    Q = tuple(sorted(s * v for v in q))
    x2, y2 = sorted((s * x, s * y))
    return Q, x2, y2, key_of(q + [x, y])


def canonical_with_extensions(base: Sequence, exts: Sequence
                              ) -> Tuple[Tuple[Fraction, ...], Tuple[Fraction, ...], int, str]:
    """(base', X', sign, key): base and extension set in the canonical orientation of the base.

    For a sign-symmetric base the orientation that makes sorted X lexicographically smaller
    is used.  key = key(base) + "|" + key_str(X').
    """
    b = fracs(base)
    X = fracs(exts)
    if is_sign_symmetric(b):
        cands = [(tuple(sorted(s * v for v in X)), s) for s in (1, -1)]
        Xc, s = min(cands)
    else:
        s = canonical_sign(b)
        Xc = tuple(sorted(s * v for v in X))
    B = tuple(sorted(s * v for v in b))
    return B, Xc, s, key_of(b) + "|" + key_str(Xc)


def naive_height(x) -> float:
    """log max(|num|, den) of a rational (natural log)."""
    x = Fraction(x)
    return math.log(max(abs(x.numerator), x.denominator))


def max_naive_height(elements: Iterable) -> float:
    return max(naive_height(x) for x in elements)


# ----------------------------------------------------------------------------
# exact tests (own code: Fraction + isqrt)
# ----------------------------------------------------------------------------
def is_square_q(q) -> bool:
    """q a rational square (0 = 0^2 included)."""
    q = Fraction(q)
    if q < 0:
        return False
    n, d = q.numerator, q.denominator
    r, s = isqrt(n), isqrt(d)
    return r * r == n and s * s == d


def pair_ok(x, y) -> bool:
    return is_square_q(Fraction(x) * Fraction(y) + 1)


def is_diophantine(elements: Iterable) -> bool:
    """Nonzero, pairwise distinct by value, every x*y+1 a rational square (0 accepted)."""
    xs = fracs(elements)
    if any(x == 0 for x in xs) or len(set(xs)) != len(xs):
        return False
    return all(pair_ok(u, w) for u, w in combinations(xs, 2))


def failing_pairs(elements: Sequence) -> List[Tuple[int, int]]:
    xs = fracs(elements)
    return [(i, j) for i, j in combinations(range(len(xs)), 2) if not pair_ok(xs[i], xs[j])]


# ----------------------------------------------------------------------------
# verifiers
# ----------------------------------------------------------------------------
_PYV = None


def py_verifier():
    """verifiers/p02_verify.py, loaded as a module (it is standard-library only)."""
    global _PYV
    if _PYV is None:
        spec = importlib.util.spec_from_file_location("p02_verify_A_corpus", str(PY_VERIFIER))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _PYV = mod
    return _PYV


def cert_bytes(elements: Sequence) -> bytes:
    """The certificate {"elements": [...]} in the verifiers' format (one line, no newline)."""
    return json.dumps({"elements": [fmt(x) for x in elements]}, separators=(",", ":")).encode()


def _summary_from_lines(lines: Sequence[str]) -> dict:
    for line in reversed(lines):
        if line.startswith("P02_SUMMARY "):
            return json.loads(line[len("P02_SUMMARY "):])
    raise RuntimeError("verifier output has no P02_SUMMARY line")


_SUMMARY_FIELDS = ("verifier", "verdict", "exit", "m", "flags", "reasons", "nonsquare_list",
                   "zero_square_list", "error")


def _slim(summary: dict) -> dict:
    return {k: summary[k] for k in _SUMMARY_FIELDS if k in summary}


def verify_py(elements: Sequence, size: Optional[int] = None, strict: bool = False) -> dict:
    """Verifier A in process on the certificate bytes; returns the P02_SUMMARY dict (slim)."""
    mod = py_verifier()
    code, lines = mod.verify_bytes(cert_bytes(elements), size=size, strict=strict, quiet=True)
    s = _slim(_summary_from_lines(lines))
    if s.get("exit") != code:
        raise RuntimeError("verifier A: exit code and summary disagree")
    return s


_CBIN: Optional[str] = None


def _sha256_file(path) -> Optional[str]:
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def c_verifier_binary() -> str:
    """Path of verifier B, built on first use (gcc -O2 -std=c99 ... -lgmp) into $TMPDIR.

    The file name carries the SHA-256 prefix of the source, so a changed source is rebuilt.
    P02_C_VERIFIER overrides the path (it must be an executable built from the same source).
    """
    global _CBIN
    if _CBIN is not None and os.path.exists(_CBIN):
        return _CBIN
    env = os.environ.get("P02_C_VERIFIER")
    if env:
        if not os.access(env, os.X_OK):
            raise RuntimeError("P02_C_VERIFIER=%s is not executable" % env)
        _CBIN = env
        return env
    sha = _sha256_file(C_VERIFIER_SRC)
    if sha is None:
        raise RuntimeError("cannot read %s" % C_VERIFIER_SRC)
    path = os.path.join(tempfile.gettempdir(), "p02_verify_%s" % sha[:16])
    if not os.access(path, os.X_OK):
        tmp = "%s.build.%d" % (path, os.getpid())
        p = subprocess.run(["gcc", "-O2", "-std=c99", "-o", tmp, str(C_VERIFIER_SRC), "-lgmp"],
                           capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            raise RuntimeError("building verifier B failed: %s" % p.stderr[-2000:])
        os.replace(tmp, path)
    _CBIN = path
    return path


def verify_c_batch(certs: Sequence[Sequence], binary: Optional[str] = None) -> List[dict]:
    """Verifier B on many certificates in one ``--stream --size any --quiet`` call.

    Returns one slim summary per certificate, in order.  Raises RuntimeError if the output
    cannot be matched to the input (wrong count, missing summary).
    """
    if not certs:
        return []
    binary = binary or c_verifier_binary()
    data = b"\n".join(cert_bytes(c) for c in certs) + b"\n"
    p = subprocess.run([binary, "--stream", "--size", "any", "--quiet", "-"], input=data,
                       capture_output=True, timeout=3600)
    if p.returncode not in (0, 1, 3):
        raise RuntimeError("verifier B --stream exit %d: %s" % (p.returncode, p.stderr[-2000:]))
    out: Dict[int, dict] = {}
    current = None
    stream_summary = None
    for line in p.stdout.decode().splitlines():
        if line.startswith("=== certificate "):
            current = int(line.split()[2])
        elif line.startswith("P02_SUMMARY ") and current is not None:
            out[current] = _slim(json.loads(line[len("P02_SUMMARY "):]))
            current = None
        elif line.startswith("P02_STREAM_SUMMARY "):
            stream_summary = json.loads(line[len("P02_STREAM_SUMMARY "):])
    if stream_summary is None or stream_summary.get("certificates") != len(certs) \
            or sorted(out) != list(range(1, len(certs) + 1)):
        raise RuntimeError("verifier B --stream output does not match its %d inputs" % len(certs))
    return [out[i] for i in range(1, len(certs) + 1)]


def verifier_full_output(elements: Sequence, strict: bool = False, size: Optional[int] = 7) -> dict:
    """Full text output of both verifiers on one certificate (used for septuple candidates)."""
    mod = py_verifier()
    code_a, lines_a = mod.render(cert_bytes(elements), size=size, strict=strict)
    args = ([] if size is None else ["--size", str(size)]) if size != 7 else []
    if size is None:
        args = ["--size", "any"]
    if strict:
        args.append("--strict")
    with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as fh:
        fh.write(cert_bytes(elements) + b"\n")
        path = fh.name
    try:
        p = subprocess.run([c_verifier_binary()] + args + [path], capture_output=True, timeout=600)
    finally:
        os.unlink(path)
    out_b = p.stdout.decode()
    return {"strict": strict, "size": size,
            "A": {"exit": code_a, "output": "\n".join(lines_a) + "\n",
                  "summary": _summary_from_lines(lines_a)},
            "B": {"exit": p.returncode, "output": out_b, "stderr": p.stderr.decode(),
                  "summary": _summary_from_lines(out_b.splitlines()) if "P02_SUMMARY" in out_b
                  else None}}


def meets(summary: Optional[dict], expect: dict) -> bool:
    """Does a verifier summary match the expectation {"kind": "accept"|"reject_only", "m", "pairs"}?"""
    if summary is None or summary.get("m") != expect["m"]:
        return False
    if expect["kind"] == "accept":
        return summary.get("verdict") in ACCEPTS
    if expect["kind"] == "reject_only":
        return (summary.get("verdict") == "REJECT" and summary.get("reasons") == ["NOT_SQUARE"]
                and summary.get("nonsquare_list") == expect["pairs"])
    raise ValueError(expect["kind"])


def _accept(m: int) -> dict:
    return {"kind": "accept", "m": m}


def _reject_only(m: int, pairs: List[List[int]]) -> dict:
    return {"kind": "reject_only", "m": m, "pairs": pairs}


# ----------------------------------------------------------------------------
# provenance
# ----------------------------------------------------------------------------
CODE_FILES = ("src/p02/corpus.py", "src/p02/miner.py", "src/p02/clique.py", "src/p02/extend.py",
              "src/p02/mw.py", "verifiers/p02_verify.py", "verifiers/p02_verify.c")


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _git(*args) -> Optional[str]:
    """stdout of a git command in the repository, unmodified (None on failure).  Callers strip
    what they need: the porcelain status format starts with a significant space."""
    try:
        p = subprocess.run(["git", *args], cwd=str(REPO), capture_output=True, text=True, timeout=30)
        return p.stdout if p.returncode == 0 else None
    except Exception:  # pragma: no cover
        return None


def porcelain_z_paths(out: str) -> List[str]:
    """The paths in the output of ``git status --porcelain -z``: NUL-separated entries
    "XY path" (X, Y status letters or spaces); a rename or copy entry is followed by an
    entry holding its source path, which is skipped."""
    paths = []
    parts = out.split("\0")
    i = 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        xy, path = entry[:2], entry[3:]
        paths.append(path)
        if "R" in xy or "C" in xy:
            i += 1
    return sorted(set(paths))


def archive_code(root, files: Sequence[str]) -> Dict[str, str]:
    """Copy each repository file to <root>/code_archive/<sha16>/<path>, once per content hash
    (sha16 = the SHA-256 prefix recorded in the runs registry).  Used for code files that
    differ from the git commit, so that every run's code stays recoverable.  Returns
    {path: archived path relative to root}; unreadable files are skipped."""
    out = {}
    root = Path(root)
    for f in files:
        try:
            data = (REPO / f).read_bytes()
        except OSError:
            continue
        sha = hashlib.sha256(data).hexdigest()[:16]
        dest = root / "code_archive" / sha / f
        if not dest.exists():
            _atomic_write(dest, data)
        out[f] = str(dest.relative_to(root))
    return out


_BASE: Optional[dict] = None


def base_provenance() -> dict:
    """Process-level provenance (computed once): commit, modified code files, code hashes,
    command line, versions, host.  Records carry git_commit and command; the rest is in
    the runs registry (<root>/runs.jsonl)."""
    global _BASE
    if _BASE is None:
        status = _git("status", "--porcelain", "-z", "--", *CODE_FILES)
        head = _git("rev-parse", "HEAD")
        _BASE = {
            "git_commit": None if head is None else head.strip(),
            "code_files_modified_since_commit": None if status is None else porcelain_z_paths(status),
            "code_sha256": {f: (_sha256_file(REPO / f) or "")[:16] for f in CODE_FILES},
            "command": shlex.join(sys.argv),
            "cwd": os.getcwd(),
            "python": sys.version.split()[0],
            "host": platform.node(),
            "pid": os.getpid(),
            "started_utc": utc_now(),
        }
    return dict(_BASE)


def new_run_id(prefix: str = "run") -> str:
    return "%s-%s-%d-%s" % (prefix, datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
                            os.getpid(), os.urandom(3).hex())


# ----------------------------------------------------------------------------
# append-only JSONL files with cross-process locking
# ----------------------------------------------------------------------------
def append_lines_locked(path: Path, lines: Sequence[bytes], fsync: bool = True) -> int:
    """Append complete lines under an exclusive flock; returns the file size afterwards.

    A torn last line left by a crashed writer (no final newline) is terminated first, so it
    stays one unparsable line instead of corrupting the next record.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "ab") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            size = os.fstat(fh.fileno()).st_size
            prefix = b""
            if size:
                with open(path, "rb") as rf:
                    rf.seek(size - 1)
                    if rf.read(1) != b"\n":
                        prefix = b"\n"
            blob = prefix + b"".join(line.rstrip(b"\n") + b"\n" for line in lines)
            if blob:
                fh.write(blob)
                fh.flush()
                if fsync:
                    os.fsync(fh.fileno())
            return os.fstat(fh.fileno()).st_size
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def read_jsonl(path: Path, start: int = 0) -> Iterator[Tuple[int, dict]]:
    """(offset, object) for every complete, parsable line from byte offset ``start``."""
    try:
        fh = open(path, "rb")
    except FileNotFoundError:
        return
    with fh:
        fh.seek(start)
        off = start
        for line in fh:
            if not line.endswith(b"\n"):
                break
            here = off
            off += len(line)
            if not line.strip():
                continue
            try:
                yield here, json.loads(line)
            except ValueError:
                continue


def verified_ok(rec: dict) -> bool:
    """Did both verifiers give every certificate of the record its expected verdict?"""
    v = rec.get("verification") if isinstance(rec, dict) else None
    return isinstance(v, dict) and v.get("ok") is True


class Store:
    """One append-only JSONL store with an in-memory key index (refreshed under the lock).

    With ``verified_only`` (the verified stores) a record counts as present only if its
    verification is ok: a record without both verdicts (e.g. written by old code with
    verifier B skipped) is counted in ``unverified`` and does not stop the object from
    being verified and stored again."""

    def __init__(self, path: Path, verified_only: bool = False):
        self.path = Path(path)
        self.verified_only = verified_only
        self.keys: set = set()
        self.offset = 0
        self.bad_lines = 0
        self.records = 0
        self.unverified = 0
        self.refresh()

    def refresh(self) -> None:
        """Index complete lines appended since the last read (by any process)."""
        try:
            fh = open(self.path, "rb")
        except FileNotFoundError:
            return
        with fh:
            fh.seek(self.offset)
            data = fh.read()
        cut = data.rfind(b"\n") + 1
        for line in data[:cut].split(b"\n"):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
                key = rec["key"]
                if self.verified_only and not verified_ok(rec):
                    self.unverified += 1
                else:
                    self.keys.add(key)
                self.records += 1
            except (ValueError, KeyError, TypeError):
                self.bad_lines += 1
        self.offset += cut

    def append(self, records: Sequence[dict]) -> List[dict]:
        """Append the records whose key is not yet in the store; returns those written."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "ab") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                self.refresh()
                fresh, seen = [], set()
                for r in records:
                    if r["key"] in self.keys or r["key"] in seen:
                        continue
                    seen.add(r["key"])
                    fresh.append(r)
                if fresh:
                    size = os.fstat(fh.fileno()).st_size
                    prefix = b""
                    if size:
                        with open(self.path, "rb") as rf:
                            rf.seek(size - 1)
                            if rf.read(1) != b"\n":
                                prefix = b"\n"
                    fh.write(prefix + b"".join(json.dumps(r, separators=(",", ":")).encode() + b"\n"
                                               for r in fresh))
                    fh.flush()
                    os.fsync(fh.fileno())
                    self.refresh()
                return fresh
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)

    def __contains__(self, key: str) -> bool:
        return key in self.keys

    def __iter__(self) -> Iterator[dict]:
        for _, rec in read_jsonl(self.path):
            yield rec


# ----------------------------------------------------------------------------
# novelty against src/p02/known.py
# ----------------------------------------------------------------------------
def _public_index():
    """src/p02/public_known.PublicIndex of results/P02/public (raises PublicDataError if the lists
    are missing or differ from their MANIFEST.json: novelty must not silently ignore them)."""
    try:
        from . import public_known as PK
    except ImportError:  # pragma: no cover - direct script execution
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import public_known as PK  # type: ignore
    return PK.public_index()


class KnownIndex:
    """Canonical keys of every object in src/p02/known.py; ``public``: the public third-party
    lists (public_known.PublicIndex: has(type, key), source_of(type, key)), loaded on first use,
    so that saving a septuple candidate never depends on them."""

    @property
    def public(self):
        if self._public is None:
            self._public = _public_index()
        return self._public

    def __init__(self):
        self._public = None
        try:
            from . import known as K
        except ImportError:  # pragma: no cover - direct script execution
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import known as K  # type: ignore
        self.sextuples = {key_of(s.elements): s.source for s in K.known_sextuples()}
        self.almost = {key_of(a.seven()): a.source for a in K.known_almost_septuples()}
        self.quintuples: Dict[str, str] = {}
        self.quadruples: Dict[str, str] = {}
        self.multi_extensions: Dict[str, Tuple[str, Tuple[Fraction, ...]]] = {}
        for o in K.KNOWN:
            if o.kind in ("quintuple", "almost_septuple"):
                self.quintuples[key_of(o.elements)] = o.name
            elif o.kind in ("quadruple", "multi_extension"):
                self.quadruples[key_of(o.elements)] = o.name
            if o.kind == "multi_extension":
                B, X, _, _ = canonical_with_extensions(o.elements, o.extensions)
                self.multi_extensions[key_of(o.elements)] = (o.name, X)
        for s in K.known_sextuples():
            for i in range(6):
                q = [v for j, v in enumerate(s.elements) if j != i]
                self.quintuples.setdefault(key_of(q), "5-subset of " + s.source)


_KNOWN: Optional[KnownIndex] = None


def known_index() -> KnownIndex:
    global _KNOWN
    if _KNOWN is None:
        _KNOWN = KnownIndex()
    return _KNOWN


# ----------------------------------------------------------------------------
# structure annotations (informational)
# ----------------------------------------------------------------------------
def torsion6_triples(xs: Sequence[Fraction]) -> List[List[int]]:
    """Index triples that are regular ((a+b-c)^2 = 4(ab+1), i.e. C^2 - 4B = 4) and satisfy
    (C + 3A)^2 = A^2 + 1: the point S = (0, 1) has order 6 on their curve, as for the
    DKMS-type family T(t) of the frozen statement, section 4."""
    out = []
    for idx in combinations(range(len(xs)), 3):
        a, b, c = (xs[i] for i in idx)
        A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
        if C * C - 4 * B == 4 and (C + 3 * A) ** 2 == A * A + 1:
            out.append(list(idx))
    return out


def structure_of(xs: Sequence[Fraction]) -> dict:
    try:
        from .regular import regular_substructure
    except ImportError:  # pragma: no cover
        from regular import regular_substructure  # type: ignore
    rs = regular_substructure(xs)
    return {"regular_quadruples": [list(t) for t in rs["regular_quadruples"]],
            "regular_quintuples": [list(t) for t in rs["regular_quintuples"]],
            "torsion6_triples": torsion6_triples(list(xs))}


def _signs(xs: Sequence[Fraction]) -> dict:
    pos = sum(1 for x in xs if x > 0)
    return {"positive": pos, "negative": len(xs) - pos, "same_sign": pos in (0, len(xs))}


# ----------------------------------------------------------------------------
# the corpus
# ----------------------------------------------------------------------------
class AddResult:
    __slots__ = ("type", "key", "new", "py_ok", "record")

    def __init__(self, type_: str, key: str, new: bool, py_ok: bool, record: Optional[dict]):
        self.type, self.key, self.new, self.py_ok, self.record = type_, key, new, py_ok, record

    def __repr__(self):  # pragma: no cover
        return "AddResult(%s, new=%s, py_ok=%s, %s)" % (self.type, self.new, self.py_ok, self.key)


class Corpus:
    """The verified object stores under <root>/corpus and <root>/candidates.

    add_*() verify with verifier A at once and buffer the record; flush() verifies the
    buffered records with verifier B (one --stream call) and appends them (or diverts
    them to anomalies.jsonl).  Deduplication is by canonical key, across processes.

    With verify_c=False (testing only: verifier B is skipped) the records go to separate
    stores under <root>/corpus_unverified/ and never to the verified stores, so an
    unverified record can never stand in for a verified one.
    """

    def __init__(self, root=DEFAULT_ROOT, run_id: Optional[str] = None, verify_c: bool = True,
                 register_run: bool = True, run_info: Optional[dict] = None):
        self.root = Path(root)
        self.dir = self.root / (CORPUS_DIR if verify_c else UNVERIFIED_DIR)
        self.cand_dir = self.root / "candidates"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.stores = {t: Store(self.dir / f, verified_only=verify_c) for t, f in STORE_FILES.items()}
        self.anomalies_path = self.dir / ANOMALIES_FILE
        self.verify_c = verify_c
        self.pending: List[Tuple[str, dict, List[Tuple[list, dict, dict]]]] = []
        self.pending_keys: Dict[str, set] = {t: set() for t in STORE_FILES}
        self.run_id = run_id or new_run_id("corpus")
        self.base = base_provenance()
        self.known = known_index()
        self.anomalies = 0
        self.written = {t: 0 for t in STORE_FILES}
        if register_run:
            info = dict(self.base)
            info.update({"run_id": self.run_id, "registered_utc": utc_now(),
                         "stores": str(self.dir.relative_to(self.root)), "verify_c": verify_c})
            if run_info:
                info.update(run_info)
            try:
                from importlib.metadata import version
                info["cypari2"] = version("cypari2")
            except Exception:  # pragma: no cover - cypari2 absent
                info["cypari2"] = None
            # code that differs from the commit is archived, so the run stays reproducible
            mod = self.base.get("code_files_modified_since_commit")
            info["code_archive"] = archive_code(self.root, CODE_FILES if mod is None else mod)
            append_lines_locked(self.root / "runs.jsonl", [json.dumps(info, separators=(",", ":")).encode()])

    # ------------------------------------------------------------------ helpers
    def contains(self, type_: str, key: str) -> bool:
        return key in self.stores[type_] or key in self.pending_keys[type_]

    def novelty(self, type_: str, key: str) -> dict:
        """{"known_as", "public_as", "in_corpus", "new"} for the canonical key of a store type:
        new = not in known.py, not in the corpus (stored or pending) and not public.  For a
        quadruple_graph the known.py / public lookups use the quadruple part of the key."""
        if type_ not in STORE_FILES:
            raise ValueError("unknown store type %r" % (type_,))
        known_as = public_as = None
        if type_ == "sextuple":
            known_as = self.known.sextuples.get(key)
            public_as = self.known.public.source_of("sextuple", key)
        elif type_ == "almost_septuple":
            known_as = self.known.almost.get(key)
            public_as = self.known.public.source_of("almost_septuple", key)
        elif type_ == "quadruple_graph":
            qk = key.split("|")[0]
            known_as = (self.known.multi_extensions.get(qk) or (None,))[0]
            public_as = self.known.public.source_of("quadruple_graph", qk)
        in_corpus = self.contains(type_, key)
        return {"known_as": known_as, "public_as": public_as, "in_corpus": in_corpus,
                "new": known_as is None and public_as is None and not in_corpus}

    def _prov(self, provenance: Optional[dict]) -> dict:
        p = {"run_id": self.run_id, "git_commit": self.base["git_commit"],
             "command": self.base["command"]}
        if provenance:
            p.update(provenance)
        return p

    def _stage(self, type_: str, record: dict, certs: List[Tuple[list, dict]]) -> AddResult:
        """Verify with A now, buffer for B.  certs: [(elements, expectation), ...]."""
        checked = []
        ok = True
        for elems, exp in certs:
            s = verify_py(elems)
            good = meets(s, exp)
            ok &= good
            checked.append((elems, exp, s))
        record["verification"] = {"A": self._tally([c[2] for c in checked], [c[1] for c in checked]),
                                  "B": None, "ok": None}
        if len(checked) == 1:
            record["verification"]["A_summary"] = checked[0][2]
        self.pending.append((type_, record, checked))
        self.pending_keys[type_].add(record["key"])
        return AddResult(type_, record["key"], True, ok, record)

    @staticmethod
    def _tally(summaries: Sequence[dict], expects: Sequence[dict]) -> dict:
        verdicts: Dict[str, int] = {}
        for s in summaries:
            verdicts[s.get("verdict")] = verdicts.get(s.get("verdict"), 0) + 1
        return {"verifier": summaries[0].get("verifier") if summaries else None,
                "certificates": len(summaries),
                "as_expected": sum(1 for s, e in zip(summaries, expects) if meets(s, e)),
                "verdicts": verdicts,
                "zero_square": any(s.get("zero_square_list") for s in summaries)}

    def _common(self, type_: str, key: str, elements: Sequence[Fraction], provenance) -> dict:
        return {"type": type_, "key": key, "elements": [fmt(x) for x in elements],
                "signs": _signs(elements), "max_naive_height": round(max_naive_height(elements), 6),
                "provenance": self._prov(provenance), "stored_utc": utc_now()}

    # ------------------------------------------------------------------ adders
    def add_sextuple(self, elements: Sequence, provenance: Optional[dict] = None) -> AddResult:
        xs = canonical(elements)
        if len(xs) != 6:
            raise ValueError("a sextuple needs 6 elements, got %d" % len(xs))
        key = key_str(xs)
        if self.contains("sextuple", key):
            return AddResult("sextuple", key, False, True, None)
        rec = self._common("sextuple", key, xs, provenance)
        rec["known_as"] = self.known.sextuples.get(key)
        rec["public_as"] = self.known.public.source_of("sextuple", key)
        rec["novel"] = rec["known_as"] is None and rec["public_as"] is None
        rec["sign_flipped"] = canonical_sign(elements) < 0
        rec["structure"] = structure_of(xs)
        return self._stage("sextuple", rec, [(list(xs), _accept(6))])

    def add_almost_septuple(self, quintuple: Sequence, x, y,
                            provenance: Optional[dict] = None) -> AddResult:
        Q, x2, y2, key = canonical_almost(quintuple, x, y)
        if len(Q) != 5:
            raise ValueError("an almost-septuple needs a quintuple")
        if self.contains("almost_septuple", key):
            return AddResult("almost_septuple", key, False, True, None)
        seven = list(Q) + [x2, y2]
        rec = self._common("almost_septuple", key, seven, provenance)
        pub = self.known.public.source_of("almost_septuple", key)
        qk = key_of(Q)
        rec.update({"quintuple": [fmt(v) for v in Q], "x": fmt(x2), "y": fmt(y2),
                    "xy_plus_1": fmt(x2 * y2 + 1), "novel": key not in self.known.almost and pub is None,
                    "known_as": self.known.almost.get(key), "public_as": pub,
                    "quintuple_novel": qk not in self.known.quintuples and not self.known.public.has("quintuple", qk)})
        return self._stage("almost_septuple", rec, [(seven, _reject_only(7, [[6, 7]]))])

    def _ext_certs(self, B: Sequence[Fraction], X: Sequence[Fraction], base_size: int):
        certs = [(list(B), _accept(base_size))]
        certs += [(list(B) + [x], _accept(base_size + 1)) for x in X]
        pairs = []
        for i, j in combinations(range(len(X)), 2):
            ok = pair_ok(X[i], X[j])
            pairs.append((i, j, ok))
            certs.append(([X[i], X[j]], _accept(2) if ok else _reject_only(2, [[1, 2]])))
        return certs, pairs

    def add_quintuple_multi(self, quintuple: Sequence, extensions: Sequence,
                            provenance: Optional[dict] = None) -> AddResult:
        B, X, _, key = canonical_with_extensions(quintuple, extensions)
        if len(B) != 5 or len(X) < 3:
            raise ValueError("quintuple_multi needs a quintuple and >= 3 extensions")
        if self.contains("quintuple_multi", key):
            return AddResult("quintuple_multi", key, False, True, None)
        certs, pairs = self._ext_certs(B, X, 5)
        rec = self._common("quintuple_multi", key, B, provenance)
        rec.update({"quintuple": [fmt(v) for v in B], "extensions": [fmt(v) for v in X],
                    "n_extensions": len(X),
                    "square_pairs": [[i, j] for i, j, ok in pairs if ok],
                    "novel": True, "quintuple_known_as": self.known.quintuples.get(key_of(B)),
                    "quintuple_public_as": self.known.public.source_of("quintuple", key_of(B))})
        return self._stage("quintuple_multi", rec, certs)

    def add_quadruple_graph(self, quadruple: Sequence, extensions: Sequence,
                            provenance: Optional[dict] = None) -> AddResult:
        B, X, _, key = canonical_with_extensions(quadruple, extensions)
        if len(B) != 4:
            raise ValueError("quadruple_graph needs a quadruple")
        if self.contains("quadruple_graph", key):
            return AddResult("quadruple_graph", key, False, True, None)
        certs, pairs = self._ext_certs(B, X, 4)
        edges = [[i, j] for i, j, ok in pairs if ok]
        adj = {i: set() for i in range(len(X))}
        for i, j in edges:
            adj[i].add(j)
            adj[j].add(i)
        triangles = [[i, j, k] for i, j, k in combinations(range(len(X)), 3)
                     if j in adj[i] and k in adj[i] and k in adj[j]]
        qk = key_of(B)
        known = self.known.multi_extensions.get(qk)
        pubX = self.known.public.quadruple_extensions(qk)
        rec = self._common("quadruple_graph", key, B, provenance)
        rec.update({"quadruple": [fmt(v) for v in B], "extensions": [fmt(v) for v in X],
                    "n_extensions": len(X), "edges": edges, "n_edges": len(edges),
                    "degrees": [len(adj[i]) for i in range(len(X))], "triangles": triangles,
                    "novel": qk not in self.known.multi_extensions and pubX is None,
                    "quadruple_known_as": self.known.quadruples.get(qk),
                    "quadruple_public_as": self.known.public.source_of("quadruple_graph", qk),
                    "extensions_not_in_known": None if known is None else
                    [fmt(v) for v in X if v not in set(known[1])],
                    "extensions_not_in_public": None if pubX is None else
                    [fmt(v) for v in X if v not in set(pubX)]})
        return self._stage("quadruple_graph", rec, certs)

    # ------------------------------------------------------------------ flush
    def flush(self) -> dict:
        """Verify the pending records with verifier B and append them; returns counts."""
        if not self.pending:
            return {"written": 0, "duplicates": 0, "anomalies": 0}
        pending, self.pending = self.pending, []
        for t in self.pending_keys:
            self.pending_keys[t] = set()
        all_certs = [c[0] for _, _, checked in pending for c in checked]
        b_summaries = verify_c_batch(all_certs) if self.verify_c else [None] * len(all_certs)
        pos = 0
        good: Dict[str, List[dict]] = {t: [] for t in STORE_FILES}
        bad: List[dict] = []
        for type_, rec, checked in pending:
            bs = b_summaries[pos:pos + len(checked)]
            pos += len(checked)
            exps = [c[1] for c in checked]
            a_ok = all(meets(c[2], c[1]) for c in checked)
            b_ok = self.verify_c and all(meets(s, e) for s, e in zip(bs, exps))
            ver = rec["verification"]
            ver["B"] = self._tally(bs, exps) if self.verify_c else "NOT RUN"
            if len(checked) == 1 and self.verify_c:
                ver["B_summary"] = bs[0]
            ver["ok"] = bool(a_ok and b_ok)
            ver["zero_square"] = bool(ver["A"]["zero_square"] or
                                      (self.verify_c and ver["B"]["zero_square"]))
            ver["expectations"] = _expectation_text(type_)
            if ver["ok"] or not self.verify_c and a_ok:
                good[type_].append(rec)
            else:
                fails = []
                for (elems, exp, sa), sb in zip(checked, bs):
                    if not (meets(sa, exp) and meets(sb, exp)):
                        fails.append({"elements": [fmt(x) for x in elems], "expect": exp,
                                      "A": sa, "B": sb})
                bad.append({"type": type_, "key": rec["key"], "record": rec,
                            "failed_certificates": fails[:50], "n_failed": len(fails),
                            "flagged_utc": utc_now()})
        written = 0
        dups = 0
        for t, recs in good.items():
            if recs:
                w = self.stores[t].append(recs)
                written += len(w)
                self.written[t] += len(w)
                dups += len(recs) - len(w)
        if bad:
            self.anomalies += len(bad)
            append_lines_locked(self.anomalies_path,
                                [json.dumps(b, separators=(",", ":")).encode() for b in bad])
        return {"written": written, "duplicates": dups, "anomalies": len(bad)}

    # ------------------------------------------------------------------ candidates
    def save_septuple_candidate(self, elements: Sequence, provenance: Optional[dict] = None,
                                how: str = "") -> dict:
        """Verify a 7-set with both verifiers (default and --strict, full output) and save it.

        Written at once (not buffered): <root>/candidates/SEPTUPLE_CANDIDATE_<id>.json and
        .cert.json when both verifiers accept (ACCEPT or ACCEPT_ZERO_SQUARE), otherwise
        FLAGGED_REJECTED_<id>.json; one line in candidates.jsonl either way.  Returns the
        record (field "accepted_by_both").
        """
        xs = canonical(elements)
        key = key_str(xs)
        sid = short_id(key)
        runs = {"default": verifier_full_output(xs, strict=False),
                "strict": verifier_full_output(xs, strict=True)}
        va = runs["default"]["A"]["summary"]["verdict"]
        vb = (runs["default"]["B"]["summary"] or {}).get("verdict")
        accepted = va in ACCEPTS and vb in ACCEPTS
        strict_ok = (runs["strict"]["A"]["summary"]["verdict"] == "ACCEPT" and
                     (runs["strict"]["B"]["summary"] or {}).get("verdict") == "ACCEPT")
        rec = {"type": "septuple_candidate", "key": key, "id": sid,
               "elements": [fmt(x) for x in xs], "found_as": [fmt(to_fraction(v)) for v in elements],
               "signs": _signs(xs), "how": how,
               "accepted_by_both": accepted, "accepted_by_both_strict": strict_ok,
               "zero_square": accepted and not strict_ok,
               "verdicts": {"A": va, "B": vb,
                            "A_strict": runs["strict"]["A"]["summary"]["verdict"],
                            "B_strict": (runs["strict"]["B"]["summary"] or {}).get("verdict")},
               "failing_pairs": [[i + 1, j + 1] for i, j in failing_pairs(xs)],
               "provenance": self._prov(provenance), "stored_utc": utc_now()}
        self.cand_dir.mkdir(parents=True, exist_ok=True)
        stem = ("SEPTUPLE_CANDIDATE_" if accepted else "FLAGGED_REJECTED_") + sid
        full = dict(rec)
        full["verifier_runs"] = runs
        _atomic_write(self.cand_dir / (stem + ".json"),
                      (json.dumps(full, indent=1) + "\n").encode())
        if accepted:
            _atomic_write(self.cand_dir / (stem + ".cert.json"), cert_bytes(xs) + b"\n")
        rec["file"] = str((self.cand_dir / (stem + ".json")).relative_to(self.root)) \
            if self.cand_dir.is_relative_to(self.root) else str(self.cand_dir / (stem + ".json"))
        append_lines_locked(self.cand_dir / CANDIDATES_FILE,
                            [json.dumps(rec, separators=(",", ":")).encode()])
        return rec

    # ------------------------------------------------------------------ reading
    def iter_records(self, type_: str) -> Iterator[dict]:
        yield from self.stores[type_]

    def summary(self) -> dict:
        """Counts per store: records, novel, zero-square, unverified (verification not ok:
        never expected in the verified stores), bad lines; the unverified stores
        (<root>/corpus_unverified/, --no-verify-c) are counted separately."""
        out = {}
        ptype = {"sextuple": "sextuple", "almost_septuple": "almost_septuple", "quadruple_graph": "quadruple_graph"}
        for t, st in self.stores.items():
            st.refresh()
            n = novel = zs = unver = nbp = 0
            for rec in st:
                n += 1
                novel += bool(rec.get("novel"))
                zs += bool(rec.get("verification", {}).get("zero_square"))
                unver += not verified_ok(rec)
                if rec.get("novel") and t in ptype:
                    pk = rec.get("key", "") if t != "quadruple_graph" else rec.get("key", "").split("|")[0]
                    nbp += self.known.public.has(ptype[t], pk)
            out[t] = {"records": n, "novel": novel, "zero_square": zs, "unverified": unver,
                      "bad_lines": st.bad_lines, "novel_but_public": nbp}
        cands = list(read_jsonl(self.cand_dir / CANDIDATES_FILE))
        out["septuple_candidates"] = {"flagged": len(cands),
                                      "accepted_by_both": sum(1 for _, r in cands if r.get("accepted_by_both"))}
        out["anomalies"] = sum(1 for _ in read_jsonl(self.anomalies_path))
        other = self.root / (UNVERIFIED_DIR if self.verify_c else CORPUS_DIR)
        if other.is_dir():
            out["other_stores"] = {"dir": other.name, "records": {
                t: sum(1 for _ in read_jsonl(other / f)) for t, f in STORE_FILES.items()}}
        return out


def _expectation_text(type_: str) -> str:
    return {
        "sextuple": "6-set: ACCEPT or ACCEPT_ZERO_SQUARE from both verifiers",
        "almost_septuple": "Q+[x,y]: REJECT (NOT_SQUARE) at exactly the pair (6,7) from both verifiers",
        "quintuple_multi": "Q, Q+[x] accepted; every pair [x,y] of X accepted iff x*y+1 is a square, "
                           "else REJECT at (1,2); both verifiers",
        "quadruple_graph": "Q4, Q4+[x] accepted; every pair [x,y] of X accepted iff it is an edge, "
                           "else REJECT at (1,2); both verifiers",
    }[type_]


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp.%d" % os.getpid())
    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    try:
        dfd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:  # pragma: no cover
        pass


atomic_write = _atomic_write


# ----------------------------------------------------------------------------
# the run ledger
# ----------------------------------------------------------------------------
class Ledger:
    """<root>/ledger.jsonl: one JSON line per work unit, buffered and appended under a lock."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.buffer: List[bytes] = []

    def add(self, entry: dict) -> None:
        self.buffer.append(json.dumps(entry, separators=(",", ":")).encode())

    def flush(self) -> int:
        """Append the buffered lines; returns the file size afterwards."""
        lines, self.buffer = self.buffer, []
        return append_lines_locked(self.path, lines)

    def size(self) -> int:
        try:
            return self.path.stat().st_size
        except FileNotFoundError:
            return 0


# ----------------------------------------------------------------------------
# audit / CLI
# ----------------------------------------------------------------------------
def audit(root=DEFAULT_ROOT) -> dict:
    """Re-verify every stored record with both verifiers (A in process, B in one batch)."""
    root = Path(root)
    certs, owners = [], []
    counts = {}
    unverified = []
    for t, f in STORE_FILES.items():
        n = 0
        for _, rec in read_jsonl(root / CORPUS_DIR / f):
            n += 1
            if not verified_ok(rec):
                unverified.append((t, rec.get("key")))
            for elems, exp in _record_certs(rec):
                certs.append((elems, exp))
                owners.append((t, rec["key"]))
        counts[t] = n
    b = verify_c_batch([c[0] for c in certs]) if certs else []
    bad = []
    for (elems, exp), sb, own in zip(certs, b, owners):
        sa = verify_py(elems)
        if not (meets(sa, exp) and meets(sb, exp)):
            bad.append({"owner": own, "elements": [fmt(x) for x in elems], "expect": exp,
                        "A": sa, "B": sb})
    return {"records": counts, "certificates": len(certs), "failures": len(bad),
            "failed": bad[:20], "records_without_ok_verification": len(unverified),
            "unverified": unverified[:20]}


def _record_certs(rec: dict) -> List[Tuple[list, dict]]:
    t = rec["type"]
    if t == "sextuple":
        return [(fracs(rec["elements"]), _accept(6))]
    if t == "almost_septuple":
        return [(fracs(rec["quintuple"]) + [to_fraction(rec["x"]), to_fraction(rec["y"])],
                 _reject_only(7, [[6, 7]]))]
    base = fracs(rec["quintuple"] if t == "quintuple_multi" else rec["quadruple"])
    X = fracs(rec["extensions"])
    certs = [(base, _accept(len(base)))] + [(base + [x], _accept(len(base) + 1)) for x in X]
    for i, j in combinations(range(len(X)), 2):
        certs.append(([X[i], X[j]], _accept(2) if pair_ok(X[i], X[j]) else _reject_only(2, [[1, 2]])))
    return certs


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="P02 corpus summary / audit")
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--audit", action="store_true")
    args = ap.parse_args(argv)
    if not (args.summary or args.audit):
        args.summary = True
    rc = 0
    if args.summary:
        c = Corpus(args.root, register_run=False)
        print(json.dumps(c.summary(), indent=1))
    if args.audit:
        t = time.time()
        rep = audit(args.root)
        rep["seconds"] = round(time.time() - t, 2)
        print(json.dumps(rep, indent=1))
        rc = 1 if rep["failures"] or rep["records_without_ok_verification"] else 0
    return rc


if __name__ == "__main__":
    sys.exit(main())
