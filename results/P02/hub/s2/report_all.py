#!/usr/bin/env python3
"""Tables over every hub run of both campaigns, for research/P02_HUB_SEARCH.md.

    python3 results/P02/hub/s2/report_all.py > <scratch>/tables_all.md
        # also writes results/P02/hub/s2/hub_table_all.tsv (one row per per-hub record)
        #         and results/P02/hub/s2/coverage_all.json (per hub: best certified radius; per class summaries;
        #             every K4-e record; the distinct almost-septuples with their certificates)

Reads only the per-hub records results/P02/hub/runs/<run>/hubs/<hub_id>.json and the hub lists (for the source
tags: results/P02/hub/hubs_*.jsonl[.gz], results/P02/hub/s2/hubs_*.jsonl).  Writes nothing outside
results/P02/hub/s2/.

Hub classes (from the source tags of the hub lists):
  tier0   a sub-triple of one of the 5 known almost-septuples (tag almost:<name>:Q inside Q, or :Q+x/y);
  tier1   a sub-triple of a known.py sextuple, not tier 0;
  corpus  a sub-triple of a corpus sextuple (campaign-1 `corpus`, s2 `miner_*`);
  order4  an order-4 triple (runs order4, s2_o4k, s2_o4k1, s2_o4k2).
"""
import csv
import glob
import gzip
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
HUB = REPO / "results" / "P02" / "hub"
S2 = HUB / "s2"
FIRST = ["tier01", "tier01u", "corpus", "deep", "order4"]


def load_list(p):
    op = gzip.open if str(p).endswith(".gz") else open
    with op(p, "rt") as fh:
        for line in fh:
            if line.strip():
                d = json.loads(line)
                if d.get("type") != "hub_list_meta":
                    yield d


def hub_tags():
    tags = defaultdict(lambda: {"tiers": set(), "sources": set()})
    files = sorted(glob.glob(str(HUB / "hubs_*.jsonl"))) + [str(HUB / "hubs_corpus.jsonl.gz")] \
        + sorted(glob.glob(str(S2 / "hubs_*.jsonl")))
    for f in files:
        if not Path(f).exists():
            continue
        for h in load_list(f):
            t = tags[h["hub_id"]]
            if h.get("tier") is not None:
                t["tiers"].add(h["tier"])
            for s in h.get("sources") or []:
                t["sources"].add(s)
    return tags


def hub_class(hid, run, tags):
    src = tags.get(hid, {}).get("sources", set())
    if run == "order4" or run.startswith("s2_o4k"):
        return "order4"
    if any(s.startswith("almost:") for s in src):
        return "tier0"
    if any(s.startswith("known_sextuple:") for s in src):
        return "tier1"
    return "corpus"


def almost_membership(hid, tags):
    """[(almost-septuple name, 'Q' or 'Q+x/y')] for a tier-0 hub."""
    out = []
    for s in tags.get(hid, {}).get("sources", set()):
        if s.startswith("almost:"):
            name, where = s[len("almost:"):].rsplit(":", 1)
            out.append((name, where))
    return sorted(set(out))


def short_almost(name):
    if "seed 1" in name:
        return "seed 1"
    if "seed 2" in name:
        return "seed 2"
    if "seed 3" in name:
        return "seed 3"
    if "17577/1760, 551/3080" in name and "551/3080, 10989/280" in name:
        return "DKP a"
    if "551/3080, 10989/280" in name and "19035/9856, 10989/280" in name:
        return "DKP b"
    return name[:40]


def fin(x):
    return isinstance(x, (int, float)) and math.isfinite(x)


def fmt(x, nd=1):
    if x is None:
        return "–"
    if isinstance(x, float) and not math.isfinite(x):
        return "∞"
    if isinstance(x, float):
        return ("%%.%df" % nd) % x
    return str(x)


def mmm(xs, nd=1):
    xs = sorted(xs)
    if not xs:
        return "–"
    return " / ".join(fmt(float(v), nd) for v in (xs[0], statistics.median(xs), xs[-1]))


def main():
    tags = hub_tags()
    runs = sorted({Path(p).name for p in glob.glob(str(HUB / "runs" / "*"))},
                  key=lambda r: (not r in FIRST, FIRST.index(r) if r in FIRST else 0, r))
    recs = []
    for run in runs:
        for f in sorted(glob.glob(str(HUB / "runs" / run / "hubs" / "*.json"))):
            r = json.loads(Path(f).read_text())
            # a rank-0 hub (finite coset) stores its radius as the string "inf"
            if r.get("coverage_radius") == "inf":
                r["coverage_radius"] = math.inf
            recs.append((run, r))
    # ------------------------------------------------------------------ per run
    print("### Per run (every record)\n")
    print("| run | records | certified | ranks | points | pairs sieved | edges R / other | K3 | K4−e | K4 | multi | "
          "certified radius min / median / max | hub CPU s |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    tot = Counter()
    rows = []
    for run in runs:
        rr = [r for rn, r in recs if rn == run]
        t = Counter()
        radii = []
        ranks = Counter()
        for r in rr:
            t["records"] += 1
            t["certified"] += bool(r.get("certified"))
            t["points"] += r.get("n_points") or 0
            t["pairs"] += (r.get("sieve") or {}).get("pairs_total", 0) or 0
            e = r.get("edges") or {}
            t["R"] += e.get("R_edges", 0) or 0
            t["other"] += e.get("other", 0) or 0
            for k in ("K3", "K4_minus_edge", "K4", "quintuple_multi"):
                t[k] += (r.get("counts") or {}).get(k, 0) or 0
            t["seconds"] += (r.get("timing") or {}).get("total_seconds", 0) or 0
            t["a2"] += bool(r.get("a2_violation"))
            ch = r.get("checks") or {}
            t["R_pred"] += (ch.get("R_pairs") or {}).get("predicted", 0) or 0
            t["R_conf"] += (ch.get("R_pairs") or {}).get("confirmed", 0) or 0
            t["sample_pairs"] += (ch.get("random_sample") or {}).get("pairs", 0) or 0
            t["sample_true"] += (ch.get("random_sample") or {}).get("true", 0) or 0
            t["sample_dropped"] += (ch.get("random_sample") or {}).get("dropped_by_sieve", 0) or 0
            t["false_positives"] += (r.get("sieve") or {}).get("false_positives", 0) or 0
            ranks[r.get("rank")] += 1
            rad = r.get("coverage_radius")
            if r.get("certified") and isinstance(rad, (int, float)):
                radii.append(rad)
        tot.update(t)
        print("| `%s` | %d | %d | %s | %s | %.3g | %s / %s | %d | %d | %d | %d | %s | %.0f |"
              % (run, t["records"], t["certified"], ", ".join("%s: %d" % kv for kv in sorted(ranks.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))),
                 format(t["points"], ","), t["pairs"], format(t["R"], ","), t["other"], t["K3"], t["K4_minus_edge"],
                 t["K4"], t["quintuple_multi"], mmm(radii), t["seconds"]))
    print("| **all** | **%d** | **%d** | | **%s** | **%.3g** | **%s / %s** | **%d** | **%d** | **%d** | **%d** | | **%.0f** |"
          % (tot["records"], tot["certified"], format(tot["points"], ","), tot["pairs"], format(tot["R"], ","),
             tot["other"], tot["K3"], tot["K4_minus_edge"], tot["K4"], tot["quintuple_multi"], tot["seconds"]))
    # by campaign
    print("\n### By campaign\n")
    print("| | campaign 1 | campaign 2 | both |")
    print("|---|---|---|---|")
    camp = {"campaign 1": [(rn, r) for rn, r in recs if rn in FIRST],
            "campaign 2": [(rn, r) for rn, r in recs if rn not in FIRST], "both": recs}
    cols = ["campaign 1", "campaign 2", "both"]

    def row(label, fn):
        print("| %s | %s |" % (label, " | ".join(fn(camp[c]) for c in cols)))
    row("hub records (certified)", lambda L: "%s (%s)" % (format(len(L), ","), format(sum(bool(r.get("certified")) for _, r in L), ",")))
    row("distinct hubs (certified)", lambda L: "%s (%s)" % (format(len({r["hub_id"] for _, r in L}), ","),
                                                         format(len({r["hub_id"] for _, r in L if r.get("certified")}), ",")))
    row("coset points", lambda L: format(sum(r.get("n_points") or 0 for _, r in L), ","))
    row("point pairs sieved", lambda L: "%.3g" % sum((r.get("sieve") or {}).get("pairs_total", 0) or 0 for _, r in L))
    row("edges: R / non-R", lambda L: "%s / %s" % (format(sum((r.get("edges") or {}).get("R_edges", 0) for _, r in L), ","),
                                                   format(sum((r.get("edges") or {}).get("other", 0) for _, r in L), ",")))
    row("K3 records (distinct sextuples)", lambda L: "%s (%d)" % (format(sum(len(r["objects"]["sextuples"]) for _, r in L), ","),
                                                                  len({o["key"] for _, r in L for o in r["objects"]["sextuples"]})))
    row("K4 − e records (distinct almost-septuples)", lambda L: "%d (%d)" % (sum(len(r["objects"]["almost_septuples"]) for _, r in L),
                                                                           len({o["key"] for _, r in L for o in r["objects"]["almost_septuples"]})))
    row("K4 (septuples)", lambda L: "%d" % sum(len(r["objects"]["septuples"]) for _, r in L))
    row("quintuples with ≥ 3 sextuple extensions", lambda L: "%d" % sum(len(r["objects"]["quintuples_multi"]) for _, r in L))
    row("hub time (s)", lambda L: "%.0f" % sum((r.get("timing") or {}).get("total_seconds", 0) or 0 for _, r in L))
    print("\nchecks over all records: R-pairs predicted %d, confirmed %d; random pairs decided exactly %d (%d true), "
          "dropped by the sieve %d; sieve false positives %d; (A2) violations %d"
          % (tot["R_pred"], tot["R_conf"], tot["sample_pairs"], tot["sample_true"], tot["sample_dropped"],
             tot["false_positives"], tot["a2"]))
    # ------------------------------------------------------------------ best coverage per hub
    best = {}
    for run, r in recs:
        hid = r["hub_id"]
        b = best.setdefault(hid, {"hub": r["hub"], "hub_id": hid, "rank": r.get("rank"),
                                  "rank_bounds": r.get("rank_bounds"), "regulator": r.get("regulator"),
                                  "torsion": r.get("torsion_structure"), "class": hub_class(hid, run, tags),
                                  "almost": almost_membership(hid, tags), "runs": [], "best_radius": None,
                                  "best_run": None, "best_N": None, "certified_any": False,
                                  "first_radius": None, "K3_max": 0, "K4e_max": 0, "other_max": 0,
                                  "max_degree": 0})
        b["runs"].append(run)
        rad = r.get("coverage_radius")
        if r.get("certified") and isinstance(rad, (int, float)):
            b["certified_any"] = True
            if b["best_radius"] is None or rad > b["best_radius"]:
                b["best_radius"], b["best_run"], b["best_N"] = rad, run, r.get("n_points")
            if run in FIRST and (b["first_radius"] is None or rad > b["first_radius"]):
                b["first_radius"] = rad
        if b["rank"] is None and r.get("rank") is not None:
            b["rank"] = r.get("rank")
        b["K3_max"] = max(b["K3_max"], (r.get("counts") or {}).get("K3", 0))
        b["K4e_max"] = max(b["K4e_max"], (r.get("counts") or {}).get("K4_minus_edge", 0))
        b["other_max"] = max(b["other_max"], (r.get("edges") or {}).get("other", 0))
        degs = [int(k) for k, v in (r.get("degree_histogram") or {}).items() if v]
        b["max_degree"] = max([b["max_degree"]] + degs)
    print("\n### Distinct hubs and their best certified radius, by class\n")
    print("| class | distinct hubs | certified | ranks (certified) | regulator min / median / max | "
          "best radius min / median / max | gain over campaign 1 (median, hubs rerun in s2) |")
    print("|---|---|---|---|---|---|---|")
    for cls in ("tier0", "tier1", "corpus", "order4"):
        hs = [b for b in best.values() if b["class"] == cls]
        cert = [b for b in hs if b["certified_any"]]
        rk = Counter(b["rank"] for b in cert)
        gains = [b["best_radius"] / b["first_radius"] for b in cert
                 if fin(b["best_radius"]) and fin(b["first_radius"]) and b["first_radius"] > 0
                 and any(x.startswith("s2_") for x in b["runs"]) and b["best_run"].startswith("s2_")]
        print("| %s | %d | %d | %s | %s | %s | %s |"
              % (cls, len(hs), len(cert), ", ".join("%s: %d" % kv for kv in sorted(rk.items())),
                 mmm([b["regulator"] for b in cert if b["regulator"] is not None], 2),
                 mmm([b["best_radius"] for b in cert]),
                 ("%.2f× (%d hubs)" % (statistics.median(gains), len(gains))) if gains else "–"))
    # tier 0 by almost-septuple
    print("\n### Tier 0: the sub-triples of each known almost-septuple (best certified radius over all runs)\n")
    print("| almost-septuple | sub-triples inside Q (certified) | best radius, inside Q: min / median / max | "
          "sub-triples meeting x or y (certified) | best radius: min / median / max | ranks |")
    print("|---|---|---|---|---|---|")
    for nm in ("seed 1", "seed 2", "seed 3", "DKP a", "DKP b"):
        inQ = [b for b in best.values() if any(short_almost(n) == nm and w == "Q" for n, w in b["almost"])]
        xy = [b for b in best.values() if any(short_almost(n) == nm and w != "Q" for n, w in b["almost"])]
        rk = Counter(b["rank"] for b in inQ + xy)
        print("| %s | %d (%d) | %s | %d (%d) | %s | %s |"
              % (nm, len(inQ), sum(b["certified_any"] for b in inQ), mmm([b["best_radius"] for b in inQ if b["certified_any"]]),
                 len(xy), sum(b["certified_any"] for b in xy), mmm([b["best_radius"] for b in xy if b["certified_any"]]),
                 ", ".join("r%s: %d" % kv for kv in sorted(rk.items()))))
    # ------------------------------------------------------------------ K4-e
    k4e_rows = []
    distinct = {}
    for run, r in recs:
        for o in (r.get("objects") or {}).get("almost_septuples", []):
            hs = {v["x"]: v["height"] for v in o.get("vertices", [])}
            k4e_rows.append({"run": run, "hub_id": r["hub_id"], "hub": r["hub"], "rank": r.get("rank"),
                             "radius": r.get("coverage_radius"), "key": o["key"], "x": o["x"], "y": o["y"],
                             "h_x": hs.get(o["x"]), "h_y": hs.get(o["y"]), "max_height": o.get("max_height"),
                             "known_as": o.get("known_as"), "R_edges": o.get("R_edges"),
                             "verified": (o.get("verification") or {}).get("ok")})
            d = distinct.setdefault(o["key"], {"quintuple": o["quintuple"], "x": o["x"], "y": o["y"],
                                               "xy_plus_1": o["xy_plus_1"], "known_as": o.get("known_as"),
                                               "hubs": set(), "records": 0, "runs": set(),
                                               "max_height_range": [math.inf, 0.0], "verified_all": True,
                                               "verdicts": set()})
            d["hubs"].add(r["hub_id"])
            d["records"] += 1
            d["runs"].add(run)
            mh = o.get("max_height") or 0.0
            d["max_height_range"] = [min(d["max_height_range"][0], mh), max(d["max_height_range"][1], mh)]
            v = o.get("verification") or {}
            d["verified_all"] &= bool(v.get("ok"))
            for tag in ("A_summary", "B_summary"):
                s = v.get(tag) or {}
                d["verdicts"].add("%s %s %s" % (tag[0], s.get("verdict"), s.get("nonsquare_list")))
    print("\n### The distinct K4 − e (almost-septuples)\n")
    print("| object | Q (as found, up to sign) | x | y | xy + 1 | hubs (records) | max ĥ of the 4 non-hub elements "
          "(min–max over hubs) | verifiers |")
    print("|---|---|---|---|---|---|---|---|")
    for k, d in sorted(distinct.items(), key=lambda kv: short_almost(kv[1]["known_as"] or "")):
        print("| %s | {%s} | %s | %s | %s | %d (%d) | %.2f–%.2f | %s |"
              % (short_almost(d["known_as"] or "NEW"), ", ".join(d["quintuple"]), d["x"], d["y"], d["xy_plus_1"],
                 len(d["hubs"]), d["records"], d["max_height_range"][0], d["max_height_range"][1],
                 "; ".join(sorted(d["verdicts"]))))
    # every tier-0 hub inside Q found its almost-septuple(s)?
    miss = []
    for run, r in recs:
        b = best[r["hub_id"]]
        want = {short_almost(n) for n, w in b["almost"] if w == "Q"}
        got = {short_almost(o.get("known_as") or "") for o in (r.get("objects") or {}).get("almost_septuples", [])}
        if r.get("certified") and want - got:
            miss.append((run, r["hub_id"], sorted(want - got)))
    print("\ncertified records of hubs inside some Q that did not list that Q's almost-septuple: %d %s"
          % (len(miss), miss[:5]))
    # ------------------------------------------------------------------ sextuples
    sx = {}
    for run, r in recs:
        for o in (r.get("objects") or {}).get("sextuples", []):
            d = sx.setdefault(o["key"], {"known_as": o.get("known_as"), "in_corpus": o.get("in_corpus"),
                                         "order3": o.get("order3_R_cycle"), "runs": set(), "hubs": set(),
                                         "verified_all": True})
            d["runs"].add(run)
            d["hubs"].add(r["hub_id"])
            d["in_corpus"] = d["in_corpus"] and o.get("in_corpus")
            d["verified_all"] &= bool((o.get("verification") or {}).get("ok"))
    print("\n### Distinct K3 (sextuples)\n")
    cls = Counter()
    for d in sx.values():
        cls["known.py" if d["known_as"] else ("corpus (not known.py)" if d["in_corpus"] else
                                               ("new to corpus, DKMS 3-cycle" if d["order3"] else "new to corpus, other"))] += 1
    print("distinct %d: %s; all verified by both verifiers in the runs: %s"
          % (len(sx), dict(cls), all(d["verified_all"] for d in sx.values())))
    first_keys = {k for k, d in sx.items() if d["runs"] & set(FIRST)}
    s2_only = {k: d for k, d in sx.items() if not (d["runs"] & set(FIRST))}
    print("found only in s2 runs: %d %s" % (len(s2_only), [(k[:80], d["known_as"], d["in_corpus"], sorted(d["runs"]))
                                                           for k, d in list(s2_only.items())[:10]]))
    # ------------------------------------------------------------------ degrees
    md = max(b["max_degree"] for b in best.values())
    print("\nmax vertex degree over all records: %d, on %d distinct hubs" % (md, sum(1 for b in best.values() if b["max_degree"] == md)))
    # ------------------------------------------------------------------ CPU
    # campaign 1: the hub processes' own timing (the driver adds little); s2: getrusage(RUSAGE_CHILDREN) deltas
    # of lane.py per step (driver + hub processes + hubsieve + verifiers), from cpu_log.jsonl.  The two driver
    # sessions killed by the container restart of 2026-09-25 (~19:21 UTC) never reached cpu_log.jsonl: their
    # finished hubs are counted by their own timing, the hub in flight is not counted (<= 35 s each).
    print("\n### CPU\n")
    first_s = sum((r.get("timing") or {}).get("total_seconds", 0) or 0 for run, r in recs if run in FIRST)
    cpu = [json.loads(l) for l in open(S2 / "cpu_log.jsonl")] if (S2 / "cpu_log.jsonl").exists() else []
    logged = {}
    for c in cpu:
        logged.setdefault(c["run_id"], []).append(c)
    lost = 0.0
    lost_rows = []
    for run in runs:
        if not run.startswith("s2_"):
            continue
        st = json.loads((HUB / "runs" / run / "state.json").read_text())
        sessions = st.get("sessions", [])
        for idx, sess in enumerate(sessions):
            # a session with no "ended_utc" that was followed by another session was killed (restart); count its
            # finished hubs' own timing.  (The last session of a run without "ended_utc" is still running.)
            if sess.get("ended_utc") or idx == len(sessions) - 1:
                continue
            t0 = sess["started_utc"]
            s = sum((r.get("timing") or {}).get("total_seconds", 0) or 0 for rn, r in recs
                    if rn == run and t0 <= (r.get("started_utc") or "") and not any(
                        t0 < s2.get("started_utc", "") <= (r.get("started_utc") or "")
                        for s2 in st["sessions"] if s2 is not sess))
            lost += s
            lost_rows.append((run, t0, round(s, 1)))
    s2_logged = sum(c["cpu_user_s"] + c["cpu_sys_s"] for c in cpu)
    print("| part | CPU s | CPU h |")
    print("|---|---|---|")
    print("| campaign 1 (hub processes' own timing, runs %s) | %.0f | %.2f |" % (", ".join(FIRST), first_s, first_s / 3600))
    by_phase = Counter()
    for c in cpu:
        ph = "s2 phase 1 (2026-09-25)" if c["utc_end"] < "2026-09-26" else "s2 phase 3 (2026-09-26)"
        by_phase[ph] += c["cpu_user_s"] + c["cpu_sys_s"]
    for ph, v in sorted(by_phase.items()):
        print("| %s, cpu_log.jsonl (%d steps) | %.0f | %.2f |"
              % (ph, sum(1 for c in cpu if (c["utc_end"] < "2026-09-26") == ph.startswith("s2 phase 1")), v, v / 3600))
    print("| s2 sessions killed by the restart (finished hubs' own timing: %s) | %.0f | %.2f |"
          % ("; ".join("%s %s" % (r_, s_) for r_, t_, s_ in lost_rows), lost, lost / 3600))
    tot_cpu = first_s + s2_logged + lost
    print("| **total** | **%.0f** | **%.2f** |" % (tot_cpu, tot_cpu / 3600))
    print("\nper s2 step (cpu_log.jsonl):\n")
    print("| UTC end | lane | step | run | exit | wall s | CPU s |")
    print("|---|---|---|---|---|---|---|")
    for c in cpu:
        print("| %s | %s | %s | `%s` | %s | %.0f | %.0f |" % (c["utc_end"][:19], c["lane"], c["step"], c["run_id"], c["exit"],
                                                        c["wall_s"], c["cpu_user_s"] + c["cpu_sys_s"]))
    # ------------------------------------------------------------------ edges vs height (from analyze_s2.py)
    sp = S2 / "summary_s2.json"
    if sp.exists():
        ev = json.loads(sp.read_text())["edges_vs_height"]
        absd = ev["absolute"]

        def merged(classes):
            acc = {}
            for cl in classes:
                for b in absd.get(cl, []):
                    k = tuple(b["bin"])
                    a = acc.setdefault(k, Counter())
                    for f in ("points", "R_edges", "other_edges", "pairs"):
                        a[f] += b[f]
            return [(k, acc[k]) for k in sorted(acc)]
        groups = [("rank 3-7 hubs (tier 0, miner, p4r3, deep2; graph sidecars of campaign 2)",
                   ["rank3", "rank4", "rank5", "rank6", "rank7"]),
                  ("order-4 hubs (rank 1-2: o4k, o4k1)", ["rank1", "rank2"])]
        for title, cl_list in groups:
            rows_ = merged(cl_list)
            if not rows_:
                continue
            print("\n### Edges vs height: %s\n" % title)
            print("| ĥ of the larger end | points | R-edges | R-edges per point | non-R edges | point pairs | "
                  "non-R edges per 10⁹ pairs |")
            print("|---|---|---|---|---|---|---|")
            for (lo, hi), a in rows_:
                print("| [%s, %s) | %s | %s | %s | %d | %.3g | %s |"
                      % (lo, hi, format(a["points"], ","), format(a["R_edges"], ","),
                         fmt(a["R_edges"] / a["points"], 3) if a["points"] else "–", a["other_edges"], a["pairs"],
                         fmt(1e9 * a["other_edges"] / a["pairs"], 3) if a["pairs"] else "–"))
            hi_pairs = sum(a["pairs"] for (lo, hi), a in rows_ if lo >= 50)
            hi_other = sum(a["other_edges"] for (lo, hi), a in rows_ if lo >= 50)
            print("\npairs with larger end at ĥ ≥ 50: %.4g, non-R edges among them: %d" % (hi_pairs, hi_other))
        for key, title in (("nonR_from_records_first_campaign", "campaign 1"), ("nonR_from_records_s2", "campaign 2")):
            d = ev.get(key)
            if not d:
                continue
            bins = d["bins"]
            print("\nnon-R edges of %s (%d records) by the larger end's ĥ (from the records' edge lists): "
                  "inside a K3 of the same hub %s; not inside a K3 %s; largest ĥ not inside a K3: %.2f"
                  % (title, d["hubs"],
                     {"[%s,%s)" % (bins[i], bins[i + 1]): v for i, v in enumerate(d["in_hub_K3"]) if v},
                     {"[%s,%s)" % (bins[i], bins[i + 1]): v for i, v in enumerate(d["not_in_hub_K3"]) if v},
                     d["max_height_not_in_K3"]))
        rel = ev["relative"].get("all", [])
        if rel:
            print("\n### Edges vs height relative to the hub's radius (all campaign-2 graph sidecars)\n")
            print("| ĥ / radius | points | R-edges | non-R edges | point pairs |")
            print("|---|---|---|---|---|")
            for b in rel:
                print("| [%.1f, %.1f) | %s | %s | %d | %.3g |" % (b["bin"][0], b["bin"][1], format(b["points"], ","),
                                                                format(b["R_edges"], ","), b["other_edges"], b["pairs"]))
    # ------------------------------------------------------------------ appendix tables
    by_hub = defaultdict(list)
    for run, r in recs:
        by_hub[r["hub_id"]].append((run, r))

    def rec_cell(run, r):
        rad = r.get("coverage_radius")
        return "%s (%s, N %s)" % (fmt(rad) if r.get("certified") else "no claim", run, format(r.get("n_points") or 0, ","))

    print("\n### Appendix: the 130 tier-0 hubs (every record; best radius in bold)\n")
    print("| hub id | hub | inside Q of / meets x, y of | r | Reg | campaign 1 | campaign 2 | K3 | K4−e | non-R | max deg |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    t0 = sorted((b for b in best.values() if b["class"] == "tier0"),
                key=lambda b: (min((short_almost(n) for n, w in b["almost"]), default=""), -(b["best_radius"] or 0)))
    for b in t0:
        c1 = [(rn, r) for rn, r in by_hub[b["hub_id"]] if rn in FIRST]
        c2 = [(rn, r) for rn, r in by_hub[b["hub_id"]] if rn not in FIRST]

        def cells(lst):
            out = []
            for rn, r in lst:
                s = rec_cell(rn, r)
                if r.get("coverage_radius") == b["best_radius"] and r.get("certified"):
                    s = "**%s**" % s
                out.append(s)
            return "; ".join(out) or "–"
        memb = ", ".join("%s %s" % (short_almost(n), "Q" if w == "Q" else "x/y") for n, w in b["almost"])
        print("| `%s` | {%s} | %s | %s | %.1f | %s | %s | %d | %d | %d | %d |"
              % (b["hub_id"], ", ".join(b["hub"]), memb, b["rank"], b["regulator"] or 0, cells(c1), cells(c2),
                 b["K3_max"], b["K4e_max"], b["other_max"], b["max_degree"]))
    print("\n### Appendix: the other campaign-2 hubs (miner, order-4, deepening)\n")
    print("| run | hub id | hub | r | Reg | tors | N | radius | R / other edges | K3 | K4−e | max deg | s |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for run, r in recs:
        if not (run.startswith("s2_miner") or run.startswith("s2_o4k") or run.startswith("s2_deep2")):
            continue
        degs = [int(k) for k, v in (r.get("degree_histogram") or {}).items() if v]
        print("| %s | `%s` | {%s} | %s | %.2f | %s | %s | %s | %s / %s | %d | %d | %d | %.0f |"
              % (run.replace("s2_", ""), r["hub_id"], ", ".join(r["hub"]), r.get("rank"), r.get("regulator") or 0,
                 "×".join(map(str, r.get("torsion_structure") or [])), format(r.get("n_points") or 0, ","),
                 fmt(r.get("coverage_radius")) if r.get("certified") else "no claim",
                 format((r.get("edges") or {}).get("R_edges", 0), ","), (r.get("edges") or {}).get("other", 0),
                 (r.get("counts") or {}).get("K3", 0), (r.get("counts") or {}).get("K4_minus_edge", 0),
                 max(degs) if degs else 0, (r.get("timing") or {}).get("total_seconds") or 0))
    # ------------------------------------------------------------------ outputs
    with open(S2 / "hub_table_all.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["run", "hub_id", "hub", "class", "almost", "rank", "rank_bounds", "regulator", "torsion", "certified",
                    "N", "coverage_radius", "B_enumerated", "R_edges", "other_edges", "K3", "K4e", "K4", "multi",
                    "max_degree", "seconds"])
        for run, r in recs:
            b = best[r["hub_id"]]
            degs = [int(k) for k, v in (r.get("degree_histogram") or {}).items() if v]
            rad = r.get("coverage_radius")
            w.writerow([run, r["hub_id"], " ".join(r["hub"]), b["class"],
                        ";".join("%s:%s" % (short_almost(n), wh) for n, wh in b["almost"]), r.get("rank"),
                        r.get("rank_bounds"), None if r.get("regulator") is None else round(r["regulator"], 4),
                        "x".join(map(str, r.get("torsion_structure") or [])), r.get("certified"), r.get("n_points"),
                        None if rad is None else (round(rad, 3) if fin(rad) else "inf"),
                        (r.get("enumeration") or {}).get("B_enumerated"),
                        (r.get("edges") or {}).get("R_edges"), (r.get("edges") or {}).get("other"),
                        (r.get("counts") or {}).get("K3"), (r.get("counts") or {}).get("K4_minus_edge"),
                        (r.get("counts") or {}).get("K4"), (r.get("counts") or {}).get("quintuple_multi"),
                        max(degs) if degs else 0, round((r.get("timing") or {}).get("total_seconds") or 0, 1)])
    out = {"runs": runs, "records": len(recs), "totals": dict(tot),
           "hubs": {hid: dict(b, best_radius=(b["best_radius"] if b["best_radius"] is None or fin(b["best_radius"]) else "inf"),
                              first_radius=(b["first_radius"] if b["first_radius"] is None or fin(b["first_radius"]) else "inf"))
                    for hid, b in best.items()},
           "K4_minus_edge_records": k4e_rows,
           "almost_septuples_distinct": {k: dict(d, hubs=sorted(d["hubs"]), runs=sorted(d["runs"]),
                                                 verdicts=sorted(d["verdicts"]), short=short_almost(d["known_as"] or ""))
                                         for k, d in distinct.items()},
           "sextuples_distinct": len(sx), "sextuple_classes": dict(cls),
           "sextuples_s2_only": {k: dict(d, runs=sorted(d["runs"]), hubs=sorted(d["hubs"])) for k, d in s2_only.items()},
           "tier0_records_missing_their_almost_septuple": miss,
           "max_degree": md,
           "cpu": {"campaign1_hub_seconds": round(first_s, 1), "s2_cpu_log_seconds": round(s2_logged, 1),
                   "s2_by_phase": {k: round(v, 1) for k, v in by_phase.items()},
                   "s2_killed_sessions_finished_hub_seconds": round(lost, 1), "killed_sessions": lost_rows,
                   "total_seconds": round(tot_cpu, 1)}}
    (S2 / "coverage_all.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
