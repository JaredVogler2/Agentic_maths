#!/usr/bin/env python3
"""DRAT certification of the P05 non-existence side results (supplementary; not a Main Theorem dependency).

    (a) M3(n) = ∅ for n = 3..97 and n = 108   (every modulus divisible by 3)
    (b) N3(a) = ∅ for a = 2..33, 35, 40      (no modulus divisible by 3; a = 34, 36..39 are SAT controls)

Subcommands:
  sanity   encoder checks: brute force vs CNF model sets for small n, positive controls (known SAT lengths decode to
           covers accepted by two literal checkers), mutation controls (dropping a constraint family makes an UNSAT
           instance SAT).  Writes a JSON report.
  certify  for every instance: write the CNF, run CaDiCaL with a binary DRAT proof, check the proof with drat-trim
           (backward mode), append one CSV row per instance to the manifest.  SAT instances are decoded and checked.
  check-archived  re-check the small proofs committed in results/P05/drat/proofs/ against results/P05/drat/manifest.csv.

Environment: CADICAL, DRAT_TRIM (paths to binaries).  See run.sh for the one-command reproduction.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import lzma
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import p05_cnf as E  # noqa: E402
from src.p05.families import definition_check  # noqa: E402

CADICAL = os.environ.get("CADICAL", "cadical")
DRAT_TRIM = os.environ.get("DRAT_TRIM", "drat-trim")
COLS = ["family", "n", "expected", "nvars", "nclauses", "cnf_bytes", "cnf_sha256", "status", "solver",
        "solver_version", "solve_s", "proof_format", "proof_bytes", "proof_sha256", "proof_xz_bytes", "drat_trim",
        "drat_trim_version", "check_s", "note", "utc"]
M3_UNSAT = list(range(3, 98)) + [108]
N3_UNSAT = list(range(2, 34)) + [35, 40]
N3_SAT = [34, 36, 37, 38, 39]
M3_SAT = list(range(98, 108))
# A123298 (number of IRDCS of length L), as quoted in research/P05_M3_THEOREM.md §6.3
A123298 = {11: 2, 17: 4, 18: 6, 19: 18, 20: 14, 21: 26, 22: 84, 23: 88, 24: 46}


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tool_version(cmd):
    try:
        return subprocess.run([cmd, "--version"], capture_output=True, text=True).stdout.strip().splitlines()[0]
    except Exception:
        return "unknown"


def git_rev(path):
    try:
        return subprocess.run(["git", "-C", os.path.dirname(os.path.realpath(path)), "rev-parse", "--short=12",
                               "HEAD"], capture_output=True, text=True).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def run_cadical(cnf_path, proof_path=None, extra=()):
    cmd = [CADICAL, "-q", *extra, cnf_path] + ([proof_path] if proof_path else [])
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t
    status = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "ERROR(rc=%d)" % p.returncode)
    model = set()
    if status == "SAT":
        for line in p.stdout.splitlines():
            if line.startswith("v "):
                model.update(int(t) for t in line[2:].split() if int(t) > 0)
    return status, dt, model


def decode(n, family, model, cl):
    return sorted(cl[v - 1] for v in model if v <= len(cl))


def check_cover(n, family, cover):
    ok1 = E.literal_check(n, cover, family)
    ok2, _ = definition_check(n, [list(c) for c in cover], family)
    return ok1 and ok2


def enumerate_models(n, family, workdir, limit=100000):
    """All models of the CNF, by a solve-and-block loop (all variables are class variables)."""
    cl, clauses = E.encode(n, family)
    clauses = [list(c) for c in clauses]
    models = []
    path = os.path.join(workdir, "enum_%s_%d.cnf" % (family, n))
    while len(models) < limit:
        with open(path, "wb") as f:
            f.write(E.dimacs(len(cl), clauses))
        status, _, model = run_cadical(path)
        if status != "SAT":
            assert status == "UNSAT", status
            break
        cover = frozenset(cl[v - 1] for v in model if v <= len(cl))
        models.append(cover)
        clauses.append([-(cl.index(c) + 1) for c in cover])
    os.remove(path)
    return models


def sanity(args):
    os.makedirs(args.workdir, exist_ok=True)
    rep = {"utc_start": utc(), "cadical": tool_version(CADICAL), "brute_force": [], "controls": [], "mutations": [],
           "a4_cnf_sha256_match": None, "ok": True}

    def fail(msg):
        rep["ok"] = False
        print("SANITY FAILURE:", msg, flush=True)

    # 0. reconstruction of audit A4's CNF
    cl, cls = E.encode(108, "M3")
    h = E.sha256(E.dimacs(len(cl), cls))
    rep["a4_cnf_sha256_match"] = (h == "8837513649522c739d5e6d14e5632e64b220de1cf0b1c57c59aa6fd40fbe4a98")
    rep["m3_108"] = {"nvars": len(cl), "nclauses": len(cls), "sha256": h}
    if not rep["a4_cnf_sha256_match"]:
        fail("M3 n=108 CNF differs from A4's")
    # 1. brute force vs CNF model sets
    for fam, nmax in (("ANY", args.bf_any), ("M3", args.bf_fam), ("N3", args.bf_fam)):
        for n in range(1, nmax + 1):
            t = time.time()
            bf = E.brute_force(n, fam)
            cl, cls = E.encode(n, fam)
            idx = {c: i + 1 for i, c in enumerate(cl)}
            for cov in bf:
                if not E.literal_check(n, sorted(cov), fam):
                    fail("brute force produced a non-cover %s %d" % (fam, n))
                assign = {i + 1: (c in cov) for i, c in enumerate(cl)}
                if any(c not in idx for c in cov) or not E.satisfies(assign, cls):
                    fail("brute-force cover violates CNF %s %d" % (fam, n))
            models = enumerate_models(n, fam, args.workdir)
            same = set(models) == set(bf) and len(models) == len(set(models))
            if not same:
                fail("model set != brute-force set for %s %d (%d vs %d)" % (fam, n, len(models), len(bf)))
            if fam == "ANY" and n in A123298 and len(bf) != A123298[n]:
                fail("brute-force count %d != A123298(%d) = %d" % (len(bf), n, A123298[n]))
            if fam == "ANY" and n not in A123298 and n <= 24 and bf:
                fail("unexpected IRDCS at n=%d" % n)
            rep["brute_force"].append({"family": fam, "n": n, "brute_force": len(bf), "cnf_models": len(models),
                                       "equal": same, "s": round(time.time() - t, 2)})
        print("brute force vs CNF done for", fam, "n <=", nmax, flush=True)
    # 2. positive controls: known SAT lengths
    for fam, ns in (("M3", M3_SAT + [109, 110]), ("N3", N3_SAT + [41, 42])):
        for n in ns:
            cl, cls = E.encode(n, fam)
            path = os.path.join(args.workdir, "ctl.cnf")
            with open(path, "wb") as f:
                f.write(E.dimacs(len(cl), cls))
            status, dt, model = run_cadical(path)
            ok = status == "SAT" and check_cover(n, fam, decode(n, fam, model, cl))
            rep["controls"].append({"family": fam, "n": n, "status": status, "cover_ok": ok, "s": round(dt, 2)})
            if not ok:
                fail("positive control %s %d: %s" % (fam, n, status))
    print("positive controls done", flush=True)
    # 3. mutations: drop one constraint family from UNSAT instances -> must become SAT, and the decoded model must
    #    violate exactly the dropped property (a genuine cover would contradict the UNSAT claim)
    for fam, n in (("M3", 50), ("M3", 97), ("M3", 108), ("N3", 20), ("N3", 35), ("N3", 40)):
        for drop in ("distinct", "exactly"):
            cl, cls = E.encode(n, fam, drop=drop)
            path = os.path.join(args.workdir, "mut.cnf")
            with open(path, "wb") as f:
                f.write(E.dimacs(len(cl), cls))
            status, dt, model = run_cadical(path)
            cover = decode(n, fam, model, cl) if status == "SAT" else []
            genuine = bool(cover) and check_cover(n, fam, cover)
            ok = status == "SAT" and not genuine
            rep["mutations"].append({"family": fam, "n": n, "dropped": drop, "status": status,
                                     "model_is_genuine_cover": genuine, "ok": ok, "s": round(dt, 2)})
            if not ok:
                fail("mutation %s %d drop=%s: %s genuine=%s" % (fam, n, drop, status, genuine))
        # relaxing the family (to ANY) must give SAT at lengths where IRDCS exist
        if n >= 17:
            cl, cls = E.encode(n, "ANY")
            path = os.path.join(args.workdir, "mut.cnf")
            with open(path, "wb") as f:
                f.write(E.dimacs(len(cl), cls))
            status, dt, model = run_cadical(path)
            ok = status == "SAT" and check_cover(n, "ANY", decode(n, "ANY", model, cl))
            rep["mutations"].append({"family": fam, "n": n, "dropped": "family->ANY", "status": status, "ok": ok,
                                     "s": round(dt, 2)})
            if not ok:
                fail("family relaxation %s %d" % (fam, n))
    print("mutations done", flush=True)
    rep["utc_end"] = utc()
    with open(args.out, "w") as f:
        json.dump(rep, f, indent=1)
        f.write("\n")
    print("sanity ok" if rep["ok"] else "SANITY FAILED", flush=True)
    return 0 if rep["ok"] else 1


def certify_one(fam, n, expected, args, meta):
    cl, cls = E.encode(n, fam)
    data = E.dimacs(len(cl), cls)
    tag = "%s_n%03d" % (fam, n)
    cnf = os.path.join(args.proofdir, tag + ".cnf")
    proof = os.path.join(args.proofdir, tag + ".drat")
    with open(cnf, "wb") as f:
        f.write(data)
    row = {"family": fam, "n": n, "expected": expected, "nvars": len(cl), "nclauses": len(cls),
           "cnf_bytes": len(data), "cnf_sha256": E.sha256(data), "solver": "CaDiCaL",
           "solver_version": meta["cadical"], "proof_format": "", "proof_bytes": "", "proof_sha256": "",
           "proof_xz_bytes": "", "drat_trim": "", "drat_trim_version": meta["drat_trim"], "check_s": "", "note": ""}
    if expected == "SAT":
        status, dt, model = run_cadical(cnf)
        row.update(status=status, solve_s=round(dt, 2))
        cover = decode(n, fam, model, cl)
        row["note"] = "control: decoded cover passes two literal checkers" if (
            status == "SAT" and check_cover(n, fam, cover)) else "CONTROL FAILED"
    else:
        status, dt, model = run_cadical(cnf, proof, extra=("--unsat",))
        row.update(status=status, solve_s=round(dt, 2))
        if status == "UNSAT":
            h = hashlib.sha256()
            with open(proof, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            row.update(proof_format="DRAT (binary)", proof_bytes=os.path.getsize(proof), proof_sha256=h.hexdigest())
            t = time.time()
            p = subprocess.run([DRAT_TRIM, cnf, proof, "-t", str(args.check_timeout)], capture_output=True,
                               text=True)
            row["check_s"] = round(time.time() - t, 2)
            lines = [l for l in p.stdout.splitlines() if l.startswith("s ")]
            row["drat_trim"] = lines[-1][2:] if lines else "NO_RESULT(rc=%d)" % p.returncode
            if "trivial UNSAT" in p.stdout:
                row["note"] = "trivial: CNF contains the empty clause (some point has no admissible class)"
            if row["proof_bytes"] <= args.keep_bytes:
                with open(proof, "rb") as f:
                    xz = lzma.compress(f.read(), preset=9)
                row["proof_xz_bytes"] = len(xz)
                if args.keep_dir and len(xz) <= args.keep_xz_bytes:
                    os.makedirs(args.keep_dir, exist_ok=True)
                    with open(os.path.join(args.keep_dir, tag + ".drat.xz"), "wb") as f:
                        f.write(xz)
            if not args.keep_proofs:
                os.remove(proof)
        elif status == "SAT":
            cover = decode(n, fam, model, cl)
            row["note"] = "UNEXPECTED SAT; cover %s literal-check=%s" % (cover, check_cover(n, fam, cover))
            print("!!! UNEXPECTED SAT", fam, n, cover, flush=True)
    os.remove(cnf)
    row["utc"] = utc()
    print(fam, n, row["status"], row["solve_s"], row["drat_trim"], row["check_s"], row["proof_bytes"], flush=True)
    return row


def certify(args):
    os.makedirs(args.proofdir, exist_ok=True)
    meta = {"cadical": tool_version(CADICAL) + " (git %s)" % git_rev(CADICAL),
            "drat_trim": "drat-trim git %s" % git_rev(DRAT_TRIM)}
    jobs = []
    if "M3" in args.families:
        jobs += [("M3", n, "UNSAT") for n in M3_UNSAT]
    if "N3" in args.families:
        jobs += [("N3", n, "UNSAT") for n in N3_UNSAT] + [("N3", n, "SAT") for n in N3_SAT]
    if args.only:
        want = set(args.only.split(","))
        jobs = [j for j in jobs if "%s:%d" % (j[0], j[1]) in want]
    jobs.sort(key=lambda j: (j[1] != 108, -j[1]))  # expensive first
    done = set()
    if os.path.exists(args.manifest):
        with open(args.manifest) as f:
            done = {(r["family"], int(r["n"])) for r in csv.DictReader(f)}
    else:
        with open(args.manifest, "w", newline="") as f:
            csv.DictWriter(f, COLS).writeheader()
    jobs = [j for j in jobs if (j[0], j[1]) not in done]
    deadline = time.time() + args.budget_s

    def work(job):
        if time.time() > deadline:
            return None
        row = certify_one(*job, args, meta)
        with open(args.manifest, "a", newline="") as f:
            csv.DictWriter(f, COLS).writerow(row)
        return row

    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        rows = [r for r in ex.map(work, jobs) if r]
    skipped = len(jobs) - len(rows)
    print("certified rows this run:", len(rows), "skipped (budget):", skipped, flush=True)
    return 0


def check_archived(args):
    """Re-check the archived (xz-compressed) proofs: regenerate each CNF, compare its sha256 with the manifest,
    decompress the proof, compare its sha256 with the manifest, and run drat-trim."""
    import glob
    import tempfile
    man = {(r["family"], int(r["n"])): r for r in csv.DictReader(open(args.manifest))}
    files = sorted(glob.glob(os.path.join(args.proof_dir, "*.drat.xz")))
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        for path in files:
            fam, n = os.path.basename(path).split(".")[0].split("_n")
            n = int(n)
            r = man[(fam, n)]
            cl, cls = E.encode(n, fam)
            data = E.dimacs(len(cl), cls)
            proof = lzma.decompress(open(path, "rb").read())
            cnf, prf = os.path.join(td, "x.cnf"), os.path.join(td, "x.drat")
            open(cnf, "wb").write(data)
            open(prf, "wb").write(proof)
            p = subprocess.run([DRAT_TRIM, cnf, prf], capture_output=True, text=True)
            ok = (E.sha256(data) == r["cnf_sha256"] and E.sha256(proof) == r["proof_sha256"]
                  and "s VERIFIED" in p.stdout)
            bad += not ok
            print(fam, n, "OK" if ok else "FAILED", flush=True)
    print("%d archived proofs, %d failed" % (len(files), bad))
    return 1 if bad or not files else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sanity")
    s.add_argument("--workdir", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--bf-any", type=int, default=24)
    s.add_argument("--bf-fam", type=int, default=30)
    c = sub.add_parser("certify")
    c.add_argument("--families", default="M3,N3")
    c.add_argument("--only", default="", help="comma list like M3:108,N3:40")
    c.add_argument("--proofdir", required=True)
    c.add_argument("--manifest", required=True)
    c.add_argument("--jobs", type=int, default=2)
    c.add_argument("--budget-s", type=float, default=3 * 3600)
    c.add_argument("--check-timeout", type=int, default=40000)
    c.add_argument("--keep-proofs", action="store_true")
    c.add_argument("--keep-dir", default="")
    c.add_argument("--keep-bytes", type=int, default=64 << 20, help="xz-compress proofs up to this raw size")
    c.add_argument("--keep-xz-bytes", type=int, default=1 << 20, help="archive compressed proofs up to this size")
    k = sub.add_parser("check-archived")
    k.add_argument("--manifest", default=os.path.join(ROOT, "results/P05/drat/manifest.csv"))
    k.add_argument("--proof-dir", default=os.path.join(ROOT, "results/P05/drat/proofs"))
    args = ap.parse_args()
    return {"sanity": sanity, "certify": certify, "check-archived": check_archived}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
