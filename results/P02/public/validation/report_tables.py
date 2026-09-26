#!/usr/bin/env python3
"""Markdown tables for VALIDATION.md from summary_validation.json (written by analyze_pub.py) and the
CPU samples of logs/cpu_samples.tsv.  Prints to stdout; VALIDATION.md quotes the output.

    python3 results/P02/public/validation/report_tables.py > results/P02/public/validation/tables.md
"""
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]


def rng(d, nd=1):
    if not d:
        return "–"
    if d["min"] == d["max"]:
        return "%.*f" % (nd, d["min"])
    return "%.*f–%.*f" % (nd, d["min"], nd, d["max"])


def main():
    S = json.loads((HERE / "summary_validation.json").read_text())
    alm = {json.loads(l)["id"]: json.loads(l) for l in open(REPO / "results/P02/public/almost_septuples_public.jsonl")}
    R = json.load(gzip.open(HERE / "reproduction.json.gz", "rt"))
    out = []
    w = out.append

    # coverage per run
    w("### Coverage per run\n")
    w("| run | hubs in list | done | timeout / error | pending | records | certified | ranks (certified) | radius min / median / max | points | pairs sieved | edges R / other | K3 | K4 − e | K4 | multi | hub s (records) | hub s (driver) |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for run, c in S["coverage"].items():
        st = c["status"]
        rad = c["radius"]
        w("| `%s` | %d | %d | %d / %d | %d | %d | %d | %s | %s | %s | %.3g | %s / %s | %d | %d | %d | %d | %.0f | %.0f |" % (
            run, c["hubs_in_list"], st.get("done", 0), st.get("timeout", 0), st.get("error", 0), c["pending"],
            c["records"], c["certified"], ", ".join("%s: %s" % kv for kv in c["ranks_certified"].items()),
            ("%.1f / %.1f / %.1f" % (rad["min"], rad["median"], rad["max"])) if rad else "–",
            "{:,}".format(c["points"]), c["pairs_sieved"], "{:,}".format(c["edges_R"]), c["edges_other"],
            c["K3"], c["K4_minus_edge"], c["K4"], c["quintuple_multi"], c["hub_seconds_records"], c["hub_seconds_driver"]))
    w("")

    # reproduction table
    w("### Reproduction of the 37 public almost-septuples (K4 − e on the hubs T ⊂ Q)\n")
    w("Columns: *Q hubs* = the 10 sub-triples inside Q, processed (certified); *records* = per-hub records over all runs "
      "(the 5 `known.py` objects have several); *exp / rep / miss* = records on which the object is expected "
      "(certified, all four non-hub elements with ĥ ≤ radius) / on which it was found / expected but not found; "
      "*ĥ max* = the largest canonical height of the four non-hub elements on E_T, range over the records "
      "(computed independently with `ellheight`); *radius* = coverage radius range; *Q±x sextuples* = the two sextuples "
      "Q + x and Q + y as K3: on the Q hubs exp/rep, and on the 20 hubs meeting x or y processed hubs, exp/rep.\n")
    w("| # | id | source (first label) | signs | known.py | Q hubs (cert.) | records | exp / rep / miss | ĥ max | radius | runs | Q+x, Q+y on Q hubs exp / rep | x/y hubs: processed, exp / rep |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    def label(A):
        st = [x for x in A["sources"] if x["source"] == "ratio_stated"]
        rb = [x for x in A["sources"] if x["source"] == "rathbun_implied"]
        parts = []
        if A.get("known_as"):
            kn = A["known_as"]
            parts.append("known.py: " + ("DKP quadruple + 2 (%s)" % A["id"][:4] if kn.startswith("derived") else kn))
        if st:
            parts.append("ratio.html #%d (%s)" % (st[0]["ordinal"], st[0]["context"].replace(
                "Dujella, Kazalicki & Petricevic 2018", "DKP 2018").replace(" (page ref. [349])", "")))
        elif any(x["source"] == "ratio_implied" for x in A["sources"]):
            parts.append("ratio.html (implied)")
        if rb:
            parts.append("Rathbun rows %s/%s%s" % (rb[0]["rows_x"][0], rb[0]["rows_y"][0],
                                                   " (Q up to sign)" if rb[0].get("cross_sign") else ""))
        return "; ".join(parts)

    def order(e):
        A = alm[e["id"]]
        st = [x for x in A["sources"] if x["source"] == "ratio_stated"]
        rb = [x for x in A["sources"] if x["source"] == "rathbun_implied"]
        return (0 if e["in_known_py"] else 1, 0 if st else 1, st[0]["ordinal"] if st else 0,
                min(rb[0]["rows_x"][0], rb[0]["rows_y"][0]) if rb else 0)

    rows = sorted(R, key=order)
    for i, e in enumerate(rows, 1):
        s = e["summary"]["almost_on_Q_hubs"]
        sq = e["summary"]["sextuples_on_Q_hubs"]
        sx = e["summary"]["sextuples_on_xy_hubs"]
        A = alm[e["id"]]
        lab = label(A)
        signs = "same" if A["signs"]["same_sign"] else "mixed"
        runs = sorted(set(s["runs"]))
        w("| %d | `%s` | %s | %s | %s | %d (%d) | %d | %d / %d / %d | %s | %s | %s | %d / %d | %d, %d / %d |" % (
            i, e["id"], lab, signs, "yes" if e["in_known_py"] else "no", s["processed"], s["certified"], s["records"],
            s["expected"], s["reproduced"], s["missing"], rng(s["max_height_of_non_hub_elements"], 2),
            rng(s["radius"], 0), ", ".join(runs) if len(runs) <= 2 else "%d runs" % len(runs),
            sq["expected"], sq["reproduced"], sx["processed"], sx["expected"], sx["reproduced"]))
    w("")
    # not reproduced
    nr = [(e["id"], t) for e in R for t in e["summary"]["almost_on_Q_hubs"]["hubs_not_reproduced"]]
    w("Not reproduced on a processed Q hub: %d record(s)%s\n" % (len(nr), "" if not nr else ": " + "; ".join(
        "%s on %s (%s): %s" % (i, t[0], t[1], t[2]) for i, t in nr)))

    # CPU
    samp = defaultdict(list)
    p = HERE / "logs" / "cpu_samples.tsv"
    if p.exists():
        for line in p.read_text().splitlines():
            f = line.split("\t")
            if len(f) < 8 or not f[7].startswith("python3"):
                continue
            tck = int(f[2])
            tot = sum(int(v) for v in f[3:7]) / tck
            samp[(f[1], f[7][:90])].append((f[0], tot))
    w("### CPU (last sample of each process of this validation: own + waited-for children CPU seconds)\n")
    w("| pid | command | first sample | last sample | CPU s |")
    w("|---|---|---|---|---|")
    tot = 0.0
    for (pid, cmd), v in sorted(samp.items(), key=lambda kv: kv[1][0][0]):
        w("| %s | `%s` | %s | %s | %.0f |" % (pid, cmd, v[0][0], v[-1][0], v[-1][1]))
        tot += v[-1][1]
    w("| | **total** | | | **%.0f** (%.2f CPU-h) |" % (tot, tot / 3600))
    print("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
