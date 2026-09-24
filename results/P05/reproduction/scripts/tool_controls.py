#!/usr/bin/env python3
"""A3 negative controls for the three repository verifiers as they are invoked in this audit.

For every (H) certificate in BASE_DIR it writes mutants that are NOT covers of the stated kind:
  drop    the last class removed (its >= 2 points become uncovered)
  shift   the first class's residue a -> a % m + 1 (its old points become uncovered)
  dupmod  the second class given the first class's modulus (repeated modulus)
  relabel the classes claimed for another family whose predicate some modulus violates
          (only the Rust verifier with --family-check and the fresh checker test family predicates)
and runs C (stream), Python definition mode (stream) and Rust (--jsonl --family-check) on them.
Every mutant must be rejected (per-line verdict != ACCEPT).  The unmutated stream must be accepted.
Usage: tool_controls.py BASE_DIR WORKDIR   (prints a JSON summary; exit 0 iff all controls behave)
"""
import json
import os
import re
import subprocess
import sys

A3 = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3"
CLONE = f"{A3}/clone"
C = f"{A3}/bin/p05_verify_c"
PYV = f"{CLONE}/verifiers/p05_verify.py"
RS = f"{CLONE}/verifiers/p05_verify_rs/target/release/p05_verify_rs"
H = ([("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)]
     + [("P", n) for n in range(17, 109)])
PRED = {"P": lambda m: m >= 3, "N3": lambda m: m % 3 != 0, "M3": lambda m: m % 3 == 0}
OTHER = {"P": "N3", "N3": "M3", "M3": "N3"}
MINMOD = {"P": "3", "N3": "2", "M3": "3"}


def mutants(obj, fam):
    cl = obj["classes"]
    out = [("drop", dict(obj, classes=cl[:-1]))]
    a, m = cl[0]
    out.append(("shift", dict(obj, classes=[[a % m + 1, m]] + cl[1:])))
    a2, _ = cl[1]
    out.append(("dupmod", dict(obj, classes=[cl[0], [((a2 - 1) % cl[0][1]) + 1, cl[0][1]]] + cl[2:])))
    return out


def count_verdicts(stdout):
    """Per-line ACCEPT verdicts ('ACCEPT ...' or 'line N: ACCEPT ...'); must agree with SUMMARY accept=K."""
    acc = sum(1 for l in stdout.splitlines() if re.match(r"^(line \d+: )?ACCEPT\b", l))
    summ = [l for l in stdout.splitlines() if l.startswith("SUMMARY")]
    s = summ[-1] if summ else ""
    m = re.search(r"\baccept=(\d+)", s)
    if m is None or int(m.group(1)) != acc:
        raise SystemExit(f"verdict count mismatch: lines {acc} vs summary {s!r}")
    return acc, s


def main():
    base, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    res = {}
    ok_all = True
    for fam in ("P", "N3", "M3"):
        good, bad, relabel = [], [], []
        for f, n in H:
            if f != fam:
                continue
            obj = json.loads(open(os.path.join(base, f, f"n{n:04d}.json")).read())
            good.append(json.dumps(obj))
            for _, mo in mutants(obj, fam):
                bad.append(json.dumps(mo))
            new = OTHER[fam]
            if not all(PRED[new](m) for _, m in obj["classes"]):
                relabel.append(json.dumps(dict(obj, family=new)))
        paths = {}
        for name, lines in (("good", good), ("bad", bad), ("relabel", relabel)):
            p = os.path.join(work, f"controls_{fam}_{name}.jsonl")
            open(p, "w").write("\n".join(lines) + "\n")
            paths[name] = p
        r = {"good": len(good), "bad_mutants": len(bad), "relabel_mutants": len(relabel)}
        for tool, cmd in (("C", [C, "--stream", "--min-hits", "2", "--min-modulus", MINMOD[fam]]),
                          ("PY", [sys.executable, PYV, "--stream", "--min-hits", "2", "--min-modulus", MINMOD[fam]]),
                          ("RS", [RS, "--jsonl", "--min-hits", "2", "--min-modulus", MINMOD[fam], "--family-check",
                                  "--require-normalized", "--methods-required", "3"])):
            g = subprocess.run(cmd + [paths["good"]], capture_output=True, text=True)
            b = subprocess.run(cmd + [paths["bad"]], capture_output=True, text=True)
            ga, gs = count_verdicts(g.stdout)
            ba, bs = count_verdicts(b.stdout)
            r[tool] = {"good_accepted": ga, "good_exit": g.returncode, "bad_accepted": ba, "bad_exit": b.returncode,
                       "bad_summary": bs}
            ok_all &= (ga == len(good) and g.returncode == 0 and ba == 0 and b.returncode != 0)
            if tool == "RS":
                x = subprocess.run(cmd + [paths["relabel"]], capture_output=True, text=True)
                xa, xs = count_verdicts(x.stdout)
                r[tool].update({"relabel_accepted": xa, "relabel_exit": x.returncode, "relabel_summary": xs})
                ok_all &= (xa == 0 and (x.returncode != 0 or not relabel))
        res[fam] = r
    res["all_controls_behave"] = ok_all
    print(json.dumps(res, indent=1))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
