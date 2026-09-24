#!/usr/bin/env python3
"""A3 audit post-processing.

Reads the regeneration ledger (written by src/p05/base_search.py in the clean clone) and the
regenerated certificate files, and
  * checks the provenance of every regenerated (H) certificate: a SAT ledger row with
    hint == null, git_commit == clone HEAD, src_p05_dirty == false, cert_sha256 == file sha256;
  * collects per-family times and every non-SAT attempt (UNKNOWN etc.) on an (H) length;
  * compares each regenerated certificate with the committed one (same class set or not);
  * writes regenerated_H.jsonl (the exact bytes of each regenerated file, one per line, in the
    (H) order N3 41..81, M3 109..326, P 17..108) and a machine-readable provenance table.
Usage: post_process.py OUT_DIR
"""
import collections
import hashlib
import json
import os
import re
import sys

A3 = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3"
CLONE = f"{A3}/clone"
REGEN = f"{A3}/regen"
LEDGER = f"{REGEN}/ledger.jsonl"
H = ([("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)]
     + [("P", n) for n in range(17, 109)])


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    head = os.popen(f"git -C {CLONE} rev-parse HEAD").read().strip()
    code_sha = sha(open(f"{CLONE}/src/p05/base_search.py", "rb").read())
    rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
    hset = set(H)
    problems = []
    # every ledger row must be hint-free and from the clean clone
    for r in rows:
        if r.get("hint") is not None or "--hint-json" in r.get("command", ""):
            problems.append(f"hint used: {r['family']} {r['n']}")
        if r.get("git_commit") != head or r.get("src_p05_dirty") is not False:
            problems.append(f"not clean clone HEAD: {r['family']} {r['n']} {r.get('git_commit')} {r.get('src_p05_dirty')}")
        if r.get("code_sha256") != code_sha:
            problems.append(f"code sha mismatch: {r['family']} {r['n']}")
        if r.get("workers", 99) > 2:
            problems.append(f"more than 2 workers: {r['family']} {r['n']}")
    per = []
    lines = []
    attempts_nonsat = []
    for r in rows:
        if (r["family"], r["n"]) in hset and r["status"] != "SAT":
            attempts_nonsat.append({k: r.get(k) for k in ("family", "n", "status", "method", "seconds", "random_seed",
                                                          "time_limit", "workers", "cpsat_status", "utc", "command",
                                                          "lanesplit_tried", "note")})
    identical = collections.Counter()
    for fam, n in H:
        p = f"{REGEN}/base/{fam}/n{n:04d}.json"
        if not os.path.exists(p):
            problems.append(f"missing regenerated {fam} {n}")
            continue
        raw = open(p, "rb").read()
        if raw.count(b"\n") != 1 or not raw.endswith(b"\n"):
            problems.append(f"{fam} {n}: file is not exactly one line")
        s = sha(raw)
        sat = [r for r in rows if r["family"] == fam and r["n"] == n and r["status"] == "SAT"
               and r.get("cert_sha256") == s]
        if not sat:
            problems.append(f"{fam} {n}: no SAT ledger row with the file's sha256")
            continue
        r = sat[-1]
        cert = json.loads(raw)
        com = json.loads(open(f"{CLONE}/results/P05/base/{fam}/n{n:04d}.json", "rb").read())
        same = sorted(map(tuple, cert["classes"])) == sorted(map(tuple, com["classes"]))
        identical[(fam, same)] += 1
        tries = [x for x in rows if x["family"] == fam and x["n"] == n]
        per.append({
            "family": fam, "n": n, "sha256": s, "num_classes": len(cert["classes"]),
            "method": r.get("method"), "seconds": r["seconds"], "random_seed": r["random_seed"],
            "workers": r["workers"], "time_limit": r["time_limit"], "cpsat_status": r.get("cpsat_status"),
            "num_candidates": r.get("num_candidates"), "utc": r["utc"], "hint": r.get("hint"),
            "lanesplit": r.get("lanesplit"), "attempts": [[x.get("method"), x["status"], x["seconds"],
                                                           x["random_seed"]] for x in tries],
            "identical_to_committed": same, "committed_num_classes": len(com["classes"]),
        })
        lines.append(raw)
    with open(f"{out}/regenerated_H.jsonl", "wb") as fh:
        fh.write(b"".join(lines))
    manifest = "".join(f"{p['family']}/n{p['n']:04d}.json:{p['sha256']}\n" for p in per)
    # phase wall times from the driver log(s)
    phases = []
    for logname in ("run.log", "retry.log"):
        lp = f"{REGEN}/{logname}"
        if os.path.exists(lp):
            for l in open(lp):
                m = re.match(r"=== PHASE (\S+) END (\S+) rc=(\d+) wall_s=([\d.]+)", l)
                if m:
                    phases.append({"log": logname, "phase": m.group(1), "end_utc": m.group(2),
                                   "rc": int(m.group(3)), "wall_s": float(m.group(4))})
    fams = {}
    for fam in ("P", "N3", "M3"):
        pp = [p for p in per if p["family"] == fam]
        ns = [p["n"] for p in pp]
        allrows = [x for x in rows if x["family"] == fam and (fam, x["n"]) in hset]
        meth = collections.Counter(p["method"] for p in pp)
        fams[fam] = {
            "lengths": [min(ns), max(ns)] if ns else None, "regenerated": len(pp),
            "expected": sum(1 for f, _ in H if f == fam),
            "by_method": dict(meth),
            "solver_seconds_successful_runs": round(sum(p["seconds"] for p in pp), 1),
            "solver_seconds_all_attempts": round(sum(x["seconds"] for x in allrows), 1),
            "max_seconds_single_success": max((p["seconds"] for p in pp), default=None),
            "nonsat_attempts": [[x["n"], x.get("method"), x["status"], x["seconds"], x["random_seed"]]
                                for x in allrows if x["status"] != "SAT"],
            "identical_to_committed": identical[(fam, True)],
            "different_from_committed": identical[(fam, False)],
            "max_num_classes": max((p["num_classes"] for p in pp), default=None),
        }
        if fam == "M3":
            for mth in ("exact", "lanesplit"):
                q = [p for p in pp if p["method"] == mth]
                fams[fam][f"{mth}_lengths"] = [p["n"] for p in q]
                fams[fam][f"{mth}_seconds"] = round(sum(p["seconds"] for p in q), 1)
    rep = {"clone_head": head, "base_search_sha256": code_sha, "ledger_rows": len(rows),
           "regenerated": len(per), "problems": problems, "families": fams, "phases": phases,
           "nonsat_attempts_on_H": attempts_nonsat,
           "regenerated_manifest_sha256": sha(manifest.encode()),
           "regenerated_jsonl_sha256": sha(b"".join(lines)), "per_certificate": per}
    with open(f"{out}/post_process.json", "w") as fh:
        json.dump(rep, fh, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k not in ("per_certificate", "nonsat_attempts_on_H")},
                     indent=1))
    return 0 if not problems and len(per) == 351 else 1


if __name__ == "__main__":
    sys.exit(main())
