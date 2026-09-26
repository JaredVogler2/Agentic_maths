#!/usr/bin/env python3
"""P06 / R8 step 4: adaptive k = 3 existence grid (full mode), using the monotonicity of the classes.

Classes: T(dir, q, w, P_L) in full mode with the nested libraries L = A < B < C < D of libs.py and the
rule alphabet y = x[r'][s+d] + c, |d| <= w, c in [-2, 2].  For fixed (map direction, scan direction):
  * T(q, w, L) is contained in T(q', w', L') when q <= q', w <= w', L <= L' (a smaller key is a coarser
    partition of the same windows, a smaller window is a larger window that ignores cells);
  * so SAT at (q, w, L) implies SAT above it, UNSAT at (q, w, L) implies UNSAT below it, and UNSAT at a
    training range implies UNSAT at every larger training range.
Series are run in the order given; within a series q increases through qlist and stops at the first SAT
(everything above is SAT by monotonicity) or after max_timeouts consecutive TIMEOUTs (default 2).  A run is skipped if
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
        if bool(k.get("stats")) != bool(c.get("stats")) or k.get("k") != c.get("k") or \
                k.get("mode", "full") != c.get("mode", "full") or k.get("mode", "full") != "full":
            continue
        bk, bc = int(bool(k.get("bound_rel"))), int(bool(c.get("bound_rel")))
        smaller = k["q"] <= c["q"] and k["w"] <= c["w"] and Lk <= L and bk <= bc and \
            set(k["ntrain"]) >= set(c["ntrain"])
        larger = k["q"] >= c["q"] and k["w"] >= c["w"] and Lk >= L and bk >= bc and \
            set(k["ntrain"]) <= set(c["ntrain"])
        if st == "SAT" and smaller:
            return "SAT"
        if st == "UNSAT" and larger:
            return "UNSAT"
    return None


def run_cfg(c, timeout):
    with tempfile.TemporaryDirectory() as td:
        gf = os.path.join(td, "grid.json")
        of = os.path.join(td, "out.jsonl")
        json.dump([c], open(gf, "w"))
        subprocess.run([sys.executable, os.path.join(HERE, "table.py"), gf, of, "--timeout", str(timeout)],
                       check=False)
        recs = [json.loads(line) for line in open(of)] if os.path.exists(of) else []
        sp = of.replace(".jsonl", "") + ".specs.jsonl"
        specs = open(sp).read() if os.path.exists(sp) else ""
    rec = recs[0] if recs else {"id": c["id"], "cfg": c, "status": "ERROR"}
    return rec, specs


def main():
    spec = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    base = spec.get("base", {})
    qlist = spec.get("qlist", list(range(1, spec.get("qmax", 6) + 1)))
    stages = spec.get("stages")            # list of [ntrain, timeout]
    known = []
    done = {}
    if os.path.exists(outp):
        for line in open(outp):
            if line.strip():
                r = json.loads(line)
                done[r["id"]] = r
                if r["status"] in ("SAT", "UNSAT") or str(r["status"]).startswith("SAT"):
                    known.append((r["cfg"], "SAT" if str(r["status"]).startswith("SAT") else "UNSAT"))
    max_to = spec.get("max_timeouts", 2)   # consecutive timeouts before a series is abandoned
    for ser in spec["series"]:
        sers = stages or [[ser["ntrain"], spec.get("timeout", 300)]]
        stop_series = False
        n_to = 0
        for q in qlist:
            if stop_series or n_to >= max_to:
                break
            for si, (ntrain, tmo) in enumerate(sers):
                c = dict(base)
                c.update({kk: vv for kk, vv in ser.items() if kk not in ("id", "ntrain")})
                c["ntrain"] = list(ntrain)
                c["q"] = q
                c["id"] = "%s_n%d_q%d" % (ser["id"], max(ntrain), q)
                c.setdefault("time_limit", tmo)
                c["time_limit"] = tmo
                if c["id"] in done:
                    r = done[c["id"]]
                    st = str(r["status"])
                else:
                    imp = implied(known, c)
                    if imp is not None:
                        r = {"id": c["id"], "cfg": c, "status": imp, "implied": True}
                        with open(outp, "a") as f:
                            f.write(json.dumps(r) + "\n")
                        print("%-44s %-8s (implied)" % (c["id"], imp), flush=True)
                    else:
                        r, specs = run_cfg(c, tmo)
                        with open(outp, "a") as f:
                            f.write(json.dumps(r) + "\n")
                        if specs:
                            with open(outp.replace(".jsonl", "") + ".specs.jsonl", "a") as f:
                                f.write(specs)
                    st = str(r["status"])
                    if st == "UNSAT":
                        known.append((c, "UNSAT"))
                    elif st.startswith("SAT"):
                        known.append((c, "SAT"))
                if st == "UNSAT":
                    n_to = 0
                    break                   # larger training sets are UNSAT too; next q
                if st.startswith("SAT"):
                    n_to = 0
                    if si == len(sers) - 1:
                        stop_series = True  # larger q are SAT too
                    continue                # next stage (larger training set)
                n_to += 1                   # TIMEOUT / ERROR: unknown here; try the next q (a larger
                break                       # q can still be SAT, and UNSAT there implies UNSAT here)


if __name__ == "__main__":
    main()
