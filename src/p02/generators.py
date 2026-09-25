#!/usr/bin/env python3
"""Seed generators of rational Diophantine sextuples for the P02 miner.

Three generators, each deterministic, resumable and bounded by a wall-clock budget.  Every
emitted sextuple passes BOTH repository verifiers (``verifiers/p02_verify.py`` and
``verifiers/p02_verify.c``) before its line is written.  Documentation, measured yields and
open issues: ``src/p02/GENERATORS_README.md``.  Tests: ``tests/p02/test_generators.py``.

Generators
----------
``dkms``    DKMS-type family (research/P02_FROZEN_STATEMENT.md section 4).  Hub triples
            T(t) = {(1-2t^2)/(2t), 2t(t^2-1)/(1-2t^2), (1-4t^2)/(2t(1-2t^2))} for t = p/q > 0
            by increasing height max(p, q).  On E_T(t) the point R = (1/abc, rst/abc) has
            order 3, so for every coset point P in S + 2E(Q) the three x(P), x(P+R), x(P+2R)
            are d, e_+, e_- of each other, and {a, b, c, d, e_+, e_-} is a sextuple whenever the
            six numbers are distinct and nonzero.  The rank comes from the engine's
            ``mw.TripleMW`` (certified when the point count reaches PARI's upper bound); the
            coset points are enumerated by ``TripleMW.enumerate_coset`` (ellipsoid, smallest
            canonical height first).
``gibbs``   Gibbs-type: regular quintuples R = {a, b, c, d, e} built from small-height triples
            {a, b, c} (complete list of triples whose elements have naive height <= H, sorted
            by height), d = d_+-(a, b, c) (regular quadruple), e = the nonzero regular
            quintuple extension of {a, b, c, d}.  The sixth element f comes from the certified
            engine ``extend.extend(R, height=B)`` (B <= 100 by default) and from the "regular
            closure" of R (d_+- of its 10 sub-triples and e_+- of its 5 sub-quadruples, tested
            exactly).  Each record lists the regular sub-structures of R + f.
``order3``  Irregular order-3 hubs (third mechanism, justified by research/P02_STRUCTURE.md
            sections 1.2-1.3): the DKMS 3-cycle works for ANY triple whose point R has
            order 3, not only for the regular triples T(t).  Such triples come from curves
            E with torsion Z/2 x Z/6 (Kubert's family, parameter u), an order-3 point R of E
            (automatically in 2E(Q)) and a rational point S of E with X(R) - X(S) a nonzero
            square (the genus-2 cover of E): with lam^2 = 1/(X(R) - X(S)),
                bc, ac, ab = lam^2 (X(S) - e_1), lam^2 (X(S) - e_2), lam^2 (X(S) - e_3),
                abc = lam^3 Y(S)
            on Y^2 = (X - e_1)(X - e_2)(X - e_3).  S of order 6 gives the regular triples
            T(t); S of infinite order gives irregular hubs, which the repository's grid
            search had not found.  Every hub is re-checked exactly (Diophantine, R of order 3
            by the group law, and (C+3A)^2 = (A^2+1)(C^2-4B-3)), and then produces sextuples
            exactly as ``dkms`` does.  By default only irregular hubs are kept (regular ones
            are ``dkms``'s domain; ``--include-regular`` keeps them, tagged).

Files (``<out>/<name>.*``, default out = results/P02/seeds, name = generator):
    <name>.jsonl         the seeds, one JSON object per line (the miner's interface):
                         {"type": "sextuple", "elements": ["p/q", ...], "key": canonical key,
                          "provenance": {"generator", "generator_version", "params"},
                          "structure": regular sub-structures (indices into elements),
                          "zero_square": bool, "known": source in known.py or null,
                          "verification": {"A": verdict, "B": verdict, "options": ...}}
                         "elements" are in construction order (e.g. a, b, c, d, e_+, e_-);
                         "key" is the canonical form min(sorted(S), sorted(-S)) (the same
                         convention as src/p02/corpus.py).  The line is itself a verifier
                         certificate (the verifiers read only "elements").
    <name>.units.jsonl   one line per work unit (t, triple, curve ...): status, rank data,
                         certified coverage, the base keys it consumed, timings.  Negative
                         results (e.g. "this quintuple has no extension with hhat <= B on
                         E_T, certified") are recorded here.
    <name>.pairs.jsonl   almost-septuples found by pairing emitted sextuples with each other
                         and with known.py's sextuples (two sextuples sharing five elements);
                         each verified (both verifiers REJECT at exactly the pair (6, 7)).
    <name>.state.json    small state file: generator, version, parameters, next unit,
                         counters, cumulative CPU and wall time.  Written atomically after
                         every unit.
    <name>.runs.jsonl    one line per invocation: argv, git commit, SHA-256 of the code,
                         library versions, start/end, CPU and wall time, units, records.

Determinism and resume.  Units are enumerated in a fixed order and every PARI call that is
randomised is preceded by ``setrand(rand_seed)``.  Per unit the order of writes is: seed lines
(fsync), unit line (fsync), state (atomic rename).  On start the files are repaired (a partial
last line from a crash is truncated), the seen sextuple keys are rebuilt from <name>.jsonl and
the consumed base keys from <name>.units.jsonl, and the run continues at
max(state.next_unit, last unit + 1).  A unit interrupted before its unit line is redone; its
sextuples are deduplicated by key.  So an interrupted and resumed run writes the same seed
file as an uninterrupted one (tested), unless a unit hit its timeout (recorded).

Septuple rule.  If two sextuples (emitted or known) share five elements and x*y + 1 is a
square, the 7-set is checked by both verifiers, saved to results/P02/candidates/ with both
outputs, "SEPTUPLE CANDIDATE" is printed and the run stops (exit status 2).

Usage (from the repository root):
    nice -n 5 python3 -m src.p02.generators run dkms   --budget-seconds 900
    nice -n 5 python3 -m src.p02.generators run gibbs  --budget-seconds 900 --height 100
    nice -n 5 python3 -m src.p02.generators run order3 --budget-seconds 900
    python3 -m src.p02.generators report              # yields of every run in the out dir
    python3 -m src.p02.generators audit               # re-verify every seed file (both verifiers)
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from itertools import combinations, product
from math import gcd, isqrt
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

try:  # package import (python3 -m src.p02.generators, tests)
    from . import known as KN
    from . import regular as RG
    from .extend import extend as engine_extend
    from .mw import TripleMW, default_pari, gen_to_fraction, json_float
except ImportError:  # pragma: no cover - direct script execution
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import known as KN  # type: ignore
    import regular as RG  # type: ignore
    from extend import extend as engine_extend  # type: ignore
    from mw import TripleMW, default_pari, gen_to_fraction, json_float  # type: ignore

REPO = Path(__file__).resolve().parents[2]
DEFAULT_OUT = REPO / "results" / "P02" / "seeds"
CANDIDATE_DIR = REPO / "results" / "P02" / "candidates"
PY_VERIFIER = REPO / "verifiers" / "p02_verify.py"
C_VERIFIER_SRC = REPO / "verifiers" / "p02_verify.c"
GENERATOR_VERSION = "1.0"
CODE_FILES = ("src/p02/generators.py", "src/p02/mw.py", "src/p02/extend.py", "src/p02/regular.py",
              "src/p02/known.py", "verifiers/p02_verify.py", "verifiers/p02_verify.c")


# ============================================================================
# exact helpers
# ============================================================================
def fmt(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def parse_q(s) -> Fraction:
    """'p/q' or 'p' (or int / Fraction) -> Fraction (strict ASCII form, as in known.Q)."""
    if isinstance(s, Fraction):
        return s
    if isinstance(s, int) and not isinstance(s, bool):
        return Fraction(s)
    t = str(s).strip()
    n, _, d = t.partition("/")
    for part in (n, d):
        if part and not (part.lstrip("+-").isascii() and part.lstrip("+-").isdigit()):
            raise ValueError("not a rational p/q: %r" % (s,))
    if d and int(d) == 0:
        raise ValueError("zero denominator: %r" % (s,))
    return Fraction(int(n), int(d) if d else 1)


def naive_height(x) -> int:
    x = Fraction(x)
    return max(abs(x.numerator), x.denominator)


def canonical(xs) -> Tuple[Fraction, ...]:
    """min(sorted(S), sorted(-S)): {a_i} and {-a_i} are the same Diophantine tuple."""
    xs = [Fraction(x) for x in xs]
    return tuple(min(sorted(xs), sorted(-x for x in xs)))


def key_of(xs) -> str:
    return ",".join(fmt(x) for x in canonical(xs))


def is_diophantine(xs, strict: bool = False) -> bool:
    """Literal definition (0 = 0^2 counts unless strict): nonzero, distinct, all x*y+1 squares."""
    xs = [Fraction(x) for x in xs]
    if any(x == 0 for x in xs) or len(set(xs)) != len(xs):
        return False
    for u, v in combinations(xs, 2):
        r = RG.rational_sqrt(u * v + 1)
        if r is None or (strict and r == 0):
            return False
    return True


def structure_of(xs) -> dict:
    """Regular sub-structures of a tuple, as index lists into ``xs``.

    regular_triples: {x, y, z} with z = x + y +- 2 sqrt(xy+1) (equivalently 0 in d_+-);
    regular_quadruples / regular_quintuples: as regular.regular_substructure.
    """
    xs = [Fraction(x) for x in xs]
    trip = []
    for idx in combinations(range(len(xs)), 3):
        try:
            if 0 in RG.triple_ext(*(xs[i] for i in idx)):
                trip.append(list(idx))
        except ValueError:
            pass
    sub = RG.regular_substructure(xs)
    return {"regular_triples": trip,
            "regular_quadruples": [list(i) for i in sub["regular_quadruples"]],
            "regular_quintuples": [list(i) for i in sub["regular_quintuples"]]}


def order3_identity(a, b, c) -> bool:
    """(C+3A)^2 == (A^2+1)(C^2-4B-3): R = (1/abc, rst/abc) has order 3 on E_abc (STRUCTURE 1.2)."""
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
    return (C + 3 * A) ** 2 == (A * A + 1) * (C * C - 4 * B - 3)


def r_point(a, b, c):
    """R = (1/abc, rst/abc) on E_abc: y^2 = (ax+1)(bx+1)(cx+1) (exact)."""
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    r, s, t = (RG.rational_sqrt(u * v + 1) for u, v in ((a, b), (a, c), (b, c)))
    A = a * b * c
    return (1 / A, r * s * t / A)


def r_order(a, b, c, max_order: int = 12) -> Optional[int]:
    """Order of R on E_abc by the exact group law (None if > max_order)."""
    E = RG.InducedCurve(a, b, c)
    R = r_point(a, b, c)
    if not E.contains(R):
        raise AssertionError("R is not on E_abc")
    Q = R
    for n in range(1, max_order + 1):
        if Q is None:
            return n
        Q = E.add(Q, R)
    return None


def regular_closure(P: Sequence[Fraction]) -> List[Tuple[Fraction, str]]:
    """Every f != 0, f not in P, with P + {f} Diophantine among the regular candidates of P:
    d_+- of the sub-triples and e_+- of the sub-quadruples.  Returns (f, first relation)."""
    P = [Fraction(x) for x in P]
    cands: Dict[Fraction, str] = {}
    for idx in combinations(range(len(P)), 3):
        try:
            ds = RG.triple_ext(*(P[i] for i in idx))
        except ValueError:
            continue
        for sgn, f in zip("+-", ds):
            cands.setdefault(f, "d%s%s" % (sgn, list(idx)))
    for idx in combinations(range(len(P)), 4):
        try:
            es = RG.quad_ext(*(P[i] for i in idx))
        except ValueError:
            continue
        for sgn, f in zip("+-", es):
            cands.setdefault(f, "e%s%s" % (sgn, list(idx)))
    out = []
    for f in sorted(cands, key=lambda z: (naive_height(z), z)):
        if f != 0 and f not in P and is_diophantine(P + [f]):
            out.append((f, cands[f]))
    return out


def relations_of(P: Sequence[Fraction], f) -> dict:
    """The regular relations of the element f with sub-tuples of P (index lists into P)."""
    P = [Fraction(x) for x in P]
    f = Fraction(f)
    r4, r5 = [], []
    for idx in combinations(range(len(P)), 3):
        try:
            if f in RG.triple_ext(*(P[i] for i in idx)):
                r4.append(list(idx))
        except ValueError:
            pass
    for idx in combinations(range(len(P)), 4):
        try:
            if f in RG.quad_ext(*(P[i] for i in idx)):
                r5.append(list(idx))
        except ValueError:
            pass
    r3 = []
    for idx in combinations(range(len(P)), 2):
        try:
            if f in RG.pair_ext(*(P[i] for i in idx)):
                r3.append(list(idx))
        except ValueError:
            pass
    return {"R3_pairs": r3, "R4_triples": r4, "R5_quadruples": r5}


def rationals_by_height(max_height: Optional[int] = None, positive_only: bool = False
                        ) -> Iterator[Fraction]:
    """Nonzero rationals p/q (gcd 1) by increasing naive height h = max(|p|, q).

    Within one height: q = 1..h; for q < h only |p| = h, for q = h every |p| <= h; +p before -p.
    Deterministic; unbounded if max_height is None.
    """
    h = 1
    while max_height is None or h <= max_height:
        for q in range(1, h + 1):
            for p in (range(1, h + 1) if q == h else (h,)):
                if gcd(p, q) != 1:
                    continue
                yield Fraction(p, q)
                if not positive_only:
                    yield Fraction(-p, q)
        h += 1


def triples_by_height(H: int) -> List[Tuple[Fraction, Fraction, Fraction]]:
    """Every rational Diophantine triple whose elements have naive height <= H, one per
    {S, -S} class (canonical form), sorted by (max height, sum of heights, canonical tuple).
    Complete for that height bound (exhaustive pair and triangle search)."""
    vals: List[Tuple[int, int]] = []
    for q in range(1, H + 1):
        for p in range(1, H + 1):
            if gcd(p, q) == 1:
                vals.append((p, q))
                vals.append((-p, q))
    n = len(vals)
    adj: List[set] = [set() for _ in range(n)]
    for i in range(n):
        p1, q1 = vals[i]
        for j in range(i + 1, n):
            p2, q2 = vals[j]
            num = p1 * p2 + q1 * q2
            if num < 0:
                continue
            z = num * q1 * q2          # (p1 p2 + q1 q2)/(q1 q2) is a square iff z is
            s = isqrt(z)
            if s * s == z:
                adj[i].add(j)
                adj[j].add(i)
    out = set()
    for i in range(n):
        for j in adj[i]:
            if j <= i:
                continue
            for k in adj[i] & adj[j]:
                if k <= j:
                    continue
                out.add(canonical(Fraction(*vals[x]) for x in (i, j, k)))
    return sorted(out, key=lambda t: (max(naive_height(x) for x in t),
                                      sum(naive_height(x) for x in t), t))


# ============================================================================
# verification (both repository verifiers, as subprocesses on the exact line bytes)
# ============================================================================
def _sha256_file(path) -> Optional[str]:
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


_CBIN: Optional[str] = None


def c_verifier_binary() -> str:
    """Verifier B, built on first use into $TMPDIR/p02_verify_<sha16 of the source> (the same
    convention as src/p02/corpus.py); P02_C_VERIFIER overrides the path."""
    global _CBIN
    if _CBIN is not None and os.access(_CBIN, os.X_OK):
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


def _parse_stream(stdout: str, n: int, who: str) -> List[dict]:
    out: Dict[int, dict] = {}
    current = None
    stream = None
    for line in stdout.splitlines():
        if line.startswith("=== certificate "):
            current = int(line.split()[2])
        elif line.startswith("P02_SUMMARY ") and current is not None:
            out[current] = json.loads(line[len("P02_SUMMARY "):])
            current = None
        elif line.startswith("P02_STREAM_SUMMARY "):
            stream = json.loads(line[len("P02_STREAM_SUMMARY "):])
    if stream is None or stream.get("certificates") != n or sorted(out) != list(range(1, n + 1)):
        raise RuntimeError("verifier %s: --stream output does not match its %d inputs" % (who, n))
    return [out[i] for i in range(1, n + 1)]


def verify_lines(lines: Sequence[bytes], size: int, strict: bool = False) -> List[Tuple[dict, dict]]:
    """Run both verifiers (--stream --size N --quiet [--strict]) on the exact bytes of ``lines``
    (one certificate per line, no blank lines).  Returns (summary A, summary B) per line."""
    if not lines:
        return []
    for ln in lines:
        if b"\n" in ln or not ln.strip(b" \t\r"):
            raise ValueError("certificate lines must be non-blank single lines")
    data = b"\n".join(lines) + b"\n"
    opts = ["--stream", "--size", str(size), "--quiet"] + (["--strict"] if strict else [])
    pa = subprocess.run([sys.executable, str(PY_VERIFIER)] + opts + ["-"], input=data,
                        capture_output=True, timeout=3600)
    pb = subprocess.run([c_verifier_binary()] + opts + ["-"], input=data,
                        capture_output=True, timeout=3600)
    for who, p in (("A", pa), ("B", pb)):
        if p.returncode not in (0, 1, 3):
            raise RuntimeError("verifier %s exit %d: %s" % (who, p.returncode, p.stderr[-2000:]))
    sa = _parse_stream(pa.stdout.decode(), len(lines), "A")
    sb = _parse_stream(pb.stdout.decode(), len(lines), "B")
    return list(zip(sa, sb))


def verifier_full_output(elements: Sequence, size: Optional[int], strict: bool) -> dict:
    """Full stdout of both verifiers on one certificate (for septuple candidates)."""
    cert = json.dumps({"elements": [fmt(x) for x in elements]}).encode()
    opts = (["--size", str(size)] if size is not None else ["--size", "any"]) + \
        (["--strict"] if strict else [])
    pa = subprocess.run([sys.executable, str(PY_VERIFIER)] + opts + ["-"], input=cert,
                        capture_output=True, timeout=600)
    pb = subprocess.run([c_verifier_binary()] + opts + ["-"], input=cert,
                        capture_output=True, timeout=600)
    return {"certificate": cert.decode(), "options": opts,
            "A": {"exit": pa.returncode, "stdout": pa.stdout.decode(), "stderr": pa.stderr.decode()},
            "B": {"exit": pb.returncode, "stdout": pb.stdout.decode(), "stderr": pb.stderr.decode()}}


# ============================================================================
# provenance
# ============================================================================
def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _git(*args) -> Optional[str]:
    try:
        p = subprocess.run(["git", "-C", str(REPO)] + list(args), capture_output=True, text=True,
                           timeout=30)
        return p.stdout.strip() if p.returncode == 0 else None
    except Exception:  # pragma: no cover
        return None


def run_provenance() -> dict:
    """Code hashes, commit, versions and host (recorded once per invocation in runs.jsonl)."""
    vers = {"python": platform.python_version()}
    try:
        import cypari2
        vers["cypari2"] = getattr(cypari2, "__version__", None)
        vers["pari"] = str(default_pari()("version()"))
    except Exception:  # pragma: no cover
        pass
    try:
        import gmpy2
        vers["gmpy2"] = gmpy2.version()
    except Exception:  # pragma: no cover
        pass
    return {"git_commit": _git("rev-parse", "HEAD"),
            "git_dirty_files": [ln[3:] for ln in (_git("status", "--porcelain", "--", *CODE_FILES)
                                                  or "").splitlines() if ln.strip()],
            "sha256": {f: _sha256_file(REPO / f) for f in CODE_FILES},
            "versions": vers, "host": socket.gethostname(), "argv": list(sys.argv)}


def cpu_seconds() -> float:
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


# ============================================================================
# known objects (for overlap and pairing)
# ============================================================================
_KNOWN: Optional[Dict[str, str]] = None


def known_sextuple_index() -> Dict[str, str]:
    """{canonical key: source} for known.known_sextuples() (21 sextuples)."""
    global _KNOWN
    if _KNOWN is None:
        _KNOWN = {key_of(s.elements): s.source for s in KN.known_sextuples()}
    return _KNOWN


# ============================================================================
# the store: seeds + unit ledger + pairs + state, resumable
# ============================================================================
class SeptupleCandidate(Exception):
    pass


def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".tmp.%d" % os.getpid())
    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _repair_jsonl(path: Path) -> int:
    """Truncate a partial last line (crash during a write).  Returns bytes removed."""
    if not path.exists():
        return 0
    size = path.stat().st_size
    if size == 0:
        return 0
    with open(path, "rb+") as fh:
        fh.seek(0)
        data = fh.read()
        if data.endswith(b"\n"):
            return 0
        cut = data.rfind(b"\n") + 1
        fh.truncate(cut)
        return size - cut


def _read_jsonl(path: Path) -> List[dict]:
    if not path.exists():
        return []
    out = []
    with open(path, "rb") as fh:
        for ln in fh:
            if ln.strip():
                out.append(json.loads(ln))
    return out


def _append_lines(path: Path, lines: Sequence[bytes]) -> None:
    if not lines:
        return
    with open(path, "ab") as fh:
        fh.write(b"".join(ln + b"\n" for ln in lines))
        fh.flush()
        os.fsync(fh.fileno())


def params_sha(params: dict) -> str:
    return hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]


def _dumps(obj) -> bytes:
    return json.dumps(obj, separators=(",", ":"), allow_nan=False).encode()


class SeedStore:
    """Files of one generator run (see the module docstring) and its resume logic."""

    def __init__(self, out_dir, name: str, generator: str, params: dict, pair_scan: bool = True):
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.name, self.generator, self.params = name, generator, params
        self.seeds_path = self.out / (name + ".jsonl")
        self.units_path = self.out / (name + ".units.jsonl")
        self.pairs_path = self.out / (name + ".pairs.jsonl")
        self.state_path = self.out / (name + ".state.json")
        self.runs_path = self.out / (name + ".runs.jsonl")
        self.pair_scan = pair_scan
        self.seeds_path.touch()            # the seed file exists (possibly empty) for every run
        self.repaired = {p.name: _repair_jsonl(p) for p in
                         (self.seeds_path, self.units_path, self.pairs_path, self.runs_path)}
        st = None
        if self.state_path.exists():
            st = json.loads(self.state_path.read_text())
            if st.get("generator") != generator or st.get("params") != params:
                raise ValueError("%s exists with different generator/parameters:\n  stored %s %s\n"
                                 "  given  %s %s\nuse another --name or --out" % (
                                     self.state_path, st.get("generator"), st.get("params"),
                                     generator, params))
        self.state = st or {"generator": generator, "generator_version": GENERATOR_VERSION,
                            "params": params, "next_unit": 0, "units_done": 0, "records": 0,
                            "rejected": 0, "almost_septuples": 0, "cpu_seconds": 0.0,
                            "wall_seconds": 0.0, "created_utc": utc_now()}
        # rebuild the indices from the files
        self.seen: Dict[str, int] = {}
        self.records: List[dict] = []
        for rec in _read_jsonl(self.seeds_path):
            self.seen[rec["key"]] = len(self.records)
            self.records.append(rec)
        # The unit ledger is authoritative: keep its longest prefix of consecutive units whose
        # sextuples are all present in the seed file (a unit line is written only after its
        # seeds were fsynced, so normally that is the whole ledger); units after a gap or with
        # missing seeds are redone.  The state file is a cache of the counters.
        self.base_keys = set()
        units = _read_jsonl(self.units_path)
        good = 0
        for i, u in enumerate(units):
            if u.get("generator") != generator or u.get("params_sha") != params_sha(params):
                raise ValueError("%s line %d was written by another generator or with other "
                                 "parameters; use another --name or --out" % (self.units_path, i + 1))
            if int(u["unit"]) != i or any(k not in self.seen for k in u.get("new_keys", ())):
                break
            good = i + 1
        if good < len(units):
            self.repaired[self.units_path.name] = "kept %d of %d unit lines" % (good, len(units))
            _atomic_write(self.units_path, b"".join(_dumps(u) + b"\n" for u in units[:good]))
            units = units[:good]
        for u in units:
            self.base_keys.update(u.get("base_keys", ()))
        self.next_unit = len(units)
        self.state["next_unit"] = self.next_unit
        self.state["units_done"] = self.next_unit
        self.pairs_seen = {p["key7"] for p in _read_jsonl(self.pairs_path)}
        # 5-subset index for the septuple / almost-septuple scan (known + own records)
        self.quint_index: Dict[str, List[Tuple[Tuple[Fraction, ...], Fraction, str]]] = {}
        if pair_scan:
            for k, src in known_sextuple_index().items():
                self._index(canonical([parse_q(x) for x in k.split(",")]), "known:" + src)
            for rec in self.records:
                self._index([parse_q(x) for x in rec["elements"]], "seed:" + rec["key"])
        self.state["records"] = len(self.records)

    # ---------------------------------------------------------------- pairing
    def _index(self, elems: Sequence[Fraction], label: str) -> List[Tuple[str, Tuple, Fraction, Tuple, Fraction, str]]:
        """Add a sextuple's six 5-subsets; return the matches with other sextuples."""
        elems = [Fraction(x) for x in elems]
        hits = []
        for x in elems:
            Q = tuple(sorted(y for y in elems if y != x))
            qk = key_of(Q)
            for Q2, x2, label2 in self.quint_index.get(qk, ()):
                y = x2 if Q2 == Q else -x2        # Q2 is Q or -Q
                if y != x and label2 != label:
                    hits.append((qk, Q, x, Q2, y, label2))
            self.quint_index.setdefault(qk, []).append((Q, x, label))
        return hits

    # ---------------------------------------------------------------- one unit
    def commit_unit(self, unit: int, unit_info: dict, candidates: Sequence[Tuple[Sequence, dict]],
                    base_keys: Sequence[str] = ()) -> dict:
        """Verify and write the unit's sextuples, then the unit line, then the state.

        candidates: (elements in construction order, params) pairs; deduplicated by key
        (against the file and within the unit), pre-checked exactly, then verified by both
        verifiers in one --stream call each.  Only ACCEPT / ACCEPT_ZERO_SQUARE from BOTH
        verifiers is written.  Returns counters for the unit.
        """
        pending: List[dict] = []
        keys = set()
        rejected: List[dict] = []
        for elems, params in candidates:
            elems = [Fraction(x) for x in elems]
            k = key_of(elems)
            if k in self.seen or k in keys:
                continue
            if len(elems) != 6 or not is_diophantine(elems):
                rejected.append({"elements": [fmt(x) for x in elems], "why": "exact pre-check"})
                continue
            keys.add(k)
            pending.append({"type": "sextuple", "elements": [fmt(x) for x in elems], "key": k,
                            "provenance": {"generator": self.generator,
                                           "generator_version": GENERATOR_VERSION,
                                           "params": params},
                            "structure": structure_of(elems)})
        written: List[dict] = []
        if pending:
            certs = [_dumps({"elements": r["elements"]}) for r in pending]
            ver = verify_lines(certs, size=6)
            known = known_sextuple_index()
            for rec, (sa, sb) in zip(pending, ver):
                va, vb = sa["verdict"], sb["verdict"]
                if va == vb and va in ("ACCEPT", "ACCEPT_ZERO_SQUARE"):
                    rec["zero_square"] = va == "ACCEPT_ZERO_SQUARE"
                    rec["known"] = known.get(rec["key"])
                    rec["verification"] = {"A": va, "B": vb, "options": "--stream --size 6"}
                    written.append(rec)
                else:
                    rejected.append({"elements": rec["elements"], "why": "verifiers", "A": va, "B": vb})
        _append_lines(self.seeds_path, [_dumps(r) for r in written])
        for rec in written:
            self.seen[rec["key"]] = len(self.records)
            self.records.append(rec)
        n_pairs = self._scan_pairs(written)
        info = dict(unit_info)
        info.update({"unit": unit, "generator": self.generator,
                     "params_sha": params_sha(self.params), "written": len(written),
                     "rejected": rejected, "base_keys": list(base_keys),
                     "new_keys": [r["key"] for r in written]})
        _append_lines(self.units_path, [_dumps(info)])
        self.base_keys.update(base_keys)
        self.next_unit = unit + 1
        self.state.update({"next_unit": self.next_unit,
                           "units_done": self.next_unit,
                           "records": len(self.records),
                           "rejected": int(self.state.get("rejected", 0)) + len(rejected),
                           "almost_septuples": int(self.state.get("almost_septuples", 0)) + n_pairs})
        self.save_state()
        return {"written": len(written), "rejected": len(rejected), "pairs": n_pairs}

    def save_state(self) -> None:
        self.state["updated_utc"] = utc_now()
        _atomic_write(self.state_path, json.dumps(self.state, indent=1, allow_nan=False).encode())

    def _scan_pairs(self, written: Sequence[dict]) -> int:
        if not self.pair_scan:
            return 0
        found = []
        for rec in written:
            for qk, Q, x, Q2, y, label2 in self._index([parse_q(v) for v in rec["elements"]],
                                                        "seed:" + rec["key"]):
                seven = list(Q) + sorted((x, y))
                k7 = key_of(seven)
                if k7 in self.pairs_seen:
                    continue
                self.pairs_seen.add(k7)
                found.append((Q, x, y, rec["key"], label2, k7))
        lines = []
        for Q, x, y, k1, label2, k7 in found:
            seven = list(Q) + [x, y]
            if RG.rational_sqrt(x * y + 1) is not None:
                self._septuple(seven, k1, label2)          # raises SeptupleCandidate
            (sa, sb), = verify_lines([_dumps({"elements": [fmt(v) for v in seven]})], size=7)
            ok = all(s["verdict"] == "REJECT" and s["nonsquare_list"] == [[6, 7]] for s in (sa, sb))
            lines.append(_dumps({"type": "almost_septuple", "quintuple": [fmt(v) for v in Q],
                                 "x": fmt(x), "y": fmt(y), "xy_plus_1": fmt(x * y + 1),
                                 "key7": k7, "sextuples": [k1, label2],
                                 "verification": {"A": sa["verdict"], "B": sb["verdict"],
                                                  "nonsquare_A": sa["nonsquare_list"],
                                                  "nonsquare_B": sb["nonsquare_list"],
                                                  "as_expected": ok}}))
        _append_lines(self.pairs_path, lines)
        return len(lines)

    def _septuple(self, seven: Sequence[Fraction], k1: str, label2: str) -> None:
        """Save a 7-set flagged by the pair scan with both verifiers' full outputs, and stop.

        It is a SEPTUPLE CANDIDATE iff both verifiers accept it under the default options
        (exit 0 ACCEPT or 3 ACCEPT_ZERO_SQUARE); otherwise (only possible through a bug) it is
        saved as FLAGGED_REJECTED.  Either way SeptupleCandidate is raised and the run stops."""
        CANDIDATE_DIR.mkdir(parents=True, exist_ok=True)
        k7 = key_of(seven)
        tag = hashlib.sha256(k7.encode()).hexdigest()[:12]
        default = verifier_full_output(seven, 7, False)
        accepted = default["A"]["exit"] in (0, 3) and default["B"]["exit"] in (0, 3)
        doc = {"type": "septuple_candidate" if accepted else "flagged_rejected",
               "elements": [fmt(v) for v in seven], "key": k7,
               "zero_square": default["A"]["exit"] == 3,
               "from_sextuples": [k1, label2], "generator": self.generator, "found_utc": utc_now(),
               "verifier_default": default,
               "verifier_strict": verifier_full_output(seven, 7, True),
               "provenance": run_provenance()}
        fname = ("SEPTUPLE_CANDIDATE_generators_%s.json" if accepted else
                 "FLAGGED_REJECTED_generators_%s.json") % tag
        _atomic_write(CANDIDATE_DIR / fname, json.dumps(doc, indent=1).encode())
        print("%s %s (saved to %s)" % ("SEPTUPLE CANDIDATE" if accepted else
                                        "FLAGGED 7-set REJECTED by the verifiers (a bug)", k7,
                                        CANDIDATE_DIR / fname), flush=True)
        raise SeptupleCandidate(k7)


# ============================================================================
# shared: DKMS sextuples on a hub whose R has order 3
# ============================================================================
def _hhat_sorted_points(mw: TripleMW, B: float, max_points: int) -> Tuple[List[tuple], bool]:
    """Coset points (T, v, t_index, hhat) with hhat <= B, sorted by (hhat, v, t_index)."""
    pts = []
    complete = True
    counter = {"points": 0}
    for T, v, ti in mw.enumerate_coset("ellipsoid", B, counter):
        if counter["points"] > max_points:
            complete = False
            break
        h = mw.quad(v) if mw.r else 0.0
        if h <= B * (1 + 1e-9) + 1e-9:
            pts.append((T, tuple(v), ti, h))
    pts.sort(key=lambda z: (round(z[3], 9), z[1], z[2]))
    return pts, complete


def mw_summary(mw: TripleMW) -> dict:
    return {"rank": mw.r, "rank_bounds": [mw.rank_lower, mw.rank_upper],
            "rank_certified": bool(mw.rank_certified), "torsion": list(mw.torsion_structure),
            "generator_heights": [round(mw.H[i][i], 6) for i in range(mw.r)],
            "points_added": list(mw.points_added)}


def dkms_sextuples(hub: Sequence[Fraction], mw: TripleMW, per_hub: int, height0: float,
                   height_max: float, max_points: int) -> Tuple[List[Tuple[list, dict]], dict]:
    """Sextuples {a, b, c, d, e_+, e_-} for the smallest-height coset points d of a hub with R of
    order 3 (so e_+ e_- + 1 is a square automatically; every candidate is re-checked exactly
    and by both verifiers).  The radius grows height0, 4 height0, ... up to height_max until
    per_hub distinct sextuples are found.  Returns (candidates, info)."""
    a, b, c = (Fraction(x) for x in hub)
    out: List[Tuple[list, dict]] = []
    info = {"radii": [], "points": 0, "complete": True}
    if mw.r == 0:
        info["status"] = "rank 0 (%s)" % ("certified" if mw.rank_certified else "uncertified")
        return out, info
    B = float(height0)
    seen = set()
    while True:
        pts, complete = _hhat_sorted_points(mw, B, max_points)
        info["radii"].append(B)
        info["points"] = len(pts)
        info["complete"] = complete
        out, seen = [], set()
        for T, v, ti, h in pts:
            d = mw.x_of(T)
            if d is None or d == 0 or d in (a, b, c) or a * b * c * d == 1:
                continue
            ep, em = RG.quad_ext(a, b, c, d)
            S6 = [a, b, c, d, ep, em]
            if 0 in S6 or len(set(S6)) != 6:
                continue
            k = key_of(S6)
            if k in seen:
                continue
            seen.add(k)
            out.append((S6, {"coset_v": list(v), "coset_t_index": ti, "hhat": round(h, 6),
                             "d": fmt(d), "e_plus": fmt(ep), "e_minus": fmt(em)}))
            if len(out) >= per_hub:
                break
        if len(out) >= per_hub or B >= height_max or not complete:
            break
        B = min(4 * B, float(height_max))
    info["found"] = len(out)
    return out, info


# ============================================================================
# the generators
# ============================================================================
class Generator:
    name = "base"

    def __init__(self, params: dict):
        self.params = dict(params)

    def units(self, start: int) -> Iterator[Tuple[int, object]]:
        raise NotImplementedError

    def process(self, index: int, unit, store: SeedStore
                ) -> Tuple[dict, List[Tuple[list, dict]], List[str]]:
        raise NotImplementedError


class DKMSGenerator(Generator):
    """(a) DKMS-type family T(t), t = p/q > 0 by height (T(-t) = -T(t))."""
    name = "dkms"
    DEFAULTS = {"t_max_height": None, "per_hub": 2, "height0": 50.0, "height_max": 300.0,
                "max_points": 20000, "saturation_bound": 1000, "rand_seed": 1, "max_effort": 3,
                "isogeny_search": True, "t_list": None}

    def units(self, start: int):
        if self.params.get("t_list"):
            seq = (parse_q(t) for t in self.params["t_list"])
        else:
            seq = rationals_by_height(self.params["t_max_height"], positive_only=True)
        for i, t in enumerate(seq):
            if i >= start:
                yield i, t

    def process(self, index, t, store):
        p = self.params
        info = {"t": fmt(t), "height_t": naive_height(t)}
        try:
            hub = KN.family_triple(t)
        except ValueError as ex:
            info["status"] = "degenerate t (%s)" % ex
            return info, [], []
        if not is_diophantine(hub):
            info["status"] = "degenerate triple (zero, repeated or not Diophantine)"
            return info, [], []
        hk = key_of(hub)
        info["hub"] = [fmt(x) for x in hub]
        if hk in store.base_keys:
            info["status"] = "hub already processed (same set as an earlier t)"
            return info, [], []
        if r_order(*hub) != 3:
            raise AssertionError("R does not have order 3 on T(%s)" % fmt(t))
        t0 = time.time()
        mw = TripleMW(*hub, pari=default_pari(), saturation_bound=p["saturation_bound"],
                      rand_seed=p["rand_seed"], max_effort=p["max_effort"],
                      isogeny_search=p["isogeny_search"])
        info["mw"] = mw_summary(mw)
        info["mw_seconds"] = round(time.time() - t0, 3)
        cands, dinfo = dkms_sextuples(hub, mw, p["per_hub"], p["height0"], p["height_max"],
                                      p["max_points"])
        info["enumeration"] = dinfo
        info["status"] = "ok"
        out = []
        for S6, extra in cands:
            prm = {"mechanism": "DKMS family T(t): R of order 3 on E_T(t)", "t": fmt(t),
                   "hub": [fmt(x) for x in hub]}
            prm.update(info["mw"])
            prm.update(extra)
            out.append((S6, prm))
        return info, out, [hk]


class GibbsGenerator(Generator):
    """(b) regular quintuples from small triples + certified engine + regular closure."""
    name = "gibbs"
    DEFAULTS = {"triple_height": 40, "height": 100.0, "skip_regular_triples": False,
                "quad_mode": "regular", "quad_height": 30.0, "quad_per_triple": 4,
                "closure": True, "saturation_bound": 1000, "rand_seed": 1, "max_effort": 3,
                "isogeny_search": True, "max_engine_points": 200000, "triples": None}

    def __init__(self, params):
        super().__init__(params)
        self._triples = None

    def triple_list(self):
        if self._triples is None:
            if self.params.get("triples"):
                self._triples = [canonical(parse_q(x) for x in t) for t in self.params["triples"]]
            else:
                self._triples = triples_by_height(int(self.params["triple_height"]))
        return self._triples

    def units(self, start: int):
        T = self.triple_list()
        for i in range(start, len(T)):
            yield i, T[i]

    def process(self, index, T, store):
        p = self.params
        a, b, c = T
        info = {"triple": [fmt(x) for x in T],
                "triple_height": max(naive_height(x) for x in T)}
        try:
            ds = RG.triple_ext(a, b, c)
        except ValueError:
            info["status"] = "not a Diophantine triple"
            return info, [], []
        regular_triple = 0 in ds
        info["regular_triple"] = regular_triple
        if regular_triple and p["skip_regular_triples"]:
            info["status"] = "regular triple skipped"
            return info, [], []
        bases = []
        keys = []
        dlist: List[Tuple[str, Fraction]] = []
        if p["quad_mode"] in ("regular", "both"):
            dlist += [("d" + sg, d) for sg, d in zip("+-", ds)]
        if p["quad_mode"] in ("coset", "both"):
            # quadruple extensions d of T from the coset S + 2E(Q) of E_T (smallest heights)
            mwT = TripleMW(a, b, c, pari=default_pari(), saturation_bound=p["saturation_bound"],
                           rand_seed=p["rand_seed"], max_effort=p["max_effort"],
                           isogeny_search=p["isogeny_search"])
            info["triple_mw"] = mw_summary(mwT)
            pts, _ = _hhat_sorted_points(mwT, p["quad_height"], 100000)
            cos: List[Tuple[str, Fraction]] = []
            for Tp, v, ti, h in pts:
                d = mwT.x_of(Tp)
                if d is None or d == 0 or d in T or any(d == z for _, z in cos + dlist):
                    continue
                cos.append(("coset v=%s t=%d hhat=%.4f" % (list(v), ti, h), d))
                if len(cos) >= int(p["quad_per_triple"]):
                    break
            dlist += cos
        if p["quad_mode"] not in ("regular", "coset", "both"):
            raise ValueError("quad_mode must be regular, coset or both")
        for sgn_d, d in dlist:
            if d == 0 or d in T:
                continue
            Q4 = [a, b, c, d]
            try:
                es = RG.quad_ext(*Q4)
            except ValueError:
                continue
            for sgn_e, e in zip("+-", es):
                if e == 0 or e in Q4:
                    continue
                P = Q4 + [e]
                if not is_diophantine(P):
                    continue
                pk = key_of(P)
                if pk in store.base_keys or pk in keys:
                    continue
                keys.append(pk)
                bases.append((P, sgn_d, sgn_e))
        info["quintuples"] = []
        out = []
        for P, sgn_d, sgn_e in bases:
            qi = {"quintuple": [fmt(x) for x in P], "d_kind": sgn_d, "e_sign": sgn_e}
            t0 = time.time()
            fs: Dict[Fraction, dict] = {}
            try:
                res = engine_extend(P, height=p["height"], pari=default_pari(),
                             saturation_bound=p["saturation_bound"], rand_seed=p["rand_seed"],
                             max_effort=p["max_effort"], isogeny_search=p["isogeny_search"],
                             max_points=p["max_engine_points"])
                eng = {"triple_indices": list(res.triple),
                       "triple": [fmt(P[i]) for i in res.triple],
                       "rank": res.mw.r, "rank_bounds": [res.mw.rank_lower, res.mw.rank_upper],
                       "rank_certified": bool(res.mw.rank_certified), "complete": res.complete,
                       "certified": res.certified, "requested_height": p["height"],
                       "certified_radius": json_float(res.radius), "points": res.points,
                       "saturation_bound": p["saturation_bound"],
                       "extensions": [[fmt(e.x), round(e.height, 6)] for e in res.sorted_extensions()]}
                for e in res.sorted_extensions():
                    fs.setdefault(e.x, {"found_by": [], "hhat": None})
                    fs[e.x]["found_by"].append("engine")
                    fs[e.x]["hhat"] = round(e.height, 6)
            except Exception as ex:  # recorded; the closure below still runs
                eng = {"error": "%s: %s" % (type(ex).__name__, ex)}
            qi["engine"] = eng
            if p["closure"]:
                clo = regular_closure(P)
                qi["closure"] = [[fmt(f), rel] for f, rel in clo]
                for f, rel in clo:
                    fs.setdefault(f, {"found_by": [], "hhat": None})
                    fs[f]["found_by"].append("regular_closure:" + rel)
            qi["seconds"] = round(time.time() - t0, 3)
            info["quintuples"].append(qi)
            for f in sorted(fs, key=lambda z: (fs[z]["hhat"] is None, fs[z]["hhat"] or 0,
                                               naive_height(z), z)):
                S6 = P + [f]
                rels = relations_of(P, f)
                irregular = not (rels["R3_pairs"] or rels["R4_triples"] or rels["R5_quadruples"])
                prm = {"mechanism": ("Gibbs-type: regular quintuple R = T + d + e(T+d) with d = "
                                     "d_+-(T)" if sgn_d[0] == "d" else
                                     "Gibbs-type variant: quintuple R = T + d + e(T+d) with d a "
                                     "coset point of E_T") +
                                    ", sixth element f by the certified engine / regular closure",
                       "triple": [fmt(x) for x in T], "regular_triple": regular_triple,
                       "d": fmt(P[3]), "d_kind": sgn_d, "e": fmt(P[4]), "e_sign": sgn_e,
                       "f": fmt(f), "f_irregular": irregular, "f_relations": rels,
                       "found_by": fs[f]["found_by"], "f_hhat_on_engine_curve": fs[f]["hhat"],
                       "engine": {k: v for k, v in eng.items() if k != "extensions"}}
                out.append((S6, prm))
        info["status"] = "ok"
        return info, out, keys


# Kubert's family of curves with torsion Z/2 x Z/6:  y^2 + (1-c) x y - b y = x^3 - b x^2,
# b = c + c^2, c = (10 - 2u)/(u^2 - 9)  (u != +-3).
def kubert_z2z6(u: Fraction) -> Optional[List[Fraction]]:
    u = Fraction(u)
    if u * u == 9:
        return None
    c = (10 - 2 * u) / (u * u - 9)
    b = c + c * c
    if b == 0 or c == 0:
        return None
    return [1 - c, -b, -b, Fraction(0), Fraction(0)]


def _two_torsion_model(ainvs: Sequence[Fraction]):
    """Y^2 = X^3 + b2 X^2 + 8 b4 X + 16 b6 with X = 4x, Y = 4(2y + a1 x + a3): returns
    (roots e_i if all rational else None, map (x, y) -> (X, Y))."""
    a1, a2, a3, a4, a6 = (Fraction(v) for v in ainvs)
    b2, b4, b6 = a1 * a1 + 4 * a2, a1 * a3 + 2 * a4, a3 * a3 + 4 * a6
    pari = default_pari()
    x = pari("x")
    f = x ** 3 + pari(str(b2)) * x ** 2 + pari(str(8 * b4)) * x + pari(str(16 * b6))
    fac = pari.factor(f)
    roots = []
    for i in range(len(fac[0])):
        g = fac[0][i]
        if int(pari.poldegree(g)) == 1:
            r = -gen_to_fraction(pari.polcoef(g, 0)) / gen_to_fraction(pari.polcoef(g, 1))
            roots += [r] * int(fac[1][i])
    roots = sorted(roots)

    def to_XY(P):
        xx, yy = gen_to_fraction(P[0]), gen_to_fraction(P[1])
        return 4 * xx, 4 * (2 * yy + a1 * xx + a3)
    return (roots if len(roots) == 3 else None), to_XY


def triple_from_points(e: Sequence[Fraction], S: Tuple[Fraction, Fraction],
                       XR: Fraction) -> Optional[Tuple[Fraction, Fraction, Fraction]]:
    """research/P02_STRUCTURE.md section 1.3: the triple of (E, S, R), or None if X(R) - X(S)
    is not a nonzero square or S is 2-torsion."""
    XS, YS = S
    if YS == 0 or XR == XS:
        return None
    lam = RG.rational_sqrt(1 / (XR - XS))
    if lam is None:
        return None
    bc, ac, ab = ((XS - ei) * lam * lam for ei in e)
    abc = YS * lam ** 3
    if abc == 0 or abc * abc != ab * ac * bc:
        raise AssertionError("S is not on the curve")
    return (abc / bc, abc / ac, abc / ab)


class Order3Generator(Generator):
    """(c) irregular hubs with R of order 3, from Kubert Z/2 x Z/6 curves."""
    name = "order3"
    DEFAULTS = {"u_max_height": None, "s_box": 2, "rank_effort": 1, "max_hubs_per_curve": 4,
                "include_regular": False, "per_hub": 2, "height0": 50.0, "height_max": 300.0,
                "max_points": 20000, "saturation_bound": 1000, "rand_seed": 1, "max_effort": 3,
                "isogeny_search": True, "u_list": None}

    def units(self, start: int):
        if self.params.get("u_list"):
            seq = (parse_q(u) for u in self.params["u_list"])
        else:
            seq = rationals_by_height(self.params["u_max_height"])
        for i, u in enumerate(seq):
            if i >= start:
                yield i, u

    def hubs_of_curve(self, u: Fraction, info: dict, exclude=()) -> List[dict]:
        """The order-3 triples of the Kubert curve E_u from S = sum n_i G_i + T (|n_i| <= s_box)."""
        p = self.params
        pari = default_pari()
        ainvs = kubert_z2z6(u)
        if ainvs is None:
            info["status"] = "degenerate u"
            return []
        E = pari.ellinit([str(v) for v in ainvs])
        if len(E) == 0:
            info["status"] = "singular curve"
            return []
        tors = pari.elltors(E)
        struct = [int(v) for v in tors[1]]
        info["curve"] = {"ainvs": [fmt(v) for v in ainvs], "torsion": struct}
        if struct != [6, 2]:
            info["status"] = "torsion %s, not Z/2 x Z/6" % struct
            return []
        roots, to_XY = _two_torsion_model(ainvs)
        if roots is None or len(set(roots)) != 3:
            raise AssertionError("Z/2 x Z/6 curve without three rational 2-torsion roots")
        g6, g2 = tors[2][0], tors[2][1]
        torsion = [pari.elladd(E, pari.ellmul(E, g6, i), pari.ellmul(E, g2, j))
                   for i in range(6) for j in range(2)]
        R3 = [P for P in torsion if len(P) > 1 and int(pari.ellorder(E, P)) == 3]
        if len(R3) != 2:
            raise AssertionError("expected two points of order 3")
        XR = to_XY(R3[0])[0]
        if to_XY(R3[1])[0] != XR:
            raise AssertionError("the two order-3 points have different X")
        pari.setrand(p["rand_seed"])
        eff = int(p["rank_effort"])
        rk = pari.ellrank(E, eff)
        while len(rk[3]) < int(rk[1]) and eff < p["max_effort"]:
            eff += 1
            rk = pari.ellrank(E, eff, rk[3])
        pts = list(rk[3])
        info["curve"].update({"rank_bounds": [int(rk[0]), int(rk[1])], "points_found": len(pts),
                              "rank_effort": eff})
        if pts:
            pts = list(pari.ellsaturation(E, pts, 100))
            H0 = pari.ellheightmatrix(E, pts)
            U = pari.qflllgram(H0)
            r = len(pts)
            gens = []
            for j in range(r):
                Pj = pari([0])
                for i in range(r):
                    n = int(U[i, j])
                    if n:
                        Pj = pari.elladd(E, Pj, pari.ellmul(E, pts[i], n))
                gens.append(Pj)
        else:
            gens = []
        info["curve"]["generator_heights"] = [round(float(pari.ellheight(E, g)), 6) for g in gens]
        hubs: List[dict] = []
        seen = set(exclude)
        L = int(p["s_box"])
        combos = sorted(product(range(-L, L + 1), repeat=len(gens)),
                        key=lambda ns: (sum(abs(n) for n in ns), ns))
        for ns in combos:
            base = pari([0])
            for g, n in zip(gens, ns):
                if n:
                    base = pari.elladd(E, base, pari.ellmul(E, g, n))
            for ti, T in enumerate(torsion):
                S = pari.elladd(E, base, T)
                if len(S) == 1:
                    continue
                trip = triple_from_points(roots, to_XY(S), XR)
                if trip is None or 0 in trip or len(set(trip)) != 3:
                    continue
                k = key_of(trip)
                if k in seen:
                    continue
                seen.add(k)
                if not is_diophantine(trip):
                    raise AssertionError("triple_from_points gave a non-Diophantine triple")
                regular = 0 in RG.triple_ext(*trip)
                hubs.append({"hub": canonical(trip), "key": k, "S_coords": list(ns),
                             "S_torsion_index": ti, "regular": regular,
                             "S_torsion": all(n == 0 for n in ns)})
        return hubs

    def process(self, index, u, store):
        p = self.params
        info = {"u": fmt(u), "height_u": naive_height(u)}
        hubs = self.hubs_of_curve(u, info, exclude=store.base_keys)
        if "status" in info:
            return info, [], []
        info["hubs_found"] = [{"hub": [fmt(x) for x in h["hub"]], "regular": h["regular"],
                               "S_coords": h["S_coords"], "S_torsion_index": h["S_torsion_index"]}
                              for h in hubs]
        use = [h for h in hubs if p["include_regular"] or not h["regular"]]
        use = use[:int(p["max_hubs_per_curve"])]
        out, keys, per = [], [], []
        for h in use:
            hub = h["hub"]
            if not order3_identity(*hub) or r_order(*hub) != 3:
                raise AssertionError("hub %s: R does not have order 3" % [fmt(x) for x in hub])
            t0 = time.time()
            mw = TripleMW(*hub, pari=default_pari(), saturation_bound=p["saturation_bound"],
                          rand_seed=p["rand_seed"], max_effort=p["max_effort"],
                          isogeny_search=p["isogeny_search"])
            ms = mw_summary(mw)
            if mw.torsion_structure != [6, 2]:
                raise AssertionError("hub curve torsion %s" % mw.torsion_structure)
            cands, dinfo = dkms_sextuples(hub, mw, p["per_hub"], p["height0"], p["height_max"],
                                          p["max_points"])
            per.append({"hub": [fmt(x) for x in hub], "regular": h["regular"], "mw": ms,
                        "mw_seconds": round(time.time() - t0, 3), "enumeration": dinfo})
            keys.append(h["key"])
            for S6, extra in cands:
                prm = {"mechanism": ("order-3 hub from a Kubert Z/2xZ/6 curve: R of order 3 on "
                                     "E_hub, DKMS 3-cycle {d, e+, e-}"),
                       "u": fmt(u), "kubert_ainvs": info["curve"]["ainvs"],
                       "hub": [fmt(x) for x in hub], "hub_regular": h["regular"],
                       "S_coords": h["S_coords"], "S_torsion_index": h["S_torsion_index"]}
                prm.update(ms)
                prm.update(extra)
                out.append((S6, prm))
        info["hubs_used"] = per
        info["status"] = "ok"
        return info, out, keys


GENERATORS: Dict[str, type] = {g.name: g for g in (DKMSGenerator, GibbsGenerator, Order3Generator)}


def make_params(gen: str, overrides: Optional[dict] = None) -> dict:
    cls = GENERATORS[gen]
    params = dict(cls.DEFAULTS)
    for k, v in (overrides or {}).items():
        if k not in params:
            raise ValueError("unknown parameter %r for %s" % (k, gen))
        params[k] = v
    return params


# ============================================================================
# driver
# ============================================================================
def run(gen: str, out_dir=DEFAULT_OUT, name: Optional[str] = None, params: Optional[dict] = None,
        budget_seconds: float = 900.0, max_units: Optional[int] = None, unit_timeout: float = 300.0,
        verbose: bool = True, pair_scan: bool = True) -> dict:
    """Run (or resume) generator ``gen``.  Stops when the wall-clock budget is used, after
    ``max_units`` units in total (counting earlier invocations), or when the units run out.
    Returns a summary of this invocation."""
    from cysignals.alarm import AlarmInterrupt, alarm, cancel_alarm
    params = make_params(gen, params)
    name = name or gen
    store = SeedStore(out_dir, name, gen, params, pair_scan=pair_scan)
    g = GENERATORS[gen](params)
    prov = run_provenance()                    # the code as it is when the run starts
    started, t_wall, c0 = utc_now(), time.time(), cpu_seconds()
    done = written = 0
    stop_reason = "units exhausted"
    if verbose:
        print("[%s] %s: resume at unit %d (%d records)%s" % (
            utc_now(), name, store.next_unit, len(store.records),
            "; repaired %s" % store.repaired if any(store.repaired.values()) else ""), flush=True)
    try:
        for index, unit in g.units(store.next_unit):
            if max_units is not None and index >= max_units:
                stop_reason = "max_units"
                break
            if time.time() - t_wall >= budget_seconds:
                stop_reason = "budget"
                break
            u0, uc0 = time.time(), cpu_seconds()
            try:
                alarm(unit_timeout)
                info, cands, bkeys = g.process(index, unit, store)
                cancel_alarm()
            except AlarmInterrupt:
                info, cands, bkeys = {"unit_repr": str(unit), "status": "timeout",
                                      "timeout_seconds": unit_timeout}, [], []
            except SeptupleCandidate:
                cancel_alarm()
                raise
            except Exception as ex:
                cancel_alarm()
                info, cands, bkeys = {"unit_repr": str(unit), "status": "error",
                                      "error": "%s: %s" % (type(ex).__name__, ex)}, [], []
            info["seconds"] = round(time.time() - u0, 3)
            info["cpu_seconds"] = round(cpu_seconds() - uc0, 3)
            res = store.commit_unit(index, info, cands, bkeys)
            done += 1
            written += res["written"]
            store.state["cpu_seconds"] = float(store.state.get("cpu_seconds", 0.0)) + (cpu_seconds() - uc0)
            store.state["wall_seconds"] = float(store.state.get("wall_seconds", 0.0)) + (time.time() - u0)
            store.save_state()
            if verbose:
                print("[%s] %s unit %d %s: %s, +%d sextuples (total %d)%s, %.1fs" % (
                    utc_now()[11:19], name, index, info.get("t") or info.get("u") or
                    info.get("triple"), info.get("status"), res["written"], len(store.records),
                    ", %d almost-septuples" % res["pairs"] if res["pairs"] else "",
                    info["seconds"]), flush=True)
    except SeptupleCandidate as ex:
        stop_reason = "SEPTUPLE CANDIDATE %s" % ex
    summary = {"name": name, "generator": gen, "started_utc": started, "ended_utc": utc_now(),
               "wall_seconds": round(time.time() - t_wall, 3),
               "cpu_seconds": round(cpu_seconds() - c0, 3), "units": done,
               "records_written": written, "records_total": len(store.records),
               "next_unit": store.next_unit, "stop_reason": stop_reason,
               "budget_seconds": budget_seconds, "max_units": max_units,
               "unit_timeout": unit_timeout, "params": params, "provenance": prov}
    _append_lines(store.runs_path, [_dumps(summary)])
    if verbose:
        print("[%s] %s: stop (%s); %d units, %d new sextuples, %.1f CPU s" % (
            utc_now(), name, stop_reason, done, written, summary["cpu_seconds"]), flush=True)
    return summary


# ============================================================================
# report and audit
# ============================================================================
def report(out_dir=DEFAULT_OUT) -> dict:
    """Yields of every run in ``out_dir``: records, distinct keys, CPU, rates, overlaps."""
    out_dir = Path(out_dir)
    known = known_sextuple_index()
    runs = {}
    all_keys: Dict[str, set] = {}
    for st_path in sorted(out_dir.glob("*.state.json")):
        name = st_path.name[:-len(".state.json")]
        st = json.loads(st_path.read_text())
        recs = _read_jsonl(out_dir / (name + ".jsonl"))
        units = _read_jsonl(out_dir / (name + ".units.jsonl"))
        pairs = _read_jsonl(out_dir / (name + ".pairs.jsonl"))
        keys = {r["key"] for r in recs}
        all_keys[name] = keys
        cpu = float(st.get("cpu_seconds", 0.0))
        status: Dict[str, int] = {}
        for u in units:
            s = str(u.get("status", "?")).split(" (")[0]
            status[s] = status.get(s, 0) + 1
        runs[name] = {
            "generator": st.get("generator"), "params": st.get("params"),
            "units": len(units), "unit_status": status, "records": len(recs),
            "distinct_keys": len(keys), "zero_square": sum(1 for r in recs if r.get("zero_square")),
            "known_overlap": sorted({known[k] for k in keys if k in known}),
            "cpu_minutes": round(cpu / 60.0, 3),
            "sextuples_per_cpu_minute": round(len(keys) / (cpu / 60.0), 3) if cpu > 0 else None,
            "almost_septuples": len(pairs),
            "verifier_verdicts": sorted({(r["verification"]["A"], r["verification"]["B"]) for r in recs}),
            "max_digits": max((len(x) for r in recs for x in r["elements"]), default=0),
        }
        if st.get("generator") in ("dkms", "order3"):
            hubs = {",".join(r["provenance"]["params"]["hub"]) for r in recs}
            runs[name]["distinct_hubs"] = len(hubs)
        if st.get("generator") == "gibbs":
            runs[name]["base_quintuples"] = sum(len(u.get("quintuples", [])) for u in units)
            runs[name]["certified_quintuples"] = sum(
                1 for u in units for q in u.get("quintuples", []) if q.get("engine", {}).get("certified"))
            runs[name]["f_irregular"] = sum(1 for r in recs if r["provenance"]["params"].get("f_irregular"))
    names = sorted(all_keys)
    overlap = {"%s & %s" % (a, b): len(all_keys[a] & all_keys[b]) for a, b in combinations(names, 2)}
    union = set().union(*all_keys.values()) if all_keys else set()
    return {"runs": runs, "pairwise_overlap": overlap, "distinct_total": len(union),
            "known_total_overlap": sorted({known[k] for k in union if k in known}),
            "cross_scan": cross_scan(out_dir)}


def cross_scan(out_dir=DEFAULT_OUT) -> dict:
    """Pairs of sextuples sharing five elements across ALL seed files and known.py.

    Returns the almost-septuples (x*y+1 not a square) and the septuple candidates (x*y+1 a
    square, 0 included) as 7-set keys.  Known-known pairs are left out.  A septuple
    candidate must then be checked with both verifiers (``run`` does this automatically
    within one run; this scan only reports)."""
    out_dir = Path(out_dir)
    index: Dict[str, List[Tuple[Tuple[Fraction, ...], Fraction, str]]] = {}
    almost, septs = set(), set()

    def add(elems, label):
        elems = [Fraction(x) for x in elems]
        for x in elems:
            Q = tuple(sorted(y for y in elems if y != x))
            qk = key_of(Q)
            for Q2, x2, label2 in index.get(qk, ()):
                y = x2 if Q2 == Q else -x2
                if y == x or (label.startswith("known:") and label2.startswith("known:")):
                    continue
                k7 = key_of(list(Q) + [x, y])
                (septs if RG.rational_sqrt(x * y + 1) is not None else almost).add(k7)
            index.setdefault(qk, []).append((Q, x, label))
    for k, src in known_sextuple_index().items():
        add([parse_q(x) for x in k.split(",")], "known:" + src)
    n = 0
    for path in sorted(out_dir.glob("*.jsonl")):
        if path.name.endswith((".units.jsonl", ".pairs.jsonl", ".runs.jsonl")):
            continue
        for rec in _read_jsonl(path):
            add([parse_q(x) for x in rec["elements"]], "%s:%s" % (path.name, rec["key"]))
            n += 1
    return {"sextuples_scanned": n, "almost_septuples": sorted(almost),
            "septuple_candidates": sorted(septs)}


def audit(out_dir=DEFAULT_OUT) -> dict:
    """Re-verify every line of every seed file with both verifiers (--stream --size 6)."""
    out_dir = Path(out_dir)
    res = {}
    for path in sorted(out_dir.glob("*.jsonl")):
        if path.name.endswith((".units.jsonl", ".pairs.jsonl", ".runs.jsonl")):
            continue
        lines = [ln.rstrip(b"\n") for ln in path.read_bytes().splitlines() if ln.strip()]
        verdicts: Dict[str, int] = {}
        bad = 0
        for i in range(0, len(lines), 2000):
            for sa, sb in verify_lines(lines[i:i + 2000], size=6):
                k = "%s/%s" % (sa["verdict"], sb["verdict"])
                verdicts[k] = verdicts.get(k, 0) + 1
                if sa["verdict"] != sb["verdict"] or sa["verdict"] not in ("ACCEPT", "ACCEPT_ZERO_SQUARE"):
                    bad += 1
        res[path.name] = {"lines": len(lines), "verdicts": verdicts, "bad": bad,
                          "sha256": _sha256_file(path)}
    return res


# ============================================================================
# CLI
# ============================================================================
def _add_gen_args(sp: argparse.ArgumentParser, gen: str) -> None:
    for k, v in GENERATORS[gen].DEFAULTS.items():
        flag = "--" + k.replace("_", "-")
        if isinstance(v, bool):
            sp.add_argument(flag, dest=k, action=argparse.BooleanOptionalAction, default=None)
        elif k in ("t_list", "u_list"):
            sp.add_argument(flag, dest=k, default=None, help="comma-separated rationals")
        elif k == "triples":
            sp.add_argument(flag, dest=k, default=None, help="triples a,b,c;a,b,c;...")
        elif k == "quad_mode":
            sp.add_argument(flag, dest=k, default=None, choices=("regular", "coset", "both"))
        elif isinstance(v, float):
            sp.add_argument(flag, dest=k, type=float, default=None)
        else:
            sp.add_argument(flag, dest=k, type=int, default=None)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m src.p02.generators",
                                 description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("run", help="run or resume a generator")
    gsub = pr.add_subparsers(dest="gen", required=True)
    for gen in GENERATORS:
        sp = gsub.add_parser(gen)
        sp.add_argument("--out", default=str(DEFAULT_OUT))
        sp.add_argument("--name", default=None)
        sp.add_argument("--budget-seconds", type=float, default=900.0)
        sp.add_argument("--max-units", type=int, default=None)
        sp.add_argument("--unit-timeout", type=float, default=300.0)
        sp.add_argument("--quiet", action="store_true")
        _add_gen_args(sp, gen)
    rp = sub.add_parser("report", help="yields of every run in the out dir")
    rp.add_argument("--out", default=str(DEFAULT_OUT))
    rp.add_argument("--json", default=None, help="also write the report to this file")
    au = sub.add_parser("audit", help="re-verify every seed file with both verifiers")
    au.add_argument("--out", default=str(DEFAULT_OUT))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        over = {}
        for k in GENERATORS[a.gen].DEFAULTS:
            v = getattr(a, k, None)
            if v is None:
                continue
            if k in ("t_list", "u_list"):
                v = [fmt(parse_q(x)) for x in v.split(",") if x.strip()]
            elif k == "triples":
                v = [[fmt(parse_q(x)) for x in t.split(",")] for t in v.split(";") if t.strip()]
            over[k] = v
        try:
            s = run(a.gen, out_dir=a.out, name=a.name, params=over, budget_seconds=a.budget_seconds,
                    max_units=a.max_units, unit_timeout=a.unit_timeout, verbose=not a.quiet)
        except ValueError as ex:
            print("error: %s" % ex, file=sys.stderr)
            return 2
        return 2 if s["stop_reason"].startswith("SEPTUPLE") else 0
    if a.cmd == "report":
        r = report(a.out)
        text = json.dumps(r, indent=1, default=str)
        print(text)
        if a.json:
            _atomic_write(Path(a.json), text.encode())
        return 0
    if a.cmd == "audit":
        r = audit(a.out)
        print(json.dumps(r, indent=1))
        return 0 if all(v["bad"] == 0 for v in r.values()) else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
