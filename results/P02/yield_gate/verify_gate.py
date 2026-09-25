#!/usr/bin/env python3
"""Step 4 of the P02 yield gate: run BOTH repository verifiers on the stored objects.

  * every almost-septuple in corpus/almost_septuples.jsonl, as the 7-set Q + [x, y]
    (expected: REJECT from both, NOT_SQUARE at exactly one pair, which is (6, 7));
  * every sextuple in corpus/sextuples.jsonl and every line of every seed file
    results/P02/seeds/*.jsonl (not *.units/runs/pairs) (expected: ACCEPT from both);
  * every quintuple_multi record, and the 10 largest quadruple graphs (base, base + [x], pairs [x, y]
    with the edge set) (expected: accept, accept, accept iff an edge);
  * the sextuples found by the miner itself (not from seed files / known.py) and the almost-septuples,
    each with the full (non-quiet) output of both verifiers under the default options, --strict and
    --positive, saved to verify/objects/.

Verifier B is built from verifiers/p02_verify.c into the path given by --bin (default: build in
$TMPDIR).  Outputs: verify/verify_summary.json and verify/*.txt.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path

GATE = Path(__file__).resolve().parent
R = GATE.parent
REPO = R.parent.parent
VA = [sys.executable, str(REPO / "verifiers" / "p02_verify.py")]
OUT = GATE / "verify"


def jl(path):
    with open(path) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def summaries(text):
    return [json.loads(l.split(" ", 1)[1]) for l in text.splitlines() if l.startswith("P02_SUMMARY ")]


def run(cmd, data):
    p = subprocess.run(cmd, input=data.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def stream_check(name, lines, size, vb, opts=()):
    """lines: list of JSON certificate strings.  Returns per-verifier verdict counts, and the
    per-line verdict pairs."""
    data = "".join(l + "\n" for l in lines)
    res = {}
    per = {}
    for tag, cmd in (("A", VA), ("B", [vb])):
        rc, so, se = run(cmd + ["--stream", "--size", str(size), "--quiet"] + list(opts) + ["-"], data)
        sm = summaries(so)
        (OUT / ("%s_%s%s.txt" % (name, tag, "".join(o.replace("-", "_") for o in opts)))).write_text(so + se)
        res[tag] = {"exit": rc, "certificates": len(sm), "verdicts": dict(Counter(s["verdict"] for s in sm))}
        per[tag] = sm
    return res, per


def full_check(name, elements, size, vb):
    """The full output of both verifiers under default, --strict, --positive."""
    cert = json.dumps({"elements": elements})
    d = OUT / "objects"
    d.mkdir(exist_ok=True)
    (d / ("%s.cert.json" % name)).write_text(cert + "\n")
    res = {}
    for opts in ((), ("--strict",), ("--positive",)):
        for tag, cmd in (("A", VA), ("B", [vb])):
            rc, so, se = run(cmd + ["--size", str(size)] + list(opts) + ["-"], cert)
            (d / ("%s_%s%s.txt" % (name, tag, "".join(o.replace("-", "_") for o in opts)))).write_text(so + se)
            s = summaries(so)
            res["%s%s" % (tag, "".join(opts))] = {"exit": rc, "verdict": s[-1]["verdict"] if s else None,
                                                  "nonsquare": s[-1].get("nonsquare_list") if s else None,
                                                  "flags": s[-1].get("flags") if s else None}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", default=None)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    src = REPO / "verifiers" / "p02_verify.c"
    vb = a.bin or os.path.join(tempfile.gettempdir(), "p02_verify_gate")
    subprocess.run(["gcc", "-O2", "-std=c99", "-o", vb, str(src), "-lgmp"], check=True)
    summ = {"verifier_A": "verifiers/p02_verify.py sha256 " + hashlib.sha256((REPO / "verifiers/p02_verify.py").read_bytes()).hexdigest(),
            "verifier_B": "gcc -O2 -std=c99 -o %s verifiers/p02_verify.c -lgmp; source sha256 %s; binary sha256 %s"
            % (vb, hashlib.sha256(src.read_bytes()).hexdigest(), hashlib.sha256(Path(vb).read_bytes()).hexdigest())}
    ok = True

    # almost-septuples
    alm = jl(R / "corpus" / "almost_septuples.jsonl")
    lines = [json.dumps({"elements": list(r["quintuple"]) + [r["x"], r["y"]]}) for r in alm]
    res, per = stream_check("almost_septuples", lines, 7, vb)
    exact = 0
    for sa, sb in zip(per["A"], per["B"]):
        good = all(s["verdict"] == "REJECT" and s.get("nonsquare_list") == [[6, 7]] for s in (sa, sb))
        exact += good
    res["reject_at_exactly_6_7_both"] = exact
    res["records"] = len(alm)
    res["ok"] = exact == len(alm)
    ok &= res["ok"]
    summ["almost_septuples"] = res
    for i, r in enumerate(alm):
        summ.setdefault("almost_full", {})[r["key"]] = full_check("almost_%d" % i, list(r["quintuple"]) + [r["x"], r["y"]], 7, vb)

    # sextuples: corpus and seed files (default and --strict)
    for name, path in [("corpus_sextuples", R / "corpus" / "sextuples.jsonl")] + [
            ("seeds_" + p.stem, p) for p in sorted((R / "seeds").glob("*.jsonl"))
            if not any(p.name.endswith(s) for s in (".units.jsonl", ".runs.jsonl", ".pairs.jsonl"))]:
        recs = jl(path)
        if not recs:
            summ[name] = {"records": 0}
            continue
        lines = [json.dumps({"elements": r["elements"]}) for r in recs]
        res, _ = stream_check(name, lines, 6, vb)
        res_s, _ = stream_check(name, lines, 6, vb, ("--strict",))
        res["strict"] = res_s
        res["records"] = len(recs)
        res["ok"] = all(res[t]["verdicts"].get("ACCEPT", 0) + res[t]["verdicts"].get("ACCEPT_ZERO_SQUARE", 0) == len(recs)
                        for t in ("A", "B")) and res["A"]["verdicts"] == res["B"]["verdicts"]
        ok &= res["ok"]
        summ[name] = res

    # miner-found sextuples: full output
    sext = jl(R / "corpus" / "sextuples.jsonl")
    mf = [r for r in sext if r["provenance"].get("source") not in ("seedfile", "known.py")]
    summ["miner_found_sextuples"] = {}
    for i, r in enumerate(mf):
        summ["miner_found_sextuples"][r["key"]] = full_check("sextuple_miner_%d" % i, r["elements"], 6, vb)

    # quintuples_multi and the largest quadruple graphs
    def graph_certs(base, X, edges_expected):
        certs, exp = [json.dumps({"elements": base})], ["accept"]
        for x in X:
            certs.append(json.dumps({"elements": list(base) + [x]}))
            exp.append("accept")
        for i in range(len(X)):
            for j in range(i + 1, len(X)):
                certs.append(json.dumps({"elements": [X[i], X[j]]}))
                exp.append("accept" if (i, j) in edges_expected else "reject")
        return certs, exp

    def check_graph(name, base, X, edges):
        certs, exp = graph_certs(base, X, edges)
        good = True
        verdicts = {}
        for tag, cmd in (("A", VA), ("B", [vb])):
            rc, so, se = run(cmd + ["--stream", "--size", "any", "--quiet", "-"], "".join(c + "\n" for c in certs))
            sm = summaries(so)
            got = ["accept" if s["verdict"].startswith("ACCEPT") else "reject" for s in sm]
            good &= got == exp
            verdicts[tag] = dict(Counter(s["verdict"] for s in sm))
        return {"certificates": len(certs), "as_expected_both": good, "verdicts": verdicts}

    qm = jl(R / "corpus" / "quintuples_multi.jsonl") if (R / "corpus" / "quintuples_multi.jsonl").exists() else []
    summ["quintuples_multi"] = {}
    for r in qm:
        X = r["extensions"]
        sp = {tuple(p) for p in r.get("square_pairs", [])}
        res = check_graph("qm", r["quintuple"], X, sp)
        ok &= res["as_expected_both"]
        summ["quintuples_multi"][r["key"]] = res
    qg = jl(R / "corpus" / "quadruple_graphs.jsonl")
    top = sorted(qg, key=lambda r: (-r["n_extensions"], -r["n_edges"], r["key"]))[:10]
    summ["quadruple_graphs_top10"] = {}
    for r in top:
        res = check_graph("qg", r["quadruple"], r["extensions"], {tuple(e) for e in r["edges"]})
        ok &= res["as_expected_both"]
        summ["quadruple_graphs_top10"][r["key"]] = res

    # candidates directory: re-verify every 7-set file present
    cand = R / "candidates"
    summ["candidates"] = {}
    if cand.exists():
        for p in sorted(cand.glob("*.json")):
            if p.name.endswith(".cert.json"):
                el = json.loads(p.read_text()).get("elements")
                if el:
                    summ["candidates"][p.name] = full_check("candidate_" + p.stem, el, 7, vb)
    summ["all_ok"] = bool(ok)
    (OUT / "verify_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: (v if k in ("all_ok", "verifier_A", "verifier_B") else
                          ({kk: vv for kk, vv in v.items() if kk in ("records", "ok", "A", "B", "reject_at_exactly_6_7_both")}
                           if isinstance(v, dict) and "records" in v else len(v) if isinstance(v, dict) else v))
                      for k, v in summ.items()}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
