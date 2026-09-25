#!/usr/bin/env python3
"""Summarise the P02 yield gate (attempts 1 and 2) from the stored files.  Read-only on everything except
its output, results/P02/yield_gate/gate_summary2.json.

Inputs: progress.json (driver steps, attempts, CPU), cpu_samples.json (attempt 1's CPU sampler),
pre_gate_snapshot.json (state before the gate, 10:30 UTC), attempt2_start_snapshot.json,
results/P02/{runs.jsonl, ledger.jsonl, corpus/*.jsonl, clique/report.json, candidates/},
results/P02/seeds/<name>.{jsonl,units.jsonl,runs.jsonl,pairs.jsonl}, miner_state/<id>/status.json,
seeds_typeab.jsonl.
"""
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

GATE = Path(__file__).resolve().parent
R = GATE.parent
REPO = R.parent.parent
sys.path.insert(0, str(REPO))
from src.p02 import known   # noqa: E402

GATE_START = "2026-09-25T10:30:20"
SEARCHES = ("main", "typeab")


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
    return xs[min(len(xs) - 1, max(0, int(math.ceil(q * len(xs))) - 1))]


def digits(s):
    f = Fraction(s)
    return max(len(str(abs(f.numerator))), len(str(f.denominator)))


def canon_key(xs):
    xs = sorted(Fraction(x) for x in xs)
    neg = sorted(-x for x in xs)
    c = min(xs, neg)
    return ",".join(str(v) for v in c)


def is_sq(v):
    v = Fraction(v)
    if v < 0:
        return False
    n, d = v.numerator, v.denominator
    return math.isqrt(n) ** 2 == n and math.isqrt(d) ** 2 == d


def legendre_profile(v, primes):
    """Fraction of the primes p (not dividing num*den) at which num*den is a nonzero square mod p."""
    v = Fraction(v)
    t = v.numerator * v.denominator
    good = tot = 0
    for p in primes:
        if t % p == 0:
            continue
        tot += 1
        good += pow(t % p, (p - 1) // 2, p) == 1
    return good, tot


def small_primes(n):
    ps, k = [], 3
    while len(ps) < n:
        if all(k % p for p in ps if p * p <= k):
            ps.append(k)
        k += 2
    return ps


def cpu_of_attempt(at, samples, step):
    if at.get("cpu_rusage") is not None:
        return at["cpu_rusage"], "rusage"
    if at.get("cpu_sampled") is not None:
        return at["cpu_sampled"], "sampled (10 s)"
    k = "%s|%s|%s" % (step, at.get("pid"), at.get("start_utc"))
    if k in samples:
        return samples[k]["cpu_s"], "sampled (10 s, attempt-1 sampler)"
    return None, None


def main():
    prog = json.loads((GATE / "progress.json").read_text())
    pre = json.loads((GATE / "pre_gate_snapshot.json").read_text())
    a2 = json.loads((GATE / "attempt2_start_snapshot.json").read_text())
    samples = json.loads((GATE / "cpu_samples.json").read_text()) if (GATE / "cpu_samples.json").exists() else {}
    out = {"gate_start_utc": GATE_START + "Z", "driver_starts": prog.get("driver_starts"),
           "finished_utc": prog.get("finished_utc"), "septuple": prog.get("septuple")}

    # ------------------------------------------------------------ steps, wall, CPU
    steps = {}
    cpu_total = 0.0
    for name, st in prog["steps"].items():
        atts = []
        cpu = 0.0
        for at in st.get("attempts", []):
            c, how = cpu_of_attempt(at, samples, name)
            cpu += c or 0.0
            atts.append({k: at.get(k) for k in ("start_utc", "end_utc", "rc", "wall", "killed", "budget_given",
                                                "pid", "log")} | {"cpu_s": c, "cpu_source": how})
        steps[name] = {"budget": st.get("budget"), "wall_used": round(st.get("used", 0.0), 1), "done": st.get("done"),
                       "done_reason": st.get("done_reason"), "cpu_s": round(cpu, 1), "attempts": atts}
        cpu_total += cpu
    out["steps"] = steps
    out["cpu_total_s"] = round(cpu_total, 1)
    out["load_samples"] = prog.get("load_samples", [])
    loads = [s[1] for s in prog.get("load_samples", [])]
    out["load_1min_summary"] = {"n": len(loads), "min": min(loads) if loads else None,
                                "median": statistics.median(loads) if loads else None, "max": max(loads) if loads else None}

    # ------------------------------------------------------------ miner searches
    runs = jl(R / "runs.jsonl")
    gate_runs = [r for r in runs if r.get("started_utc", "") >= GATE_START]
    out["gate_runs"] = [{"run_id": r["run_id"], "tool": r.get("tool"), "search_id": r.get("search_id"),
                         "started_utc": r.get("started_utc"), "command": r.get("command"),
                         "code_sha256": r.get("code_sha256"), "pari": r.get("pari"),
                         "git_commit": r.get("git_commit"), "code_archive": r.get("code_archive")} for r in gate_runs]
    ledger = jl(R / "ledger.jsonl")
    miner = {}
    step_of = {"main": "miner_main", "typeab": "miner_typeab"}
    for sid in SEARCHES:
        ids = {r["run_id"] for r in gate_runs if r.get("tool") == "miner" and r.get("search_id") == sid}
        led = [x for x in ledger if x.get("run_id") in ids]
        m = {"run_ids": sorted(ids), "units": len(led)}
        st = steps.get(step_of[sid], {})
        wall = st.get("wall_used")
        cpu = st.get("cpu_s")
        m["wall_seconds"] = wall
        m["cpu_seconds"] = cpu
        if led:
            m["unit_index_range"] = [min(x["unit_index"] for x in led), max(x["unit_index"] for x in led)]
            m["utc_range"] = [min(x["utc"] for x in led), max(x["utc"] for x in led)]
        by_t = defaultdict(list)
        for x in led:
            by_t[x["type"]].append(x)
        m["per_type"] = {}
        for t, xs in sorted(by_t.items()):
            secs = [x.get("seconds", 0.0) or 0.0 for x in xs]
            d = {"units": len(xs),
                 "levels": dict(sorted(Counter(x["level"] for x in xs).items())),
                 "outcomes": dict(Counter(x["outcome"].split(":")[0] for x in xs)),
                 "certified": sum(1 for x in xs if x.get("certified")),
                 "x_hist": dict(sorted(Counter(x.get("n_ext", 0) for x in xs).items())),
                 "rank_hist": dict(sorted(Counter(x.get("rank") for x in xs if x.get("rank") is not None).items())),
                 "radius_hist": dict(sorted(Counter(x.get("radius") for x in xs).items(), key=lambda kv: str(kv[0]))),
                 "seconds_sum": round(sum(secs), 1),
                 "seconds_mean": round(statistics.mean(secs), 3) if secs else None,
                 "seconds_median": round(statistics.median(secs), 3) if secs else None,
                 "seconds_p90": pct(secs, 0.9), "seconds_p99": pct(secs, 0.99), "seconds_max": max(secs) if secs else None,
                 "mw_seconds_sum": round(sum(x.get("mw_seconds") or 0.0 for x in xs), 1),
                 "enum_seconds_sum": round(sum(x.get("enum_seconds") or 0.0 for x in xs), 1),
                 "points": sum(x.get("points") or 0 for x in xs),
                 "new_sextuples": sum(x.get("new_sextuples") or 0 for x in xs),
                 "new_almost": sum(x.get("new_almost") or 0 for x in xs),
                 "flagged": sum(x.get("flagged") or 0 for x in xs),
                 "known_outside_region_units": sum(1 for x in xs if x.get("known_outside_region")),
                 "depth_hist": dict(sorted(Counter(x.get("depth") for x in xs).items()))}
            d["certified_fraction"] = round(d["certified"] / len(xs), 4) if xs else None
            if t == "Q4":
                d["edges_hist"] = dict(sorted(Counter(len(x.get("edges") or []) for x in xs).items()))
                d["triangles"] = sum(x.get("triangles") or 0 for x in xs)
            if wall:
                d["units_per_wall_hour_in_mix"] = round(len(xs) / (wall / 3600.0), 1)
            if sum(secs) > 0:
                d["units_per_unit_hour"] = round(len(xs) / (sum(secs) / 3600.0), 1)
            m["per_type"][t] = d
        by_level = defaultdict(list)
        for x in led:
            by_level[(x["type"], x["level"])].append(x)
        m["per_type_level"] = {"%s L%d" % k: {"units": len(v), "certified": sum(1 for x in v if x.get("certified")),
                                              "seconds_sum": round(sum(x.get("seconds") or 0 for x in v), 1),
                                              "x_hist": dict(sorted(Counter(x.get("n_ext", 0) for x in v).items())),
                                              "new_sextuples": sum(x.get("new_sextuples") or 0 for x in v),
                                              "new_almost": sum(x.get("new_almost") or 0 for x in v)}
                               for k, v in sorted(by_level.items())}
        if led and wall:
            m["units_per_wall_hour"] = round(len(led) / (wall / 3600.0), 1)
        if led and cpu:
            m["units_per_cpu_hour"] = round(len(led) / (cpu / 3600.0), 1)
        m["certified_total"] = sum(1 for x in led if x.get("certified"))
        m["certified_fraction"] = round(m["certified_total"] / len(led), 4) if led else None
        m["units_with_new_sextuples"] = [
            {"uid": x["uid"], "type": x["type"], "level": x["level"], "key": x["key"], "new_sextuples": x.get("new_sextuples"),
             "n_ext": x.get("n_ext"), "rank": x.get("rank"), "certified": x.get("certified"), "radius": x.get("radius"),
             "extensions": x.get("extensions"), "edges": x.get("edges")}
            for x in led if (x.get("new_sextuples") or 0) > 0]
        m["units_with_new_almost_or_flagged"] = [
            {"uid": x["uid"], "type": x["type"], "key": x["key"], "new_almost": x.get("new_almost"),
             "flagged": x.get("flagged"), "extensions": x.get("extensions"), "edges": x.get("edges")}
            for x in led if (x.get("new_almost") or 0) + (x.get("flagged") or 0) > 0]
        m["q5_units_with_ge2_extensions"] = [{"uid": x["uid"], "level": x["level"], "key": x["key"], "n_ext": x["n_ext"],
                                              "extensions": x.get("extensions")}
                                             for x in led if x["type"] == "Q5" and (x.get("n_ext") or 0) >= 2]
        m["q5_units_with_ge3_extensions"] = [u for u in m["q5_units_with_ge2_extensions"] if u["n_ext"] >= 3]
        q4 = sorted((x for x in led if x["type"] == "Q4"),
                    key=lambda x: (-(x.get("n_ext") or 0), -len(x.get("edges") or []), x["uid"]))
        m["q4_largest"] = [{"uid": x["uid"], "level": x["level"], "key": x["key"], "n_ext": x.get("n_ext"),
                            "n_edges": len(x.get("edges") or []), "edges": x.get("edges"), "triangles": x.get("triangles"),
                            "rank": x.get("rank"), "radius": x.get("radius"), "certified": x.get("certified")}
                           for x in q4[:10]]
        # errors / timeouts
        m["non_ok_units"] = [{"uid": x["uid"], "type": x["type"], "outcome": x["outcome"][:200], "seconds": x.get("seconds")}
                             for x in led if x["outcome"] != "ok"]
        m["uncertified_units"] = [{"uid": x["uid"], "type": x["type"], "level": x["level"], "rank_bounds": x.get("rank_bounds"),
                                   "complete": x.get("complete"), "points": x.get("points"), "outcome": x["outcome"][:80]}
                                  for x in led if not x.get("certified")][:40]
        try:
            stj = json.loads((R / "miner_state" / sid / "status.json").read_text())
            m["status_after"] = {"utc": stj.get("utc"), "reason": stj.get("reason"), "counters": stj.get("counters"),
                                 "queue": stj.get("queue"), "x_histogram": stj.get("x_histogram"),
                                 "timing_this_process": stj.get("timing_this_process")}
        except FileNotFoundError:
            m["status_after"] = None
        miner[sid] = m
    miner["main"]["status_before_gate"] = {"counters": pre["miner_status_counters"], "queue": pre["miner_queue"]}
    miner["main"]["status_at_attempt2_start"] = {"counters": a2["miner_main_counters"], "queue": a2["miner_main_queue"]}
    out["miner"] = miner

    # ------------------------------------------------------------ corpus
    ks = {canon_key(s.elements): s.source for s in known.known_sextuples()}
    ka = {canon_key(a.seven()): a.source for a in known.known_almost_septuples()}
    kq5 = {}
    for s in known.known_sextuples():
        for q in combinations(s.elements, 5):
            kq5.setdefault(canon_key(q), s.source)
    kelems = {abs(Fraction(v)) for s in known.known_sextuples() for v in s.elements}
    sext = jl(R / "corpus" / "sextuples.jsonl")
    gs = [r for r in sext if r.get("stored_utc", "") >= GATE_START]
    c = {"sextuples_total": len(sext), "sextuples_before_gate": pre["files"]["results/P02/corpus/sextuples.jsonl"]["lines"],
         "sextuples_stored_in_gate": len(gs),
         "by_source": dict(Counter(r["provenance"].get("source") for r in gs)),
         "by_search": dict(Counter("%s/%s" % (r["provenance"].get("search_id"), r["provenance"].get("source")) for r in gs)),
         "novel_in_gate": sum(1 for r in gs if r.get("novel")),
         "novel_recheck_in_gate": sum(1 for r in gs if canon_key(r["elements"]) not in ks),
         "zero_square_in_gate": sum(1 for r in gs if r.get("verification", {}).get("zero_square")),
         "unverified_in_gate": sum(1 for r in gs if not r.get("verification", {}).get("ok"))}
    c["seedfile_by_file"] = dict(Counter(Path(r["provenance"].get("seed_file", "?")).name
                                         for r in gs if r["provenance"].get("source") == "seedfile"))
    c["found_by_miner_in_gate"] = [
        {"key": r["key"], "elements": r["elements"], "source": r["provenance"].get("source"),
         "search_id": r["provenance"].get("search_id"), "unit_index": r["provenance"].get("unit_index"),
         "level": r["provenance"].get("level"), "novel": r.get("novel"), "in_known_py": canon_key(r["elements"]) in ks,
         "known_as": r.get("known_as"), "max_naive_height": r.get("max_naive_height"),
         "max_digits": max(digits(e) for e in r["elements"]), "structure": r.get("structure"),
         "parent": r["provenance"].get("parent"), "engine": r["provenance"].get("engine"),
         "verification_ok": r.get("verification", {}).get("ok"), "stored_utc": r.get("stored_utc")}
        for r in gs if r["provenance"].get("source") not in ("seedfile", "known.py")]
    c["found_by_miner_ever"] = [{"key": r["key"], "source": r["provenance"].get("source"),
                                 "run_id": r["provenance"].get("run_id"), "search_id": r["provenance"].get("search_id"),
                                 "stored_utc": r.get("stored_utc")}
                                for r in sext if r["provenance"].get("source") not in ("seedfile", "known.py")]
    alm = jl(R / "corpus" / "almost_septuples.jsonl")
    c["almost_total"] = len(alm)
    c["almost_before_gate"] = pre["files"]["results/P02/corpus/almost_septuples.jsonl"]["lines"]
    c["almost_in_gate"] = []
    for r in alm:
        if r.get("stored_utc", "") < GATE_START:
            continue
        seven = list(r["quintuple"]) + [r["x"], r["y"]]
        c["almost_in_gate"].append({
            "key": r["key"], "quintuple": r["quintuple"], "x": r["x"], "y": r["y"], "xy_plus_1": r["xy_plus_1"],
            "certificate": {"elements": seven}, "novel": r.get("novel"), "in_known_py": canon_key(seven) in ka,
            "quintuple_in_known_py_sextuple": kq5.get(canon_key(r["quintuple"])),
            "elements_in_known_py": sum(1 for v in seven if abs(Fraction(v)) in kelems),
            "quintuple_novel": r.get("quintuple_novel"), "known_as": r.get("known_as"),
            "source": r["provenance"].get("source"), "search_id": r["provenance"].get("search_id"),
            "unit_index": r["provenance"].get("unit_index"), "verification": r.get("verification")})
    c["almost_all"] = [{"key": r["key"], "novel": r.get("novel"), "known_as": r.get("known_as"),
                        "stored_utc": r.get("stored_utc"), "source": r["provenance"].get("source"),
                        "search_id": r["provenance"].get("search_id")} for r in alm]
    qm = jl(R / "corpus" / "quintuples_multi.jsonl")
    c["quintuples_multi_total"] = len(qm)
    c["quintuples_multi"] = [{"key": r["key"], "extensions": r.get("extensions"), "square_pairs": r.get("square_pairs"),
                              "stored_utc": r.get("stored_utc"), "novel": r.get("novel"),
                              "search_id": r["provenance"].get("search_id")} for r in qm]
    # quadruple graphs: sizes and closeness to a triangle
    qg = jl(R / "corpus" / "quadruple_graphs.jsonl")
    gq = [r for r in qg if r.get("stored_utc", "") >= GATE_START]
    primes = small_primes(60)
    alm_keys = {canon_key(list(r["quintuple"]) + [r["x"], r["y"]]) for r in alm}

    def tri_profile(r):
        n = r["n_extensions"]
        E = {tuple(sorted(e)) for e in r["edges"]}
        best, paths = 0, []
        for i, j, k in combinations(range(n), 3):
            e = sum(1 for p in ((i, j), (i, k), (j, k)) if p in E)
            best = max(best, e)
            if e == 2:
                miss = next(p for p in ((i, j), (i, k), (j, k)) if p not in E)
                hub = ({i, j, k} - set(miss)).pop()
                v = Fraction(r["extensions"][miss[0]]) * Fraction(r["extensions"][miss[1]]) + 1
                g, tot = legendre_profile(v, primes)
                seven = list(r["quadruple"]) + [r["extensions"][hub], r["extensions"][miss[0]], r["extensions"][miss[1]]]
                k7 = canon_key(seven)
                paths.append({"triple": [i, j, k], "missing_pair": list(miss), "missing_value_digits": digits(v),
                              "missing_value_sign": "+" if v > 0 else ("0" if v == 0 else "-"),
                              "square_mod_p": "%d/%d" % (g, tot), "almost_septuple_key": k7,
                              "in_corpus_almost": k7 in alm_keys, "in_known_py": ka.get(k7)})
        return best, paths

    prof = []
    for r in qg:
        best, paths = tri_profile(r)
        prof.append((r, best, paths))
    c["quadruple_graphs_total"] = len(qg)
    c["quadruple_graphs_before_gate"] = pre["files"]["results/P02/corpus/quadruple_graphs.jsonl"]["lines"]
    c["quadruple_graphs_in_gate"] = len(gq)
    c["qg_by_search_in_gate"] = dict(Counter(r["provenance"].get("search_id") for r in gq))
    c["qg_n_ext_hist_all"] = dict(sorted(Counter(r["n_extensions"] for r in qg).items()))
    c["qg_n_edges_hist_all"] = dict(sorted(Counter(r["n_edges"] for r in qg).items()))
    c["qg_n_ext_hist_gate"] = dict(sorted(Counter(r["n_extensions"] for r in gq).items()))
    c["qg_n_edges_hist_gate"] = dict(sorted(Counter(r["n_edges"] for r in gq).items()))
    c["qg_max_edges_in_a_vertex_triple_hist_all"] = dict(sorted(Counter(b for _, b, _ in prof).items()))
    c["qg_max_edges_in_a_vertex_triple_hist_gate"] = dict(sorted(Counter(
        b for r, b, _ in prof if r.get("stored_utc", "") >= GATE_START).items()))
    two = [p for _, b, paths in prof if b >= 2 for p in paths]
    c["qg_2paths_summary"] = {"graphs": sum(1 for _, b, _ in prof if b >= 2), "paths": len(two),
                              "distinct_almost_septuples": len({p["almost_septuple_key"] for p in two}),
                              "all_in_corpus_almost": all(p["in_corpus_almost"] for p in two),
                              "in_known_py": dict(Counter(p["in_known_py"] or "NOT IN known.py" for p in two))}
    c["qg_with_2_edges_in_a_triple"] = [
        {"quadruple": r["quadruple"], "extensions": r["extensions"], "edges": r["edges"], "paths": paths,
         "search_id": r["provenance"].get("search_id"), "unit_index": r["provenance"].get("unit_index"),
         "stored_utc": r.get("stored_utc"), "novel": r.get("novel"), "quadruple_known_as": r.get("quadruple_known_as")}
        for r, b, paths in prof if b >= 2]
    top = sorted(qg, key=lambda r: (-r["n_extensions"], -r["n_edges"], r["key"]))[:12]
    c["qg_largest_all"] = [{"quadruple": r["quadruple"], "n_ext": r["n_extensions"], "extensions": r["extensions"],
                            "edges": r["edges"], "degrees": r["degrees"], "triangles": r["triangles"], "novel": r.get("novel"),
                            "quadruple_known_as": r.get("quadruple_known_as"), "engine": r["provenance"].get("engine"),
                            "search_id": r["provenance"].get("search_id"), "unit_index": r["provenance"].get("unit_index"),
                            "stored_utc": r.get("stored_utc")} for r in top]
    topg = sorted(gq, key=lambda r: (-r["n_extensions"], -r["n_edges"], r["key"]))[:12]
    c["qg_largest_gate"] = [{"quadruple": r["quadruple"], "n_ext": r["n_extensions"], "n_edges": r["n_edges"],
                             "edges": r["edges"], "novel": r.get("novel"), "quadruple_known_as": r.get("quadruple_known_as"),
                             "engine": r["provenance"].get("engine"), "search_id": r["provenance"].get("search_id"),
                             "unit_index": r["provenance"].get("unit_index")} for r in topg]
    anomalies = jl(R / "corpus" / "anomalies.jsonl")
    c["anomalies"] = len(anomalies)
    out["corpus"] = c

    # ------------------------------------------------------------ generators
    gens = {}
    for name, step in (("dkms_fast", "gen_dkms_fast"), ("order3", "gen_order3"), ("gibbs_irr", "gen_gibbs_irr")):
        rl = jl(R / "seeds" / ("%s.runs.jsonl" % name))
        starts = [x for x in rl if x.get("event") == "start" and x.get("started_utc", "") >= GATE_START]
        ids = {x["run_id"] for x in starts}
        ends = [x for x in rl if x.get("event") == "end" and x.get("run_id") in ids]
        units = [x for x in jl(R / "seeds" / ("%s.units.jsonl" % name)) if x.get("run_id") in ids]
        recs = jl(R / "seeds" / ("%s.jsonl" % name))
        before = pre["files"].get("results/P02/seeds/%s.jsonl" % name, {}).get("lines") or 0
        new = recs[before:]
        g = {"run_ids": sorted(ids), "invocations": len(starts), "units": len(units),
             "resume_points": [x.get("resume_at_unit") for x in starts],
             "unit_status": dict(Counter(u.get("status") for u in units)),
             "records_before": before, "records_after": len(recs), "records_new": len(new),
             "unit_cpu_seconds": round(sum((u.get("cpu_seconds") or 0) + (u.get("commit_cpu_seconds") or 0) for u in units), 1),
             "unit_wall_seconds": round(sum((u.get("seconds") or 0) + (u.get("commit_seconds") or 0) for u in units), 1),
             "driver_cpu_seconds": steps.get(step, {}).get("cpu_s"), "driver_wall_seconds": steps.get(step, {}).get("wall_used"),
             "end_events": [{k: e.get(k) for k in e if k not in ("params", "provenance", "versions", "code_sha256")}
                            for e in ends]}
        if units:
            u0, u1 = units[0], units[-1]
            g["first_unit"] = {k: u0.get(k) for k in ("unit", "t", "u", "height_t", "height_u", "triple", "triple_height") if k in u0}
            g["last_unit"] = {k: u1.get(k) for k in ("unit", "t", "u", "height_t", "height_u", "triple", "triple_height") if k in u1}
        if new:
            dg = [max(digits(e) for e in r["elements"]) for r in new]
            g["new_max_digits"] = {"min": min(dg), "median": statistics.median(dg), "max": max(dg)}
            g["new_in_known_py"] = sum(1 for r in new if canon_key(r["elements"]) in ks)
        cpu_min = (g["driver_cpu_seconds"] or g["unit_cpu_seconds"] or 0) / 60.0
        g["records_per_cpu_min"] = round(len(new) / cpu_min, 2) if cpu_min else None
        g["pairs_lines"] = len(jl(R / "seeds" / ("%s.pairs.jsonl" % name)))
        gens[name] = g
    # overlap of the new generator records with the corpus before the gate is implied by the miner's seed ingestion
    out["generators"] = gens

    # ------------------------------------------------------------ typeab seeds, clique, candidates
    man = GATE / "seeds_typeab_manifest.json"
    out["typeab_seed_manifest"] = json.loads(man.read_text()) if man.exists() else None
    try:
        out["clique_report"] = json.loads((R / "clique" / "report.json").read_text())
        out["clique_report"].pop("K6_new", None) if len(out["clique_report"].get("K6_new") or []) > 50 else None
    except FileNotFoundError:
        out["clique_report"] = None
    cand = R / "candidates"
    out["candidates_files"] = sorted(p.name for p in cand.iterdir()) if cand.exists() else []
    (GATE / "gate_summary2.json").write_text(json.dumps(out, indent=1, default=str))
    brief = {"cpu_total_s": out["cpu_total_s"],
             "steps": {k: {kk: v[kk] for kk in ("wall_used", "cpu_s", "done_reason")} for k, v in steps.items()},
             "miner": {sid: {"units": m["units"], "wall": m.get("wall_seconds"), "cpu": m.get("cpu_seconds"),
                             "units_per_wall_hour": m.get("units_per_wall_hour"), "units_per_cpu_hour": m.get("units_per_cpu_hour"),
                             "certified_fraction": m.get("certified_fraction"),
                             "per_type": {t: {kk: d.get(kk) for kk in ("units", "certified", "x_hist", "levels",
                                                                        "units_per_wall_hour_in_mix", "new_sextuples",
                                                                        "new_almost", "flagged")}
                                          for t, d in m["per_type"].items()}}
                       for sid, m in miner.items()},
             "corpus": {k: c[k] for k in ("sextuples_total", "sextuples_stored_in_gate", "by_source", "by_search",
                                          "novel_in_gate", "almost_total", "quintuples_multi_total",
                                          "quadruple_graphs_in_gate", "qg_max_edges_in_a_vertex_triple_hist_all",
                                          "qg_max_edges_in_a_vertex_triple_hist_gate", "anomalies")},
             "found_by_miner_in_gate": len(c["found_by_miner_in_gate"]), "almost_in_gate": len(c["almost_in_gate"]),
             "generators": {k: {kk: v[kk] for kk in ("units", "records_new", "driver_cpu_seconds", "records_per_cpu_min")}
                            for k, v in gens.items()},
             "candidates": out["candidates_files"]}
    print(json.dumps(brief, indent=1, default=str))


if __name__ == "__main__":
    main()
