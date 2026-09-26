#!/usr/bin/env python3
"""P06 / R8 step 4: adaptive k = 3 existence grid (full mode), using the monotonicity of the classes.

Classes: T(dir, q, w, P_L) in full mode with the nested libraries L = A < B < C < D of libs.py and the
rule alphabet y = x[r'][s+d] + c, |d| <= w, c in [-2, 2].  For fixed (map direction, scan direction):
  * T(q, w, L) is contained in T(q', w', L') when q <= q', w <= w', L <= L' (a smaller key is a coarser
    partition of the same windows, a smaller window is a larger window that ignores cells);
  * so SAT at (q, w, L) implies SAT above it, UNSAT at (q, w, L) implies UNSAT below it, and UNSAT at a
    training range implies UNSAT at every larger training range.
Series are run in the order given; within a series q increases from 1 to qmax and stops at the first SAT
(everything above is SAT by monotonicity) or at the first TIMEOUT (unknown above).  A run is skipped if
its verdict is implied by an earlier run.  Each run is a table.py subprocess with a hard timeout.

Usage: python3 adaptive.py SERIES.json OUT.jsonl
SERIES.json: {"base": {...config defaults...}, "series": [{"id":..., "src":..., "tgt":..., "dir":..., "w":..,
             "lib":..., "ntrain": [...]}, ...], "qmax": 6, "timeout": 300}
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LIBORDER = {"A": 0, "B": 1, "C": 2, "D": 3}


def key_of(c):
    return (c["src"], c["dir"])


def implied(known, c):
    """known: list of (cfg, status).  Returns 'SAT', 'UNSAT' or None."""
    L = LIBORDER[c["lib"][-1]]
    N = max(c["ntrain"])
    for (k, st) in known:
        if key_of(k) != key_of(c):
            continue
        Lk = LIBORDER[k["lib"][-1]]
        Nk = max(k["ntrain"])
        smaller = k["q"] <= c["q"] and k["w"] <= c["w"] and Lk <= L and Nk >= N and set(k["ntrain"]) >= set(c["ntrain"])
        larger = k["q"] >= c["q"] and k["w"] >= c["w"] and Lk >= L and set(k["ntrain"]) <= set(c["ntrain"])
        if st == "SAT" and smaller:
            return "SAT"
        if st == "UNSAT" and larger:
            return "UNSAT"
    return None


def main():
    spec = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    base = spec.get("base", {})
    qmax = spec.get("qmax", 6)
    timeout = spec.get("timeout", 300)
    known = []
    done = {}
    if os.path.exists(outp):
        for line in open(outp):
            if line.strip():
                r = json.loads(line)
                done[r["id"]] = r
                if r["status"] in ("SAT", "UNSAT") and not r.get("implied"):
                    known.append((r["cfg"], r["status"]))
    for ser in spec["series"]:
        for q in range(1, qmax + 1):
            c = dict(base)
            c.update({kk: vv for kk, vv in ser.items() if kk != "id"})
            c["q"] = q
            c["id"] = "%s_q%d" % (ser["id"], q)
            if c["id"] in done:
                st = done[c["id"]]["status"]
                if st in ("SAT",) or st.startswith("TIMEOUT") or st == "ERROR":
                    break
                continue
            imp = implied(known, c)
            if imp is not None:
                rec = {"id": c["id"], "cfg": c, "status": imp, "implied": True}
                with open(outp, "a") as f:
                    f.write(json.dumps(rec) + "\n")
                print("%-40s %-8s (implied)" % (c["id"], imp), flush=True)
                if imp == "SAT":
                    break
                continue
            with tempfile.TemporaryDirectory() as td:
                gf = os.path.join(td, "grid.json")
                of = os.path.join(td, "out.jsonl")
                json.dump([c], open(gf, "w"))
                subprocess.run([sys.executable, os.path.join(HERE, "table.py"), gf, of, "--timeout", str(timeout)],
                               check=False)
                recs = [json.loads(line) for line in open(of)] if os.path.exists(of) else []
                specs = open(of.replace(".jsonl", "") + ".specs.jsonl").read() if os.path.exists(
                    of.replace(".jsonl", "") + ".specs.jsonl") else ""
            rec = recs[0] if recs else {"id": c["id"], "cfg": c, "status": "ERROR"}
            with open(outp, "a") as f:
                f.write(json.dumps(rec) + "\n")
            if specs:
                with open(outp.replace(".jsonl", "") + ".specs.jsonl", "a") as f:
                    f.write(specs)
            st = rec["status"]
            if st == "UNSAT":
                known.append((c, "UNSAT"))
                continue
            if st.startswith("SAT"):
                known.append((c, "SAT"))
            break


if __name__ == "__main__":
    main()
