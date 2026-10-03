#!/usr/bin/env python3
"""
Mutation attack on the PROJECT's verifiers (verify/certify.py, verify/certify.mjs, verify/certify.gp).
Nothing in the project directory is modified: each mutated certificate is written to a temporary
directory, and the verifier is run from there (certify.gp reads certificates/first_counterexamples.gpvec
relative to the working directory, so a temporary copy of that layout is used).
A verifier "accepts" a file iff it exits with status 0 and prints its ALL ... VERIFIED line.
Expected: every genuine certificate accepted, every mutant rejected.
"""
import json
import os
import subprocess
import sys
import tempfile

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..",
                                    "ACTIVE_PROJECTS", "PS-A01_birnbaum_234"))
CERT = os.path.join(PROJ, "certificates", "first_counterexamples.json")
GPVEC = os.path.join(PROJ, "certificates", "first_counterexamples.gpvec")


def run_all(records):
    """Run the three project verifiers on `records` (list of dicts with k, n, i, j). Returns dict name->accepted."""
    res = {}
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "certificates"))
        jpath = os.path.join(d, "certificates", "first_counterexamples.json")
        json.dump(records, open(jpath, "w"))
        with open(os.path.join(d, "certificates", "first_counterexamples.gpvec"), "w") as f:
            for r in records:
                f.write(f"[{r['k']},{r['n']},{r['i']},{r['j']}]\n")
        cmds = {
            "py": ["python3", os.path.join(PROJ, "verify", "certify.py"), jpath],
            "js": ["node", os.path.join(PROJ, "verify", "certify.mjs"), jpath],
            "gp": ["gp", "-q", "-f", os.path.join(PROJ, "verify", "certify.gp")],
        }
        for name, cmd in cmds.items():
            p = subprocess.run(cmd, cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
            out = p.stdout + p.stderr
            accepted = (p.returncode == 0) and ("CERTIFICATES VERIFIED" in out) and ("error" not in out.lower())
            res[name] = accepted
    return res


def main():
    genuine = json.load(open(CERT))
    # consistency of the two certificate files
    gp_lines = [l.strip() for l in open(GPVEC) if l.strip()]
    gp_recs = [tuple(int(x) for x in l.strip("[]").split(",")) for l in gp_lines]
    js_recs = [(r["k"], r["n"], r["i"], r["j"]) for r in genuine]
    print("json/gpvec certificate files consistent:", gp_recs == js_recs, f"({len(js_recs)} records)")
    # t field consistent with j
    print("t field == (j-1)/k in every JSON record:", all((r["j"] - 1) == r["t"] * r["k"] for r in genuine))

    base = run_all(genuine)
    print("genuine certificates accepted:", base)

    mutants = [
        ((3, 72, 34, 36), "swap i and j"),
        ((3, 71, 36, 34), "k=3 n=71 (i outside first half)"),
        ((3, 71, 35, 34), "k=3 n=71 i=35 (no violation)"),
        ((3, 72, 35, 34), "i=35 (no violation)"),
        ((3, 72, 36, 33), "j not = 1 mod k"),
        ((3, 72, 37, 34), "i > n/2"),
        ((3, 40, 20, 4), "t = 1"),
        ((3, 72, 34, 34), "i = j"),
        ((3, 72, 36, 31), "other j, no violation"),
        ((4, 77, 38, 37), "k=4 n=77"),
        ((2, 60, 30, 5), "k=2"),
        ((40, 3126, 1563, 1561), "k=40 n=3126 (i outside first half)"),
        ((40, 3127, 1562, 1561), "k=40 i=1562 (no violation)"),
        ((3, 65, 33, 31), "ceil-reading witness (i = middle of odd n): must be rejected under n >= 2i"),
    ]
    bad = 0
    for (k, n, i, j), label in mutants:
        rec = [dict(k=k, n=n, i=i, j=j, t=(j - 1) // k)]
        r = run_all(rec)
        rejected = not any(r.values())
        bad += not rejected
        print(f"mutant {label:70s} {(k, n, i, j)} -> accepted by {[x for x, v in r.items() if v]} "
              f"{'OK (rejected by all)' if rejected else 'PROBLEM'}")
    # a mixed file: 37 genuine + 1 mutant must be rejected as a whole
    mixed = genuine[:-1] + [dict(k=3, n=72, i=35, j=34, t=11)]
    r = run_all(mixed)
    print("mixed file (37 genuine + 1 mutant) accepted by:", [x for x, v in r.items() if v] or "none (OK)")
    bad += any(r.values())
    print("RESULT:", "all mutants rejected" if bad == 0 else f"{bad} PROBLEMS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
