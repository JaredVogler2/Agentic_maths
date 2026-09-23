#!/usr/bin/env python3
"""P04: independent SAT (CNF) formulation of the exact congruence cover problem.

Problem (research/P04_SOURCE_DOSSIER.md).  For fixed n and H find classes
(a, m), m >= 2, pairwise distinct moduli, such that the sets
S(a, m) = {x in [1, n] : x == a (mod m)} partition [1, n] and every selected
set has >= H elements.  H = 3 is the open P04 question, H = 2 is the ordinary
IRDCS (Myerson-Poon-Simpson 2009).

This module is deliberately independent of the other P04 solvers: it does NOT
import src/p04/candidates.py or cpsat_solver.py; the candidate classes are
enumerated here from the definition (``enumerate_classes``), the CNF is written
by hand or with pysat.card, and it is decided by CaDiCaL 1.5.3 (default) or
any other pysat back end (Glucose 4, CaDiCaL 1.9.5, Kissat 4.0.4, ...).  Every
SAT model is decoded and passed to verifiers/p04_verify.py.  For UNSAT answers
a DRAT proof can be written and checked by the small forward DRAT checker that
is embedded below (C source ``CHECKER_C``; compiled on first use into the
scratch directory), so that an UNSAT claim does not rest on trusting the SAT
solver.

Variables
    x_c for every candidate class c = (a, m): 1 <= a <= m, m >= 2,
    a + (H-1) m <= n  (i.e. |S(a, m)| >= H).  Var ids 1..K in (m, a) order.
Clauses
    (P) every x in [1, n] lies in exactly one selected class
        -- "exactly one" over {x_c : x in S(c)}, encoding selectable (--eo);
    (M) at most one selected class per modulus m (--amo);
    (S) optional reflection symmetry breaking (--sym-depth d), see README.
Cube-and-conquer (--cnc DEPTH): the exact-cover branching tree to DEPTH is
solved cube by cube under assumptions on one incremental CaDiCaL instance;
the cube negations and the inner-node lemmas are stitched into its DRAT proof.

See src/p04/SAT_README.md for the soundness arguments and measured timings.

CLI (run from the repo root; every run that says something about an n is
appended to results/P04/ledger.jsonl unless --no-ledger):

    python3 src/p04/sat_solver.py solve --n 60 --H 3 [--solver cadical153]
            [--eo pairwise] [--amo pairwise] [--sym-depth 0] [--proof]
            [--check-proof] [--dimacs out.cnf] [--time-limit 600]
    python3 src/p04/sat_solver.py sweep --H 3 --from 5 --to 70 [--time-limit 600]
    python3 src/p04/sat_solver.py solve --n 82 --H 3 --cnc 3 --sym-depth 200 --check-proof
            (incremental cube-and-conquer; about 1.6-2x faster than a plain solve)
    python3 src/p04/sat_solver.py solve --n 76 --H 3 --cubes --jobs 2
            (independent cubes on the class covering 1, child processes)
    python3 src/p04/sat_solver.py compare --H 3 --n 60 70 --eo pairwise seqcounter ladder
    python3 src/p04/sat_solver.py count --n 22 --H 2 [--sym-depth 0]
    python3 src/p04/sat_solver.py dimacs --n 60 --H 3 -o /tmp/p04_sat/n60.cnf
    python3 src/p04/sat_solver.py check --cnf F.cnf --proof F.drat
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LEDGER = REPO_ROOT / "results" / "P04" / "ledger.jsonl"
DEFAULT_CAND_DIR = REPO_ROOT / "results" / "P04" / "candidates"
VERIFIER_PATH = REPO_ROOT / "verifiers" / "p04_verify.py"
SCRATCH = Path(os.environ.get("P04_SAT_SCRATCH", "/tmp/p04_sat"))
FAMILY = "sat_cnf_v1"

# pysat back ends: CLI name -> pysat.solvers class name
SOLVERS = {
    "cadical153": "Cadical153",
    "cadical195": "Cadical195",
    "glucose4": "Glucose4",
    "glucose3": "Glucose3",
    "kissat404": "Kissat404",
    "lingeling": "Lingeling",
    "minisat22": "Minisat22",
    "maplechrono": "MapleChrono",
}
# back ends for which pysat can log a DRAT/DRUP proof
PROOF_SOLVERS = {"cadical153", "cadical195", "glucose4", "glucose3", "lingeling", "maplechrono"}

# per-point "exactly one" encodings: our own deduplicated pairwise encoding, or a
# pysat.card encoding (applied as CardEnc.equals(lits, 1))
EO_ENCODINGS = ["pairwise", "seqcounter", "ladder", "totalizer", "mtotalizer",
                "kmtotalizer", "sortnetwrk", "cardnetwrk", "bitwise"]
AMO_ENCODINGS = EO_ENCODINGS


# ---------------------------------------------------------------------------
# candidate classes (independent of src/p04/candidates.py)
# ---------------------------------------------------------------------------

def enumerate_classes(n: int, H: int, min_modulus: int = 2,
                      exclude_moduli: Iterable[int] = ()) -> List[Tuple[int, int, Tuple[int, ...]]]:
    """All (a, m, S(a, m)) with m >= max(2, min_modulus), m not excluded,
    1 <= a <= m and |S(a, m)| >= H, sorted by (m, a).

    Why this is complete: a congruence x == r (mod m) that meets [1, n] has a
    least element a in [1, n]; a - m < 1, so a <= m; thus (a, m) is the unique
    normalised name of that congruence and S(a, m) = {a, a+m, ..., } within
    [1, n] has floor((n - a)/m) + 1 elements, which is >= H iff
    a + (H-1) m <= n.  Congruences missing [1, n] have 0 < H hits.
    """
    if H < 2:
        raise ValueError("H must be >= 2 (for H = 1 the candidate set is infinite)")
    if n < 1:
        raise ValueError("n must be >= 1")
    excl = set(int(m) for m in exclude_moduli)
    out = []
    m = max(2, min_modulus)
    while 1 + (H - 1) * m <= n:
        if m not in excl:
            a = 1
            while a <= m and a + (H - 1) * m <= n:
                out.append((a, m, tuple(range(a, n + 1, m))))
                a += 1
        m += 1
    return out


# ---------------------------------------------------------------------------
# CNF construction
# ---------------------------------------------------------------------------

class CNFInstance:
    """A built CNF: clauses over vars 1..nvars; class var i+1 <-> classes[i]."""

    def __init__(self, n, H, classes, clauses, nvars, options, stats):
        self.n = n
        self.H = H
        self.classes = classes          # list of (a, m, elems)
        self.clauses = clauses          # list of lists of ints
        self.nvars = nvars
        self.options = options          # dict of encoding options
        self.stats = stats              # dict of clause counts per part

    @property
    def num_class_vars(self) -> int:
        return len(self.classes)

    def dimacs_lines(self, comments: bool = True):
        if comments:
            yield f"c P04 {FAMILY} n={self.n} H={self.H} options={json.dumps(self.options, sort_keys=True)}"
            yield f"c class variables 1..{len(self.classes)}; 'c v <var> <a> <m>' lines give the mapping"
            for i, (a, m, _) in enumerate(self.classes):
                yield f"c v {i + 1} {a} {m}"
        yield f"p cnf {self.nvars} {len(self.clauses)}"
        for cl in self.clauses:
            yield " ".join(map(str, cl)) + " 0"

    def write_dimacs(self, path, comments: bool = True) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as fh:
            for line in self.dimacs_lines(comments):
                fh.write(line + "\n")

    def sha256(self) -> str:
        """SHA-256 of the comment-free DIMACS text (header + clauses)."""
        h = hashlib.sha256()
        for line in self.dimacs_lines(comments=False):
            h.update(line.encode())
            h.update(b"\n")
        return h.hexdigest()

    def decode(self, model: Sequence[int]) -> List[Tuple[int, int]]:
        pos = set(l for l in model if l > 0)
        return [(a, m) for i, (a, m, _) in enumerate(self.classes) if (i + 1) in pos]


def _card(lits, kind, encoding, top):
    from pysat.card import CardEnc, EncType
    enc = getattr(EncType, encoding)
    if kind == "equals":
        c = CardEnc.equals(lits=list(lits), bound=1, top_id=top, encoding=enc)
    else:
        c = CardEnc.atmost(lits=list(lits), bound=1, top_id=top, encoding=enc)
    return c.clauses, max(top, c.nv)


def build_cnf(n: int, H: int, eo: str = "pairwise", amo: str = "pairwise", sym_depth: int = 0,
              min_modulus: int = 2, exclude_moduli: Iterable[int] = ()) -> CNFInstance:
    """Build the CNF for (n, H).  See module docstring / SAT_README.md."""
    if eo not in EO_ENCODINGS:
        raise ValueError(f"unknown eo encoding {eo}")
    if amo not in AMO_ENCODINGS:
        raise ValueError(f"unknown amo encoding {amo}")
    exclude_moduli = sorted(set(int(m) for m in exclude_moduli))
    classes = enumerate_classes(n, H, min_modulus, exclude_moduli)
    K = len(classes)
    top = K
    cov: List[List[int]] = [[] for _ in range(n + 1)]
    mod_of = [0] * (K + 1)
    for i, (a, m, el) in enumerate(classes):
        mod_of[i + 1] = m
        for x in el:
            cov[x].append(i + 1)
    clauses: List[List[int]] = []
    stats = {"class_vars": K}

    # a point that no candidate covers makes the instance trivially UNSAT;
    # we express that with a fresh variable z and clauses (z), (-z).
    uncovered = [x for x in range(1, n + 1) if not cov[x]]
    if uncovered:
        top += 1
        clauses.append([top])
        clauses.append([-top])
    stats["uncovered_points"] = uncovered

    # (P) exactly one per point
    start = len(clauses)
    if eo == "pairwise":
        edges = set()
        for x in range(1, n + 1):
            L = cov[x]
            if not L:
                continue
            clauses.append(list(L))
            for i in range(len(L)):
                for j in range(i + 1, len(L)):
                    edges.add((L[i], L[j]))
        for (u, v) in sorted(edges):
            clauses.append([-u, -v])
    else:
        for x in range(1, n + 1):
            L = cov[x]
            if not L:
                continue
            if len(L) == 1:
                clauses.append([L[0]])
                continue
            cl, top = _card(L, "equals", eo, top)
            clauses.extend(cl)
    stats["point_clauses"] = len(clauses) - start

    # (M) at most one per modulus
    start = len(clauses)
    groups: Dict[int, List[int]] = {}
    for v in range(1, K + 1):
        groups.setdefault(mod_of[v], []).append(v)
    for m in sorted(groups):
        L = groups[m]
        if len(L) < 2:
            continue
        if amo == "pairwise":
            for i in range(len(L)):
                for j in range(i + 1, len(L)):
                    clauses.append([-L[i], -L[j]])
        else:
            cl, top = _card(L, "atmost", amo, top)
            clauses.extend(cl)
    stats["modulus_clauses"] = len(clauses) - start

    # (S) reflection symmetry breaking: (M(1),...,M(d)) <=lex (M(n),...,M(n+1-d))
    # where M(x) is the modulus of the class covering x.  e_i == "first i
    # positions equal"; only positions i < n+1-i matter.
    start = len(clauses)
    depth = min(max(0, int(sym_depth)), n // 2)
    prev = None  # literal e_{i-1}; None means "true"
    for i in range(1, depth + 1):
        j = n + 1 - i
        guard = [] if prev is None else [-prev]
        for c in cov[i]:
            for d in cov[j]:
                if mod_of[c] > mod_of[d]:
                    clauses.append(guard + [-c, -d])
        if i < depth:
            top += 1
            e = top
            # prefix still equal: the same class covers i and j (distinct
            # classes with equal modulus are excluded by (M))
            both = set(cov[i]) & set(cov[j])
            for c in sorted(both):
                clauses.append(guard + [-c, e])
            prev = e
    stats["symmetry_clauses"] = len(clauses) - start
    stats["symmetry_depth_effective"] = depth

    options = {"eo": eo, "amo": amo, "sym_depth": int(sym_depth), "min_modulus": int(min_modulus),
               "exclude_moduli": exclude_moduli}
    return CNFInstance(n, H, classes, clauses, top, options, stats)


# ---------------------------------------------------------------------------
# verification of SAT models (definition-only verifier in verifiers/)
# ---------------------------------------------------------------------------

_VERIFIER = None


def verifier():
    global _VERIFIER
    if _VERIFIER is None:
        spec = importlib.util.spec_from_file_location("p04_verify_for_sat", VERIFIER_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _VERIFIER = mod
    return _VERIFIER


def verify_classes(n: int, classes: Sequence[Tuple[int, int]], H: int) -> Tuple[bool, List[str]]:
    return verifier().verify(n, [list(c) for c in classes], min_hits=H)


def verify_certificate_subprocess(path: Path, H: int) -> Tuple[bool, str]:
    p = subprocess.run([sys.executable, str(VERIFIER_PATH), str(path), "--min-hits", str(H)],
                       capture_output=True, text=True, timeout=600)
    return p.returncode == 0, (p.stdout + p.stderr).strip()


# ---------------------------------------------------------------------------
# solving
# ---------------------------------------------------------------------------

def _pysat_version() -> str:
    try:
        import pysat
        return pysat.__version__
    except Exception:  # pragma: no cover
        return "?"


def _solver_class(name: str):
    import pysat.solvers as ps
    if name not in SOLVERS:
        raise ValueError(f"unknown solver {name}; choose from {sorted(SOLVERS)}")
    return getattr(ps, SOLVERS[name])


def _libc_fflush_all() -> None:
    import ctypes
    try:
        ctypes.CDLL(None).fflush(None)
    except Exception:  # pragma: no cover - non-glibc platforms
        pass


def run_sat(inst: CNFInstance, solver: str = "cadical153", proof_path: Optional[Path] = None,
            conflict_limit: Optional[int] = None) -> dict:
    """Run one pysat back end on inst (in this process).

    Returns dict(status SAT|UNSAT|UNKNOWN, seconds, model (list) or None,
    solver_stats, proof info)."""
    cls = _solver_class(solver)
    kw = {}
    if proof_path is not None:
        if solver not in PROOF_SOLVERS:
            raise ValueError(f"pysat cannot log proofs for {solver}")
        kw["with_proof"] = True
    t0 = time.perf_counter()
    s = cls(bootstrap_with=inst.clauses, **kw)
    t_load = time.perf_counter() - t0
    proof_fd = None
    if proof_path is not None:
        # keep our own handle on pysat's temporary proof file; the solver's
        # C-level stream is flushed and closed by s.delete()
        proof_fd = os.dup(s.prfile.fileno())
    t1 = time.perf_counter()
    if conflict_limit:
        s.conf_budget(int(conflict_limit))
        r = s.solve_limited()
    else:
        r = s.solve()
    t_solve = time.perf_counter() - t1
    model = s.get_model() if r else None
    try:
        st = dict(s.accum_stats() or {})
    except Exception:
        st = {}
    if proof_fd is not None:
        # pysat hands CaDiCaL a C stdio stream on the proof file and never
        # flushes it: without this the tail of every CaDiCaL proof is lost
        # (observed with pysat 1.9.dev15: all CaDiCaL proofs were truncated).
        # fflush(NULL) flushes every open C output stream of this process; it
        # must run while pysat's file (and hence the stream's fd) is still open.
        _libc_fflush_all()
    s.delete()
    res = {"status": "SAT" if r is True else ("UNSAT" if r is False else "UNKNOWN"),
           "seconds": round(t_load + t_solve, 3), "solve_seconds": round(t_solve, 3),
           "model": model, "solver_stats": st}
    if proof_fd is not None:
        proof_path = Path(proof_path)
        proof_path.parent.mkdir(parents=True, exist_ok=True)
        os.lseek(proof_fd, 0, os.SEEK_SET)
        h = hashlib.sha256()
        size = 0
        with open(proof_path, "wb") as out:
            while True:
                chunk = os.read(proof_fd, 1 << 20)
                if not chunk:
                    break
                h.update(chunk)
                size += len(chunk)
                out.write(chunk)
        os.close(proof_fd)
        res["proof"] = {"path": str(proof_path), "bytes": size, "sha256": h.hexdigest(),
                        "format": "binary-DRAT" if solver.startswith("cadical") else "text-DRAT"}
    return res


def cube_tree(inst: CNFInstance, depth: int):
    """Exact-cover branching tree of the given depth (DLX-style, point with the
    fewest compatible classes first).

    Returns (leaves, dead, internal):
      leaves   -- cubes (lists of class variables, all true) to hand to the SAT
                  solver as assumptions, in DFS order; a cube that is already a
                  complete cover is included (the solver then returns SAT);
      dead     -- cubes after which some uncovered point has no compatible class
                  (their negation is RUP w.r.t. the CNF alone);
      internal -- inner nodes in post-order (children before parents; the root
                  [] comes last).
    Exhaustiveness: at a node with cube P and branching point x, every class
    covering x is either a child option or incompatible with P (it meets a
    class of P, or repeats a modulus of P), and the CNF has the binary clause
    refuting each incompatible pair plus the at-least-one clause of x; so
    -P is RUP once -(P + [o]) is known for every option o.  (This argument
    needs the pairwise encodings; run_cnc refuses the others.)
    """
    n = inst.n
    masks = []
    cov = [[] for _ in range(n + 1)]
    for i, (a, m, el) in enumerate(inst.classes):
        mk = 0
        for x in el:
            mk |= 1 << x
            cov[x].append(i)
        masks.append(mk)
    mods = [m for (a, m, el) in inst.classes]
    full = ((1 << (n + 1)) - 1) & ~1
    leaves, dead, internal = [], [], []

    def rec(covmask, used, cube, d):
        rem = full & ~covmask
        best = None
        while rem:
            low = rem & -rem
            x = low.bit_length() - 1
            rem ^= low
            opts = [i for i in cov[x] if mods[i] not in used and not (masks[i] & covmask)]
            if not opts:
                dead.append(cube)
                return
            if best is None or len(opts) < len(best[1]):
                best = (x, opts)
                if len(opts) == 1:
                    break
        if best is None or d == 0:
            leaves.append(cube)
            return
        for i in best[1]:
            rec(covmask | masks[i], used | {mods[i]}, cube + [i + 1], d - 1)
        internal.append(cube)

    rec(0, frozenset(), [], depth)
    return leaves, dead, internal


def _binary_drat_add(lits) -> bytes:
    out = bytearray(b"a")
    for l in lits:
        u = 2 * abs(l) + (1 if l < 0 else 0)
        while True:
            b = u & 0x7F
            u >>= 7
            if u:
                out.append(b | 0x80)
            else:
                out.append(b)
                break
    out.append(0)
    return bytes(out)


def run_cnc(inst: CNFInstance, depth: int, solver: str = "cadical153",
            proof_path: Optional[Path] = None) -> dict:
    """Incremental cube-and-conquer: one solver, every cube of cube_tree(depth)
    solved under assumptions, learnt clauses shared between cubes.

    With a proof: after each UNSAT cube the C streams are flushed and the lemma
    -cube is recorded at the current end of the solver's proof; the final proof
    is the solver's proof with these lemmas inserted at those offsets, followed
    by the lemmas of the dead cubes and of the inner nodes in post-order, ending
    with the empty clause.  Each inserted lemma is expected to be RUP; the
    DRAT checker decides (nothing here is trusted)."""
    if inst.options.get("eo") != "pairwise" or inst.options.get("amo") != "pairwise":
        raise ValueError("cube-and-conquer needs --eo pairwise --amo pairwise")
    if proof_path is not None and not solver.startswith("cadical"):
        # Glucose logs an empty clause "0" whenever a solve under assumptions
        # returns UNSAT, which makes its incremental proofs invalid.
        raise ValueError("cube-and-conquer proofs are only supported for the CaDiCaL back ends")
    t0 = time.perf_counter()
    leaves, dead, internal = cube_tree(inst, depth)
    t_cubes = time.perf_counter() - t0
    cls = _solver_class(solver)
    kw = {"with_proof": True} if proof_path is not None else {}
    s = cls(**kw)
    if solver.startswith("cadical"):
        # no variable elimination: class variables are assumptions of later cubes
        s.configure({"elim": 0})
    for cl in inst.clauses:
        s.add_clause(cl)
    proof_fd = os.dup(s.prfile.fileno()) if proof_path is not None else None
    inserts = []   # (offset, lemma)
    status, model, solved = "UNSAT", None, 0
    t1 = time.perf_counter()
    for cube in leaves:
        r = s.solve(assumptions=cube)
        solved += 1
        if r:
            status, model = "SAT", s.get_model()
            break
        if proof_fd is not None:
            _libc_fflush_all()
            inserts.append((os.fstat(proof_fd).st_size, [-v for v in cube]))
    t_solve = time.perf_counter() - t1
    try:
        st = dict(s.accum_stats() or {})
    except Exception:
        st = {}
    if proof_fd is not None:
        _libc_fflush_all()
    s.delete()
    res = {"status": status, "seconds": round(time.perf_counter() - t0, 3), "solve_seconds": round(t_solve, 3),
           "model": model, "solver_stats": st,
           "cnc": {"depth": depth, "leaves": len(leaves), "dead": len(dead), "internal": len(internal),
                   "solved_cubes": solved, "cube_seconds": round(t_cubes, 3)}}
    if proof_fd is not None:
        binary = solver.startswith("cadical")
        enc = _binary_drat_add if binary else (lambda lits: (" ".join(map(str, lits)) + " 0\n").encode())
        tail = []
        if status == "UNSAT":
            tail = [[-v for v in c] for c in dead] + [[-v for v in c] for c in internal]
        proof_path = Path(proof_path)
        proof_path.parent.mkdir(parents=True, exist_ok=True)
        h = hashlib.sha256()
        size = 0
        pos = 0
        os.lseek(proof_fd, 0, os.SEEK_SET)
        with open(proof_path, "wb") as out:
            def emit(b):
                nonlocal size
                h.update(b)
                out.write(b)
                size += len(b)
            for off, lemma in inserts + [(None, None)]:
                while off is None or pos < off:
                    want = (1 << 20) if off is None else min(1 << 20, off - pos)
                    chunk = os.read(proof_fd, want)
                    if not chunk:
                        break
                    emit(chunk)
                    pos += len(chunk)
                if lemma is not None:
                    emit(enc(lemma))
            for lemma in tail:
                emit(enc(lemma))
        os.close(proof_fd)
        res["proof"] = {"path": str(proof_path), "bytes": size, "sha256": h.hexdigest(),
                        "format": "binary-DRAT" if binary else "text-DRAT",
                        "inserted_lemmas": len(inserts) + len(tail)}
    return res


def _git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except Exception:  # pragma: no cover
        return "?"


def _utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def append_ledger(record: dict, ledger: Optional[Path]) -> None:
    if ledger is None:
        return
    ledger = Path(ledger)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, sort_keys=False)
    with open(ledger, "a") as fh:
        fh.write(line + "\n")


def solve_instance(n: int, H: int, solver: str = "cadical153", eo: str = "pairwise",
                   amo: str = "pairwise", sym_depth: int = 0, min_modulus: int = 2,
                   exclude_moduli: Iterable[int] = (), proof: bool = False,
                   check_proof: bool = False, dimacs: Optional[str] = None,
                   conflict_limit: Optional[int] = None, proof_dir: Optional[Path] = None,
                   check_timeout: Optional[float] = None, keep_proof: bool = True,
                   units: Sequence[int] = (), cnc_depth: int = 0) -> dict:
    """Build, solve and (for SAT) verify one instance, in this process.

    ``units``: extra unit clauses (cube literals) appended to the CNF; they are
    part of the CNF that is hashed, written and proof-checked.
    Returns a JSON-serialisable result dict (no ledger side effects)."""
    t0 = time.perf_counter()
    inst = build_cnf(n, H, eo, amo, sym_depth, min_modulus, exclude_moduli)
    if units:
        inst.clauses = inst.clauses + [[int(u)] for u in units]
        inst.options = dict(inst.options, units=[int(u) for u in units])
    t_build = time.perf_counter() - t0
    cnf_sha = inst.sha256()
    res = {"n": n, "H": H, "solver": solver, "options": inst.options,
           "cnf": {"vars": inst.nvars, "clauses": len(inst.clauses), "sha256": cnf_sha, **inst.stats},
           "build_seconds": round(t_build, 3)}
    cnf_path = None
    if dimacs:
        cnf_path = Path(dimacs)
        inst.write_dimacs(cnf_path)
        res["cnf"]["path"] = str(cnf_path)
    proof_path = None
    if proof or check_proof:
        pd = Path(proof_dir) if proof_dir else SCRATCH / "proofs"
        # review M1: include the mode and the pid so concurrent or plain/--cnc runs never share scratch paths
        tag = f"n{n}_H{H}_{solver}_{cnf_sha[:12]}_{'cnc' + str(int(cnc_depth)) if cnc_depth else 'plain'}_{os.getpid()}"
        proof_path = pd / (tag + (".drat" if solver.startswith("cadical") else ".drup.txt"))
        if cnf_path is None:
            cnf_path = pd / (tag + ".cnf")
            inst.write_dimacs(cnf_path)
            res["cnf"]["path"] = str(cnf_path)
    if cnc_depth and cnc_depth > 0:
        r = run_cnc(inst, int(cnc_depth), solver, proof_path)
        res["options"] = dict(res["options"], cnc_depth=int(cnc_depth))
    else:
        r = run_sat(inst, solver, proof_path, conflict_limit)
    res.update({k: v for k, v in r.items() if k != "model"})
    if r["status"] == "SAT":
        classes = inst.decode(r["model"])
        ok, reasons = verify_classes(n, classes, H)
        res["certificate"] = {"n": n, "classes": [list(c) for c in classes], "min_hits": H}
        res["verified"] = ok
        if not ok:
            res["status"] = "ERROR"
            res["verifier_reasons"] = reasons[:20]
        if proof_path is not None and proof_path.exists() and not keep_proof:
            proof_path.unlink()
    if r["status"] == "UNSAT" and check_proof and proof_path is not None:
        res["proof_check"] = check_drat(cnf_path, proof_path, timeout=check_timeout)
        if res["proof_check"].get("result") != "VERIFIED":
            # review M2: an UNSAT whose proof did not verify must not be counted as a checked UNSAT
            res["status"] = "UNSAT_UNVERIFIED"
        if not keep_proof and res["proof_check"].get("result") == "VERIFIED":
            proof_path.unlink()
            res["proof"]["deleted_after_check"] = True
    return res


def cube_literals(inst: CNFInstance, point: int = 1) -> List[int]:
    """Class variables whose class contains ``point``.  The CNF contains the
    clause OR(these variables) (the at-least-one half of the exactly-one
    constraint of that point; for the pysat encodings the equivalent
    CardEnc.equals clauses), so every model sets one of them: the cubes
    F & (x_c) for these c are exhaustive."""
    return [i + 1 for i, (a, m, el) in enumerate(inst.classes) if point in el]


def solve_cubes(n: int, H: int, jobs: int = 1, time_limit: Optional[float] = None, point: int = 1,
                printer=None, **kw) -> dict:
    """Split on the class covering ``point`` and solve every cube (in child processes).

    UNSAT iff every cube is UNSAT; SAT as soon as one cube is SAT (the model
    is verified like any other).  With check_proof every cube's DRAT proof is
    checked against its own CNF (= F plus the cube's unit clause)."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    kw = dict(kw)
    kw.pop("units", None)
    inst = build_cnf(n, H, kw.get("eo", "pairwise"), kw.get("amo", "pairwise"), kw.get("sym_depth", 0),
                     kw.get("min_modulus", 2), kw.get("exclude_moduli", ()))
    lits = cube_literals(inst, point)
    t0 = time.perf_counter()
    cubes = []
    found = None
    with ThreadPoolExecutor(max_workers=max(1, int(jobs))) as ex:
        futs = {ex.submit(solve_with_limit, time_limit, True, n=n, H=H, units=[v], **kw): v for v in lits}
        for fut in as_completed(futs):
            if fut.cancelled():
                continue
            v = futs[fut]
            r = fut.result()
            a, m, _ = inst.classes[v - 1]
            row = {"cube": [a, m], "status": r.get("status"), "seconds": r.get("seconds"),
                   "conflicts": (r.get("solver_stats") or {}).get("conflicts")}
            if "proof_check" in r:
                row["proof_check"] = r["proof_check"].get("result")
                row["proof_bytes"] = r.get("proof", {}).get("bytes")
                row["proof_sha256"] = r.get("proof", {}).get("sha256")
                row["cnf_sha256"] = r.get("cnf", {}).get("sha256")
            if r.get("error"):
                row["error"] = r["error"]
            cubes.append(row)
            if printer:
                printer(f"   cube x==({a} mod {m}) covers {point}: {row['status']} {row['seconds']}s"
                        + (f" proof={row.get('proof_check')}" if 'proof_check' in row else ""))
            if r.get("status") == "SAT" and found is None:
                found = r
                for f in futs:
                    f.cancel()
    statuses = [c["status"] for c in cubes]
    if found is not None:
        res = dict(found)
    else:
        res = {"n": n, "H": H, "solver": kw.get("solver", "cadical153")}
        if any(s_ == "ERROR" for s_ in statuses):
            res["status"] = "ERROR"
            res["error"] = "cube error"
        elif len(cubes) == len(lits) and all(s_ == "UNSAT" for s_ in statuses):
            # every cube literal was solved and refuted
            res["status"] = "UNSAT"
        else:
            res["status"] = "UNKNOWN"
            res["note_extra"] = f"{statuses.count('UNSAT')}/{len(lits)} cubes UNSAT, rest undecided"
    res["options"] = dict(inst.options, cubes=f"class covering point {point}", jobs=int(jobs))
    res["cnf"] = {"vars": inst.nvars, "clauses": len(inst.clauses), "sha256": inst.sha256(), **inst.stats}
    res["seconds"] = round(time.perf_counter() - t0, 3)
    res["cpu_seconds_sum"] = round(sum(c.get("seconds") or 0 for c in cubes), 3)
    res["cubes"] = sorted(cubes, key=lambda c: c["cube"][1])
    res["num_cubes"] = len(lits)
    if kw.get("check_proof") and res["status"] == "UNSAT":
        ok = all(c.get("proof_check") == "VERIFIED" for c in cubes)
        if not ok:
            res["status"] = "UNSAT_UNVERIFIED"  # review M2
        res["proof_check"] = {"result": "VERIFIED" if ok else "NOT ALL VERIFIED",
                              "per_cube": "see params.cubes",
                              "exhaustiveness": f"F contains the at-least-one clause of point {point}, whose "
                                                f"literals are exactly the {len(lits)} cube literals"}
    return res


def _worker_main(argv):
    """Internal: run solve_instance with JSON kwargs, print JSON result."""
    kwargs = json.loads(argv[0])
    try:
        res = solve_instance(**kwargs)
    except Exception as e:  # report, never crash silently
        res = {"status": "ERROR", "error": f"{type(e).__name__}: {e}"}
    sys.stdout.write("\n@@RESULT@@" + json.dumps(res) + "\n")
    sys.stdout.flush()
    return 0


def solve_with_limit(time_limit: Optional[float], force_subprocess: bool = False, **kwargs) -> dict:
    """solve_instance in a child process, killed after time_limit seconds (UNKNOWN).
    Without a limit the instance runs in this process unless force_subprocess."""
    if not time_limit and not force_subprocess:
        return solve_instance(**kwargs)
    time_limit = time_limit or None
    cmd = [sys.executable, str(Path(__file__).resolve()), "_worker", json.dumps(kwargs)]
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=time_limit)
    except subprocess.TimeoutExpired:
        return {"n": kwargs["n"], "H": kwargs["H"], "solver": kwargs.get("solver", "cadical153"),
                "status": "UNKNOWN", "seconds": round(time.perf_counter() - t0, 3),
                "note_extra": f"wall-clock limit {time_limit}s reached (child killed)"}
    out = p.stdout
    i = out.rfind("@@RESULT@@")
    if i < 0:
        return {"n": kwargs["n"], "H": kwargs["H"], "status": "ERROR",
                "seconds": round(time.perf_counter() - t0, 3),
                "error": f"worker failed rc={p.returncode}: {p.stderr[-2000:]}"}
    return json.loads(out[i + len("@@RESULT@@"):].strip().splitlines()[0])


def ledger_record(res: dict, extra_note: str = "", time_limit: Optional[float] = None,
                  conflict_limit: Optional[int] = None) -> dict:
    n, H = res["n"], res["H"]
    solver = res.get("solver", "cadical153")
    status = res["status"]
    opts = res.get("options", {})
    params = {
        "family": FAMILY,
        "encoding": opts,
        "cnf": res.get("cnf"),
        "backend": solver,
        "pysat": _pysat_version(),
        "script": "src/p04/sat_solver.py",
        "candidates": "own enumerate_classes() in sat_solver.py (independent of src/p04/candidates.py)",
        "time_limit": time_limit,
        "conflict_limit": conflict_limit,
        "solver_stats": res.get("solver_stats"),
        "build_seconds": res.get("build_seconds"),
        "git_commit": _git_commit(),
        "timestamp": _utc(),
        "host": platform.node(),
        "python": platform.python_version(),
    }
    if "proof" in res:
        params["proof"] = res["proof"]
    if "proof_check" in res:
        params["proof_check"] = res["proof_check"]
    if "cnc" in res:
        params["cnc"] = res["cnc"]
    if "cubes" in res:
        params["cubes"] = res["cubes"]
        params["num_cubes"] = res.get("num_cubes")
        params["cpu_seconds_sum"] = res.get("cpu_seconds_sum")
    if "certificate" in res:
        params["certificate"] = res["certificate"]
        params["verified_by"] = "verifiers/p04_verify.py verify()"
        params["verified"] = res.get("verified")
    notes = []
    if status == "UNSAT":
        notes.append(f"CNF UNSAT by {solver}")
        pc = res.get("proof_check")
        if pc:
            notes.append(f"DRAT proof check: {pc.get('result')}")
    elif status == "SAT":
        notes.append(f"CNF SAT by {solver}; model verified={res.get('verified')}")
    elif status == "UNKNOWN":
        notes.append(res.get("note_extra", "limit reached"))
    else:
        notes.append(res.get("error", "error"))
    if opts.get("sym_depth"):
        notes.append(f"reflection lex-leader depth {opts['sym_depth']} (sound for SAT/UNSAT, not for counting)")
    if opts.get("exclude_moduli"):
        notes.append(f"RESTRICTED/CONDITIONAL: moduli {opts['exclude_moduli']} excluded")
    if opts.get("min_modulus", 2) > 2:
        notes.append(f"RESTRICTED: min modulus {opts['min_modulus']}")
    if extra_note:
        notes.append(extra_note)
    fam = FAMILY + ("_cubes" if "cubes" in res else "") + ("_cnc" if opts.get("cnc_depth") else "")
    threads = int(opts.get("jobs", 1)) if "cubes" in res else 1
    return {"n": n, "min_hits": H, "solver": f"{fam}/{solver}", "status": status,
            "seconds": res.get("seconds"), "threads": threads, "params": params, "note": "; ".join(notes)}


def write_candidate(res: dict, cand_dir: Path = DEFAULT_CAND_DIR) -> Tuple[Path, bool, str]:
    """Write a SAT certificate for H >= 3 and re-verify it in a subprocess."""
    cert = dict(res["certificate"])
    cert["note"] = f"found by {FAMILY}/{res.get('solver')} options={json.dumps(res.get('options'))}"
    body = json.dumps(cert, sort_keys=True)
    sha = hashlib.sha256(body.encode()).hexdigest()
    cand_dir = Path(cand_dir)
    cand_dir.mkdir(parents=True, exist_ok=True)
    path = cand_dir / f"{FAMILY}_n{res['n']}_H{res['H']}_{sha[:12]}.json"
    path.write_text(body + "\n")
    ok, out = verify_certificate_subprocess(path, res["H"])
    return path, ok, out


# ---------------------------------------------------------------------------
# enumeration (for tests / counting)
# ---------------------------------------------------------------------------

def count_solutions(n: int, H: int, solver: str = "glucose4", eo: str = "pairwise", amo: str = "pairwise",
                    sym_depth: int = 0, limit: Optional[int] = None, verify: bool = True) -> Tuple[int, List]:
    """Count covers by blocking clauses over the class variables.

    A cover is determined by its set T of selected classes, and no other
    cover contains T or is contained in T (exactness), so the blocking
    clause OR_{c in T} -x_c removes exactly that cover."""
    inst = build_cnf(n, H, eo, amo, sym_depth)
    cls = _solver_class(solver)
    s = cls(bootstrap_with=inst.clauses)
    sols = []
    K = inst.num_class_vars
    while s.solve():
        model = s.get_model()
        chosen = [l for l in model if 0 < l <= K]
        classes = inst.decode(model)
        if verify:
            ok, reasons = verify_classes(n, classes, H)
            if not ok:
                s.delete()
                raise AssertionError(f"invalid model n={n} H={H}: {reasons[:3]}")
        sols.append(sorted(classes, key=lambda c: (c[1], c[0])))
        if limit is not None and len(sols) >= limit:
            break
        if not chosen:
            break
        s.add_clause([-l for l in chosen])
    s.delete()
    return len(sols), sols


# ---------------------------------------------------------------------------
# forward DRAT checker (C, embedded)
# ---------------------------------------------------------------------------

CHECKER_C = r'''
/* drat_fwd.c -- small forward DRAT checker for the P04 SAT component.
 *
 * Usage: drat_fwd FORMULA.cnf PROOF [binary|text|auto]
 *
 * Every lemma of the proof is checked, in order, against the checker's own
 * clause database D (original clauses + accepted lemmas - honoured deletions):
 *   RUP: unit propagation on D plus the negated lemma yields a conflict; else
 *   RAT on the lemma's first literal p: for every clause E in D containing -p,
 *        lemma + (E - {-p}) is a tautology or RUP.
 * A deletion of a clause that is satisfied by a root-level literal is ignored
 * (the clause is kept); a deletion of a clause not in D is ignored.  Keeping
 * clauses never breaks soundness: each step adds a clause that is implied (RUP)
 * or satisfiability-preserving (RAT) w.r.t. D, and deletions only drop
 * clauses, so  F satisfiable ==> D satisfiable  holds invariantly; a root-level
 * conflict in D therefore proves F unsatisfiable.
 * Output: "s VERIFIED" (exit 0) when a root conflict is reached,
 *         "s NOT VERIFIED" (exit 1) when the proof ends without one,
 *         "s FAILED" (exit 2) when some lemma is neither RUP nor RAT.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

typedef struct { int cid; int blit; } Watch;
typedef struct { Watch *w; int n, cap; } WList;

static int maxvar = 0;
static signed char *val = NULL;   /* by literal code 2v+s */
static WList *wl = NULL;
static int *trail = NULL; static int trail_n = 0, qhead = 0;
static unsigned char *mark = NULL;

static int *arena = NULL; static size_t arena_n = 0, arena_cap = 0, arena_dead = 0;
static size_t *coff = NULL; static int *clen = NULL; static unsigned char *cdel = NULL;
static int *hnext = NULL; static uint64_t *chash = NULL;
static int ncls = 0, cls_cap = 0;
static int *htab = NULL; static size_t hcap = 0; static size_t hcount = 0;

static int inconsistent = 0;
static long long props = 0;

static void die(const char *m) { fprintf(stderr, "error: %s\n", m); printf("s ERROR\n"); exit(3); }
static void *xrealloc(void *p, size_t s) { void *q = realloc(p, s ? s : 1); if (!q) die("out of memory"); return q; }

static void ensure_var(int v) {
  if (v <= maxvar) return;
  int nm = maxvar ? maxvar : 16;
  while (nm < v) nm *= 2;
  size_t oldl = 2 * (size_t)(maxvar + 1), newl = 2 * (size_t)(nm + 1);
  val = xrealloc(val, newl); memset(val + oldl, 0, newl - oldl);
  mark = xrealloc(mark, newl); memset(mark + oldl, 0, newl - oldl);
  wl = xrealloc(wl, newl * sizeof(WList)); memset(wl + oldl, 0, (newl - oldl) * sizeof(WList));
  trail = xrealloc(trail, (size_t)(nm + 1) * sizeof(int));
  maxvar = nm;
}

static inline void wpush(WList *l, int cid, int blit) {
  if (l->n == l->cap) { l->cap = l->cap ? 2 * l->cap : 4; l->w = xrealloc(l->w, (size_t)l->cap * sizeof(Watch)); }
  l->w[l->n].cid = cid; l->w[l->n].blit = blit; l->n++;
}

static inline void assign(int lit) { val[lit] = 1; val[lit ^ 1] = -1; trail[trail_n++] = lit; }

static void backtrack(int to) {
  while (trail_n > to) { int l = trail[--trail_n]; val[l] = 0; val[l ^ 1] = 0; }
  qhead = to;
}

static int propagate(void) {
  while (qhead < trail_n) {
    int fl = trail[qhead++] ^ 1;
    WList *ws = &wl[fl];
    Watch *w = ws->w; int n = ws->n, i = 0, j = 0;
    props++;
    while (i < n) {
      Watch cw = w[i++];
      if (cdel[cw.cid]) continue;
      if (val[cw.blit] == 1) { w[j++] = cw; continue; }
      int *c = arena + coff[cw.cid]; int len = clen[cw.cid];
      if (c[0] == fl) { c[0] = c[1]; c[1] = fl; }
      int first = c[0];
      if (val[first] == 1) { cw.blit = first; w[j++] = cw; continue; }
      int k, found = 0;
      for (k = 2; k < len; k++) {
        if (val[c[k]] != -1) { c[1] = c[k]; c[k] = fl; wpush(&wl[c[1]], cw.cid, first); found = 1; break; }
      }
      if (found) continue;
      w[j++] = cw;
      if (val[first] == -1) { while (i < n) w[j++] = w[i++]; ws->n = j; return 1; }
      assign(first);
    }
    ws->n = j;
  }
  return 0;
}

static uint64_t mix(uint64_t x) {
  x += 0x9E3779B97F4A7C15ULL; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
  x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL; return x ^ (x >> 31);
}
static uint64_t hash_lits(const int *l, int k) { uint64_t h = (uint64_t)k * 0x100000001B3ULL; for (int i = 0; i < k; i++) h += mix((uint64_t)l[i]); return h; }

static int cmpint(const void *a, const void *b) { int x = *(const int *)a, y = *(const int *)b; return (x > y) - (x < y); }
/* sort + dedupe; returns new length, or -1 if tautology */
static int normalize(int *l, int k) {
  if (k > 1) qsort(l, (size_t)k, sizeof(int), cmpint);
  int j = 0;
  for (int i = 0; i < k; i++) {
    if (j > 0 && l[j - 1] == l[i]) continue;
    if (j > 0 && (l[j - 1] ^ 1) == l[i]) return -1;
    l[j++] = l[i];
  }
  return j;
}

static void hash_rebuild(size_t cap) {
  free(htab); htab = xrealloc(NULL, cap * sizeof(int)); for (size_t i = 0; i < cap; i++) htab[i] = -1; hcap = cap;
  for (int c = 0; c < ncls; c++) if (!cdel[c]) { size_t b = chash[c] & (hcap - 1); hnext[c] = htab[b]; htab[b] = c; }
}

static void gc(void) {
  size_t live = arena_n - arena_dead, cap = 2 * live + 1024, nn = 0;
  int *na = xrealloc(NULL, cap * sizeof(int));
  for (int c = 0; c < ncls; c++) if (!cdel[c]) { memcpy(na + nn, arena + coff[c], (size_t)clen[c] * sizeof(int)); coff[c] = nn; nn += (size_t)clen[c]; }
  free(arena); arena = na; arena_n = nn; arena_cap = cap; arena_dead = 0;
  for (size_t l = 0; l < 2 * (size_t)(maxvar + 1); l++) { WList *ws = &wl[l]; int j = 0; for (int i = 0; i < ws->n; i++) if (!cdel[ws->w[i].cid]) ws->w[j++] = ws->w[i]; ws->n = j; }
}

static int add_clause(const int *l, int k) {       /* l normalized, no tautology; at root */
  if (ncls == cls_cap) {
    cls_cap = cls_cap ? 2 * cls_cap : 1024;
    coff = xrealloc(coff, (size_t)cls_cap * sizeof(size_t)); clen = xrealloc(clen, (size_t)cls_cap * sizeof(int));
    cdel = xrealloc(cdel, (size_t)cls_cap); hnext = xrealloc(hnext, (size_t)cls_cap * sizeof(int));
    chash = xrealloc(chash, (size_t)cls_cap * sizeof(uint64_t));
  }
  if (arena_n + (size_t)k + 1 > arena_cap) { while (arena_n + (size_t)k + 1 > arena_cap) arena_cap = arena_cap ? 2 * arena_cap : (1 << 20); arena = xrealloc(arena, arena_cap * sizeof(int)); }
  if (hcount + 1 > hcap / 2) hash_rebuild(hcap ? 2 * hcap : (1 << 16));   /* before the new id exists */
  int cid = ncls++;
  coff[cid] = arena_n; clen[cid] = k; cdel[cid] = 0; chash[cid] = hash_lits(l, k);
  memcpy(arena + arena_n, l, (size_t)k * sizeof(int)); arena_n += (size_t)k;
  { size_t b = chash[cid] & (hcap - 1); hnext[cid] = htab[b]; htab[b] = cid; hcount++; }
  if (inconsistent) return cid;
  int *c = arena + coff[cid];
  if (k == 0) { inconsistent = 1; return cid; }
  int nf = 0;
  for (int i = 0; i < k; i++) if (val[c[i]] != -1) { int t = c[nf]; c[nf] = c[i]; c[i] = t; nf++; }
  if (k == 1) {
    if (val[c[0]] == 0) { assign(c[0]); if (propagate()) inconsistent = 1; }
    else if (val[c[0]] == -1) inconsistent = 1;
    return cid;
  }
  if (nf == 0) { inconsistent = 1; return cid; }
  wpush(&wl[c[0]], cid, c[1]); wpush(&wl[c[1]], cid, c[0]);
  if (nf == 1 && val[c[0]] == 0) { assign(c[0]); if (propagate()) inconsistent = 1; }
  return cid;
}

/* 1 if the clause l[0..k) (normalized) is RUP w.r.t. D; trail must be at root */
static int rup(const int *l, int k) {
  int save = trail_n;
  for (int i = 0; i < k; i++) {
    if (val[l[i]] == 1) { backtrack(save); return 1; }
    if (val[l[i]] == 0) assign(l[i] ^ 1);
  }
  int confl = propagate();
  backtrack(save);
  return confl;
}

static int *tmp = NULL; static size_t tmp_cap = 0;
static long long rat_checks = 0;
static int rat(const int *l, int k, int pivot) {
  int np = pivot ^ 1;
  for (int c = 0; c < ncls; c++) {
    if (cdel[c]) continue;
    int *cl = arena + coff[c]; int len = clen[c], has = 0;
    for (int i = 0; i < len; i++) if (cl[i] == np) { has = 1; break; }
    if (!has) continue;
    if ((size_t)(k + len) > tmp_cap) { tmp_cap = 2 * (size_t)(k + len); tmp = xrealloc(tmp, tmp_cap * sizeof(int)); }
    int t = 0;
    for (int i = 0; i < k; i++) tmp[t++] = l[i];
    for (int i = 0; i < len; i++) if (cl[i] != np) tmp[t++] = cl[i];
    int nt = normalize(tmp, t);
    if (nt < 0) continue;
    rat_checks++;
    if (!rup(tmp, nt)) return 0;
  }
  return 1;
}

/* find a live clause equal (as a set) to l[0..k), or -1 */
static int find_clause(const int *l, int k) {
  if (!hcap) return -1;
  uint64_t h = hash_lits(l, k);
  for (int i = 0; i < k; i++) mark[l[i]] = 1;
  int res = -1;
  for (int c = htab[h & (hcap - 1)]; c >= 0; c = hnext[c]) {
    if (cdel[c] || chash[c] != h || clen[c] != k) continue;
    int *cl = arena + coff[c], ok = 1;
    for (int i = 0; i < k; i++) if (!mark[cl[i]]) { ok = 0; break; }
    if (ok) { res = c; break; }
  }
  for (int i = 0; i < k; i++) mark[l[i]] = 0;
  return res;
}

static void unlink_hash(int cid) {
  size_t b = chash[cid] & (hcap - 1);
  int *p = &htab[b];
  while (*p >= 0) { if (*p == cid) { *p = hnext[cid]; hcount--; return; } p = &hnext[*p]; }
}

/* ---------------- input ---------------- */
static FILE *pf; static int binary_mode = 0;
static int *buf = NULL; static size_t buf_cap = 0;
static void bpush(size_t i, int v) { if (i >= buf_cap) { buf_cap = buf_cap ? 2 * buf_cap : 1024; buf = xrealloc(buf, buf_cap * sizeof(int)); } buf[i] = v; }
static inline int code_of(long d) { long v = d < 0 ? -d : d; if (v > 0x3fffffff) die("variable too large"); ensure_var((int)v); return (int)(2 * v + (d < 0)); }

/* read one proof step: returns 0 at EOF, else 'a' or 'd'; lits in buf, count in *k, first literal kept at buf[0] */
static int read_step(int *k) {
  if (binary_mode) {
    int ch;
    for (;;) { ch = getc(pf); if (ch == EOF) return 0; if (ch == 'a' || ch == 'd') break; if (ch == '\n' || ch == ' ' || ch == '\r') continue; die("bad binary proof byte"); }
    size_t n = 0;
    for (;;) {
      uint64_t u = 0; int sh = 0, b;
      do { b = getc(pf); if (b == EOF) die("truncated binary proof"); u |= (uint64_t)(b & 0x7f) << sh; sh += 7; if (sh > 63) die("varint overflow"); } while (b & 0x80);
      if (u == 0) break;
      long v = (long)(u >> 1); if (v == 0) die("bad literal");
      bpush(n++, code_of((u & 1) ? -v : v));
    }
    *k = (int)n; return ch;
  } else {
    int ch, type = 'a';
    for (;;) {
      ch = getc(pf);
      if (ch == EOF) return 0;
      if (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') continue;
      if (ch == 'c') { while (ch != '\n' && ch != EOF) ch = getc(pf); continue; }
      if (ch == 'd') { type = 'd'; break; }
      ungetc(ch, pf); break;
    }
    size_t n = 0; long d;
    for (;;) { if (fscanf(pf, " %ld", &d) != 1) die("bad text proof"); if (d == 0) break; bpush(n++, code_of(d)); }
    *k = (int)n; return type;
  }
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: %s formula.cnf proof [binary|text|auto]\n", argv[0]); return 3; }
  clock_t t0 = clock();
  FILE *f = fopen(argv[1], "r"); if (!f) die("cannot open formula");
  int ch; long nv = 0, nc = 0; size_t k = 0; long orig = 0;
  ensure_var(16);
  for (;;) {
    ch = getc(f);
    if (ch == EOF) break;
    if (ch == 'c') { while (ch != '\n' && ch != EOF) ch = getc(f); continue; }
    if (ch == 'p') { if (fscanf(f, " cnf %ld %ld", &nv, &nc) != 2) die("bad header"); ensure_var((int)(nv > 16 ? nv : 16)); continue; }
    if (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') continue;
    ungetc(ch, f);
    long d; if (fscanf(f, " %ld", &d) != 1) die("bad clause");
    if (d == 0) {
      int kk = normalize(buf, (int)k);
      if (kk >= 0) add_clause(buf, kk);
      orig++; k = 0;
    } else bpush(k++, code_of(d));
  }
  fclose(f);
  if (k) die("last clause not terminated");
  if (orig != nc) fprintf(stderr, "warning: header says %ld clauses, read %ld\n", nc, orig);
  pf = fopen(argv[2], "rb"); if (!pf) die("cannot open proof");
  const char *mode = argc > 3 ? argv[3] : "auto";
  if (!strcmp(mode, "binary")) binary_mode = 1;
  else if (!strcmp(mode, "text")) binary_mode = 0;
  else {
    unsigned char hb[256]; size_t r = fread(hb, 1, sizeof hb, pf); binary_mode = 0;
    for (size_t i = 0; i < r; i++) { unsigned char c = hb[i]; if (c == 'a' || c > 127 || (c < 32 && c != '\n' && c != '\r' && c != '\t') ) { binary_mode = 1; break; } }
    rewind(pf);
  }
  long long lemmas = 0, rats = 0, dels = 0, del_ignored_sat = 0, del_missing = 0, taut = 0;
  int failed = 0; long long fail_at = -1;
  int kk;
  while (!inconsistent) {
    int t = read_step(&kk);
    if (!t) break;
    if (t == 'a') {
      lemmas++;
      int pivot = kk > 0 ? buf[0] : -1;
      int nk = normalize(buf, kk);
      if (nk < 0) { taut++; continue; }
      if (rup(buf, nk)) { add_clause(buf, nk); continue; }
      if (nk > 0 && rat(buf, nk, pivot)) { rats++; add_clause(buf, nk); continue; }
      failed = 1; fail_at = lemmas; break;
    } else {
      dels++;
      int nk = normalize(buf, kk);
      if (nk < 0) { del_missing++; continue; }
      int c = find_clause(buf, nk);
      if (c < 0) { del_missing++; continue; }
      int sat = 0; int *cl = arena + coff[c];
      for (int i = 0; i < clen[c]; i++) if (val[cl[i]] == 1) { sat = 1; break; }
      if (sat) { del_ignored_sat++; continue; }
      cdel[c] = 1; unlink_hash(c); arena_dead += (size_t)clen[c];
      if (arena_dead > (1u << 24) && arena_dead > arena_n / 2) gc();
    }
  }
  double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
  printf("c original_clauses=%ld lemmas=%lld rat_lemmas=%lld rat_checks=%lld tautologies=%lld deletions=%lld ignored_sat_deletions=%lld missing_deletions=%lld propagations=%lld format=%s seconds=%.3f\n",
         orig, lemmas, rats, rat_checks, taut, dels, del_ignored_sat, del_missing, props, binary_mode ? "binary" : "text", secs);
  if (failed) { printf("s FAILED lemma %lld\n", fail_at); return 2; }
  if (inconsistent) { printf("s VERIFIED\n"); return 0; }
  printf("s NOT VERIFIED\n"); return 1;
}
'''


def checker_binary() -> Path:
    """Compile CHECKER_C (once per source hash) into the scratch directory."""
    sha = hashlib.sha256(CHECKER_C.encode()).hexdigest()[:16]
    bindir = SCRATCH / "bin"
    exe = bindir / f"drat_fwd_{sha}"
    if exe.exists():
        return exe
    bindir.mkdir(parents=True, exist_ok=True)
    src = bindir / f"drat_fwd_{sha}.c"
    src.write_text(CHECKER_C)
    cc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    if not cc:
        raise RuntimeError("no C compiler found for the DRAT checker")
    tmp_exe = bindir / f".drat_fwd_{sha}.{os.getpid()}"
    subprocess.run([cc, "-O2", "-o", str(tmp_exe), str(src)], check=True, capture_output=True, text=True)
    os.replace(tmp_exe, exe)
    return exe


def check_drat(cnf_path, proof_path, mode: str = "auto", timeout: Optional[float] = None) -> dict:
    """Run the embedded forward DRAT checker. result: VERIFIED | NOT VERIFIED | FAILED | ERROR | TIMEOUT."""
    exe = checker_binary()
    t0 = time.perf_counter()
    try:
        p = subprocess.run([str(exe), str(cnf_path), str(proof_path), mode], capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"result": "TIMEOUT", "seconds": round(time.perf_counter() - t0, 3), "checker": exe.name}
    out = p.stdout
    res = {"result": "ERROR", "seconds": round(time.perf_counter() - t0, 3), "checker": exe.name,
           "checker_source_sha256": hashlib.sha256(CHECKER_C.encode()).hexdigest(), "returncode": p.returncode}
    for line in out.splitlines():
        if line.startswith("s "):
            res["result"] = line[2:].strip()
            if res["result"].startswith("FAILED"):
                res["result"] = "FAILED"
                res["detail"] = line[2:].strip()
        elif line.startswith("c "):
            for tok in line[2:].split():
                if "=" in tok:
                    k, v = tok.split("=", 1)
                    try:
                        res[k] = float(v) if "." in v else int(v)
                    except ValueError:
                        res[k] = v
    if p.stderr.strip():
        res["stderr"] = p.stderr.strip()[-500:]
    return res


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _add_model_args(ap):
    ap.add_argument("--H", type=int, default=3, help="minimum hits per class (default 3)")
    ap.add_argument("--solver", default="cadical153", choices=sorted(SOLVERS))
    ap.add_argument("--eo", default="pairwise", choices=EO_ENCODINGS, help="per-point exactly-one encoding")
    ap.add_argument("--amo", default="pairwise", choices=AMO_ENCODINGS, help="per-modulus at-most-one encoding")
    ap.add_argument("--sym-depth", type=int, default=0, help="reflection lex-leader depth (0 = off)")
    ap.add_argument("--min-modulus", type=int, default=2, help="RESTRICTED search if > 2")
    ap.add_argument("--exclude-moduli", type=str, default="",
                    help="comma list of moduli to exclude (CONDITIONAL result; recorded in the ledger)")
    ap.add_argument("--proof", action="store_true", help="log a DRAT proof (scratch dir)")
    ap.add_argument("--check-proof", action="store_true", help="log and check a DRAT proof for UNSAT")
    ap.add_argument("--delete-proof", action="store_true", help="delete the proof file after a VERIFIED check")
    ap.add_argument("--time-limit", type=float, default=None, help="wall-clock limit (child process is killed)")
    ap.add_argument("--check-timeout", type=float, default=None)
    ap.add_argument("--conflict-limit", type=int, default=None)
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--note", default="")
    ap.add_argument("--cand-dir", default=str(DEFAULT_CAND_DIR))
    ap.add_argument("--cubes", action="store_true",
                    help="split on the class covering point 1 (one child process per cube)")
    ap.add_argument("--jobs", type=int, default=1, help="parallel cubes (keep <= 2 on the shared box)")
    ap.add_argument("--cnc", type=int, default=0, metavar="DEPTH",
                    help="incremental cube-and-conquer with an exact-cover cube tree of this depth (e.g. 3)")


def _kwargs_from(args, n) -> dict:
    return dict(n=n, H=args.H, solver=args.solver, eo=args.eo, amo=args.amo, sym_depth=args.sym_depth,
                min_modulus=args.min_modulus,
                exclude_moduli=[int(x) for x in args.exclude_moduli.split(",") if x.strip()],
                proof=args.proof, check_proof=args.check_proof, dimacs=getattr(args, "dimacs", None),
                conflict_limit=args.conflict_limit, check_timeout=args.check_timeout,
                keep_proof=not args.delete_proof, cnc_depth=getattr(args, "cnc", 0))


def _run_and_record(args, n, printer=print) -> dict:
    kw = _kwargs_from(args, n)
    if getattr(args, "cubes", False):
        kw.pop("dimacs", None)
        res = solve_cubes(time_limit=args.time_limit, jobs=args.jobs, printer=printer, **kw)
    else:
        res = solve_with_limit(args.time_limit, **kw)
    res.setdefault("options", {"eo": args.eo, "amo": args.amo, "sym_depth": args.sym_depth,
                               "min_modulus": args.min_modulus, "exclude_moduli": kw["exclude_moduli"]})
    res.setdefault("solver", args.solver)
    extra = args.note
    if res.get("status") == "SAT" and res.get("H", 0) >= 3:
        path, ok, out = write_candidate(res, Path(args.cand_dir))
        res["candidate_path"] = str(path)
        res["subprocess_verifier"] = out
        extra = (extra + "; " if extra else "") + f"certificate {path.name} subprocess verifier: {out}"
        if not ok:
            res["status"] = "ERROR"
    rec = ledger_record(res, extra, args.time_limit, args.conflict_limit)
    if not args.no_ledger:
        append_ledger(rec, Path(args.ledger))
    pc = res.get("proof_check", {})
    st = res.get("solver_stats") or {}
    msg = (f"n={n:4d} H={args.H} {res['status']:7s} {res.get('seconds', 0):9.2f}s "
           f"solver={args.solver} eo={args.eo} amo={args.amo} sym={args.sym_depth} "
           f"vars={res.get('cnf', {}).get('vars', '?')} clauses={res.get('cnf', {}).get('clauses', '?')} "
           f"conflicts={st.get('conflicts', '?')}")
    if pc and not res.get("cubes"):
        msg += f" proof={pc.get('result')} ({pc.get('seconds')}s, {res.get('proof', {}).get('bytes')} B)"
    elif pc:
        msg += f" proof={pc.get('result')} (all cubes)"
    if res.get("certificate"):
        msg += f" cert={res['certificate']['classes']} verified={res.get('verified')}"
    if res.get("cubes"):
        msg += f" cubes={res.get('num_cubes')} jobs={args.jobs} cpu_sum={res.get('cpu_seconds_sum')}s"
    if res.get("error"):
        msg += f" error={res['error']}"
    printer(msg)
    return res


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_worker":
        return _worker_main(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("solve", help="solve one or more n")
    p.add_argument("--n", type=int, nargs="+", required=True)
    p.add_argument("--dimacs", default=None, help="also write the CNF (DIMACS) to this path")
    _add_model_args(p)

    p = sub.add_parser("sweep", help="solve a range of n")
    p.add_argument("--from", dest="lo", type=int, required=True)
    p.add_argument("--to", dest="hi", type=int, required=True)
    p.add_argument("--stop-on-sat", action="store_true")
    _add_model_args(p)

    p = sub.add_parser("compare", help="compare encodings/back ends on the same n")
    p.add_argument("--n", type=int, nargs="+", required=True)
    p.add_argument("--eo-list", nargs="+", default=["pairwise"], choices=EO_ENCODINGS)
    p.add_argument("--amo-list", nargs="+", default=["pairwise"], choices=AMO_ENCODINGS)
    p.add_argument("--solvers", nargs="+", default=["cadical153"], choices=sorted(SOLVERS))
    p.add_argument("--sym-list", nargs="+", type=int, default=[0])
    _add_model_args(p)

    p = sub.add_parser("count", help="count covers by blocking clauses (small n)")
    p.add_argument("--n", type=int, nargs="+", required=True)
    p.add_argument("--H", type=int, default=2)
    p.add_argument("--solver", default="glucose4", choices=sorted(SOLVERS))
    p.add_argument("--sym-depth", type=int, default=0)
    p.add_argument("--limit", type=int, default=None)

    p = sub.add_parser("dimacs", help="write the CNF for one n")
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--H", type=int, default=3)
    p.add_argument("--eo", default="pairwise", choices=EO_ENCODINGS)
    p.add_argument("--amo", default="pairwise", choices=AMO_ENCODINGS)
    p.add_argument("--sym-depth", type=int, default=0)
    p.add_argument("--min-modulus", type=int, default=2)
    p.add_argument("--exclude-moduli", type=str, default="")
    p.add_argument("-o", "--output", required=True)

    p = sub.add_parser("check", help="check a DRAT proof with the embedded forward checker")
    p.add_argument("--cnf", required=True)
    p.add_argument("--proof", required=True)
    p.add_argument("--mode", default="auto", choices=["auto", "binary", "text"])

    args = ap.parse_args(argv)
    if args.cmd == "solve":
        rc = 0
        for n in args.n:
            r = _run_and_record(args, n)
            if r["status"] == "ERROR":
                rc = 2
        return rc
    if args.cmd == "sweep":
        for n in range(args.lo, args.hi + 1):
            r = _run_and_record(args, n)
            if r["status"] == "ERROR":
                return 2
            if r["status"] == "SAT" and args.stop_on_sat:
                break
        return 0
    if args.cmd == "compare":
        for n in args.n:
            for solver in args.solvers:
                for eo in args.eo_list:
                    for amo in args.amo_list:
                        for sym in args.sym_list:
                            args.solver, args.eo, args.amo, args.sym_depth = solver, eo, amo, sym
                            _run_and_record(args, n)
        return 0
    if args.cmd == "count":
        for n in args.n:
            t0 = time.perf_counter()
            c, _ = count_solutions(n, args.H, args.solver, sym_depth=args.sym_depth, limit=args.limit)
            print(f"n={n} H={args.H} sym={args.sym_depth} count={c} ({time.perf_counter() - t0:.2f}s)")
        return 0
    if args.cmd == "dimacs":
        inst = build_cnf(args.n, args.H, args.eo, args.amo, args.sym_depth, args.min_modulus,
                         [int(x) for x in args.exclude_moduli.split(",") if x.strip()])
        inst.write_dimacs(args.output)
        print(f"wrote {args.output}: vars={inst.nvars} clauses={len(inst.clauses)} sha256={inst.sha256()}")
        return 0
    if args.cmd == "check":
        r = check_drat(args.cnf, args.proof, args.mode)
        print(json.dumps(r, indent=1))
        return 0 if r["result"] == "VERIFIED" else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
