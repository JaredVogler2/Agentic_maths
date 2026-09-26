"""T2-R02 audit: run both repository verifiers (A = Python, B = C+GMP) on stored P02 certificates, read-only."""
import json, subprocess, sys, os, collections, time
REPO = "/home/user/Agentic_maths/"
SP = os.path.dirname(os.path.abspath(__file__))
A = ["python3", REPO + "verifiers/p02_verify.py"]
B = [SP + "/p02_verify_c2"]
JOBS = [  # (store, size, extra flags, expectation)
    ("results/P02/hub/s2/verify_all/certs_almost_septuple.jsonl", "7", [], "REJECT exactly (6,7)"),
    ("results/P02/corpus/almost_septuples.jsonl", "7", [], "REJECT exactly (6,7)"),
    ("results/P02/families/certs_7.jsonl", "7", [], "REJECT one pair"),
    ("results/P02/order4_theory/cycles_certs.jsonl", "7", [], "REJECT exactly the 2 diagonals"),
    ("results/P02/order4_theory/triples_certs.jsonl", "3", ["--strict"], "ACCEPT"),
    ("results/P02/order4_theory/triples_certs_build.jsonl", "3", ["--strict"], "ACCEPT"),
    ("results/P02/hub/s2/verify_all/certs_sextuple.jsonl", "6", [], "ACCEPT"),
    ("results/P02/families/certs_6.jsonl", "6", [], "ACCEPT"),
    ("results/P02/families/certs_5.jsonl", "5", [], "ACCEPT"),
    ("results/P02/corpus/sextuples.jsonl", "6", [], "ACCEPT"),
    ("results/P02/public/sextuples_ratio.jsonl", "6", [], "ACCEPT"),
    ("results/P02/public/sextuples_rathbun.jsonl", "6", [], "ACCEPT"),
    ("results/P02/seeds/dkms.jsonl", "6", [], "ACCEPT"),
    ("results/P02/seeds/dkms_fast.jsonl", "6", [], "ACCEPT"),
    ("results/P02/seeds/order3.jsonl", "6", [], "ACCEPT"),
]
def certs(path):
    out = []
    for line in open(REPO + path):
        if line.strip():
            r = json.loads(line)
            out.append(json.dumps({"elements": r["elements"]}))
    return out
res = {}
for path, size, extra, expect in JOBS:
    if not os.path.exists(REPO + path):
        res[path] = "MISSING"; continue
    lines = certs(path)
    data = ("\n".join(lines) + "\n").encode()
    row = {"n": len(lines), "expect": expect}
    for name, cmd in (("A", A), ("B", B)):
        t = time.time()
        p = subprocess.run(cmd + ["--stream", "--quiet", "--size", size] + extra + ["-"], input=data, capture_output=True)
        sums = [json.loads(l.split(" ", 1)[1]) for l in p.stdout.decode().splitlines() if l.startswith("P02_SUMMARY ")]
        verd = collections.Counter(s.get("verdict") for s in sums)
        ns = collections.Counter(json.dumps(s.get("nonsquare_list")) for s in sums)
        row[name] = {"exit": p.returncode, "summaries": len(sums), "verdicts": dict(verd),
                     "nonsquare_patterns": dict(ns.most_common(4)), "sec": round(time.time() - t, 1)}
    res[path] = row
    print(path, json.dumps(row), flush=True)
json.dump(res, open(SP + "/run_verifiers.json", "w"), indent=1)
