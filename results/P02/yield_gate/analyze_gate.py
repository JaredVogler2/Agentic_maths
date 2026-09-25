#!/usr/bin/env python3
"""Summarise the P02 yield gate from the stored files (read-only; writes gate_summary.json).

Inputs: progress.json and cpu_samples.json (this directory), pre_gate_snapshot.json,
results/P02/{runs.jsonl, ledger.jsonl, corpus/*.jsonl, clique/report.json, candidates/},
results/P02/seeds/<name>.{jsonl,units.jsonl,runs.jsonl}.
"""
import json
import math
import statistics
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

GATE = Path(__file__).resolve().parent
R = GATE.parent
REPO = R.parent.parent


def jl(path):
    out = []
    try:
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        pass
    except FileNotFoundError:
        pass
    return out


def pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(math.ceil(q * len(xs))) - 1)]


def digits(s):
    f = Fraction(s)
    return max(len(str(abs(f.numerator))), len(str(f.denominator)))


def main():
    prog = json.loads((GATE / "progress.json").read_text())
    snap = json.loads((GATE / "pre_gate_snapshot.json").read_text())
    cpu = json.loads((GATE / "cpu_samples.json").read_text()) if (GATE / "cpu_samples.json").exists() else {}
    gate_start = prog["created_utc"].replace("Z", "+00:00")
    out = {"gate_start_utc": gate_start, "steps": prog["steps"]}

    # ---------------- CPU per step (sampler) ----------------
    cpu_step = defaultdict(float)
    for k, v in cpu.items():
        cpu_step[k.split("|")[0]] += v["cpu_s"]
    out["cpu_seconds_sampled"] = {k: round(v, 1) for k, v in cpu_step.items()}

    # ---------------- miner ----------------
    runs = jl(R / "runs.jsonl")
    gate_runs = [r for r in runs if r.get("started_utc", "") >= gate_start]
    miner_ids = {r["run_id"] for r in gate_runs if r.get("tool") == "miner"}
    out["miner_run_ids"] = sorted(miner_ids)
    out["other_gate_run_ids"] = sorted((r["run_id"], r.get("tool")) for r in gate_runs if r.get("tool") != "miner")
    led = [x for x in jl(R / "ledger.jsonl") if x.get("run_id") in miner_ids]
    m = {"units": len(led)}
    by_t = defaultdict(list)
    for x in led:
        by_t[x["type"]].append(x)
    wall = prog["steps"].get("miner_main", {}).get("used")
    m["wall_seconds_driver"] = round(wall, 1) if wall else None
    if led:
        m["unit_index_range"] = [min(x["unit_index"] for x in led), max(x["unit_index"] for x in led)]
        m["utc_range"] = [min(x["utc"] for x in led), max(x["utc"] for x in led)]
    m["per_type"] = {}
    for t, xs in sorted(by_t.items()):
        secs = [x.get("seconds", 0.0) for x in xs]
        d = {
            "units": len(xs),
            "levels": dict(Counter(x["level"] for x in xs)),
            "outcomes": dict(Counter(x["outcome"].split(":")[0] for x in xs)),
            "certified": sum(1 for x in xs if x.get("certified")),
            "x_hist": dict(sorted(Counter(x.get("n_ext", 0) for x in xs).items())),
            "rank_hist": dict(sorted(Counter(x.get("rank") for x in xs if x.get("rank") is not None).items())),
            "seconds_sum": round(sum(secs), 1),
            "seconds_mean": round(statistics.mean(secs), 3) if secs else None,
            "seconds_median": round(statistics.median(secs), 3) if secs else None,
            "seconds_p90": pct(secs, 0.9), "seconds_p99": pct(secs, 0.99), "seconds_max": max(secs) if secs else None,
            "mw_seconds_sum": round(sum(x.get("mw_seconds", 0.0) or 0.0 for x in xs), 1),
            "enum_seconds_sum": round(sum(x.get("enum_seconds", 0.0) or 0.0 for x in xs), 1),
            "points": sum(x.get("points", 0) or 0 for x in xs),
            "new_sextuples": sum(x.get("new_sextuples", 0) or 0 for x in xs),
            "new_almost": sum(x.get("new_almost", 0) or 0 for x in xs),
            "flagged": sum(x.get("flagged", 0) or 0 for x in xs),
            "priority_range": [round(min(x["priority"] for x in xs), 3), round(max(x["priority"] for x in xs), 3)],
            "depth_hist": dict(sorted(Counter(x.get("depth") for x in xs).items())),
        }
        if t == "Q4":
            d["edges_hist"] = dict(sorted(Counter(len(x.get("edges", []) or []) for x in xs).items()))
            d["triangles"] = sum(len(x.get("triangles", []) or []) for x in xs)
        if wall:
            d["units_per_hour_in_mix"] = round(len(xs) / (wall / 3600.0), 1)
        if secs and sum(secs) > 0:
            d["units_per_hour_type_alone"] = round(len(xs) / (sum(secs) / 3600.0), 1)
        m["per_type"][t] = d
    if wall and led:
        m["units_per_hour_total"] = round(len(led) / (wall / 3600.0), 1)
    # unit-level results with something in them
    m["units_with_new_sextuples"] = [
        {"uid": x["uid"], "type": x["type"], "key": x["key"], "new_sextuples": x.get("new_sextuples"),
         "n_ext": x.get("n_ext"), "rank": x.get("rank"), "certified": x.get("certified")}
        for x in led if (x.get("new_sextuples") or 0) > 0]
    m["units_with_new_almost_or_flagged"] = [
        {"uid": x["uid"], "type": x["type"], "key": x["key"], "new_almost": x.get("new_almost"),
         "flagged": x.get("flagged")} for x in led if (x.get("new_almost") or 0) + (x.get("flagged") or 0) > 0]
    q5big = [x for x in led if x["type"] == "Q5" and (x.get("n_ext") or 0) >= 3]
    m["q5_units_with_ge3_extensions"] = [{"uid": x["uid"], "key": x["key"], "n_ext": x["n_ext"],
                                          "extensions": x.get("extensions")} for x in q5big]
    q4 = sorted((x for x in led if x["type"] == "Q4"),
                key=lambda x: (-(x.get("n_ext") or 0), -len(x.get("edges") or []), x["uid"]))
    m["q4_largest"] = [{"uid": x["uid"], "key": x["key"], "n_ext": x.get("n_ext"),
                        "edges": x.get("edges"), "triangles": x.get("triangles"), "rank": x.get("rank"),
                        "curve": x.get("curve"), "radius": x.get("radius"), "certified": x.get("certified")}
                       for x in q4[:12]]
    # seed polls
    st = json.loads((R / "miner_state" / "main" / "status.json").read_text())
    m["status_after"] = {"counters": st.get("counters"), "queue": st.get("queue"), "reason": st.get("reason"),
                         "seed_polls": st.get("seed_polls", {}).get("count"),
                         "x_histogram_cumulative": st.get("x_histogram")}
    m["status_before"] = {"counters": snap["miner_status_counters"], "queue": snap["miner_queue"]}
    out["miner"] = m

    # ---------------- corpus records from the gate ----------------
    sext = jl(R / "corpus" / "sextuples.jsonl")
    gs = [r for r in sext if r.get("stored_utc", "") >= gate_start]
    c = {"sextuples_total": len(sext), "sextuples_stored_in_gate": len(gs),
         "by_source": dict(Counter(r["provenance"].get("source") for r in gs)),
         "novel_in_gate": sum(1 for r in gs if r.get("novel")),
         "zero_square_in_gate": sum(1 for r in gs if r.get("verification", {}).get("zero_square")),
         "unverified_in_gate": sum(1 for r in gs if not r.get("verification", {}).get("ok"))}
    c["seedfile_by_file"] = dict(Counter(Path(r["provenance"].get("seed_file", "?")).name
                                         for r in gs if r["provenance"].get("source") == "seedfile"))
    c["miner_found_sextuples"] = [
        {"key": r["key"], "elements": r["elements"], "source": r["provenance"].get("source"),
         "unit_index": r["provenance"].get("unit_index"), "novel": r.get("novel"), "known_as": r.get("known_as"),
         "max_naive_height": r.get("max_naive_height"), "max_digits": max(digits(e) for e in r["elements"]),
         "structure": r.get("structure"), "parent": r["provenance"].get("parent"),
         "engine": r["provenance"].get("engine"), "verification_ok": r.get("verification", {}).get("ok")}
        for r in gs if r["provenance"].get("source") not in ("seedfile", "known.py")]
    c["all_miner_found_sextuples_ever"] = [
        {"key": r["key"], "source": r["provenance"].get("source"), "run_id": r["provenance"].get("run_id"),
         "novel": r.get("novel")}
        for r in sext if r["provenance"].get("source") not in ("seedfile", "known.py")]
    alm = jl(R / "corpus" / "almost_septuples.jsonl")
    c["almost_total"] = len(alm)
    c["almost_in_gate"] = [
        {"key": r["key"], "quintuple": r["quintuple"], "x": r["x"], "y": r["y"], "xy_plus_1": r["xy_plus_1"],
         "novel": r.get("novel"), "quintuple_novel": r.get("quintuple_novel"), "known_as": r.get("known_as"),
         "source": r["provenance"].get("source"), "verification_ok": r.get("verification", {}).get("ok")}
        for r in alm if r.get("stored_utc", "") >= gate_start]
    c["almost_all"] = [{"key": r["key"], "novel": r.get("novel"), "known_as": r.get("known_as"),
                        "stored_utc": r.get("stored_utc")} for r in alm]
    qm = jl(R / "corpus" / "quintuples_multi.jsonl")
    c["quintuples_multi_total"] = len(qm)
    c["quintuples_multi"] = [{"key": r["key"], "extensions": r.get("extensions"),
                              "square_pairs": r.get("square_pairs"), "stored_utc": r.get("stored_utc"),
                              "novel": r.get("novel")} for r in qm]
    qg = jl(R / "corpus" / "quadruple_graphs.jsonl")
    gq = [r for r in qg if r.get("stored_utc", "") >= gate_start]
    c["quadruple_graphs_total"] = len(qg)
    c["quadruple_graphs_in_gate"] = len(gq)
    c["qg_n_ext_hist_all"] = dict(sorted(Counter(r["n_extensions"] for r in qg).items()))
    c["qg_n_edges_hist_all"] = dict(sorted(Counter(r["n_edges"] for r in qg).items()))
    c["qg_n_ext_hist_gate"] = dict(sorted(Counter(r["n_extensions"] for r in gq).items()))
    c["qg_n_edges_hist_gate"] = dict(sorted(Counter(r["n_edges"] for r in gq).items()))
    top = sorted(qg, key=lambda r: (-r["n_extensions"], -r["n_edges"], r["key"]))[:10]
    c["qg_largest_all"] = [{"quadruple": r["quadruple"], "extensions": r["extensions"], "edges": r["edges"],
                            "degrees": r["degrees"], "triangles": r["triangles"], "novel": r.get("novel"),
                            "engine": r["provenance"].get("engine"), "unit_index": r["provenance"].get("unit_index"),
                            "run_id": r["provenance"].get("run_id"), "stored_utc": r.get("stored_utc")}
                           for r in top]
    topd = sorted(qg, key=lambda r: (-r["n_edges"], -r["n_extensions"], r["key"]))[:5]
    c["qg_most_edges_all"] = [{"quadruple": r["quadruple"], "n_ext": r["n_extensions"], "edges": r["edges"],
                               "unit_index": r["provenance"].get("unit_index")} for r in topd]
    anomalies = jl(R / "corpus" / "anomalies.jsonl")
    c["anomalies"] = len(anomalies)
    out["corpus"] = c

    # ---------------- generators ----------------
    gens = {}
    for name in ("dkms_fast", "order3", "gibbs_irr"):
        rl = [x for x in jl(R / "seeds" / ("%s.runs.jsonl" % name))
              if x.get("event") == "start" and x.get("started_utc", "") >= gate_start]
        ids = {x["run_id"] for x in rl}
        ends = [x for x in jl(R / "seeds" / ("%s.runs.jsonl" % name)) if x.get("event") == "end" and x.get("run_id") in ids]
        units = [x for x in jl(R / "seeds" / ("%s.units.jsonl" % name)) if x.get("run_id") in ids]
        recs = jl(R / "seeds" / ("%s.jsonl" % name))
        before = snap["files"].get("results/P02/seeds/%s.jsonl" % name, {}).get("lines") or 0
        new = recs[before:]
        g = {"run_ids": sorted(ids), "units": len(units),
             "unit_status": dict(Counter(u.get("status") for u in units)),
             "records_before": before, "records_after": len(recs), "records_new": len(new),
             "unit_cpu_seconds": round(sum((u.get("cpu_seconds") or 0) + (u.get("commit_cpu_seconds") or 0) for u in units), 1),
             "unit_wall_seconds": round(sum((u.get("seconds") or 0) + (u.get("commit_seconds") or 0) for u in units), 1),
             "end_events": [{k: e.get(k) for k in e if k not in ("params", "provenance")} for e in ends],
             "sampled_cpu_seconds": round(cpu_step.get("gen_" + name, 0.0), 1)}
        if units:
            key = "u" if name == "order3" else ("t" if name.startswith("dkms") else None)
            if key:
                hk = "height_" + key
                g["height_range"] = [min(u.get(hk, 0) for u in units), max(u.get(hk, 0) for u in units)]
            if name.startswith("gibbs"):
                g["unit_first_last"] = [units[0].get("triple") or units[0].get("unit"), units[-1].get("triple") or units[-1].get("unit")]
        if new:
            dg = [max(digits(e) for e in r["elements"]) for r in new]
            g["new_max_digits_median"] = statistics.median(dg)
            g["new_max_digits_min"] = min(dg)
            g["new_max_digits_max"] = max(dg)
        cpu_min = (g["sampled_cpu_seconds"] or g["unit_cpu_seconds"]) / 60.0
        g["records_per_cpu_min"] = round(len(new) / cpu_min, 1) if cpu_min else None
        pairs = jl(R / "seeds" / ("%s.pairs.jsonl" % name))
        g["pairs_lines"] = len(pairs)
        gens[name] = g
    out["generators"] = gens

    # ---------------- clique, candidates ----------------
    try:
        out["clique_report"] = json.loads((R / "clique" / "report.json").read_text())
    except FileNotFoundError:
        out["clique_report"] = None
    cand = R / "candidates"
    out["candidates_files"] = sorted(p.name for p in cand.iterdir()) if cand.exists() else []
    (GATE / "gate_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"miner_units": m["units"], "per_type": {t: {k: v for k, v in d.items() if k in (
        "units", "certified", "x_hist", "units_per_hour_in_mix", "units_per_hour_type_alone", "new_sextuples",
        "new_almost", "flagged")} for t, d in m["per_type"].items()},
        "sextuples_stored_in_gate": c["sextuples_stored_in_gate"], "by_source": c["by_source"],
        "almost_in_gate": len(c["almost_in_gate"]), "quintuples_multi": c["quintuples_multi_total"],
        "generators": {k: {kk: v[kk] for kk in ("units", "records_new", "sampled_cpu_seconds", "records_per_cpu_min")}
                       for k, v in gens.items()},
        "candidates": out["candidates_files"]}, indent=1))


if __name__ == "__main__":
    main()
