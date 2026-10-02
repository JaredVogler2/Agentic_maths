#!/usr/bin/env python3
"""Exact (VIPR-certified) decision of "is there an IRDCS of [1, n] with every modulus >= M?".

Writes the 0/1 model as an LP file (variable y_a_m <=> the class a mod m, 1 <= a <= m, a + m <= n, m >= M; one row
per modulus "at most one class", one row per point "covered exactly once"), solves it with SCIP in exact rational
mode (SCIP 10.1.0 + SoPlex 8.1.0 built with GMP/MPFR, `set exact enable TRUE`), lets SCIP write a VIPR certificate,
and checks that certificate with viprchk (github.com/scipopt/vipr).  The VIPR file restates the constraint system it
proves infeasible, so `model_matches` re-derives that system independently from (n, M) and compares it with the
certificate's VAR/INT/CON sections; the verdict counts only if both viprchk and this comparison pass.

Usage: vipr_minmod.py SCIP VIPRCOMP VIPRCHK N M [WORKDIR]
Appends one row to vipr.jsonl (model and certificate SHA-256, SCIP status, viprchk verdict, model match).
"""
import hashlib, json, re, subprocess, sys, tempfile, time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent


def classes(n, M):
    return [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]


def write_lp(n, M, path):
    cl = classes(n, M)
    v = {c: f"y_{c[0]}_{c[1]}" for c in cl}
    out = ["Minimize", " obj: " + " + ".join(f"u_{p}" for p in range(1, n + 1)), "Subject To"]
    for m in range(M, n):
        l = [v[a, m] for a in range(1, m + 1) if (a, m) in v]
        if l:
            out.append(f" mod_{m}: " + " + ".join(l) + " <= 1")
    for p in range(1, n + 1):
        l = [v[a, m] for (a, m) in cl if a <= p and (p - a) % m == 0]
        out.append(f" pt_{p}: " + " + ".join(l) + f" + u_{p} = 1")
    out += ["Binary"] + [" " + v[c] for c in cl] + [f" u_{p}" for p in range(1, n + 1)] + ["End"]
    Path(path).write_text("\n".join(out) + "\n")


def expected_rows(n, M):
    """The model as a multiset of (sense, rhs, frozenset of (var name, coef))."""
    cl = classes(n, M)
    rows = []
    for m in range(M, n):
        l = [f"y_{a}_{m}" for a in range(1, m + 1) if (a, m) in set(cl)]
        if l:
            rows.append(("L", Fraction(1), frozenset((x, Fraction(1)) for x in l)))
    for p in range(1, n + 1):
        l = [f"y_{a}_{m}" for (a, m) in cl if a <= p and (p - a) % m == 0]
        rows.append(("E", Fraction(1), frozenset((x, Fraction(1)) for x in l + [f"u_{p}"])))
    return {f"y_{a}_{m}" for a, m in cl} | {f"u_{p}" for p in range(1, n + 1)}, rows


def parse_vipr_model(path):
    """Read the VAR, INT, OBJ, CON and RTP sections of a VIPR 1.x file (whitespace-separated tokens)."""
    toks = []
    with open(path) as f:
        for line in f:
            if line.startswith("%"):
                continue
            toks.extend(line.split())
            if "SOL" in toks[-3:] or "DER" in toks[-3:]:
                break
    it = iter(toks)
    nxt = lambda: next(it)
    while nxt() != "VAR":
        pass
    nv = int(nxt()); names = [nxt() for _ in range(nv)]
    # SCIP names the variables of its transformed problem t_<original name>; nothing else is renamed
    names = [x[2:] if x.startswith("t_") else x for x in names]
    assert nxt() == "INT"; ni = int(nxt()); ints = {int(nxt()) for _ in range(ni)}
    assert nxt() == "OBJ"; osense = nxt()
    k = int(nxt()); obj = {}
    for _ in range(k):
        j = int(nxt()); obj[names[j]] = Fraction(nxt())
    assert nxt() == "CON"; nc = int(nxt()); nb = int(nxt())
    rows = []
    for _ in range(nc):
        name = nxt(); s = nxt(); rhs = Fraction(nxt())
        t = nxt()
        if t == "OBJ":
            raise ValueError("objective-row constraints not expected in the model section")
        cnt = int(t); coefs = []
        for _ in range(cnt):
            j = int(nxt()); c = Fraction(nxt()); coefs.append((names[j], c))
        rows.append((s, rhs, frozenset(coefs), name))
    assert nxt() == "RTP"; rtp = [nxt()]
    if rtp[0] == "range":
        rtp += [nxt(), nxt()]
    return names, ints, osense, obj, rows, nb, rtp


def model_matches(path, n, M):
    """Does the certificate state exactly our model, and does it claim min sum u_p >= a positive bound?"""
    names, ints, osense, obj, rows, nb, rtp = parse_vipr_model(path)
    want_vars, want_rows = expected_rows(n, M)
    var_ok = set(names) == want_vars and len(names) == len(want_vars)
    int_ok = all(i in ints for i in range(len(names)))
    obj_ok = osense == "min" and obj == {f"u_{p}": Fraction(1) for p in range(1, n + 1)}
    have = {}
    for s, rhs, co, _ in rows:
        have.setdefault((rhs, co), set()).add(s)
    rows_ok = True
    for s, rhs, co in want_rows:
        got = have.get((rhs, co), set())
        if s == "E":
            rows_ok &= ("E" in got) or ({"G", "L"} <= got)
        else:
            rows_ok &= bool(got & {"L", "E"})
    # besides the model rows, only the bounds 0 <= x <= 1 may appear (they are implied by binarity)
    allowed = {(rhs, co) for _, rhs, co in want_rows}
    bounds_ok = True
    for s, rhs, co, _ in rows:
        if (rhs, co) in allowed:
            continue
        if len(co) == 1:
            (x, c), = co
            if c == 1 and ((s == "L" and rhs >= 1) or (s == "G" and rhs <= 0)):
                continue
        bounds_ok = False
    lb = None
    if rtp[0] == "range" and rtp[1] != "-inf":
        lb = Fraction(rtp[1])
    claim_ok = rtp[0] == "infeas" or (lb is not None and lb > 0)
    return {"vars_ok": var_ok, "int_ok": int_ok, "obj_ok": obj_ok, "rows_ok": rows_ok,
            "extra_rows_only_bounds": bounds_ok, "n_con": len(rows), "rtp": " ".join(rtp), "claim_ok": claim_ok,
            "ok": var_ok and int_ok and obj_ok and rows_ok and bounds_ok and claim_ok}


def run(scip, viprcomp, viprchk, n, M, wd):
    wd = Path(wd); wd.mkdir(parents=True, exist_ok=True)
    lp, cert = wd / f"m_{n}_{M}.lp", wd / f"m_{n}_{M}.vipr"
    write_lp(n, M, lp)
    t0 = time.time()
    r = subprocess.run([scip, "-c", f"set exact enable TRUE set certificate filename {cert} read {lp} opt "
                        "display statistics quit"], capture_output=True, text=True)
    secs = round(time.time() - t0, 1)
    m = re.search(r"SCIP Status\s*:\s*(.*)", r.stdout)
    status = m.group(1).strip() if m else "?"
    t1 = time.time()
    subprocess.run([viprcomp, "--threads=1", str(cert)], capture_output=True, text=True, check=True)
    comp = cert.with_name(cert.stem + "_complete.vipr")
    c = subprocess.run([viprchk, str(comp)], capture_output=True, text=True)
    vok = c.returncode == 0 and ("Successfully verified" in c.stdout)
    vtxt = [l for l in c.stdout.splitlines() if "verified" in l.lower() or "fail" in l.lower()][-1:]
    mm = model_matches(comp, n, M)
    row = {"n": n, "M": M, "scip": "10.1.0 exact", "status": status, "secs": secs,
           "lp_sha256": hashlib.sha256(lp.read_bytes()).hexdigest(),
           "vipr_sha256": hashlib.sha256(cert.read_bytes()).hexdigest(), "vipr_bytes": cert.stat().st_size,
           "complete_sha256": hashlib.sha256(comp.read_bytes()).hexdigest(),
           "viprchk": "VERIFIED" if vok else "NOT_VERIFIED", "viprchk_msg": vtxt,
           "comp_chk_s": round(time.time() - t1, 1), "model_match": mm,
           "verdict": "NO_COVER_CERTIFIED" if vok and mm["ok"] else "NOT_CERTIFIED"}
    with open(HERE / "vipr.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return row


if __name__ == "__main__":
    scip, viprcomp, viprchk, n, M = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    wd = sys.argv[6] if len(sys.argv) > 6 else tempfile.mkdtemp()
    run(scip, viprcomp, viprchk, n, M, wd)
