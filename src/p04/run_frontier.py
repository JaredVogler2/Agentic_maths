#!/usr/bin/env python3
"""Parallel exhaustive frontier sweep for P04 with src/p04/endsearch.

For each n in [lo, hi] run K independent parts `endsearch -H 3 -p k/K -d D n`
(optionally with -s, reflection symmetry breaking), wait for all of them, and
record the combined verdict:

  UNSAT   every part finished and reported UNSAT  (the parts partition the
          search tree, see the -p documentation in endsearch.c)
  SAT     some part printed a certificate; it is checked immediately with
          verifiers/p04_verify.py and the C verifier before being reported
  UNKNOWN anything else (a part died, was killed, or hit a node limit)

Results: one JSON line per n appended to results/P04/sweeps/frontier.jsonl and
to the experiment ledger results/P04/ledger.jsonl (solver "endsearch_v1").
Certificates go to results/P04/candidates/.  The sweep stops at the first SAT.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import platform
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BIN = os.path.join(ROOT, "src", "p04", "endsearch")
SRC = os.path.join(ROOT, "src", "p04", "endsearch.c")
LEDGER = os.path.join(ROOT, "results", "P04", "ledger.jsonl")
OUT = os.path.join(ROOT, "results", "P04", "sweeps", "frontier.jsonl")
CAND = os.path.join(ROOT, "results", "P04", "candidates")


def git_commit():
    try:
        return subprocess.check_output(["git", "-C", ROOT, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return None


def append_jsonl(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(json.dumps(obj, sort_keys=True) + "\n")
        fh.flush()
        fcntl.flock(fh, fcntl.LOCK_UN)


def verify_both(cert_path, H):
    py = subprocess.run([sys.executable, os.path.join(ROOT, "verifiers", "p04_verify.py"), "--min-hits", str(H), cert_path],
                        capture_output=True, text=True)
    cbin = os.path.join(ROOT, "verifiers", "p04_verify")
    if not os.path.exists(cbin):
        subprocess.run(["gcc", "-O2", "-std=c99", "-o", cbin, os.path.join(ROOT, "verifiers", "p04_verify.c")], check=True)
    c = subprocess.run([cbin, "--min-hits", str(H), cert_path], capture_output=True, text=True)
    return py.returncode == 0, c.returncode == 0, (py.stdout + py.stderr + c.stdout + c.stderr)[-2000:]


def run_n(n, H, K, D, sym, extra):
    procs = []
    t0 = time.time()
    for k in range(K):
        cmd = [BIN, "-H", str(H)] + (["-S"] if sym else []) + ["-p", f"{k}/{K}", "-d", str(D)] + extra + [str(n)]
        procs.append((k, cmd, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
    parts = []
    for k, cmd, p in procs:
        out, err = p.communicate()
        parts.append({"k": k, "cmd": " ".join(cmd), "rc": p.returncode, "out": out.strip(), "err": err.strip()[-500:]})
    wall = time.time() - t0
    statuses, nodes, certs = [], 0, []
    for pt in parts:
        line = next((l for l in pt["out"].splitlines() if l.startswith("n=")), "")
        st = next((f.split("=")[1] for f in line.split() if f.startswith("status=")), "ERROR")
        nd = next((int(f.split("=")[1]) for f in line.split() if f.startswith("nodes=")), 0)
        # review F4: the status line must echo exactly the n, H, part and depth that were run
        f = dict(t.split("=", 1) for t in line.split() if "=" in t)
        if (f.get("n"), f.get("H"), f.get("part"), f.get("depth")) != (str(n), str(H), f"{pt['k']}/{K}", str(D)):
            st = "ERROR"
        statuses.append(st if pt["rc"] == 0 else "ERROR")
        nodes += nd
        certs += [l[5:] for l in pt["out"].splitlines() if l.startswith("CERT ")]
    return statuses, nodes, certs, wall, parts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lo", type=int)
    ap.add_argument("hi", type=int)
    ap.add_argument("--H", type=int, default=3)
    ap.add_argument("--parts", type=int, default=3)
    ap.add_argument("--depth", type=int, default=4)
    ap.add_argument("--sym", action="store_true", help="lazy reflection symmetry breaking -S (sound for existence)")
    args = ap.parse_args()
    global BIN
    if args.hi < 128:
        BIN = BIN + "_w2"
    if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SRC):
        subprocess.run(["gcc", "-O3", "-march=native"] + (["-DW=2"] if args.hi < 128 else []) + ["-o", BIN, SRC], check=True)
    src_sha = hashlib.sha256(open(SRC, "rb").read()).hexdigest()
    bin_sha = hashlib.sha256(open(BIN, "rb").read()).hexdigest()  # review F3: identify the binary actually run
    for n in range(args.lo, args.hi + 1):
        statuses, nodes, certs, wall, parts = run_n(n, args.H, args.parts, args.depth, args.sym, [])
        if certs:
            status = "SAT"
        elif all(s == "UNSAT" for s in statuses):
            status = "UNSAT"
        else:
            status = "UNKNOWN"
        rec = {
            "n": n, "min_hits": args.H, "solver": "endsearch_v1", "status": status, "seconds": round(wall, 3),
            "threads": args.parts,
            "params": {"parts": args.parts, "split_depth": args.depth, "symmetry": args.sym, "part_statuses": statuses,
                       "nodes_total": nodes, "endsearch_c_sha256": src_sha, "endsearch_bin_sha256": bin_sha, "git_commit": git_commit(),
                       "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "cpu": platform.processor() or platform.machine(), "cpus": os.cpu_count()},
            "note": ("exhaustive MRV backtracking split into %d parts%s; UNSAT means every part completed"
                     % (args.parts, ", lazy reflection symmetry breaking mod(1)<=mod(n) (endsearch -S; sound for existence)" if args.sym else "")),
        }
        if certs:
            os.makedirs(CAND, exist_ok=True)
            cert = json.loads(certs[0])
            cert["min_hits"] = args.H
            body = json.dumps(cert, sort_keys=True)
            path = os.path.join(CAND, "endsearch_H%d_n%d_%s.json" % (args.H, n, hashlib.sha256(body.encode()).hexdigest()[:12]))
            with open(path, "w") as fh:
                fh.write(body + "\n")
            okpy, okc, log = verify_both(path, args.H)
            rec["params"]["certificate"] = os.path.relpath(path, ROOT)
            rec["params"]["verify_py"] = okpy
            rec["params"]["verify_c"] = okc
            if not (okpy and okc):
                rec["status"] = "ERROR"
                rec["note"] += "; CERTIFICATE REJECTED BY A VERIFIER: " + log
        append_jsonl(OUT, rec)
        append_jsonl(LEDGER, rec)
        print(json.dumps({"n": n, "status": rec["status"], "seconds": rec["seconds"], "nodes": nodes, "parts": statuses}), flush=True)
        if rec["status"] in ("SAT", "ERROR"):
            break


if __name__ == "__main__":
    main()
