#!/usr/bin/env python3
"""T2-N01 (session 3): DRAT-certified E1 sweep -- no odd IRDCS of length n contains a class of modulus q.

For every length n and every residue r of the forced class (r, q) up to the reversal x -> n + 1 - x (same residue
order as t2n01_e1_sweep.py), build the CNF with one of two encoders:
  --encoder multi : t2n01_multi.build(n, ["odd"], seed=0, force=[(r, q)])  -- EXACTLY the CNF of the E1 sweep of
                    session 2 (seed-0 permutation, classes meeting the forced class pruned, sequential-counter AMO);
  --encoder indep : t2n01_e1_indep_cnf.encode(n, r, q)  -- independent encoder (no pruning, unit clause for the forced
                    class, pairwise AMO, no auxiliary variables);
then run cadical 1.7.3 (--unsat) writing a binary DRAT proof, and check the proof with drat-trim (backward mode).
With --lrat, drat-trim also emits an LRAT proof (-L) of the core lemmas, which is checked again with lrat-check
(the LRAT checker shipped with drat-trim).  Trivial instances (the forced class has < 2 points, or some point has
no usable class) are re-derived by an independent direct argument (function trivial_reason) instead of a solver.

Output: one TSV row per instance (appended to --tsv), one ledger line per instance, CPU seconds to the budget file.
Proofs are written to --proofdir (scratch; NOT in the repository); size and sha256 of every CNF and proof are
recorded.  A SAT answer would be an odd IRDCS containing (r, q): it is decoded, checked with t2n01_check.check and
written to certs/odd_smallmod/.

    python3 t2n01_e1_certify.py --q 3 --lengths 4-112,114,117 --encoder multi --proofdir SCRATCH/e1 --tsv e1_mod3_drat.tsv
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402
import t2n01_e1_indep_cnf as indep  # noqa: E402
from t2n01_multi import build, LEDGER, budget_add  # noqa: E402

SCRATCH = os.environ.get("T2N01_SCRATCH",
                         "/tmp/claude-0/-home-user-Agentic-maths/47c967c1-85b1-5b9c-9c0d-c04b1d770cc1/scratchpad")
DRAT_TRIM = os.environ.get("DRAT_TRIM", os.path.join(SCRATCH, "drat-trim", "drat-trim"))
LRAT_CHECK = os.environ.get("LRAT_CHECK", os.path.join(SCRATCH, "drat-trim", "lrat-check"))
COLS = ["n", "r", "q", "encoder", "nvars", "nclauses", "cnf_bytes", "cnf_sha256", "status", "solve_s", "proof_bytes",
        "proof_sha256", "drat_trim", "drat_s", "lrat_bytes", "lrat_check", "lrat_s", "note", "utc"]


def parse_lengths(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def residues(n, q):
    """residues r of (r, q) up to reversal, in the order of t2n01_e1_sweep.py"""
    done, out = set(), []
    for r in range(1, q + 1):
        rr = ((n + 1 - r) - 1) % q + 1
        if rr in done:
            continue
        done.add(r)
        out.append(r)
    return out


def trivial_reason(n, r, q):
    """Independent direct argument (no solver): returns a reason string if NO odd IRDCS of length n contains (r, q)
    for an elementary reason, else None.  (1) (r, q) has < 2 points in [1, n];  (2) some point x outside (r, q) lies
    in no odd class (a, m), m != q, with >= 2 points that avoids the points of (r, q)."""
    fp = set(range(r, n + 1, q))
    if len(fp) < 2:
        return f"forced class ({r},{q}) has {len(fp)} point(s) in [1,{n}]"
    for x in range(1, n + 1):
        if x in fp:
            continue
        ok = False
        for m in range(3, n, 2):
            if m == q:
                continue
            a = x % m or m
            pts = set(range(a, n + 1, m))
            if len(pts) >= 2 and not (pts & fp):
                ok = True
                break
        if not ok:
            return f"point {x} lies in no usable odd class (all meet ({r},{q}) or have < 2 points)"
    return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_cnf(path, nvars, clauses):
    with open(path, "w") as f:
        f.write(f"p cnf {nvars} {len(clauses)}\n")
        f.write("".join(" ".join(map(str, c)) + " 0\n" for c in clauses))


def make_cnf(n, r, q, encoder, path):
    """returns (nvars, nclauses, varmap {(a,m): v}) or (None, reason, None)"""
    if encoder == "multi":
        enc, var, err = build(n, ["odd"], 0, force=[(r, q)])
        if enc is None:
            return None, err, None
        write_cnf(path, enc.nv, enc.clauses)
        return enc.nv, len(enc.clauses), var
    clauses, var = indep.encode(n, r, q)
    if clauses is None:
        return None, var, None
    if any(len(c) == 0 for c in clauses):
        x = next(i for i, c in enumerate(clauses) if len(c) == 0)
        return None, "empty clause (a point with no odd candidate class at all)", None
    write_cnf(path, len(var), clauses)
    return len(var), len(clauses), var


def run(cmd, timeout):
    t0 = time.time()
    try:
        pr = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return pr.returncode, pr.stdout + pr.stderr, time.time() - t0
    except subprocess.TimeoutExpired:
        return -1, "", time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--q", type=int, default=3)
    ap.add_argument("--lengths", required=True, help="e.g. 4-112,114,117")
    ap.add_argument("--encoder", choices=["multi", "indep"], default="multi")
    ap.add_argument("--proofdir", default=os.path.join(SCRATCH, "e1proofs"))
    ap.add_argument("--tsv", default=os.path.join(HERE, "e1_certificates.tsv"))
    ap.add_argument("--solve-timeout", type=float, default=600)
    ap.add_argument("--check-timeout", type=float, default=3000)
    ap.add_argument("--lrat", action="store_true", help="also emit LRAT with drat-trim -L and check it with lrat-check")
    ap.add_argument("--keep", action="store_true", help="keep CNF and DRAT files in --proofdir (default: delete)")
    ap.add_argument("--cadical-opts", default="--unsat")
    args = ap.parse_args(argv)
    q = args.q
    os.makedirs(args.proofdir, exist_ok=True)
    new = not os.path.exists(args.tsv)
    tsv = open(args.tsv, "a")
    if new:
        tsv.write("\t".join(COLS) + "\n")
    for n in parse_lengths(args.lengths):
        for r in residues(n, q):
            row = {k: "" for k in COLS}
            row.update({"n": n, "r": r, "q": q, "encoder": args.encoder})
            stem = os.path.join(args.proofdir, f"{args.encoder}_q{q}_n{n:04d}_r{r}")
            cnf, proof, lrat = stem + ".cnf", stem + ".drat", stem + ".lrat"
            nv, nc, var = make_cnf(n, r, q, args.encoder, cnf)
            if nv is None:
                why = trivial_reason(n, r, q)
                row.update({"status": "TRIVIAL" if why else "TRIVIAL_UNCONFIRMED",
                            "note": f"encoder: {nc}; independent: {why}"})
            else:
                row.update({"nvars": nv, "nclauses": nc, "cnf_bytes": os.path.getsize(cnf), "cnf_sha256": sha256(cnf)})
                rc, out, dt = run(["cadical", "-q"] + args.cadical_opts.split() + [cnf, proof], args.solve_timeout)
                row["solve_s"] = round(dt, 2)
                budget_add(f"E1 certify q={q} n={n} r={r} {args.encoder} solve", dt)
                if rc == 20:
                    row["status"] = "UNSAT"
                    row.update({"proof_bytes": os.path.getsize(proof), "proof_sha256": sha256(proof)})
                    cmd = [DRAT_TRIM, cnf, proof, "-t", str(int(args.check_timeout)), "-w"]
                    if args.lrat:
                        cmd += ["-L", lrat]
                    rc2, out2, dt2 = run(cmd, args.check_timeout + 60)
                    budget_add(f"E1 certify q={q} n={n} r={r} {args.encoder} drat-trim", dt2)
                    row["drat_s"] = round(dt2, 2)
                    if rc2 == 0 and re.search(r"^s VERIFIED", out2, re.M):
                        row["drat_trim"] = "VERIFIED"
                    elif re.search(r"^s NOT VERIFIED", out2, re.M):
                        row["drat_trim"] = "NOT_VERIFIED"
                    else:
                        row["drat_trim"] = f"NO_ANSWER(rc={rc2})"
                    if args.lrat and row["drat_trim"] == "VERIFIED":
                        row["lrat_bytes"] = os.path.getsize(lrat)
                        rc3, out3, dt3 = run([LRAT_CHECK, cnf, lrat], args.check_timeout + 60)
                        budget_add(f"E1 certify q={q} n={n} r={r} {args.encoder} lrat-check", dt3)
                        row["lrat_s"] = round(dt3, 2)
                        # lrat-check prints "c VERIFIED" (exit 0) only if the empty clause is derived without error
                        if rc3 == 0 and re.search(r"^c VERIFIED", out3, re.M):
                            row["lrat_check"] = "VERIFIED"
                        else:
                            row["lrat_check"] = f"FAILED(rc={rc3})"
                elif rc == 10:
                    row["status"] = "SAT"
                    lits = set()
                    for line in out.splitlines():
                        if line.startswith("v "):
                            lits.update(int(t) for t in line[2:].split() if int(t) > 0)
                    classes = sorted([list(k) for k, v in var.items() if v in lits], key=lambda c: (c[1], c[0]))
                    ok, msg = check(n, classes, ["odd"])
                    row["note"] = f"model decoded; checker: {msg}"
                    if ok:
                        p = os.path.join(HERE, "certs", "odd_smallmod", f"n{n:04d}_m{q}_r{r}.json")
                        os.makedirs(os.path.dirname(p), exist_ok=True)
                        json.dump({"n": n, "classes": classes, "family": ["odd"], "forced": [r, q],
                                   "found_by": "t2n01_e1_certify.py"}, open(p, "w"))
                else:
                    row["status"] = f"UNKNOWN(rc={rc})"
                for p in ((lrat,) if args.keep else (cnf, proof, lrat)):   # LRAT files are always deleted (large)
                    if os.path.exists(p):
                        os.remove(p)
            row["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            tsv.write("\t".join(str(row[k]) for k in COLS) + "\n")
            tsv.flush()
            with open(LEDGER, "a") as f:
                f.write(json.dumps({**row, "method": "E1 DRAT certification (t2n01_e1_certify.py: cadical 1.7.3 "
                                    "--unsat + drat-trim" + (" + lrat-check" if args.lrat else "") + ")",
                                    "families": ["odd"], "force": [[r, q]]}) + "\n")
            print(json.dumps({k: row[k] for k in ("n", "r", "encoder", "status", "solve_s", "proof_bytes", "drat_trim",
                                                    "drat_s", "lrat_check", "lrat_s", "note") if row[k] != ""}),
                  flush=True)


if __name__ == "__main__":
    main()
