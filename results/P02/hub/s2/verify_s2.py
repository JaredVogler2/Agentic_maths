#!/usr/bin/env python3
"""Independent re-verification of every object found by the s2 hub runs, with both repository verifiers.

    python3 results/P02/hub/s2/verify_s2.py              # the s2 runs  -> results/P02/hub/s2/verify/
    python3 results/P02/hub/s2/verify_s2.py --all-runs   # every run of both campaigns -> results/P02/hub/s2/verify_all/

The hub runs already verify every object in process (hub.verify_objects: verifier A in process, verifier B
in one --stream batch).  This script repeats that from the stored per-hub records alone, as separate
processes, with verifier B built from source by the exact command of the frozen statement:

    gcc -O2 -std=c99 -o <scratch>/p02_verify_B verifiers/p02_verify.c -lgmp

Certificates (one JSON line each, verifiers' --stream format) and expected verdicts:
  * sextuple (distinct canonical key over all s2 hubs)      --size 6   ACCEPT (default and --strict)
  * almost-septuple Q + [x, y] (distinct key)               --size 7   REJECT, the only non-square pair (6, 7)
  * septuple (K4), if any                                   --size 7   ACCEPT; saved under candidates/ by hub.py
  * quintuple_multi Q (+ each extension), if any            --size any ACCEPT
Outputs: verify/certs_<kind>.jsonl, verify/<kind>_<A|B>[_strict].out (full verifier output), and
verify/verify_summary.json (per object: A and B verdicts, the non-square pairs, expectation met).
"""
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
HUB = REPO / "results" / "P02" / "hub"
OUT = HUB / "s2" / "verify"
VA = REPO / "verifiers" / "p02_verify.py"
VB_SRC = REPO / "verifiers" / "p02_verify.c"


def build_b() -> Path:
    d = Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
    exe = d / ("p02_verify_B_%s" % hashlib.sha256(VB_SRC.read_bytes()).hexdigest()[:16])
    if not exe.exists():
        subprocess.run(["gcc", "-O2", "-std=c99", "-o", str(exe), str(VB_SRC), "-lgmp"], check=True)
    return exe


def summaries(text: str):
    out = []
    for line in text.splitlines():
        if line.startswith("P02_SUMMARY "):
            out.append(json.loads(line[len("P02_SUMMARY "):]))
    return out


def run(cmd, certs_path: Path, out_path: Path):
    with open(certs_path, "rb") as fh:
        p = subprocess.run(cmd + ["--stream", "-"], stdin=fh, capture_output=True)
    out_path.write_bytes(p.stdout + (b"\n--- stderr ---\n" + p.stderr if p.stderr else b""))
    return summaries(p.stdout.decode()), p.returncode


def main():
    global OUT
    all_runs = "--all-runs" in sys.argv[1:]
    if all_runs:
        OUT = HUB / "s2" / "verify_all"
    OUT.mkdir(parents=True, exist_ok=True)
    objs = {"sextuple": {}, "almost_septuple": {}, "septuple": {}, "quintuple_multi": {}}
    n_records = 0
    for f in sorted(glob.glob(str(HUB / "runs" / ("*" if all_runs else "s2_*") / "hubs" / "*.json"))):
        r = json.loads(Path(f).read_text())
        n_records += 1
        for o in r["objects"]["sextuples"]:
            objs["sextuple"].setdefault(o["key"], {"elements": o["elements"], "hubs": []})["hubs"].append(r["hub_id"])
        for o in r["objects"]["almost_septuples"]:
            objs["almost_septuple"].setdefault(o["key"], {"elements": o["quintuple"] + [o["x"], o["y"]],
                                                          "hubs": []})["hubs"].append(r["hub_id"])
        for o in r["objects"]["septuples"]:
            objs["septuple"].setdefault(o["key"], {"elements": o["elements"], "hubs": []})["hubs"].append(r["hub_id"])
        for o in r["objects"]["quintuples_multi"]:
            e = objs["quintuple_multi"].setdefault(o["key"], {"elements": o["quintuple"], "hubs": [],
                                                              "extensions": o["extensions"]})
            e["hubs"].append(r["hub_id"])
    vb = build_b()
    size = {"sextuple": "6", "almost_septuple": "7", "septuple": "7", "quintuple_multi": "any"}
    summary = {"verifier_B_binary": str(vb), "verifier_B_build": "gcc -O2 -std=c99 -o %s %s -lgmp" % (vb, VB_SRC),
               "runs": "all" if all_runs else "s2_*", "records": n_records, "kinds": {}}
    ok_all = True
    for kind, d in objs.items():
        certs = []
        keys = sorted(d)
        for k in keys:
            certs.append({"elements": d[k]["elements"], "note": "%s %s" % (kind, k)})
            if kind == "quintuple_multi":
                for z in d[k]["extensions"]:
                    certs.append({"elements": d[k]["elements"] + [z], "note": "%s %s + %s" % (kind, k, z)})
        cp = OUT / ("certs_%s.jsonl" % kind)
        cp.write_text("".join(json.dumps(c) + "\n" for c in certs))
        if not certs:
            summary["kinds"][kind] = {"objects": 0}
            continue
        res = {}
        for tag, cmd in (("A", [sys.executable, str(VA), "--size", size[kind]]),
                         ("B", [str(vb), "--size", size[kind]]),
                         ("A_strict", [sys.executable, str(VA), "--size", size[kind], "--strict"]),
                         ("B_strict", [str(vb), "--size", size[kind], "--strict"])):
            res[tag], code = run(cmd, cp, OUT / ("%s_%s.out" % (kind, tag)))
            if len(res[tag]) != len(certs):
                raise SystemExit("verifier %s returned %d summaries for %d certificates" % (tag, len(res[tag]), len(certs)))
        rows = []
        for i, c in enumerate(certs):
            v = {t: res[t][i]["verdict"] for t in res}
            ns = {t: res[t][i].get("nonsquare_list") for t in res}
            if kind == "almost_septuple":
                exp = all(v[t] == "REJECT" and ns[t] == [[6, 7]] for t in res)
            else:
                exp = all(v[t] == "ACCEPT" for t in res)
            ok_all &= exp
            rows.append({"note": c["note"], "verdicts": v, "nonsquare": ns["A"], "expectation_met": exp})
        summary["kinds"][kind] = {"objects": len(d), "certificates": len(certs),
                                  "expectation_met": sum(r["expectation_met"] for r in rows), "rows": rows}
        print("%-16s %4d objects, %4d certificates: expectation met %d/%d"
              % (kind, len(d), len(certs), summary["kinds"][kind]["expectation_met"], len(certs)))
    summary["all_expectations_met"] = ok_all
    (OUT / "verify_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print("all expectations met:", ok_all)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
