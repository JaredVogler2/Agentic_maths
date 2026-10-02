#!/usr/bin/env python3
"""Exact (VIPR-certified) proof of "no IRDCS of [1, n] has every modulus >= M", split on one point.

Point p must be covered by exactly one class.  For each class c containing p (all of them, by the definition), exact
SCIP (SCIP 10, exact mode, SoPlex with GMP; conflict analysis off, because its VIPR steps failed viprchk in tests) solves the model plus the extra constraint y_c >= 1 and writes a VIPR
certificate; viprcomp completes it and viprchk checks it.  vipr_problem_check.py then checks that each certificate's
problem is the model plus exactly that one fixing constraint, and that the cases cover every class containing p.

Usage: vipr_split.py N M OUTDIR [--point P] [--jobs J] [--time T]
Environment: SCIP, VIPRCOMP, VIPRCHK (paths to binaries).
Writes OUTDIR/split.jsonl (one row per case) and OUTDIR/case_*.vipr.gz (completed certificates, gzip).
"""
import argparse, gzip, hashlib, json, os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent


def classes(n, M):
    return [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]


def lp_text(n, M, fix=None):
    cls = classes(n, M)
    nm = lambda c: f"y_{c[0]}_{c[1]}"
    out = ["Minimize", " obj: 0 " + nm(cls[0]), "Subject To"]
    for m in range(M, n):
        out.append(f" mod{m}: " + " + ".join(nm(c) for c in cls if c[1] == m) + " <= 1")
    for p in range(1, n + 1):
        out.append(f" pt{p}: " + " + ".join(nm((a, m)) for (a, m) in cls if a <= p and (p - a) % m == 0) + " = 1")
    if fix:
        out.append(f" fix: {nm(fix)} >= 1")
    out += ["Binary"] + [" " + nm(c) for c in cls] + ["End"]
    return "\n".join(out) + "\n"


def run_case(n, M, c, outdir, tl):
    tag = f"case_a{c[0]:03d}_m{c[1]:03d}"
    lp, cert = outdir / f"{tag}.lp", outdir / f"{tag}.vipr"
    lp.write_text(lp_text(n, M, c))
    t0 = time.time()
    r = subprocess.run([os.environ["SCIP"], "-c",
                        f"set exact enable TRUE set conflict enable FALSE set certificate filename {cert} set limits time {tl} "
                        f"read {lp} opt quit"], capture_output=True, text=True)
    status = next((l.split(":", 1)[1].strip() for l in r.stdout.splitlines() if l.startswith("SCIP Status")), "?")
    row = {"case": list(c), "scip_status": status, "scip_s": round(time.time() - t0, 1)}
    if "infeasible" in status:
        subprocess.run([os.environ["VIPRCOMP"], str(cert)], capture_output=True, text=True, cwd=outdir)
        comp = outdir / f"{tag}_complete.vipr"
        chk = subprocess.run([os.environ["VIPRCHK"], str(comp)], capture_output=True, text=True)
        row["viprchk"] = "Successfully verified infeasibility." in chk.stdout
        pc = subprocess.run(["python3", str(HERE / "vipr_problem_check.py"), str(comp), str(n), str(M),
                             "--fix", f"{c[0]},{c[1]}"], capture_output=True, text=True)
        row["problem_check"] = pc.returncode == 0
        row["sha256"] = hashlib.sha256(comp.read_bytes()).hexdigest()
        with open(comp, "rb") as f, gzip.open(str(comp) + ".gz", "wb") as g:
            shutil.copyfileobj(f, g)
        for f in (cert, comp, Path(str(cert) + "_ori")):
            f.unlink(missing_ok=True)
    lp.unlink(missing_ok=True)
    with open(outdir / "split.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int); ap.add_argument("M", type=int); ap.add_argument("outdir")
    ap.add_argument("--point", type=int); ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--time", type=float, default=3600)
    a = ap.parse_args()
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    cls = classes(a.n, a.M)
    cnt = lambda p: [c for c in cls if c[0] <= p and (p - c[0]) % c[1] == 0]
    p = a.point or min(range(1, a.n + 1), key=lambda q: len(cnt(q)))
    cases = cnt(p)
    done = set()
    if (out / "split.jsonl").exists():
        done = {tuple(json.loads(l)["case"]) for l in open(out / "split.jsonl")
                if json.loads(l).get("viprchk") and json.loads(l).get("problem_check")}
    print(f"split on point {p}: {len(cases)} cases, {len(done)} already certified", flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(lambda c: run_case(a.n, a.M, c, out, a.time), [c for c in cases if c not in done]))
