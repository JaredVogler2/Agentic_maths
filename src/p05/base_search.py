#!/usr/bin/env python3
"""CP-SAT search for P05 base certificates (families P, N3, M3; see families.py).

Model for a given n and family F:
    one Boolean y_(a,m) per class (a, m) with 1 <= a <= m, m allowed in F, and
    >= 2 elements in [1, n] (i.e. a + m <= n);
    for every x in [1, n]:  ExactlyOne(y_(a,m) : x in S(a, m));
    for every modulus m:    AtMostOne(y_(a,m) : a = 1..m).
This is exactly the definition of a cover of length n with moduli in F, so SAT answers are
covers and INFEASIBLE answers (if the solver is correct) prove non-existence.

For every n the driver appends one JSON line to results/P05/ledger.jsonl (append-only) and,
for SAT, writes results/P05/base/<family>/n<NNNN>.json after the certificate has been
accepted by
    1. families.definition_check   (literal O(n * #classes) definition check, family predicate),
    2. families.fast_check          (O(n + #classes) byte-array walk),
    3. verifiers/p04_verify.py      (subprocess, --min-hits 2) and
    4. p04_verify.verify(n, classes, min_hits=2, min_modulus=FAMILY_MIN_MODULUS[family]).
A certificate that fails any check is not written; the ledger line gets status REJECTED.

INFEASIBLE lines are single-solver results (CP-SAT only) and are labelled as such.

Examples:
    python3 -m src.p05.base_search --family N3 --range 11 100 --time-limit 120 --workers 2
    python3 -m src.p05.base_search --family M3 --n 109 --hint-json SCRATCH/V_17_200.json
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import ortools
from ortools.sat.python import cp_model

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from src.p05.families import (FAMILIES, FAMILY_DESCRIPTIONS, FAMILY_MIN_MODULUS,  # type: ignore
                                  allowed, definition_check, fast_check)
else:
    from .families import (FAMILIES, FAMILY_DESCRIPTIONS, FAMILY_MIN_MODULUS, allowed,
                           definition_check, fast_check)

REPO_ROOT = Path(__file__).resolve().parents[2]
VERIFIER = REPO_ROOT / "verifiers" / "p04_verify.py"
DEFAULT_LEDGER = REPO_ROOT / "results" / "P05" / "ledger.jsonl"
DEFAULT_BASE_DIR = REPO_ROOT / "results" / "P05" / "base"
SEARCH_FAMILIES = ("P", "N3", "M3")
MIN_HITS = 2
INFEASIBLE_NOTE = ("single-solver side result: CP-SAT reported INFEASIBLE; not independently "
                   "reproduced")

Class = Tuple[int, int]


# ----------------------------------------------------------------------------
# provenance helpers
# ----------------------------------------------------------------------------
def git_commit() -> Tuple[Optional[str], Optional[bool]]:
    try:
        head = subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=30).stdout.strip() or None
        st = subprocess.run(["git", "-C", str(REPO_ROOT), "status", "--porcelain", "--", "src/p05"],
                            capture_output=True, text=True, timeout=30).stdout
        return head, bool(st.strip())
    except Exception:
        return None, None


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_p04_verifier():
    spec = importlib.util.spec_from_file_location("p04_verify", VERIFIER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


# ----------------------------------------------------------------------------
# model
# ----------------------------------------------------------------------------
def candidate_classes(n: int, family: str, min_hits: int = MIN_HITS) -> List[Class]:
    """All (a, m), 1 <= a <= m, m allowed in ``family``, with >= min_hits elements in [1, n]."""
    pred = allowed(family)
    out: List[Class] = []
    for m in range(2, n):
        if not pred(m):
            continue
        amax = min(m, n - (min_hits - 1) * m)  # a + (min_hits - 1) m <= n
        for a in range(1, amax + 1):
            out.append((a, m))
    return out


def build_model(n: int, family: str):
    """Return (model, {class: var}, uncoverable_points)."""
    cands = candidate_classes(n, family)
    model = cp_model.CpModel()
    y: Dict[Class, cp_model.IntVar] = {}
    cover: List[List] = [[] for _ in range(n + 1)]
    by_m: Dict[int, List] = {}
    for a, m in cands:
        v = model.NewBoolVar(f"y_{a}_{m}")
        y[(a, m)] = v
        by_m.setdefault(m, []).append(v)
        for x in range(a, n + 1, m):
            cover[x].append(v)
    uncoverable = [x for x in range(1, n + 1) if not cover[x]]
    for x in range(1, n + 1):
        if cover[x]:
            model.AddExactlyOne(cover[x])
        else:
            model.AddBoolOr([])  # empty clause
    for m, vs in by_m.items():
        if len(vs) > 1:
            model.AddAtMostOne(vs)
    return model, y, uncoverable


def solve(n: int, family: str, time_limit: float = 120.0, workers: int = 2, seed: int = 0,
          hint: Optional[Sequence[Sequence[int]]] = None):
    """Return (status, classes or None, seconds, info)."""
    t0 = time.time()
    model, y, uncoverable = build_model(n, family)
    info = {"num_candidates": len(y)}
    if uncoverable:
        info["uncoverable_points"] = uncoverable[:10]
        return "INFEASIBLE", None, time.time() - t0, info
    if hint is not None:
        hs = {tuple(c) for c in hint}
        for c, v in y.items():
            model.AddHint(v, 1 if c in hs else 0)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(time_limit)
    solver.parameters.num_workers = int(workers)
    solver.parameters.random_seed = int(seed)
    st = solver.Solve(model)
    secs = time.time() - t0
    info["cpsat_status"] = solver.StatusName(st)
    info["cpsat_wall_time"] = round(solver.WallTime(), 3)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        classes = sorted(((a, m) for (a, m), v in y.items() if solver.Value(v)), key=lambda c: (c[1], c[0]))
        return "SAT", [list(c) for c in classes], secs, info
    if st == cp_model.INFEASIBLE:
        return "INFEASIBLE", None, secs, info
    if st == cp_model.MODEL_INVALID:
        return "ERROR", None, secs, info
    return "UNKNOWN", None, secs, info


# ----------------------------------------------------------------------------
# verification + writing
# ----------------------------------------------------------------------------
def verify_all(n: int, family: str, classes: Sequence[Sequence[int]], cert_path: Optional[Path] = None,
               p04=None) -> Tuple[bool, List[str]]:
    """Run all four checks listed in the module docstring.  Returns (ok, reasons)."""
    reasons: List[str] = []
    ok1, r1 = definition_check(n, classes, family, MIN_HITS)
    if not ok1:
        reasons += ["definition_check: " + r for r in r1[:10]]
    ok2, r2 = fast_check(n, classes, family, MIN_HITS)
    if not ok2:
        reasons += ["fast_check: " + r for r in r2[:10]]
    p04 = p04 or _load_p04_verifier()
    ok3, r3 = p04.verify(n, [list(c) for c in classes], min_hits=MIN_HITS,
                         min_modulus=FAMILY_MIN_MODULUS[family])
    if not ok3:
        reasons += ["p04_verify.verify: " + r for r in r3[:10]]
    if cert_path is not None:
        pr = subprocess.run([sys.executable, str(VERIFIER), str(cert_path), "--min-hits", str(MIN_HITS)],
                            capture_output=True, text=True, timeout=600)
        if pr.returncode != 0 or not pr.stdout.startswith("ACCEPT"):
            reasons.append("p04_verify.py subprocess: " + (pr.stdout + pr.stderr).strip()[:500])
    return (not reasons), reasons


def cert_path_for(base_dir: Path, family: str, n: int) -> Path:
    return Path(base_dir) / family / f"n{n:04d}.json"


def write_certificate(base_dir: Path, family: str, n: int, classes, note: str) -> Tuple[bool, List[str], Path]:
    """Verify and atomically write the certificate.  Returns (ok, reasons, path)."""
    final = cert_path_for(base_dir, family, n)
    final.parent.mkdir(parents=True, exist_ok=True)
    cert = {"n": n, "family": family, "classes": [list(c) for c in classes], "min_hits": MIN_HITS,
            "note": note}
    fd, tmp = tempfile.mkstemp(prefix=f".n{n:04d}.", suffix=".json.tmp", dir=str(final.parent))
    with os.fdopen(fd, "w") as fh:
        fh.write(json.dumps(cert) + "\n")
    ok, reasons = verify_all(n, family, cert["classes"], Path(tmp))
    if not ok:
        os.unlink(tmp)
        return False, reasons, final
    os.replace(tmp, final)
    return True, [], final


def append_ledger(ledger: Path, row: dict) -> None:
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with open(ledger, "a") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def load_hints(paths: Sequence[str]) -> Dict[int, List[List[int]]]:
    """Hint files: {"n": [status, [[a, m], ...]]} (scratch format) or {"n": [[a, m], ...]}."""
    hints: Dict[int, List[List[int]]] = {}
    for p in paths:
        with open(p) as fh:
            d = json.load(fh)
        for k, v in d.items():
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str):
                if v[0] != "SAT" or not v[1]:
                    continue
                v = v[1]
            hints.setdefault(int(k), [list(c) for c in v])
    return hints


# ----------------------------------------------------------------------------
# driver
# ----------------------------------------------------------------------------
def run(family: str, ns: Sequence[int], time_limit: float, workers: int, seed: int,
        ledger: Path, base_dir: Path, hints: Dict[int, List[List[int]]], hint_sources: Sequence[str],
        skip_existing: bool, command: str, quiet: bool = False) -> List[dict]:
    head, dirty = git_commit()
    code_sha = file_sha256(Path(__file__))
    p04 = _load_p04_verifier()
    rows = []
    for n in ns:
        cp = cert_path_for(base_dir, family, n)
        if skip_existing and cp.exists():
            with open(cp) as fh:
                c = json.load(fh)
            ok, _ = verify_all(n, family, c["classes"], None, p04)
            if ok:
                if not quiet:
                    print(f"{family} n={n} SKIP (existing certificate verifies)", flush=True)
                continue
        hint = None
        hint_used = None
        if n in hints:
            h = hints[n]
            if definition_check(n, h, family, MIN_HITS)[0]:
                hint, hint_used = h, ",".join(hint_sources)
        status, classes, secs, info = solve(n, family, time_limit, workers, seed, hint)
        row = {
            "problem": "P05", "n": n, "family": family, "status": status, "seconds": round(secs, 3),
            "solver": "ortools-cpsat", "solver_version": ortools.__version__, "workers": workers,
            "time_limit": time_limit, "random_seed": seed, "min_hits": MIN_HITS,
            "git_commit": head, "src_p05_dirty": dirty, "code_sha256": code_sha,
            "utc": utc_now(), "command": command, "hint": hint_used,
        }
        row.update(info)
        if status == "SAT":
            note = (f"CP-SAT {ortools.__version__} ({workers} workers, seed {seed}"
                    + (", solution hint from seed file" if hint_used else "")
                    + f"); family {family}: {FAMILY_DESCRIPTIONS[family]}; accepted by "
                    "families.definition_check, families.fast_check, verifiers/p04_verify.py "
                    f"--min-hits 2 (subprocess) and p04_verify.verify(min_modulus="
                    f"{FAMILY_MIN_MODULUS[family]}); written by src/p05/base_search.py at {row['utc']}")
            ok, reasons, path = write_certificate(base_dir, family, n, classes, note)
            if ok:
                row["num_classes"] = len(classes)
                row["cert"] = str(path.relative_to(REPO_ROOT)) if str(path).startswith(str(REPO_ROOT)) else str(path)
                row["cert_sha256"] = file_sha256(path)
                row["verified_by"] = ["families.definition_check", "families.fast_check",
                                      "verifiers/p04_verify.py (subprocess)", "p04_verify.verify"]
            else:
                row["status"] = "REJECTED"
                row["reasons"] = reasons[:20]
        elif status == "INFEASIBLE":
            row["note"] = INFEASIBLE_NOTE + (" (a point has no candidate class)" if info.get("uncoverable_points") else "")
        elif status == "UNKNOWN":
            row["note"] = f"time limit {time_limit}s reached without an answer"
        append_ledger(ledger, row)
        rows.append(row)
        if not quiet:
            extra = f" classes={len(classes)}" if row["status"] == "SAT" else ""
            print(f"{family} n={n} {row['status']} {secs:.2f}s{extra}", flush=True)
    return rows


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", required=True, choices=SEARCH_FAMILIES)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--range", nargs=2, type=int, metavar=("LO", "HI"), help="inclusive range of n")
    g.add_argument("--n", type=int, nargs="+", help="explicit list of n")
    ap.add_argument("--time-limit", type=float, default=120.0, help="seconds per n (default 120)")
    ap.add_argument("--workers", type=int, default=2, help="CP-SAT workers (default 2)")
    ap.add_argument("--seed", type=int, default=0, help="CP-SAT random_seed (default 0)")
    ap.add_argument("--hint-json", action="append", default=[],
                    help="optional solution-hint file(s): {\"n\": [status, [[a,m],...]]}")
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    ap.add_argument("--base-dir", default=str(DEFAULT_BASE_DIR))
    ap.add_argument("--skip-existing", action="store_true",
                    help="skip n whose certificate file already exists and verifies")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    ns = list(range(args.range[0], args.range[1] + 1)) if args.range else args.n
    hints = load_hints(args.hint_json)
    command = shlex.join(["python3", "-m", "src.p05.base_search"] + argv)
    rows = run(args.family, ns, args.time_limit, args.workers, args.seed, Path(args.ledger),
               Path(args.base_dir), hints, args.hint_json, args.skip_existing, command, args.quiet)
    bad = [r for r in rows if r["status"] in ("REJECTED", "ERROR")]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
