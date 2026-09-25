#!/usr/bin/env python3
"""Step 4 of the P02 yield gate: BOTH repository verifiers on the stored objects (read-only on the stores).

Verifier A: python3 verifiers/p02_verify.py.  Verifier B: built here from verifiers/p02_verify.c with
`gcc -O2 -std=c99 -o BIN verifiers/p02_verify.c -lgmp` (BIN = --bin, default in the session scratchpad).

Stream checks (--quiet; the per-certificate P02_SUMMARY lines are compared):
  * every almost-septuple of corpus/almost_septuples.jsonl as the 7-set Q + [x, y]: expected REJECT from
    both, NOT_SQUARE at exactly the pair (6, 7);
  * every sextuple of corpus/sextuples.jsonl and every line of every seed file results/P02/seeds/*.jsonl
    (not *.units/runs/pairs) and of the targeted search's seed file: expected ACCEPT from both, also
    under --strict;
  * every quintuple_multi record, and the quadruple graphs with the most extensions / edges: base,
    base + [x] accepted, [x, y] accepted iff an edge.
Full outputs (default, --strict, --positive; saved under verify/objects/):
  * every almost-septuple;
  * every sextuple found by a miner itself (source miner:* or clique), from any run;
  * a seeded random sample (SAMPLE, seed 20260925) of the stored sextuples;
  * every file in results/P02/candidates/ with elements.
Outputs: verify/verify_summary.json and verify/*.txt.
"""
import argparse
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

GATE = Path(__file__).resolve().parent
R = GATE.parent
REPO = R.parent.parent
VA = [sys.executable, str(REPO / "verifiers" / "p02_verify.py")]
OUT = GATE / "verify"
SAMPLE = 60
SCRATCH_BIN = "/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/gate2/p02_verify_B"


def jl(path):
    try:
        with open(path) as fh:
            return [json.loads(l) for l in fh if l.strip()]
    except FileNotFoundError:
        return []


def summaries(text):
    return [json.loads(l.split(" ", 1)[1]) for l in text.splitlines() if l.startswith("P02_SUMMARY ")]


def run(cmd, data):
    p = subprocess.run(cmd, input=data.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def stream_check(name, lines, size, vb, opts=()):
    data = "".join(l + "\n" for l in lines)
    res, per = {}, {}
    for tag, cmd in (("A", VA), ("B", [vb])):
        rc, so, se = run(cmd + ["--stream", "--size", str(size), "--quiet"] + list(opts) + ["-"], data)
        sm = summaries(so)
        (OUT / ("%s_%s%s.txt" % (name, tag, "".join(o.replace("-", "_") for o in opts)))).write_text(so + se)
        res[tag] = {"exit": rc, "certificates": len(sm), "verdicts": dict(Counter(s["verdict"] for s in sm))}
        per[tag] = sm
    return res, per


def full_check(name, elements, size, vb):
    cert = json.dumps({"elements": list(elements)})
    d = OUT / "objects"
    d.mkdir(exist_ok=True)
    (d / ("%s.cert.json" % name)).write_text(cert + "\n")
    res = {"sha256_cert": hashlib.sha256((cert + "\n").encode()).hexdigest()}
    for opts in ((), ("--strict",), ("--positive",)):
        for tag, cmd in (("A", VA), ("B", [vb])):
            rc, so, se = run(cmd + ["--size", str(size)] + list(opts) + ["-"], cert)
            (d / ("%s_%s%s.txt" % (name, tag, "".join(o.replace("-", "_") for o in opts)))).write_text(so + se)
            s = summaries(so)
            res["%s%s" % (tag, "".join(opts))] = {"exit": rc, "verdict": s[-1]["verdict"] if s else None,
                                                  "nonsquare": s[-1].get("nonsquare_list") if s else None,
                                                  "flags": s[-1].get("flags") if s else None}
    return res


def graph_check(base, X, edges, vb):
    certs, exp = [json.dumps({"elements": list(base)})], ["accept"]
    for x in X:
        certs.append(json.dumps({"elements": list(base) + [x]}))
        exp.append("accept")
    for i in range(len(X)):
        for j in range(i + 1, len(X)):
            certs.append(json.dumps({"elements": [X[i], X[j]]}))
            exp.append("accept" if (i, j) in edges else "reject")
    good, verdicts = True, {}
    for tag, cmd in (("A", VA), ("B", [vb])):
        rc, so, se = run(cmd + ["--stream", "--size", "any", "--quiet", "-"], "".join(c + "\n" for c in certs))
        sm = summaries(so)
        got = ["accept" if s["verdict"].startswith("ACCEPT") else "reject" for s in sm]
        good &= got == exp
        verdicts[tag] = dict(Counter(s["verdict"] for s in sm))
    return {"certificates": len(certs), "as_expected_both": good, "verdicts": verdicts}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", default=SCRATCH_BIN)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    src = REPO / "verifiers" / "p02_verify.c"
    vb = a.bin
    Path(vb).parent.mkdir(parents=True, exist_ok=True)
    build = ["gcc", "-O2", "-std=c99", "-o", vb, str(src), "-lgmp"]
    subprocess.run(build, check=True)
    summ = {"verifier_A": "verifiers/p02_verify.py sha256 %s" % hashlib.sha256(
                (REPO / "verifiers/p02_verify.py").read_bytes()).hexdigest(),
            "verifier_B": {"build": " ".join(build), "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
                           "binary_sha256": hashlib.sha256(Path(vb).read_bytes()).hexdigest()}}
    ok = True

    # ---- almost-septuples: stream + full
    alm = jl(R / "corpus" / "almost_septuples.jsonl")
    lines = [json.dumps({"elements": list(r["quintuple"]) + [r["x"], r["y"]]}) for r in alm]
    res, per = stream_check("almost_septuples", lines, 7, vb)
    exact = sum(1 for sa, sb in zip(per["A"], per["B"])
                if all(s["verdict"] == "REJECT" and s.get("nonsquare_list") == [[6, 7]] for s in (sa, sb)))
    res.update({"records": len(alm), "reject_at_exactly_6_7_both": exact,
                "ok": exact == len(alm) and len(per["A"]) == len(per["B"]) == len(alm)})
    ok &= res["ok"]
    summ["almost_septuples"] = res
    summ["almost_full"] = {}
    for i, r in enumerate(alm):
        f = full_check("almost_%02d" % i, list(r["quintuple"]) + [r["x"], r["y"]], 7, vb)
        f["key"] = r["key"]
        f["ok"] = all(f[k]["verdict"] == "REJECT" and f[k]["nonsquare"] == [[6, 7]] for k in ("A", "B", "A--strict", "B--strict"))
        ok &= f["ok"]
        summ["almost_full"]["almost_%02d" % i] = f

    # ---- sextuples: corpus, seed files, typeab seeds (stream, default and --strict)
    sources = [("corpus_sextuples", R / "corpus" / "sextuples.jsonl")] + [
        ("seeds_" + p.stem, p) for p in sorted((R / "seeds").glob("*.jsonl"))
        if not any(p.name.endswith(s) for s in (".units.jsonl", ".runs.jsonl", ".pairs.jsonl"))]
    for name, path in sources:
        recs = [r for r in jl(path) if r.get("type", "sextuple") == "sextuple"]
        if not recs:
            summ[name] = {"records": 0, "ok": True}
            continue
        lines = [json.dumps({"elements": r["elements"]}) for r in recs]
        res, _ = stream_check(name, lines, 6, vb)
        res_s, _ = stream_check(name, lines, 6, vb, ("--strict",))
        res["strict"] = res_s
        res["records"] = len(recs)
        res["ok"] = all(res[t]["verdicts"].get("ACCEPT", 0) + res[t]["verdicts"].get("ACCEPT_ZERO_SQUARE", 0) == len(recs)
                        for t in ("A", "B")) and res["A"]["verdicts"] == res["B"]["verdicts"] \
            and res_s["A"]["verdicts"] == res_s["B"]["verdicts"]
        res["zero_square_or_strict_reject"] = {t: len(recs) - res_s[t]["verdicts"].get("ACCEPT", 0) for t in ("A", "B")}
        ok &= res["ok"]
        summ[name] = res
    ts = [r for r in jl(GATE / "seeds_typeab.jsonl") if r["type"] == "sextuple"]
    if ts:
        res, _ = stream_check("typeab_seed_sextuples", [json.dumps({"elements": r["elements"]}) for r in ts], 6, vb, ("--strict",))
        res["records"] = len(ts)
        res["ok"] = all(res[t]["verdicts"].get("ACCEPT", 0) == len(ts) for t in ("A", "B"))
        ok &= res["ok"]
        summ["typeab_seed_sextuples_strict"] = res

    # ---- full outputs: miner-found sextuples, and a random sample
    sext = jl(R / "corpus" / "sextuples.jsonl")
    mf = [r for r in sext if r["provenance"].get("source") not in ("seedfile", "known.py")]
    summ["miner_found_sextuples_full"] = {}
    for i, r in enumerate(mf):
        f = full_check("sextuple_found_%03d" % i, r["elements"], 6, vb)
        f.update({"key": r["key"], "source": r["provenance"].get("source"),
                  "search_id": r["provenance"].get("search_id"), "unit_index": r["provenance"].get("unit_index")})
        f["ok"] = all(f[k]["verdict"] == "ACCEPT" for k in ("A", "B", "A--strict", "B--strict"))
        ok &= f["ok"]
        summ["miner_found_sextuples_full"]["sextuple_found_%03d" % i] = f
    rng = random.Random(20260925)
    pick = sorted(rng.sample(range(len(sext)), min(SAMPLE, len(sext))))
    summ["random_sample_full"] = {"seed": 20260925, "size": len(pick), "of": len(sext), "indices": pick, "results": {}}
    for i in pick:
        r = sext[i]
        f = full_check("sextuple_sample_%05d" % i, r["elements"], 6, vb)
        f.update({"key": r["key"], "source": r["provenance"].get("source")})
        f["ok"] = all(f[k]["verdict"] == "ACCEPT" for k in ("A", "B", "A--strict", "B--strict"))
        ok &= f["ok"]
        summ["random_sample_full"]["results"]["%05d" % i] = f
    summ["random_sample_full"]["all_ok"] = all(v["ok"] for v in summ["random_sample_full"]["results"].values())

    # ---- quintuples_multi and quadruple graphs
    summ["quintuples_multi"] = {}
    for r in jl(R / "corpus" / "quintuples_multi.jsonl"):
        X = r["extensions"]
        sp = set()
        for p in r.get("square_pairs", []):
            if isinstance(p[0], int):
                sp.add(tuple(p))
            else:
                sp.add((X.index(p[0]), X.index(p[1])))
        res = graph_check(r["quintuple"], X, sp, vb)
        ok &= res["as_expected_both"]
        summ["quintuples_multi"][r["key"]] = res
    qg = jl(R / "corpus" / "quadruple_graphs.jsonl")
    top = sorted(qg, key=lambda r: (-r["n_extensions"], -r["n_edges"], r["key"]))[:12]
    top += [r for r in sorted(qg, key=lambda r: (-r["n_edges"], -r["n_extensions"], r["key"]))[:8] if r not in top]
    summ["quadruple_graphs_checked"] = {}
    for r in top:
        res = graph_check(r["quadruple"], r["extensions"], {tuple(e) for e in r["edges"]}, vb)
        ok &= res["as_expected_both"]
        summ["quadruple_graphs_checked"][r["key"]] = res

    # ---- candidates
    summ["candidates"] = {}
    cand = R / "candidates"
    if cand.exists():
        for p in sorted(cand.glob("*.json")):
            try:
                el = json.loads(p.read_text()).get("elements")
            except ValueError:
                el = None
            if el:
                summ["candidates"][p.name] = full_check("candidate_" + p.stem, el, len(el), vb)
    summ["all_ok"] = bool(ok)
    (OUT / "verify_summary.json").write_text(json.dumps(summ, indent=1))
    brief = {"all_ok": summ["all_ok"], "almost": summ["almost_septuples"],
             "sextuple_sources": {k: {kk: summ[k].get(kk) for kk in ("records", "ok")} for k, _ in sources},
             "miner_found_full": {k: v["ok"] for k, v in summ["miner_found_sextuples_full"].items()},
             "random_sample": {"size": len(pick), "all_ok": summ["random_sample_full"]["all_ok"]},
             "quintuples_multi": len(summ["quintuples_multi"]),
             "quadruple_graphs_checked": {k: v["as_expected_both"] for k, v in summ["quadruple_graphs_checked"].items()},
             "candidates": list(summ["candidates"])}
    print(json.dumps(brief, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
