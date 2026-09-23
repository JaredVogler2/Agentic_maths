#!/usr/bin/env python3
"""Production CP-SAT model and sweep driver for P04.

P04 (frozen statement, research/P04_SOURCE_DOSSIER.md): find n and congruences
x == a_i (mod m_i) with pairwise distinct moduli m_i >= 2 such that every x in
[1, n] satisfies exactly one congruence and every congruence is satisfied by
>= H integers of [1, n] (H = 3 for P04, H = 2 for ordinary IRDCS).

Model: one Boolean y_c per candidate class c = (a, m) (see candidates.py);
    for every x in [1, n]:  exactly one selected class contains x;
    for every modulus m:    at most one selected class has modulus m.
Optional constraints (all documented and justified in src/p04/README.md):
    --symmetry              reflection lex-leader (x -> n + 1 - x);
    --exclude-small-lanes   forbid moduli 2 and 3 (H >= 3; CONDITIONAL on all
                            relevant smaller n being infeasible);
    --redundant ...         implied constraints (hits, count, prefix, suffix, used, starts);
    --split-jobs J          cube-and-conquer on the modulus of the class containing 1.
Benchmarks (README): the plain model with CP-SAT defaults is the fastest variant
measured; recommended sweep: --threads 1 [--exclude-small-lanes] --resume.

Every SAT answer is written to results/P04/candidates/ and checked with
verifiers/p04_verify.py in a subprocess before it is reported as SAT.  Every run
that says something about a specific n is appended to results/P04/ledger.jsonl.

Examples:
    python3 -m src.p04.cpsat_solver --n 60 --min-hits 3 --threads 1
    python3 -m src.p04.cpsat_solver --range 81 100 --step 2 --min-hits 3 --threads 1 --exclude-small-lanes --resume
    python3 -m src.p04.cpsat_solver --range 3 22 --min-hits 2 --enumerate
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from ortools.sat.python import cp_model
from google.protobuf import text_format

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from src.p04.candidates import Candidate, cover_index, generate_candidates, moduli_groups  # type: ignore
else:
    from .candidates import Candidate, cover_index, generate_candidates, moduli_groups

REPO_ROOT = Path(__file__).resolve().parents[2]
VERIFIER = REPO_ROOT / "verifiers" / "p04_verify.py"
DEFAULT_LEDGER = REPO_ROOT / "results" / "P04" / "ledger.jsonl"
DEFAULT_CAND_DIR = REPO_ROOT / "results" / "P04" / "candidates"
SOLVER_NAME = "cpsat_v1"

REDUNDANT_KINDS = ("hits", "count", "prefix", "suffix", "used", "starts")


# ----------------------------------------------------------------------------
# options
# ----------------------------------------------------------------------------
@dataclass
class ModelOptions:
    min_hits: int = 3
    min_modulus: int = 2
    max_modulus: Optional[int] = None
    symmetry: bool = False            # reflection lex-leader, see README
    symmetry_depth: int = 1           # number of positions in the lex comparison
    exclude_small_lanes: bool = False  # forbid prime moduli p <= H (i.e. 2, 3 for H = 3); CONDITIONAL
    cover_encoding: str = "exactly_one"   # "exactly_one" | "linear"
    modulus_encoding: str = "at_most_one"  # "at_most_one" | "linear"
    redundant: Tuple[str, ...] = ()
    first_modulus: Optional[int] = None    # cube: the class containing 1 has this modulus
    strategy: str = "auto"                 # "auto" | "start_order"

    def to_params(self) -> dict:
        d = asdict(self)
        d["redundant"] = list(self.redundant)
        return d


@dataclass
class SolverOptions:
    threads: int = 1
    time_limit: Optional[float] = None
    seed: int = 0
    cpsat_params: Dict[str, str] = field(default_factory=dict)  # extra "name: value" CP-SAT params
    log: bool = False


def small_lane_moduli(min_hits: int) -> List[int]:
    """Prime moduli p <= H.  If such a modulus is used in an H-cover (H >= p), every other
    modulus is a multiple of p and the cover splits into p lanes (see README)."""
    return [p for p in range(2, min_hits + 1) if all(p % q for q in range(2, p))]


def small_lane_prerequisites(n: int, min_hits: int) -> List[int]:
    """Lane lengths that must be H-infeasible for --exclude-small-lanes to be sound at n.

    Lane r (r = 1..p) of [1, n] under modulus p is {r, r + p, ...}, of length
    ceil((n - r + 1) / p).  We (conservatively) require every lane length to be
    infeasible for every small-lane prime p."""
    need: Set[int] = set()
    for p in small_lane_moduli(min_hits):
        if 1 + (min_hits - 1) * p > n:
            continue  # modulus p cannot carry min_hits points in [1, n]: nothing to exclude
        for r in range(1, p + 1):
            L = -(-(n - r + 1) // p)
            if L >= 1:
                need.add(L)
    return sorted(need)


# ----------------------------------------------------------------------------
# model
# ----------------------------------------------------------------------------
@dataclass
class BuiltModel:
    n: int
    model: cp_model.CpModel
    y: List[cp_model.IntVar]
    cands: List[Candidate]
    info: dict


def build_model(n: int, mo: ModelOptions) -> BuiltModel:
    if mo.exclude_small_lanes and mo.min_hits < 3:
        raise ValueError("--exclude-small-lanes is only implemented/justified for min_hits >= 3")
    forbidden = small_lane_moduli(mo.min_hits) if mo.exclude_small_lanes else None
    cands = generate_candidates(n, mo.min_hits, mo.min_modulus, mo.max_modulus,
                                forbidden_moduli=forbidden)
    model = cp_model.CpModel()
    y = [model.NewBoolVar(f"y_{c.a}_{c.m}") for c in cands]
    cover = cover_index(n, cands)
    info = {"num_candidates": len(cands)}

    trivially_infeasible = any(not cover[x] for x in range(1, n + 1))
    info["uncoverable_points"] = [x for x in range(1, n + 1) if not cover[x]][:10]

    # exact cover rows
    for x in range(1, n + 1):
        lits = [y[i] for i in cover[x]]
        if not lits:
            model.AddBoolOr([])  # empty clause: infeasible
            continue
        if mo.cover_encoding == "exactly_one":
            model.AddExactlyOne(lits)
        elif mo.cover_encoding == "linear":
            model.Add(sum(lits) == 1)
        else:
            raise ValueError(f"unknown cover_encoding {mo.cover_encoding}")

    # distinct moduli
    groups = moduli_groups(cands)
    for m, idx in sorted(groups.items()):
        if len(idx) < 2:
            continue
        lits = [y[i] for i in idx]
        if mo.modulus_encoding == "at_most_one":
            model.AddAtMostOne(lits)
        elif mo.modulus_encoding == "linear":
            model.Add(sum(lits) <= 1)
        else:
            raise ValueError(f"unknown modulus_encoding {mo.modulus_encoding}")

    # implied (redundant) constraints -- each is a consequence of the rows above
    for kind in mo.redundant:
        if kind not in REDUNDANT_KINDS:
            raise ValueError(f"unknown redundant constraint {kind!r}; choose from {REDUNDANT_KINDS}")
    if "hits" in mo.redundant and cands:
        model.Add(sum(c.hits * y[i] for i, c in enumerate(cands)) == n)
    if "count" in mo.redundant and cands:
        model.Add(sum(y) <= n // mo.min_hits)
    if "prefix" in mo.redundant:
        for k in range(1, n):
            terms = [(sum(1 for e in c.elems if e <= k), y[i]) for i, c in enumerate(cands) if c.a <= k]
            if terms:
                model.Add(sum(w * v for w, v in terms) == k)
    if "suffix" in mo.redundant:
        for k in range(1, n):  # last k points: (n-k, n]
            lo = n - k
            terms = [(sum(1 for e in c.elems if e > lo), y[i]) for i, c in enumerate(cands) if c.end > lo]
            if terms:
                model.Add(sum(w * v for w, v in terms) == k)

    if "used" in mo.redundant:
        # u_m <-> (modulus m is used): ExactlyOne(~u_m, y_(1,m), ..., y_(m,m)); functionally determined aux
        for m, idx in sorted(groups.items()):
            u = model.NewBoolVar(f"used_{m}")
            model.AddExactlyOne([u.Not()] + [y[i] for i in idx])
    if "starts" in mo.redundant:
        # s_x <-> (x is the least element of its class): ExactlyOne(~s_x, y_(x,m) for all m)
        by_start: Dict[int, List[int]] = {}
        for i, c in enumerate(cands):
            by_start.setdefault(c.a, []).append(i)
        for x, idx in sorted(by_start.items()):
            sx = model.NewBoolVar(f"start_{x}")
            model.AddExactlyOne([sx.Not()] + [y[i] for i in idx])

    # cube: modulus of the class containing 1
    if mo.first_modulus is not None:
        for i in cover[1]:
            if cands[i].m != mo.first_modulus:
                model.Add(y[i] == 0)
        if not any(cands[i].m == mo.first_modulus for i in cover[1]):
            model.AddBoolOr([])

    # reflection symmetry breaking: (mod(1..d)) <=_lex (mod(n..n-d+1))
    if mo.symmetry and n >= 2 and not trivially_infeasible:
        depth = max(1, min(mo.symmetry_depth, n // 2))
        prev_eq = None
        for i in range(1, depth + 1):
            u = sum(cands[j].m * y[j] for j in cover[i])
            v = sum(cands[j].m * y[j] for j in cover[n + 1 - i])
            if prev_eq is None:
                model.Add(u <= v)
            else:
                model.Add(u <= v).OnlyEnforceIf(prev_eq)
            if i == depth:
                break
            lt = model.NewBoolVar(f"lex_lt_{i}")
            model.Add(u < v).OnlyEnforceIf(lt)
            model.Add(u >= v).OnlyEnforceIf(lt.Not())
            eq = model.NewBoolVar(f"lex_eq_{i}")
            # eq <-> prev_eq & ~lt
            if prev_eq is None:
                model.AddBoolAnd([lt.Not()]).OnlyEnforceIf(eq)
                model.AddBoolOr([lt, eq])
            else:
                model.AddBoolAnd([prev_eq, lt.Not()]).OnlyEnforceIf(eq)
                model.AddBoolOr([prev_eq.Not(), lt, eq])
            prev_eq = eq

    if mo.strategy == "start_order":
        order = sorted(range(len(cands)), key=lambda i: (cands[i].a, cands[i].m))
        model.AddDecisionStrategy([y[i] for i in order], cp_model.CHOOSE_FIRST, cp_model.SELECT_MAX_VALUE)
    elif mo.strategy != "auto":
        raise ValueError(f"unknown strategy {mo.strategy}")

    return BuiltModel(n, model, y, cands, info)


def _merge_param(p, key: str, value: str) -> None:
    """Merge one 'key: value' CP-SAT parameter (text format); string values may be given unquoted."""
    texts = [f"{key}: {value}"]
    if not (value.startswith('"') or value.startswith("'")):
        texts.append(f'{key}: "{value}"')
    last = None
    for t in texts:
        try:
            if hasattr(p, "merge_text_format"):      # OR-Tools >= 9.12 pybind parameters
                ok = p.merge_text_format(t)
                if ok is False:
                    raise ValueError(f"cannot parse CP-SAT parameter {t!r}")
            else:                                     # protobuf message
                text_format.Merge(t, p)
            return
        except Exception as exc:  # try the quoted form next
            last = exc
    raise ValueError(f"bad CP-SAT parameter {key}={value}: {last}")


def configure_solver(so: SolverOptions, mo: ModelOptions, enumerate_all: bool = False) -> cp_model.CpSolver:
    solver = cp_model.CpSolver()
    p = solver.parameters
    p.num_workers = max(1, int(so.threads))
    p.random_seed = int(so.seed)
    if so.time_limit is not None:
        p.max_time_in_seconds = float(so.time_limit)
    p.log_search_progress = bool(so.log)
    if mo.strategy == "start_order":
        p.search_branching = cp_model.FIXED_SEARCH if p.num_workers == 1 else p.search_branching
    for k, v in so.cpsat_params.items():
        _merge_param(p, k, v)
    if enumerate_all:
        # Complete enumeration: single worker, no solution-removing presolve, no symmetry breaking.
        p.enumerate_all_solutions = True
        p.keep_all_feasible_solutions_in_presolve = True
        p.num_workers = 1
        p.symmetry_level = 0
    return solver


# ----------------------------------------------------------------------------
# certificates, verification, ledger
# ----------------------------------------------------------------------------
def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except Exception:
        return "unknown"


def _utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_certificate(n: int, classes: Sequence[Tuple[int, int]], min_hits: int, note: str,
                      cand_dir: Path = DEFAULT_CAND_DIR) -> Path:
    cand_dir = Path(cand_dir)
    cand_dir.mkdir(parents=True, exist_ok=True)
    cls = sorted([int(a), int(m)] for a, m in classes)
    body = {"n": int(n), "classes": [[a, m] for a, m in sorted(cls, key=lambda t: (t[1], t[0]))],
            "min_hits": int(min_hits), "note": note}
    blob = json.dumps(body, sort_keys=True).encode()
    digest = hashlib.sha256(blob).hexdigest()[:12]
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = cand_dir / f"cpsat_H{min_hits}_n{n}_{stamp}_{digest}.json"
    with open(path, "w") as fh:
        json.dump(body, fh, indent=1)
        fh.write("\n")
    return path


def verify_certificate_subprocess(path: Path, min_hits: int) -> Tuple[bool, str]:
    """Run verifiers/p04_verify.py on a certificate file.  Returns (accepted, output)."""
    proc = subprocess.run([sys.executable, str(VERIFIER), str(path), "--min-hits", str(min_hits)],
                          capture_output=True, text=True, timeout=600)
    out = (proc.stdout + proc.stderr).strip()
    return proc.returncode == 0 and out.startswith("ACCEPT"), out


_VERIFIER_MOD = None


def verifier_module():
    """Import verifiers/p04_verify.py (definition-only verifier) as a module, for bulk checks."""
    global _VERIFIER_MOD
    if _VERIFIER_MOD is None:
        spec = importlib.util.spec_from_file_location("p04_verify", VERIFIER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        _VERIFIER_MOD = mod
    return _VERIFIER_MOD


def append_ledger(record: dict, ledger: Optional[Path]) -> None:
    if ledger is None:
        return
    ledger = Path(ledger)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    keys = ("n", "min_hits", "solver", "status", "seconds", "threads", "params", "note")
    line = json.dumps({k: record.get(k) for k in keys}, sort_keys=False) + "\n"
    import fcntl
    with open(ledger, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            fh.write(line)
            fh.flush()
            os.fsync(fh.fileno())
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


# ----------------------------------------------------------------------------
# solving
# ----------------------------------------------------------------------------
STATUS_MAP = {
    cp_model.OPTIMAL: "SAT",
    cp_model.FEASIBLE: "SAT",
    cp_model.INFEASIBLE: "UNSAT",
    cp_model.UNKNOWN: "UNKNOWN",
    cp_model.MODEL_INVALID: "ERROR",
}


def _run_params(mo: ModelOptions, so: SolverOptions, extra: Optional[dict] = None) -> dict:
    params = {"model": mo.to_params(), "time_limit": so.time_limit, "seed": so.seed,
              "cpsat_params": dict(so.cpsat_params), "ortools": _ortools_version(),
              "git_commit": git_commit(), "timestamp": _utc(), "host_cpus": os.cpu_count()}
    if extra:
        params.update(extra)
    return params


def _ortools_version() -> str:
    try:
        import ortools
        return ortools.__version__
    except Exception:
        return "unknown"


def _check_prereq(n: int, mo: ModelOptions, known_unsat: Optional[Set[int]]) -> List[int]:
    if not mo.exclude_small_lanes:
        return []
    prereq = small_lane_prerequisites(n, mo.min_hits)
    missing = [L for L in prereq if not (known_unsat and L in known_unsat)]
    if missing:
        raise RuntimeError(
            f"--exclude-small-lanes at n={n} needs H={mo.min_hits} infeasibility of lane lengths "
            f"{prereq}; not established: {missing}.  Sweep upward from small n, or pass "
            f"--assume-unsat-upto K (recorded in the ledger as an assumption).")
    return prereq


def _solve_core(n: int, mo: ModelOptions, so: SolverOptions) -> dict:
    """Build + solve one model.  No side effects (safe to run in a worker process)."""
    t0 = time.perf_counter()
    bm = build_model(n, mo)
    build_s = time.perf_counter() - t0
    solver = configure_solver(so, mo)
    code = solver.Solve(bm.model)
    wall = time.perf_counter() - t0
    status = STATUS_MAP.get(code, "ERROR")
    classes = None
    if status == "SAT":
        classes = [(c.a, c.m) for c, v in zip(bm.cands, bm.y) if solver.Value(v)]
    return {"status": status, "cpsat_status": solver.StatusName(code), "seconds": round(wall, 3),
            "classes": classes, "threads": solver.parameters.num_workers, "first_modulus": mo.first_modulus,
            "stats": {"build_seconds": round(build_s, 3), "wall_time": round(solver.WallTime(), 3),
                      "branches": solver.NumBranches(), "conflicts": solver.NumConflicts(),
                      "deterministic_time": round(solver.ResponseProto().deterministic_time, 3),
                      "num_candidates": bm.info["num_candidates"]}}


def _certify(n: int, classes, mo: ModelOptions, cand_dir: Path, solver_name: str) -> Tuple[bool, str, str]:
    """Write the certificate and check it with the verifier subprocess.  Returns (ok, path, output)."""
    cert = write_certificate(n, classes, mo.min_hits,
                             note=f"{solver_name} n={n} H={mo.min_hits} opts={json.dumps(mo.to_params())}",
                             cand_dir=cand_dir)
    ok, out = verify_certificate_subprocess(cert, mo.min_hits)
    return ok, str(cert), out


def _conditions_note(mo: ModelOptions, prereq: List[int]) -> str:
    cond = []
    if mo.symmetry:
        cond.append(f"reflection lex-leader depth {mo.symmetry_depth} (sound, see README)")
    if mo.exclude_small_lanes:
        cond.append(f"moduli {small_lane_moduli(mo.min_hits)} excluded; CONDITIONAL on H={mo.min_hits} "
                    f"infeasibility of lane lengths {prereq}")
    return "CP-SAT INFEASIBLE" + (" with " + "; ".join(cond) if cond else "")


def _restricted_note(mo: ModelOptions) -> List[str]:
    if not is_restricted(mo):
        return []
    return [f"RESTRICTED search: moduli in [{mo.min_modulus}, {mo.max_modulus or 'max'}] only "
            f"(an UNSAT here is NOT a refutation of n)"]


def _rel(path: str) -> str:
    p = Path(path)
    try:
        return str(p.relative_to(REPO_ROOT))
    except ValueError:
        return str(p)


def solve_n(n: int, mo: ModelOptions, so: SolverOptions, ledger: Optional[Path] = DEFAULT_LEDGER,
            cand_dir: Path = DEFAULT_CAND_DIR, known_unsat: Optional[Set[int]] = None,
            assumption_note: str = "") -> dict:
    """Decide whether an H-cover of length n exists (restricted by the model options).

    Returns a dict with keys n, status (SAT/UNSAT/UNKNOWN/ERROR), seconds, classes,
    certificate, verifier_output, stats.  Appends one ledger line.
    """
    prereq = _check_prereq(n, mo, known_unsat)
    core = _solve_core(n, mo, so)
    res = {"n": n, "min_hits": mo.min_hits, "status": core["status"], "seconds": core["seconds"],
           "cpsat_status": core["cpsat_status"], "classes": core["classes"], "certificate": None,
           "verifier_output": None, "stats": core["stats"]}
    notes = _restricted_note(mo)
    if core["status"] == "SAT":
        ok, cert, out = _certify(n, core["classes"], mo, cand_dir, SOLVER_NAME)
        res["certificate"], res["verifier_output"] = cert, out
        if ok:
            notes.append(f"certificate {_rel(cert)} ACCEPTED by verifiers/p04_verify.py")
        else:
            res["status"] = "ERROR"
            notes.append(f"SOLVER BUG: certificate {cert} REJECTED by verifier: {out[:300]}")
    if mo.first_modulus is not None and res["status"] == "UNSAT":
        # a single cube proves nothing about n on its own -> record conservatively
        res["status"] = "UNKNOWN"
        notes.append(f"PARTIAL: cube first_modulus={mo.first_modulus} is INFEASIBLE (other cubes not covered by this line)")
    if res["status"] == "UNSAT":
        notes.append(_conditions_note(mo, prereq))
    if res["status"] == "UNKNOWN" and mo.first_modulus is None:
        notes.append(f"CP-SAT {core['cpsat_status']} (time limit {so.time_limit})")
    if assumption_note:
        notes.append(assumption_note)
    st = core["stats"]
    notes.append(f"branches={st['branches']} conflicts={st['conflicts']} cands={st['num_candidates']}")
    res["note"] = "; ".join(notes)
    extra = {"stats": st}
    if mo.exclude_small_lanes:
        extra["small_lane_prerequisites"] = prereq
    if res["certificate"]:
        extra["certificate"] = _rel(res["certificate"])
    append_ledger({"n": n, "min_hits": mo.min_hits,
                   "solver": SOLVER_NAME + ("_restricted" if is_restricted(mo) else ""), "status": res["status"],
                   "seconds": res["seconds"], "threads": core["threads"],
                   "params": _run_params(mo, so, extra), "note": res["note"]}, ledger)
    return res


def first_modulus_cubes(n: int, mo: ModelOptions) -> List[int]:
    """Moduli available to the class containing 1 (the cube split of solve_n_split)."""
    forbidden = small_lane_moduli(mo.min_hits) if mo.exclude_small_lanes else None
    cands = generate_candidates(n, mo.min_hits, mo.min_modulus, mo.max_modulus, forbidden_moduli=forbidden)
    return sorted({c.m for c in cands if c.a == 1})


def solve_n_split(n: int, mo: ModelOptions, so: SolverOptions, jobs: int = 1,
                  ledger: Optional[Path] = DEFAULT_LEDGER, cand_dir: Path = DEFAULT_CAND_DIR,
                  known_unsat: Optional[Set[int]] = None, assumption_note: str = "",
                  printer=None) -> dict:
    """Cube-and-conquer on the modulus M of the class containing 1.

    The cubes M in first_modulus_cubes(n) partition the solution space (the class
    containing 1 is (1, M) for exactly one M), so n is UNSAT iff every cube is
    INFEASIBLE.  Cubes run in `jobs` worker processes (each with so.threads workers).
    One aggregated ledger line (solver cpsat_v1_split) with per-cube statistics.
    """
    if mo.first_modulus is not None:
        raise ValueError("solve_n_split: do not combine with first_modulus")
    prereq = _check_prereq(n, mo, known_unsat)
    cubes = first_modulus_cubes(n, mo)
    t0 = time.perf_counter()
    per_cube: List[dict] = []
    sat_core = None
    if cubes:
        todo = [(n, replace(mo, first_modulus=M), so) for M in cubes]
        if jobs <= 1:
            for args in todo:
                c = _solve_core(*args)
                per_cube.append(c)
                if printer:
                    printer(f"  cube M={c['first_modulus']}: {c['status']} {c['seconds']}s")
                if c["status"] in ("SAT", "ERROR"):
                    sat_core = c if c["status"] == "SAT" else sat_core
                    break
        else:
            import concurrent.futures as cf
            import multiprocessing as mp
            with cf.ProcessPoolExecutor(max_workers=jobs, mp_context=mp.get_context("spawn")) as ex:
                futs = {ex.submit(_solve_core, *args): args[1].first_modulus for args in todo}
                for fut in cf.as_completed(futs):
                    c = fut.result()
                    per_cube.append(c)
                    if printer:
                        printer(f"  cube M={c['first_modulus']}: {c['status']} {c['seconds']}s")
                    if c["status"] == "SAT":
                        sat_core = c
                        for f in futs:
                            f.cancel()
                        break
    wall = round(time.perf_counter() - t0, 3)
    statuses = [c["status"] for c in per_cube]
    notes = _restricted_note(mo)
    res = {"n": n, "min_hits": mo.min_hits, "seconds": wall, "classes": None, "certificate": None,
           "verifier_output": None}
    if sat_core is not None:
        ok, cert, out = _certify(n, sat_core["classes"], mo, cand_dir, SOLVER_NAME + "_split")
        res.update(status="SAT" if ok else "ERROR", classes=sat_core["classes"], certificate=cert,
                   verifier_output=out)
        notes.append(f"cube M={sat_core['first_modulus']} SAT; certificate {_rel(cert)} "
                     + ("ACCEPTED by verifiers/p04_verify.py" if ok else f"REJECTED (SOLVER BUG): {out[:300]}"))
    elif "ERROR" in statuses:
        res["status"] = "ERROR"
        notes.append("a cube returned MODEL_INVALID/ERROR")
    elif len(per_cube) == len(cubes) and all(st == "UNSAT" for st in statuses):
        res["status"] = "UNSAT"
        notes.append(_conditions_note(mo, prereq) + f"; all {len(cubes)} first-modulus cubes INFEASIBLE")
    else:
        res["status"] = "UNKNOWN"
        open_cubes = sorted(c["first_modulus"] for c in per_cube if c["status"] != "UNSAT")
        notes.append(f"cubes not refuted: {open_cubes} (time limit {so.time_limit} per cube)")
    if assumption_note:
        notes.append(assumption_note)
    tot_conf = sum(c["stats"]["conflicts"] for c in per_cube)
    cube_secs = round(sum(c["seconds"] for c in per_cube), 3)
    notes.append(f"cubes={len(cubes)} jobs={jobs} sum_cube_seconds={cube_secs} conflicts={tot_conf}")
    res["note"] = "; ".join(notes)
    res["stats"] = {"cubes": len(cubes), "sum_cube_seconds": cube_secs, "conflicts": tot_conf,
                    "branches": sum(c["stats"]["branches"] for c in per_cube),
                    "num_candidates": per_cube[0]["stats"]["num_candidates"] if per_cube else 0}
    extra = {"stats": res["stats"], "split": "first_modulus", "jobs": jobs,
             "per_cube": [[c["first_modulus"], c["status"], c["seconds"], c["stats"]["conflicts"]]
                          for c in sorted(per_cube, key=lambda c: c["first_modulus"])]}
    if mo.exclude_small_lanes:
        extra["small_lane_prerequisites"] = prereq
    if res["certificate"]:
        extra["certificate"] = _rel(res["certificate"])
    append_ledger({"n": n, "min_hits": mo.min_hits,
                   "solver": SOLVER_NAME + "_split" + ("_restricted" if is_restricted(mo) else ""),
                   "status": res["status"],
                   "seconds": wall, "threads": max(1, jobs) * max(1, so.threads),
                   "params": _run_params(mo, so, extra), "note": res["note"]}, ledger)
    return res


class _Collector(cp_model.CpSolverSolutionCallback):
    def __init__(self, y, cands, limit=None):
        super().__init__()
        self._y = y
        self._cands = cands
        self.solutions: List[List[Tuple[int, int]]] = []
        self._limit = limit

    def on_solution_callback(self):
        self.solutions.append(sorted(((c.a, c.m) for c, v in zip(self._cands, self._y) if self.Value(v)),
                                     key=lambda t: (t[1], t[0])))
        if self._limit is not None and len(self.solutions) >= self._limit:
            self.StopSearch()


def enumerate_n(n: int, mo: ModelOptions, so: SolverOptions, ledger: Optional[Path] = DEFAULT_LEDGER,
                cand_dir: Path = DEFAULT_CAND_DIR, out_path: Optional[Path] = None,
                max_solutions: Optional[int] = None) -> dict:
    """Enumerate ALL covers of length n (no symmetry breaking, no lane exclusion, no cubes).

    Every solution is checked with the definition-only verifier (imported from
    verifiers/p04_verify.py).  For H >= 3 every solution is additionally written as a
    certificate and checked by the verifier in a subprocess.
    """
    if mo.symmetry or mo.exclude_small_lanes or mo.first_modulus is not None:
        raise ValueError("--enumerate must not be combined with --symmetry, --exclude-small-lanes or cubes")
    t0 = time.perf_counter()
    bm = build_model(n, mo)
    solver = configure_solver(so, mo, enumerate_all=True)
    col = _Collector(bm.y, bm.cands, max_solutions)
    code = solver.Solve(bm.model, col)
    wall = time.perf_counter() - t0
    complete = code in (cp_model.OPTIMAL, cp_model.INFEASIBLE) and (
        max_solutions is None or len(col.solutions) < max_solutions)
    ver = verifier_module()
    bad = []
    uniq = {tuple(s) for s in col.solutions}
    for s in col.solutions:
        ok, reasons = ver.verify(n, [list(p) for p in s], mo.min_hits)
        if not ok:
            bad.append((s, reasons[:3]))
    certs = []
    if mo.min_hits >= 3:
        for s in col.solutions:
            ok, cert, out = _certify(n, s, mo, cand_dir, SOLVER_NAME + "_enumerate")
            certs.append((_rel(cert), ok))
            if not ok:
                bad.append((s, [out[:200]]))
    count = len(col.solutions)
    if bad or len(uniq) != count:
        status = "ERROR"
    elif count > 0:
        status = "SAT"
    elif complete:
        status = "UNSAT"
    else:
        status = "UNKNOWN"
    note = (f"enumerate: {count} solutions ({'complete' if complete else 'INCOMPLETE'}; "
            f"cpsat={solver.StatusName(code)}); all verified by p04_verify.verify"
            if not bad else f"enumerate: {len(bad)} solutions REJECTED by verifier (solver bug)")
    if len(uniq) != count:
        note += f"; DUPLICATE solutions reported ({count} vs {len(uniq)} unique)"
    if is_restricted(mo):
        note += f"; RESTRICTED: moduli in [{mo.min_modulus}, {mo.max_modulus or 'max'}] only"
    if out_path is not None:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w") as fh:
            json.dump({"n": n, "min_hits": mo.min_hits, "count": count, "complete": complete,
                       "solutions": col.solutions}, fh)
        note += f"; solutions written to {out_path}"
    res = {"n": n, "min_hits": mo.min_hits, "status": status, "count": count, "complete": complete,
           "seconds": round(wall, 3), "solutions": col.solutions, "certificates": certs, "note": note,
           "cpsat_status": solver.StatusName(code)}
    append_ledger({"n": n, "min_hits": mo.min_hits,
                   "solver": SOLVER_NAME + "_enumerate" + ("_restricted" if is_restricted(mo) else ""),
                   "status": status, "seconds": res["seconds"], "threads": 1,
                   "params": _run_params(mo, so, {"count": count, "complete": complete,
                                                  "certificates": certs or None}),
                   "note": note}, ledger)
    return res


def ledger_unsat_set(ledger: Optional[Path], min_hits: int) -> Set[int]:
    """n values recorded UNSAT for the WHOLE (unrestricted, non-cube) problem by this solver
    family (cpsat_v1, cpsat_v1_split, complete cpsat_v1_enumerate) in the ledger."""
    out: Set[int] = set()
    if ledger is None or not Path(ledger).exists():
        return out
    ok_solvers = {SOLVER_NAME, SOLVER_NAME + "_split", SOLVER_NAME + "_enumerate"}
    with open(ledger) as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(rec, dict):
                continue
            solver = str(rec.get("solver", ""))
            params = rec.get("params") or {}
            model = params.get("model") or {}
            if solver not in ok_solvers or rec.get("status") != "UNSAT" or rec.get("min_hits") != min_hits:
                continue
            # review D1: conditional lines (built on an --assume-unsat-upto ASSUMPTION) are not established results
            if any(tag in str(rec.get("note", "")) for tag in ("PARTIAL", "RESTRICTED", "ASSUMPTION")):
                continue
            if model.get("first_modulus") is not None or model.get("max_modulus") is not None \
                    or model.get("min_modulus", 2) > 2:
                continue
            if solver.endswith("_enumerate") and params.get("complete") is not True:
                continue
            try:
                out.add(int(rec["n"]))
            except (KeyError, TypeError, ValueError):
                continue
    return out


def is_restricted(mo: ModelOptions) -> bool:
    """True if the model searches only part of the P04 space (then UNSAT is not a refutation of n)."""
    return mo.min_modulus > 2 or mo.max_modulus is not None


def sweep(lo: int, hi: int, mo: ModelOptions, so: SolverOptions, ledger: Optional[Path] = DEFAULT_LEDGER,
          cand_dir: Path = DEFAULT_CAND_DIR, assume_unsat_upto: int = 0, stop_on_sat: bool = True,
          printer=print, split_jobs: int = 0, resume: bool = False, step: int = 1) -> List[dict]:
    """Upward sweep lo..hi.

    Tracks which n were proven UNSAT (for --exclude-small-lanes prerequisites).  With
    resume=True, n already recorded UNSAT in the ledger by this solver family (full,
    unrestricted, non-cube runs) are skipped and count as known UNSAT.  split_jobs > 0
    solves each n by first-modulus cubes in that many processes (solve_n_split).
    """
    known_unsat: Set[int] = set(range(1, assume_unsat_upto + 1))
    notes0 = []
    if assume_unsat_upto and mo.exclude_small_lanes:
        notes0.append(f"ASSUMPTION: no H={mo.min_hits} cover for n<={assume_unsat_upto} (--assume-unsat-upto)")
    from_ledger: Set[int] = set()
    if resume and not is_restricted(mo):
        from_ledger = ledger_unsat_set(ledger, mo.min_hits)
        known_unsat |= from_ledger
    results = []
    for n in range(lo, hi + 1, max(1, step)):
        if n in from_ledger:
            printer(f"n={n:4d} H={mo.min_hits} skipped (UNSAT already in ledger)")
            continue
        mo_n, notes = mo, list(notes0)
        if mo.exclude_small_lanes:
            need = small_lane_prerequisites(n, mo.min_hits)
            missing = [L for L in need if L not in known_unsat]
            if missing:
                # never exclude without the prerequisites: fall back to the unconditional model
                mo_n = replace(mo, exclude_small_lanes=False)
                notes.append(f"exclude-small-lanes DROPPED at this n (prerequisites {missing} not established)")
            elif any(L in from_ledger for L in need):
                notes.append(f"lane prerequisites {sorted(L for L in need if L in from_ledger)} taken from "
                             f"earlier {SOLVER_NAME} UNSAT ledger lines (--resume)")
        if split_jobs:
            r = solve_n_split(n, mo_n, so, jobs=split_jobs, ledger=ledger, cand_dir=cand_dir,
                              known_unsat=known_unsat, assumption_note="; ".join(notes))
        else:
            r = solve_n(n, mo_n, so, ledger=ledger, cand_dir=cand_dir, known_unsat=known_unsat,
                        assumption_note="; ".join(notes))
        results.append(r)
        printer(format_result(r))
        if r["status"] == "UNSAT" and not is_restricted(mo_n):
            known_unsat.add(n)
        if r["status"] == "SAT" and stop_on_sat:
            break
        if r["status"] == "ERROR":
            break
    return results


def format_result(r: dict) -> str:
    s = f"n={r['n']:4d} H={r['min_hits']} {r['status']:7s} {r['seconds']:9.2f}s"
    st = r.get("stats") or {}
    if st:
        s += f"  branches={st.get('branches')} conflicts={st.get('conflicts')} cands={st.get('num_candidates')}"
        if "cubes" in st:
            s += f" cubes={st['cubes']} sum_cube_seconds={st['sum_cube_seconds']}"
    if r.get("classes"):
        s += f"  classes={r['classes']}"
    if r.get("certificate"):
        s += f"  cert={r['certificate']} [{r['verifier_output']}]"
    return s


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="P04 CP-SAT solver / sweep driver",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--n", type=int, help="single interval length")
    g.add_argument("--range", nargs=2, type=int, metavar=("LO", "HI"), help="upward sweep LO..HI inclusive")
    ap.add_argument("--min-hits", type=int, default=3, help="H (default 3 = P04)")
    ap.add_argument("--min-modulus", type=int, default=2)
    ap.add_argument("--max-modulus", type=int, default=None)
    ap.add_argument("--threads", type=int, default=1,
                    help="CP-SAT workers per n (default 1: with 2 workers CP-SAT still runs a single full "
                         "search plus LNS helpers that cannot help on infeasible n; see README)")
    ap.add_argument("--time-limit", type=float, default=None, help="seconds per n (default: none)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--enumerate", action="store_true", help="enumerate/count ALL solutions (1 worker)")
    ap.add_argument("--max-solutions", type=int, default=None, help="with --enumerate: stop after this many")
    ap.add_argument("--solutions-out", type=str, default=None, help="with --enumerate: write solutions JSON here")
    ap.add_argument("--symmetry", action="store_true", help="reflection lex-leader symmetry breaking")
    ap.add_argument("--symmetry-depth", type=int, default=1, help="lex depth for --symmetry (default 1)")
    ap.add_argument("--exclude-small-lanes", action="store_true",
                    help="forbid moduli 2,3 (H>=3). CONDITIONAL: sound only if the lane lengths "
                         "ceil/floor(n/2), ceil/floor(n/3) are known H-infeasible (checked; see README)")
    ap.add_argument("--assume-unsat-upto", type=int, default=0,
                    help="treat all n'<=K as known H-infeasible for --exclude-small-lanes (recorded in ledger)")
    ap.add_argument("--redundant", nargs="*", default=[], choices=REDUNDANT_KINDS,
                    help="implied constraints to add")
    ap.add_argument("--cover-encoding", choices=("exactly_one", "linear"), default="exactly_one")
    ap.add_argument("--modulus-encoding", choices=("at_most_one", "linear"), default="at_most_one")
    ap.add_argument("--strategy", choices=("auto", "start_order"), default="auto")
    ap.add_argument("--first-modulus", type=int, default=None,
                    help="cube: fix the modulus of the class containing 1 (UNSAT recorded as partial/UNKNOWN)")
    ap.add_argument("--param", action="append", default=[], metavar="NAME=VALUE",
                    help="extra CP-SAT parameter, e.g. --param linearization_level=2 (repeatable)")
    ap.add_argument("--split-jobs", type=int, default=0,
                    help="solve each n by first-modulus cubes in J processes (each with --threads workers); 0 = off")
    ap.add_argument("--resume", action="store_true",
                    help="skip n already UNSAT in the ledger (cpsat_v1 family, unrestricted) and use them as "
                         "known UNSAT for --exclude-small-lanes prerequisites")
    ap.add_argument("--step", type=int, default=1,
                    help="sweep LO, LO+STEP, ... (e.g. two processes with --step 2 on odd/even n)")
    ap.add_argument("--no-stop-on-sat", action="store_true", help="continue a sweep after a SAT n")
    ap.add_argument("--ledger", type=str, default=str(DEFAULT_LEDGER), help="ledger path ('none' to disable)")
    ap.add_argument("--cand-dir", type=str, default=str(DEFAULT_CAND_DIR))
    ap.add_argument("--log", action="store_true", help="CP-SAT search log")
    ap.add_argument("--json", action="store_true", help="print one JSON result per n")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    cp_params = {}
    for kv in args.param:
        if "=" not in kv:
            raise SystemExit(f"--param expects NAME=VALUE, got {kv!r}")
        k, v = kv.split("=", 1)
        cp_params[k.strip()] = v.strip()
    mo = ModelOptions(min_hits=args.min_hits, min_modulus=args.min_modulus, max_modulus=args.max_modulus,
                      symmetry=args.symmetry, symmetry_depth=args.symmetry_depth,
                      exclude_small_lanes=args.exclude_small_lanes, cover_encoding=args.cover_encoding,
                      modulus_encoding=args.modulus_encoding, redundant=tuple(args.redundant),
                      first_modulus=args.first_modulus, strategy=args.strategy)
    so = SolverOptions(threads=args.threads, time_limit=args.time_limit, seed=args.seed,
                       cpsat_params=cp_params, log=args.log)
    ledger = None if args.ledger.lower() == "none" else Path(args.ledger)
    cand_dir = Path(args.cand_dir)
    lo, hi = (args.n, args.n) if args.n is not None else tuple(args.range)
    any_sat = False
    if args.enumerate:
        for n in range(lo, hi + 1):
            r = enumerate_n(n, mo, so, ledger=ledger, cand_dir=cand_dir,
                            out_path=Path(args.solutions_out.format(n=n)) if args.solutions_out else None,
                            max_solutions=args.max_solutions)
            if args.json:
                print(json.dumps({k: r[k] for k in ("n", "min_hits", "status", "count", "complete", "seconds")}))
            else:
                print(f"n={n:4d} H={mo.min_hits} {r['status']:7s} count={r['count']} "
                      f"{'complete' if r['complete'] else 'INCOMPLETE'} {r['seconds']:.2f}s")
            any_sat |= r["status"] == "SAT"
        return 0
    printer = (lambda r: None) if args.json else print
    if args.split_jobs and args.first_modulus is not None:
        raise SystemExit("--split-jobs and --first-modulus are mutually exclusive")
    if args.n is not None:
        known = set(range(1, args.assume_unsat_upto + 1))
        notes = []
        if args.assume_unsat_upto and mo.exclude_small_lanes:
            notes.append(f"ASSUMPTION: no H={mo.min_hits} cover for n<={args.assume_unsat_upto} (--assume-unsat-upto)")
        if args.resume and mo.exclude_small_lanes:
            led = ledger_unsat_set(ledger, mo.min_hits)
            used = [L for L in small_lane_prerequisites(args.n, mo.min_hits) if L in led and L not in known]
            known |= led
            if used:
                notes.append(f"lane prerequisites {used} taken from earlier {SOLVER_NAME} UNSAT ledger lines (--resume)")
        if args.split_jobs:
            results = [solve_n_split(args.n, mo, so, jobs=args.split_jobs, ledger=ledger, cand_dir=cand_dir,
                                     known_unsat=known, assumption_note="; ".join(notes),
                                     printer=None if args.json else print)]
        else:
            results = [solve_n(args.n, mo, so, ledger=ledger, cand_dir=cand_dir, known_unsat=known,
                               assumption_note="; ".join(notes))]
        printer(format_result(results[0]))
    else:
        results = sweep(lo, hi, mo, so, ledger=ledger, cand_dir=cand_dir,
                        assume_unsat_upto=args.assume_unsat_upto, stop_on_sat=not args.no_stop_on_sat,
                        printer=printer, split_jobs=args.split_jobs, resume=args.resume, step=args.step)
    if args.json:
        for r in results:
            print(json.dumps({k: r.get(k) for k in ("n", "min_hits", "status", "seconds", "classes",
                                                     "certificate", "note")}))
    return 2 if any(r["status"] == "ERROR" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
