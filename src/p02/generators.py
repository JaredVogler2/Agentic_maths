#!/usr/bin/env python3
"""Seed generators of rational Diophantine sextuples for the P02 miner.

Three generators, each deterministic, resumable and bounded by a wall-clock budget.  Every
emitted sextuple passes BOTH repository verifiers (``verifiers/p02_verify.py`` and
``verifiers/p02_verify.c``), run on the exact bytes of its line, before the line is written.
Documentation, measured yields and open issues: ``src/p02/GENERATORS_README.md``.  Tests:
``tests/p02/test_generators.py``.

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
            ``quad_mode`` chooses d: "regular" (d_+-(T), the spec), "coset" (the smallest
            coset points of E_T, which may include d_+-(T)), "coset_irregular" (the same with
            d_+-(T) left out as d and as e, so neither T + {d} nor T + {e} is a regular
            quadruple) or "both".
``order3``  Irregular order-3 hubs: the published DKMS order-3 mechanism (DKMS 2017, triples
            whose induced curve has torsion Z/2 x Z/6) applied to irregular triples, found
            as in research/P02_STRUCTURE.md sections 1.2-1.3.  The DKMS 3-cycle works for ANY
            triple whose point R has order 3, not only for the regular triples T(t).  Such
            triples come from curves E with torsion Z/2 x Z/6 (Kubert's family, parameter u),
            an order-3 point R of E (automatically in 2E(Q)) and a rational point S of E with
            X(R) - X(S) a nonzero square (the genus-2 cover of E): with lam^2 = 1/(X(R) - X(S)),
                bc, ac, ab = lam^2 (X(S) - e_1), lam^2 (X(S) - e_2), lam^2 (X(S) - e_3),
                abc = lam^3 Y(S)
            on Y^2 = (X - e_1)(X - e_2)(X - e_3).  S of order 6 gives the regular triples
            T(t); S of infinite order gives irregular hubs.  Every hub is re-checked exactly
            (Diophantine, R of order 3 by the group law, and (C+3A)^2 = (A^2+1)(C^2-4B-3)),
            and then produces sextuples exactly as ``dkms`` does.  By default only irregular
            hubs are kept (regular ones are ``dkms``'s domain; ``--include-regular`` keeps
            them, tagged).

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
                         certificate (the verifiers read only "elements"), and it is exactly
                         the byte string both verifiers accepted.  The file is append-only
                         (a partial last line left by a crash is truncated; nothing else is
                         ever rewritten, except by the explicit ``repair`` command).
    <name>.units.jsonl   one line per work unit (t, triple, curve ...): status, rank data,
                         certified coverage, the base keys it consumed, "new_keys" (the
                         records the unit accounts for), timings (process: seconds,
                         cpu_seconds; verification and pair scan: commit_seconds,
                         commit_cpu_seconds) and the run_id of the invocation that committed
                         it.  Negative results (e.g. "this quintuple has no extension with
                         hhat <= B on E_T, certified") are recorded here.
    <name>.pairs.jsonl   almost-septuples found by pairing emitted sextuples with each other
                         and with known.py's sextuples (two sextuples sharing five elements).
                         Each is run through both verifiers; "as_expected" records whether
                         both REJECT at exactly the pair (6, 7).  A line with as_expected
                         false (a bug somewhere) is still written, flagged, and a WARNING is
                         printed.
    <name>.state.json    small state file: generator, version, parameters, counters,
                         cumulative CPU and wall time.  A cache: the counters are rebuilt
                         from the files on every start, and it is written at the start and
                         end of every invocation and after every unit (atomic rename).
    <name>.runs.jsonl    two lines per invocation, linked by run_id: {"event": "start", ...}
                         (argv, git commit, SHA-256 of the code, library versions, host, the
                         resume point) written and fsynced before any work, and
                         {"event": "end", ...} (CPU and wall time, units, records, stop
                         reason) at exit.  A killed invocation has only its start line.
                         (Lines of runs made before the start/end scheme have no "event".)
    <name>.lock          the run lock (fcntl.flock, held for the whole invocation): a second
                         invocation on the same <out>/<name> is refused (RunLocked, exit 75).

Determinism and resume.  Units are enumerated in a fixed order and every PARI call that is
randomised is preceded by ``setrand(rand_seed)``.  Per unit the order of writes is: seed lines
(fsync), pairs lines and septuple candidates, unit line (fsync), state (atomic rename).  On
start the files are repaired (a partial last line from a crash is truncated), the seen
sextuple keys are rebuilt from <name>.jsonl, the ledger is cut to its longest prefix of
consecutive units whose records are all present, and the run continues at the length of that
prefix (the state's next_unit is only a cache).  Records in the seed file that no kept unit
lists in new_keys ("orphans": written by a unit that was interrupted before its unit line)
are adopted by the redone unit that produces them again, so the ledger of an interrupted run
equals that of an uninterrupted one apart from timings and run_id.  The pair scan is redone at every start for all records
(any pair not yet in <name>.pairs.jsonl is verified and written, any septuple candidate saved
again), so no almost-septuple or septuple is lost by a crash, and a run that found a septuple
candidate stops again whenever it is restarted.  So an interrupted and resumed run writes the
same seed and pairs files as an uninterrupted one, and the same ledger apart from timings and
run_id (tested), unless a unit hit its
timeout (recorded as status "timeout") or failed with --on-error record (status "error").
By default (--on-error stop) a unit that raises is retried once in the same process; if it
fails again the run stops without committing it (exit 1) and the next invocation retries it.

Septuple rule.  If two sextuples (emitted or known) share five elements and x*y + 1 is a
square, the 7-set is checked by both verifiers, saved to results/P02/candidates/ with both
outputs, and the run stops.  It is a SEPTUPLE CANDIDATE only if both verifiers return the same
verdict, ACCEPT or ACCEPT_ZERO_SQUARE: then "SEPTUPLE CANDIDATE" is printed and the exit status
is 2.  Otherwise (only possible through a bug) it is saved as FLAGGED_REJECTED, the stop reason
says FLAGGED_REJECTED, and the exit status is 1.  ``report`` repeats the scan across all seed
files and known.py, and saves and verifies any septuple candidate it finds in the same way
(exit 2).

Exit status: 0 done (units exhausted, budget or max_units); 1 stopped on an error (a unit that
kept failing, a FLAGGED_REJECTED 7-set, an audit failure); 2 SEPTUPLE CANDIDATE (and nothing
else); 64 usage error (bad arguments, parameters that do not match the stored run); 75 the run
is locked by another invocation.

Usage (from the repository root):
    nice -n 5 python3 -m src.p02.generators run dkms   --budget-seconds 900
    nice -n 5 python3 -m src.p02.generators run gibbs  --budget-seconds 900 --height 100
    nice -n 5 python3 -m src.p02.generators run order3 --budget-seconds 900
    python3 -m src.p02.generators report              # yields of every run in the out dir
    python3 -m src.p02.generators audit               # re-verify every seed file (both verifiers)
    python3 -m src.p02.generators repair --name NAME  # drop duplicate-key lines (see repair())
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import tempfile
import time
import uuid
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
# GENERATOR_VERSION is part of every seed line.  It changes exactly when the seed lines produced
# for the same parameters change (so that a resumed run never mixes two versions silently);
# changes of the code that leave the output unchanged are identified by the SHA-256 of the code
# in the "start" line of <name>.runs.jsonl, which every unit line links to by run_id.
GENERATOR_VERSION = "1.0"
CODE_FILES = ("src/p02/generators.py", "src/p02/mw.py", "src/p02/extend.py", "src/p02/regular.py",
              "src/p02/known.py", "verifiers/p02_verify.py", "verifiers/p02_verify.c")
EXIT_OK, EXIT_ERROR, EXIT_SEPTUPLE, EXIT_USAGE, EXIT_LOCKED = 0, 1, 2, 64, 75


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
    """Raised after a 7-set flagged by the pair scan was saved to CANDIDATE_DIR.

    ``accepted`` is True iff both verifiers gave the same accepting verdict (a SEPTUPLE
    CANDIDATE); False means FLAGGED_REJECTED (only possible through a bug)."""

    def __init__(self, k7: str, accepted: bool = True, path=None, verdicts=None, others=()):
        super().__init__(k7)
        self.k7, self.accepted, self.path = k7, bool(accepted), path
        self.verdicts = dict(verdicts or {})
        self.others = list(others)          # further 7-sets flagged in the same scan (k7, accepted)


class RunLocked(RuntimeError):
    """Another live process holds the lock of this run (<out>/<name>.lock)."""


class RunLock:
    """Exclusive, non-blocking fcntl.flock on ``path`` (released on close and when the process
    dies, including by SIGKILL or a VM restart).  The lock file is never deleted (deleting it
    would let two processes lock two different inodes); it holds the pid for the message."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.fh = None

    def acquire(self) -> "RunLock":
        fh = open(self.path, "a+")
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError):
            fh.seek(0)
            holder = fh.read().strip()
            fh.close()
            raise RunLocked("%s is held by another process (%s); a run directory takes one "
                            "invocation at a time" % (self.path, holder or "pid unknown"))
        fh.seek(0)
        fh.truncate()
        fh.write("pid %d host %s since %s\n" % (os.getpid(), socket.gethostname(), utc_now()))
        fh.flush()
        self.fh = fh
        return self

    def release(self) -> None:
        if self.fh is not None:
            try:
                fcntl.flock(self.fh.fileno(), fcntl.LOCK_UN)
            finally:
                self.fh.close()
                self.fh = None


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


def ledger_cpu_seconds(units: Sequence[dict]) -> float:
    """CPU of the committed units themselves: process + verification + pair scan (the last two
    are recorded as commit_cpu_seconds since the fixes of review F4; older lines lack them)."""
    return float(sum(float(u.get("cpu_seconds", 0.0)) + float(u.get("commit_cpu_seconds", 0.0))
                     for u in units))


def ledger_wall_seconds(units: Sequence[dict]) -> float:
    return float(sum(float(u.get("seconds", 0.0)) + float(u.get("commit_seconds", 0.0))
                     for u in units))


EXIT_VERDICT = {0: "ACCEPT", 1: "REJECT", 2: "MALFORMED", 3: "ACCEPT_ZERO_SQUARE"}
ACCEPTING = ("ACCEPT", "ACCEPT_ZERO_SQUARE")


def full_output_verdict(out: dict) -> str:
    """The verdict of one verifier run in ``verifier_full_output``: its P02_SUMMARY verdict,
    which must agree with its exit status (otherwise 'INCONSISTENT(...)')."""
    v = None
    for line in str(out.get("stdout", "")).splitlines():
        if line.startswith("P02_SUMMARY "):
            try:
                v = json.loads(line[len("P02_SUMMARY "):]).get("verdict")
            except ValueError:
                v = None
    ev = EXIT_VERDICT.get(out.get("exit"))
    if v is None or ev is None or v != ev:
        return "INCONSISTENT(summary %s, exit %s)" % (v, out.get("exit"))
    return v


def save_septuple_candidate(seven: Sequence, sources: Sequence[str], context: Optional[dict] = None
                            ) -> Tuple[bool, Path, str, str]:
    """Run both verifiers (default and --strict, full output) on a flagged 7-set and save it to
    CANDIDATE_DIR.  SEPTUPLE_CANDIDATE_generators_<hash>.json iff both verifiers give the SAME
    verdict, ACCEPT or ACCEPT_ZERO_SQUARE (then zero_square is that verdict); otherwise
    FLAGGED_REJECTED_generators_<hash>.json.  Prints one line starting with "SEPTUPLE
    CANDIDATE" or "FLAGGED_REJECTED".  Returns (accepted, path, verdict A, verdict B)."""
    seven = [Fraction(v) for v in seven]
    CANDIDATE_DIR.mkdir(parents=True, exist_ok=True)
    k7 = key_of(seven)
    tag = hashlib.sha256(k7.encode()).hexdigest()[:12]
    default = verifier_full_output(seven, 7, False)
    strict = verifier_full_output(seven, 7, True)
    va, vb = full_output_verdict(default["A"]), full_output_verdict(default["B"])
    accepted = va == vb and va in ACCEPTING
    fname = ("SEPTUPLE_CANDIDATE_generators_%s.json" if accepted else
             "FLAGGED_REJECTED_generators_%s.json") % tag
    path = CANDIDATE_DIR / fname
    first = utc_now()
    if path.exists():                       # found again (e.g. after a restart): keep the date
        try:
            first = json.loads(path.read_text()).get("first_found_utc", first)
        except (OSError, ValueError):
            pass
    doc = {"type": "septuple_candidate" if accepted else "flagged_rejected",
           "elements": [fmt(v) for v in seven], "key": k7,
           "verdicts": {"A": va, "B": vb},
           "strict_verdicts": {"A": full_output_verdict(strict["A"]),
                               "B": full_output_verdict(strict["B"])},
           "zero_square": accepted and va == "ACCEPT_ZERO_SQUARE",
           "from_sextuples": list(sources), "first_found_utc": first, "found_utc": utc_now()}
    doc.update(context or {})
    doc.update({"verifier_default": default, "verifier_strict": strict,
                "provenance": run_provenance()})
    _atomic_write(path, json.dumps(doc, indent=1).encode())
    if accepted:
        print("SEPTUPLE CANDIDATE %s (verdicts A %s, B %s; saved to %s)" % (k7, va, vb, path),
              flush=True)
    else:
        print("FLAGGED_REJECTED 7-set %s: x*y+1 is a square by the exact check but the verifiers "
              "say A %s, B %s (a bug; saved to %s)" % (k7, va, vb, path), flush=True)
    return accepted, path, va, vb


class SeedStore:
    """Files of one generator run (see the module docstring) and its resume logic.

    Holds the run lock from construction to ``close()`` (also a context manager)."""

    def __init__(self, out_dir, name: str, generator: str, params: dict, pair_scan: bool = True):
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.name, self.generator, self.params = name, generator, params
        self.run_id: Optional[str] = None
        self.lock = RunLock(self.out / (name + ".lock")).acquire()
        try:
            self._load(pair_scan)
        except BaseException:
            self.close()
            raise

    def close(self) -> None:
        if getattr(self, "lock", None) is not None:
            self.lock.release()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def _load(self, pair_scan: bool) -> None:
        name, generator, params = self.name, self.generator, self.params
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
                            "params": params, "created_utc": utc_now()}
        # the seeds: first occurrence of each key (a second line with a key already seen can
        # only come from two concurrent invocations of a version without the run lock; it is
        # ignored here and counted, and ``repair`` removes it)
        self.seen: Dict[str, int] = {}
        self.records: List[dict] = []
        self.duplicate_lines = 0
        for rec in _read_jsonl(self.seeds_path):
            if rec["key"] in self.seen:
                self.duplicate_lines += 1
                continue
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
        claimed = set()
        for u in units:
            self.base_keys.update(u.get("base_keys", ()))
            claimed.update(u.get("new_keys", ()))
        # orphans: records that no kept unit accounts for (written by a unit interrupted before
        # its unit line); the redone unit adopts them (commit_unit)
        self.orphans: Dict[str, None] = {k: None for k in self.seen if k not in claimed}
        self.next_unit = len(units)
        pairs = _read_jsonl(self.pairs_path)
        self.pairs_seen = {p["key7"] for p in pairs}
        # counters: rebuilt from the files (the state may be stale or lost)
        self.state.update({"next_unit": self.next_unit, "units_done": self.next_unit,
                           "records": len(self.records),
                           "rejected": sum(len(u.get("rejected", ())) for u in units),
                           "almost_septuples": len(self.pairs_seen),
                           "pairs_unexpected": len({p["key7"] for p in pairs if not
                                                    p.get("verification", {}).get("as_expected", True)}),
                           "orphan_records": len(self.orphans),
                           "duplicate_seed_lines": self.duplicate_lines})
        if st is None:                     # lost state: the ledger's own CPU and wall time
            self.state["cpu_seconds"] = ledger_cpu_seconds(units)
            self.state["wall_seconds"] = ledger_wall_seconds(units)
        self.state.setdefault("cpu_seconds", 0.0)
        self.state.setdefault("wall_seconds", 0.0)
        # 5-subset index for the septuple / almost-septuple scan (known + own records).  Every
        # pair of this run's records (or of a record and a known sextuple) whose 7-set is not
        # yet in the pairs file is pending: resume_pair_scan() handles it before any new work.
        self.quint_index: Dict[str, List[Tuple[Tuple[Fraction, ...], Fraction, str]]] = {}
        self.pending_hits: List[tuple] = []
        if pair_scan:
            for k, src in known_sextuple_index().items():   # known-known pairs are not ours
                self._index(canonical([parse_q(x) for x in k.split(",")]), "known:" + src)
            self.pending_hits = self._collect_hits(self.records)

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

    def _collect_hits(self, recs: Sequence[dict]) -> List[tuple]:
        """Index ``recs`` (in order); return their pairs (Q, x, y, key, label2, k7) with sextuples
        indexed before them, one per 7-set, leaving out the 7-sets already in the pairs file."""
        out, local = [], set()
        for rec in recs:
            for qk, Q, x, Q2, y, label2 in self._index([parse_q(v) for v in rec["elements"]],
                                                       "seed:" + rec["key"]):
                k7 = key_of(list(Q) + sorted((x, y)))
                if k7 in self.pairs_seen or k7 in local:
                    continue
                local.add(k7)
                out.append((Q, x, y, rec["key"], label2, k7))
        return out

    def _process_hits(self, hits: Sequence[tuple]) -> int:
        """Verify and write the almost-septuples among ``hits`` (both verifiers, one --stream
        call), then save every septuple candidate (x*y+1 a square) and raise SeptupleCandidate.
        Returns the number of pairs lines written."""
        almost, septs = [], []
        for h in hits:
            Q, x, y = h[0], h[1], h[2]
            (septs if RG.rational_sqrt(x * y + 1) is not None else almost).append(h)
        lines = []
        if almost:
            certs = [_dumps({"elements": [fmt(v) for v in list(Q) + [x, y]]})
                     for Q, x, y, _k1, _l2, _k7 in almost]
            ver = verify_lines(certs, size=7)
            for (Q, x, y, k1, label2, k7), (sa, sb) in zip(almost, ver):
                ok = all(s["verdict"] == "REJECT" and s["nonsquare_list"] == [[6, 7]] for s in (sa, sb))
                if not ok:
                    self.state["pairs_unexpected"] = int(self.state.get("pairs_unexpected", 0)) + 1
                    print("WARNING almost-septuple %s: the verifiers do not REJECT it at exactly "
                          "(6, 7) (A %s %s, B %s %s); written with as_expected false" % (
                              k7, sa["verdict"], sa["nonsquare_list"], sb["verdict"],
                              sb["nonsquare_list"]), flush=True)
                lines.append(_dumps({"type": "almost_septuple", "quintuple": [fmt(v) for v in Q],
                                     "x": fmt(x), "y": fmt(y), "xy_plus_1": fmt(x * y + 1),
                                     "key7": k7, "sextuples": [k1, label2],
                                     "verification": {"A": sa["verdict"], "B": sb["verdict"],
                                                      "nonsquare_A": sa["nonsquare_list"],
                                                      "nonsquare_B": sb["nonsquare_list"],
                                                      "as_expected": ok}}))
            _append_lines(self.pairs_path, lines)
            self.pairs_seen.update(h[5] for h in almost)
            self.state["almost_septuples"] = len(self.pairs_seen)
        if septs:
            saved = []
            for Q, x, y, k1, label2, k7 in septs:
                acc, path, va, vb = save_septuple_candidate(
                    list(Q) + [x, y], [k1, label2],
                    {"generator": self.generator, "run": self.name, "run_id": self.run_id})
                saved.append((k7, acc, path, va, vb))
            first = next((s for s in saved if s[1]), saved[0])   # an accepted one, if any
            raise SeptupleCandidate(first[0], first[1], first[2], {"A": first[3], "B": first[4]},
                                    others=[(s[0], s[1]) for s in saved if s is not first])
        return len(lines)

    def _septuple(self, seven: Sequence[Fraction], k1: str, label2: str) -> None:
        """Save a flagged 7-set (save_septuple_candidate) and raise SeptupleCandidate."""
        acc, path, va, vb = save_septuple_candidate(
            seven, [k1, label2], {"generator": self.generator, "run": self.name, "run_id": self.run_id})
        raise SeptupleCandidate(key_of(seven), acc, path, {"A": va, "B": vb})

    def resume_pair_scan(self) -> int:
        """Handle the pairs found when the files were loaded that are not in the pairs file yet
        (a crash between the seed lines and the pairs lines, or a run that stopped on a septuple
        candidate).  Raises SeptupleCandidate like the scan of a unit.  Returns lines written."""
        hits, self.pending_hits = self.pending_hits, []
        if not hits:
            return 0
        n = self._process_hits(hits)
        self.save_state()
        return n

    # ---------------------------------------------------------------- one unit
    def commit_unit(self, unit: int, unit_info: dict, candidates: Sequence[Tuple[Sequence, dict]],
                    base_keys: Sequence[str] = ()) -> dict:
        """Verify and write the unit's sextuples, scan them for pairs, then write the unit line,
        then the state.

        candidates: (elements in construction order, params) pairs.  A candidate whose key is
        already accounted for (by an earlier unit, or earlier in this unit) is skipped; one
        whose key is an orphan record (written by an interrupted attempt at this unit) is
        adopted: listed in new_keys without being written again.  The others are pre-checked
        exactly, their lines are built with the verdict the exact check predicts (ACCEPT, or
        ACCEPT_ZERO_SQUARE if some product plus 1 is 0), and those exact line bytes go through
        both verifiers in one --stream call each.  A line is written only if BOTH verifiers
        return exactly the predicted verdict.  Returns counters for the unit.
        """
        t0, c0 = time.time(), cpu_seconds()
        order: List[str] = []
        adopted = set()
        pending: List[dict] = []
        keys = set()
        rejected: List[dict] = []
        for elems, params in candidates:
            elems = [Fraction(x) for x in elems]
            k = key_of(elems)
            if k in keys:
                continue
            if k in self.seen:
                if k in self.orphans:
                    keys.add(k)
                    adopted.add(k)
                    order.append(k)
                continue
            if len(elems) != 6 or not is_diophantine(elems):
                rejected.append({"elements": [fmt(x) for x in elems], "why": "exact pre-check"})
                continue
            keys.add(k)
            order.append(k)
            zs = not is_diophantine(elems, strict=True)
            expected = "ACCEPT_ZERO_SQUARE" if zs else "ACCEPT"
            pending.append({"type": "sextuple", "elements": [fmt(x) for x in elems], "key": k,
                            "provenance": {"generator": self.generator,
                                           "generator_version": GENERATOR_VERSION,
                                           "params": params},
                            "structure": structure_of(elems),
                            "zero_square": zs, "known": None,
                            "verification": {"A": expected, "B": expected,
                                             "options": "--stream --size 6"}})
        written: List[dict] = []
        lines: List[bytes] = []
        if pending:
            known = known_sextuple_index()
            for rec in pending:
                rec["known"] = known.get(rec["key"])
            cand_lines = [_dumps(r) for r in pending]
            ver = verify_lines(cand_lines, size=6)          # the exact bytes that get written
            for rec, line, (sa, sb) in zip(pending, cand_lines, ver):
                va, vb = sa["verdict"], sb["verdict"]
                expected = rec["verification"]["A"]
                if va == vb == expected:
                    written.append(rec)
                    lines.append(line)
                else:
                    rejected.append({"elements": rec["elements"], "why": "verifiers", "A": va,
                                     "B": vb, "expected": expected})
        _append_lines(self.seeds_path, lines)
        for rec in written:
            self.seen[rec["key"]] = len(self.records)
            self.records.append(rec)
        wkeys = {r["key"] for r in written}
        new_keys = [k for k in order if k in adopted or k in wkeys]
        for k in adopted:
            self.orphans.pop(k, None)
        n_pairs = self._process_hits(self._collect_hits(written)) if self.pair_scan else 0
        info = dict(unit_info)
        info.update({"unit": unit, "generator": self.generator,
                     "params_sha": params_sha(self.params), "written": len(new_keys),
                     "rejected": rejected, "base_keys": list(base_keys),
                     "new_keys": new_keys,
                     "commit_seconds": round(time.time() - t0, 3),
                     "commit_cpu_seconds": round(cpu_seconds() - c0, 3)})
        if self.run_id is not None:
            info["run_id"] = self.run_id
        _append_lines(self.units_path, [_dumps(info)])
        self.base_keys.update(base_keys)
        self.next_unit = unit + 1
        self.state.update({"next_unit": self.next_unit,
                           "units_done": self.next_unit,
                           "records": len(self.records),
                           "rejected": int(self.state.get("rejected", 0)) + len(rejected),
                           "almost_septuples": len(self.pairs_seen),
                           "orphan_records": len(self.orphans)})
        self.save_state()
        return {"written": len(new_keys), "new_lines": len(written), "adopted": len(adopted),
                "rejected": len(rejected), "pairs": n_pairs}

    def save_state(self) -> None:
        self.state["updated_utc"] = utc_now()
        _atomic_write(self.state_path, json.dumps(self.state, indent=1, allow_nan=False).encode())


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

    # "coset": the smallest coset points d of E_T, d_+-(T) included (the first gibbs_coset run);
    # "coset_irregular": the same without d_+-(T), and without the quintuples whose e is in
    # d_+-(T), so neither T + {d} nor T + {e} is a regular quadruple and no quintuple of the
    # regular mode is repeated (review F6); "both": d_+-(T), then the other coset points.
    QUAD_MODES = ("regular", "coset", "coset_irregular", "both")

    def __init__(self, params):
        super().__init__(params)
        if self.params.get("quad_mode") not in self.QUAD_MODES:
            raise ValueError("quad_mode must be one of %s" % (self.QUAD_MODES,))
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
        if p["quad_mode"] not in self.QUAD_MODES:
            raise ValueError("quad_mode must be one of %s" % (self.QUAD_MODES,))
        if p["quad_mode"] in ("coset", "coset_irregular", "both"):
            # quadruple extensions d of T from the coset S + 2E(Q) of E_T (smallest heights)
            skip = set(ds) if p["quad_mode"] == "coset_irregular" else set()
            mwT = TripleMW(a, b, c, pari=default_pari(), saturation_bound=p["saturation_bound"],
                           rand_seed=p["rand_seed"], max_effort=p["max_effort"],
                           isogeny_search=p["isogeny_search"])
            info["triple_mw"] = mw_summary(mwT)
            pts, _ = _hhat_sorted_points(mwT, p["quad_height"], 100000)
            cos: List[Tuple[str, Fraction]] = []
            for Tp, v, ti, h in pts:
                d = mwT.x_of(Tp)
                if d is None or d == 0 or d in T or d in skip or any(d == z for _, z in cos + dlist):
                    continue
                cos.append(("coset v=%s t=%d hhat=%.4f" % (list(v), ti, h), d))
                if len(cos) >= int(p["quad_per_triple"]):
                    break
            dlist += cos
        for sgn_d, d in dlist:
            if d == 0 or d in T:
                continue
            Q4 = [a, b, c, d]
            try:
                es = RG.quad_ext(*Q4)
            except ValueError:
                continue
            for sgn_e, e in zip("+-", es):
                if e == 0 or e in Q4 or (p["quad_mode"] == "coset_irregular" and e in ds):
                    continue                # (T + {e} regular: the regular mode's quintuple)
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
def new_run_id() -> str:
    return "%s-%d-%s" % (datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
                         os.getpid(), uuid.uuid4().hex[:8])


def run(gen: str, out_dir=DEFAULT_OUT, name: Optional[str] = None, params: Optional[dict] = None,
        budget_seconds: float = 900.0, max_units: Optional[int] = None, unit_timeout: float = 300.0,
        verbose: bool = True, pair_scan: bool = True, on_error: str = "stop",
        unit_retries: int = 1) -> dict:
    """Run (or resume) generator ``gen``.  Stops when the wall-clock budget is used, after
    ``max_units`` units in total (counting earlier invocations), when the units run out, on a
    flagged 7-set (stop_reason "SEPTUPLE CANDIDATE <key>" or "FLAGGED_REJECTED <key>"), or, with
    on_error="stop", on a unit that still raises after ``unit_retries`` retries (stop_reason
    "error at unit ..."; the unit is not committed, so the next invocation retries it).  With
    on_error="record" such a unit is committed with status "error" and never retried.
    Raises RunLocked if another process holds the run, ValueError on a parameter mismatch.
    Returns a summary of this invocation (also the "end" line of <name>.runs.jsonl)."""
    from cysignals.alarm import AlarmInterrupt, alarm, cancel_alarm
    if on_error not in ("stop", "record"):
        raise ValueError("on_error must be 'stop' or 'record'")
    params = make_params(gen, params)
    name = name or gen
    g = GENERATORS[gen](params)
    store = SeedStore(out_dir, name, gen, params, pair_scan=pair_scan)
    try:
        run_id = store.run_id = new_run_id()
        prov = run_provenance()                # the code as it is when the run starts
        started, t_wall, c0 = utc_now(), time.time(), cpu_seconds()
        start = {"event": "start", "run_id": run_id, "name": name, "generator": gen,
                 "generator_version": GENERATOR_VERSION, "started_utc": started,
                 "pid": os.getpid(), "resume_at_unit": store.next_unit,
                 "records_at_start": len(store.records), "orphan_records": len(store.orphans),
                 "duplicate_seed_lines": store.duplicate_lines,
                 "pending_pairs": len(store.pending_hits), "repaired": store.repaired,
                 "budget_seconds": budget_seconds, "max_units": max_units,
                 "unit_timeout": unit_timeout, "on_error": on_error, "params": params,
                 "params_sha": params_sha(params), "provenance": prov}
        _append_lines(store.runs_path, [_dumps(start)])     # before any work (review F2)
        store.state["last_run_id"] = run_id
        store.save_state()
        done = written = 0
        stop_reason = "units exhausted"
        if verbose:
            print("[%s] %s: run %s, resume at unit %d (%d records%s%s%s)%s" % (
                utc_now(), name, run_id, store.next_unit, len(store.records),
                ", %d orphan records" % len(store.orphans) if store.orphans else "",
                ", %d pending pairs" % len(store.pending_hits) if store.pending_hits else "",
                ", %d DUPLICATE seed lines (use repair)" % store.duplicate_lines
                if store.duplicate_lines else "",
                "; repaired %s" % store.repaired if any(store.repaired.values()) else ""), flush=True)
        finished = False
        try:
            try:
                c1 = cpu_seconds()
                n0 = store.resume_pair_scan()
                store.state["cpu_seconds"] = float(store.state.get("cpu_seconds", 0.0)) + (cpu_seconds() - c1)
                if n0 and verbose:
                    print("[%s] %s: pair scan of earlier records wrote %d almost-septuple lines"
                          % (utc_now(), name, n0), flush=True)
                for index, unit in g.units(store.next_unit):
                    if max_units is not None and index >= max_units:
                        stop_reason = "max_units"
                        break
                    if time.time() - t_wall >= budget_seconds:
                        stop_reason = "budget"
                        break
                    u0, uc0 = time.time(), cpu_seconds()
                    errors: List[str] = []
                    info = None
                    for _attempt in range(max(0, int(unit_retries)) + 1):
                        try:
                            alarm(unit_timeout)
                            info, cands, bkeys = g.process(index, unit, store)
                            cancel_alarm()
                            break
                        except AlarmInterrupt:
                            info, cands, bkeys = {"unit_repr": str(unit), "status": "timeout",
                                                  "timeout_seconds": unit_timeout}, [], []
                            break
                        except SeptupleCandidate:
                            cancel_alarm()
                            raise
                        except Exception as ex:
                            cancel_alarm()
                            errors.append("%s: %s" % (type(ex).__name__, ex))
                    if info is None:
                        if on_error == "stop":
                            stop_reason = "error at unit %d (%s), not committed: %s" % (
                                index, unit, errors[-1])
                            store.state["cpu_seconds"] = float(store.state.get("cpu_seconds", 0.0)) + (cpu_seconds() - uc0)
                            store.state["wall_seconds"] = float(store.state.get("wall_seconds", 0.0)) + (time.time() - u0)
                            break
                        info, cands, bkeys = {"unit_repr": str(unit), "status": "error",
                                              "error": errors[-1], "attempts": len(errors)}, [], []
                    info["seconds"] = round(time.time() - u0, 3)
                    info["cpu_seconds"] = round(cpu_seconds() - uc0, 3)
                    res = store.commit_unit(index, info, cands, bkeys)
                    done += 1
                    written += res["new_lines"]
                    store.state["cpu_seconds"] = float(store.state.get("cpu_seconds", 0.0)) + (cpu_seconds() - uc0)
                    store.state["wall_seconds"] = float(store.state.get("wall_seconds", 0.0)) + (time.time() - u0)
                    store.save_state()
                    if verbose:
                        print("[%s] %s unit %d %s: %s, +%d sextuples%s (total %d)%s, %.1fs" % (
                            utc_now()[11:19], name, index, info.get("t") or info.get("u") or
                            info.get("triple"), info.get("status"), res["new_lines"],
                            " (+%d adopted)" % res["adopted"] if res["adopted"] else "",
                            len(store.records),
                            ", %d almost-septuples" % res["pairs"] if res["pairs"] else "",
                            info["seconds"]), flush=True)
            except SeptupleCandidate as ex:
                stop_reason = ("SEPTUPLE CANDIDATE %s" if ex.accepted else "FLAGGED_REJECTED %s") % ex.k7
            finished = True
        finally:
            if not finished:
                stop_reason = "interrupted (%s)" % (sys.exc_info()[0].__name__,)
            summary = {"event": "end", "run_id": run_id, "name": name, "generator": gen,
                       "started_utc": started, "ended_utc": utc_now(),
                       "wall_seconds": round(time.time() - t_wall, 3),
                       "cpu_seconds": round(cpu_seconds() - c0, 3), "units": done,
                       "records_written": written, "records_total": len(store.records),
                       "next_unit": store.next_unit, "stop_reason": stop_reason,
                       "budget_seconds": budget_seconds, "max_units": max_units,
                       "unit_timeout": unit_timeout, "params": params, "provenance": prov}
            try:
                _append_lines(store.runs_path, [_dumps(summary)])
                store.save_state()
            except Exception:  # pragma: no cover - never mask the original exception
                if finished:
                    raise
        if verbose:
            print("[%s] %s: stop (%s); %d units, %d new sextuples, %.1f CPU s" % (
                utc_now(), name, stop_reason, done, written, summary["cpu_seconds"]), flush=True)
        return summary
    finally:
        store.close()


def exit_status_of(summary: dict) -> int:
    """CLI exit status of a run summary (module docstring)."""
    s = summary["stop_reason"]
    if s.startswith("SEPTUPLE CANDIDATE"):
        return EXIT_SEPTUPLE
    if s.startswith(("FLAGGED_REJECTED", "error")):
        return EXIT_ERROR
    return EXIT_OK


def repair(out_dir, name: str) -> dict:
    """Rewrite <name>.jsonl without lines whose key occurred earlier, and <name>.pairs.jsonl
    without lines whose key7 occurred earlier (first occurrence kept, order kept), holding the
    run lock.  Such lines can only come from two concurrent invocations of a version without
    the lock.  This is the only operation that rewrites a seed file: the miner reads seed files
    from byte offsets it stores, so a miner that has already read this file must be pointed at
    it again from offset 0 (it deduplicates by key).  Returns the number of lines removed."""
    out = Path(out_dir)
    lock = RunLock(out / (name + ".lock")).acquire()
    try:
        res = {}
        for path, field in ((out / (name + ".jsonl"), "key"), (out / (name + ".pairs.jsonl"), "key7")):
            if not path.exists():
                continue
            _repair_jsonl(path)
            raw = [ln for ln in path.read_bytes().splitlines() if ln.strip()]
            keep, seen = [], set()
            for ln in raw:
                k = json.loads(ln)[field]
                if k in seen:
                    continue
                seen.add(k)
                keep.append(ln)
            if len(keep) != len(raw):
                _atomic_write(path, b"".join(ln + b"\n" for ln in keep))
            res[path.name] = {"lines": len(raw), "removed": len(raw) - len(keep)}
        return res
    finally:
        lock.release()


# ============================================================================
# report and audit
# ============================================================================
def _run_names(out_dir: Path) -> List[str]:
    names = set()
    for suffix in (".state.json", ".units.jsonl", ".runs.jsonl"):
        names.update(p.name[:-len(suffix)] for p in out_dir.glob("*" + suffix))
    return sorted(names)


def gibbs_quintuple_classes(units: Sequence[dict]) -> Dict[str, int]:
    """Base quintuples T + {d, e} of a gibbs ledger, counted by two flags: "regular_over_T" if
    d or e is in d_+-(T) (the quintuple contains the regular quadruple T + {d_+-}, so the
    regular mode builds it too) else "irregular_over_T"; "zero_square" if some product plus 1
    in it is 0 (then every sextuple containing it is ACCEPT_ZERO_SQUARE) else "strict"."""
    out: Dict[str, int] = {}
    for u in units:
        if "triple" not in u:
            continue
        try:
            ds = RG.triple_ext(*(parse_q(x) for x in u["triple"]))
        except ValueError:
            ds = ()
        for q in u.get("quintuples", ()):
            P = [parse_q(x) for x in q["quintuple"]]
            c = "%s_over_T,%s" % ("regular" if (P[3] in ds or P[4] in ds) else "irregular",
                                  "strict" if is_diophantine(P, strict=True) else "zero_square")
            out[c] = out.get(c, 0) + 1
    return dict(sorted(out.items()))


def report(out_dir=DEFAULT_OUT, save_candidates: bool = True) -> dict:
    """Yields of every run in ``out_dir``: records, distinct keys, CPU, rates, overlaps, and the
    cross-scan of all seed files with known.py.  Every septuple candidate of the cross-scan is
    verified and saved by save_septuple_candidate (unless save_candidates is False); the
    result lists them under "septuple_candidates_saved".

    cpu_minutes is the larger of the state's cumulative CPU (every invocation, including
    redone units) and the ledger's own CPU (the committed units; this survives a lost state)."""
    out_dir = Path(out_dir)
    known = known_sextuple_index()
    runs = {}
    all_keys: Dict[str, set] = {}
    quint_keys: Dict[str, set] = {}
    all_pairs = set()
    for name in _run_names(out_dir):
        st_path = out_dir / (name + ".state.json")
        st = json.loads(st_path.read_text()) if st_path.exists() else {}
        recs = _read_jsonl(out_dir / (name + ".jsonl"))
        units = _read_jsonl(out_dir / (name + ".units.jsonl"))
        pairs = _read_jsonl(out_dir / (name + ".pairs.jsonl"))
        runl = _read_jsonl(out_dir / (name + ".runs.jsonl"))
        generator = st.get("generator") or next((u.get("generator") for u in units), None) or \
            next((r.get("generator") for r in runl if r.get("generator")), None)
        params = st.get("params") or next((r.get("params") for r in reversed(runl) if r.get("params")), None)
        keys = {r["key"] for r in recs}
        all_keys[name] = keys
        claimed = set()
        for u in units:
            claimed.update(u.get("new_keys", ()))
        pk = {p["key7"] for p in pairs}
        all_pairs |= pk
        cpu_state = float(st.get("cpu_seconds", 0.0))
        cpu_ledger = ledger_cpu_seconds(units)
        cpu = max(cpu_state, cpu_ledger)
        status: Dict[str, int] = {}
        for u in units:
            s = str(u.get("status", "?")).split(" (")[0]
            status[s] = status.get(s, 0) + 1
        starts = {r["run_id"] for r in runl if r.get("event") == "start"}
        ends = {r["run_id"] for r in runl if r.get("event") == "end"}
        runs[name] = {
            "generator": generator, "params": params, "state_missing": not st_path.exists(),
            "units": len(units), "unit_status": status, "records": len(recs),
            "distinct_keys": len(keys), "duplicate_lines": len(recs) - len(keys),
            "orphan_records": len(keys - claimed),
            "zero_square": sum(1 for r in recs if r.get("zero_square")),
            "known_overlap": sorted({known[k] for k in keys if k in known}),
            "cpu_minutes": round(cpu / 60.0, 3),
            "cpu_minutes_state": round(cpu_state / 60.0, 3),
            "cpu_minutes_ledger": round(cpu_ledger / 60.0, 3),
            "sextuples_per_cpu_minute": round(len(keys) / (cpu / 60.0), 3) if cpu > 0 else None,
            "almost_septuples": len(pk),
            "pairs_unexpected": sum(1 for p in pairs if not p.get("verification", {}).get("as_expected", True)),
            "verifier_verdicts": sorted({(r["verification"]["A"], r["verification"]["B"]) for r in recs}),
            "max_digits": max((len(x) for r in recs for x in r["elements"]), default=0),
            "invocations": len(starts) + sum(1 for r in runl if "event" not in r),
            "invocations_without_end_line": len(starts - ends),
        }
        if generator in ("dkms", "order3"):
            hubs = {",".join(r["provenance"]["params"]["hub"]) for r in recs}
            runs[name]["distinct_hubs"] = len(hubs)
        if generator == "gibbs":
            runs[name]["base_quintuples"] = sum(len(u.get("quintuples", [])) for u in units)
            runs[name]["certified_quintuples"] = sum(
                1 for u in units for q in u.get("quintuples", []) if q.get("engine", {}).get("certified"))
            runs[name]["f_irregular"] = sum(1 for r in recs if r["provenance"]["params"].get("f_irregular"))
            runs[name]["quintuple_classes"] = gibbs_quintuple_classes(units)
            quint_keys[name] = {key_of([parse_q(x) for x in q["quintuple"]])
                                for u in units for q in u.get("quintuples", ())}
    names = sorted(all_keys)
    overlap = {"%s & %s" % (a, b): len(all_keys[a] & all_keys[b]) for a, b in combinations(names, 2)}
    union = set().union(*all_keys.values()) if all_keys else set()
    cs = cross_scan(out_dir)
    saved = []
    if save_candidates:
        for d in cs["septuple_details"]:
            acc, path, va, vb = save_septuple_candidate(
                [parse_q(x) for x in d["elements"]], d["sources"],
                {"found_by": "generators report (cross_scan of %s)" % out_dir})
            saved.append({"key": d["key"], "accepted": acc, "verdicts": {"A": va, "B": vb},
                          "path": str(path)})
    cs["septuple_candidates_saved"] = saved
    cs["almost_septuples_not_in_pairs_files"] = sorted(set(cs["almost_septuples"]) - all_pairs)
    qn = sorted(quint_keys)
    return {"runs": runs, "pairwise_overlap": overlap,
            "gibbs_base_quintuple_overlap": {"%s & %s" % (a, b): len(quint_keys[a] & quint_keys[b])
                                             for a, b in combinations(qn, 2)},
            "distinct_total": len(union),
            "known_total_overlap": sorted({known[k] for k in union if k in known}),
            "cross_scan": cs}


def cross_scan(out_dir=DEFAULT_OUT) -> dict:
    """Pairs of sextuples sharing five elements across ALL seed files and known.py.

    Returns the almost-septuples (x*y+1 not a square) and the septuple candidates (x*y+1 a
    square, 0 included) as 7-set keys, and for the latter the 7 elements and the two sources
    ("septuple_details").  Known-known pairs are left out.  This scan only finds them; report()
    verifies and saves the septuple candidates."""
    out_dir = Path(out_dir)
    index: Dict[str, List[Tuple[Tuple[Fraction, ...], Fraction, str]]] = {}
    almost, septs = set(), {}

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
                if RG.rational_sqrt(x * y + 1) is not None:
                    septs.setdefault(k7, {"key": k7, "elements": [fmt(v) for v in list(Q) + [x, y]],
                                          "sources": [label, label2]})
                else:
                    almost.add(k7)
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
            "septuple_candidates": sorted(septs),
            "septuple_details": [septs[k] for k in sorted(septs)]}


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
class _Parser(argparse.ArgumentParser):
    """argparse with usage errors at exit status 64, so that 2 means SEPTUPLE CANDIDATE only."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(EXIT_USAGE, "%s: error: %s\n" % (self.prog, message))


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
            sp.add_argument(flag, dest=k, default=None, choices=GibbsGenerator.QUAD_MODES)
        elif isinstance(v, float):
            sp.add_argument(flag, dest=k, type=float, default=None)
        else:
            sp.add_argument(flag, dest=k, type=int, default=None)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = _Parser(prog="python3 -m src.p02.generators", description=__doc__.split("\n")[0])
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
        sp.add_argument("--on-error", choices=("stop", "record"), default="stop",
                        help="a unit that raises twice: stop without committing it (default; the "
                             "next invocation retries it) or record it as status 'error'")
        sp.add_argument("--quiet", action="store_true")
        _add_gen_args(sp, gen)
    rp = sub.add_parser("report", help="yields of every run in the out dir; cross-scan")
    rp.add_argument("--out", default=str(DEFAULT_OUT))
    rp.add_argument("--json", default=None, help="also write the report to this file")
    au = sub.add_parser("audit", help="re-verify every seed file with both verifiers")
    au.add_argument("--out", default=str(DEFAULT_OUT))
    rr = sub.add_parser("repair", help="drop duplicate-key lines of one run (see repair())")
    rr.add_argument("--out", default=str(DEFAULT_OUT))
    rr.add_argument("--name", required=True)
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
                    max_units=a.max_units, unit_timeout=a.unit_timeout, verbose=not a.quiet,
                    on_error=a.on_error)
        except RunLocked as ex:
            print("error: %s" % ex, file=sys.stderr)
            return EXIT_LOCKED
        except ValueError as ex:
            print("error: %s" % ex, file=sys.stderr)
            return EXIT_USAGE
        return exit_status_of(s)
    if a.cmd == "report":
        r = report(a.out)
        text = json.dumps(r, indent=1, default=str)
        print(text)
        if a.json:
            _atomic_write(Path(a.json), text.encode())
        saved = r["cross_scan"]["septuple_candidates_saved"]
        if any(c["accepted"] for c in saved):
            return EXIT_SEPTUPLE
        return EXIT_ERROR if saved else EXIT_OK
    if a.cmd == "audit":
        r = audit(a.out)
        print(json.dumps(r, indent=1))
        return EXIT_OK if all(v["bad"] == 0 for v in r.values()) else EXIT_ERROR
    if a.cmd == "repair":
        try:
            r = repair(a.out, a.name)
        except RunLocked as ex:
            print("error: %s" % ex, file=sys.stderr)
            return EXIT_LOCKED
        print(json.dumps(r, indent=1))
        return EXIT_OK
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
