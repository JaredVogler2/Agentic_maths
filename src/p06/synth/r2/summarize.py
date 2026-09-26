#!/usr/bin/env python3
"""R2 (resumed run): final search accounting.

Reads results/P06/synth/r2/search_*.json (r2eng.c runs of the first session) and
search_v2_*.json (register-sound r2eng_v2.c re-runs), classifies each run, and writes
results/P06/synth/r2/search_summary_final.json plus a markdown table on stdout.

Classification:
  * register-free alphabets (no op reads the conflict register): r2eng.c pruning is sound,
    the recorded runs stand;
  * register-reading alphabets (km = 1 ops, SHIFT ops): the r2eng.c runs are superseded by the
    v2 re-runs; the old numbers are kept in the JSON for the record.
"maximal" marks the runs whose parameter box is not contained in another run of the same table
(reruns '...b' and nested boxes are not maximal).
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
OUT = os.path.join(ROOT, "results/P06/synth/r2")

REGISTER = {"Fkm_d3c7", "Bkm_d3c7", "Fkm_d4c6", "Fkms_d4c6", "Fkms_d4c6b", "Bkms_d4c6", "Bkms_d4c6b",
            "words_F_d6", "words_F_d6b", "words_B_d6", "words_B_d6b", "words_F_d7", "words_B_d7"}
MAXIMAL_OLD = {"F_d3c10", "F_d4c8", "B_d3c10", "B_d4c8", "FB_d3c9", "BF_d3c9", "Fbr_d3c9", "Bbr_d3c9"}
MAXIMAL_V2 = {"Fkm_d3c7", "Bkm_d3c7", "Fkms_d4c6", "Bkms_d4c6", "words_F_d7", "words_B_d7"}
FAMILY = {"F": "F moves, all parameter deviations", "B": "B moves, all parameter deviations",
          "FB": "F + B moves (inverse type +1)", "BF": "B + F moves (inverse type +1)",
          "Fbr": "default F moves + one branch on row 3", "Bbr": "default B moves + one branch on row 3",
          "Fkm": "F moves (<=2 dev.) + register modes", "Bkm": "B moves (<=2 dev.) + register modes",
          "Fkms": "F moves (<=1 dev.) + register modes + shifts", "Bkms": "B moves (<=1 dev.) + register modes + shifts",
          "words": "15 default moves (F, B on 3 pairs) + register modes"}


def fam(run):
    return run.split("_")[0]


def load(pattern, engine):
    rows = []
    for fn in sorted(glob.glob(os.path.join(OUT, pattern))):
        if os.path.basename(fn).startswith("search_summary"):
            continue
        rec = json.load(open(fn))
        nm = rec["near_misses"]
        n5 = rec.get("near_misses_by_n5", [])
        s = rec["summary"]
        rows.append({"run": rec["run"], "engine": engine, "direction": rec["direction"],
                     "family": FAMILY[fam(rec["run"])], "alphabet": rec["alphabet_size"],
                     "maxdepth": rec["maxdepth"], "maxcost": rec["maxcost"],
                     "tested": s["programs_tested"], "pruned": s["prefix_pruned"],
                     "register_split": s.get("register_split"), "pass_n4": s["pass_n4"],
                     "survivors": s["survivors"],
                     "min_fail4": min((r["fail4"] for r in nm), default=None),
                     "best_distinct5": max((r["distinct5"] for r in nm + n5), default=None),
                     "cpu_s": rec.get("cpu_seconds")})
    return rows


def main():
    old = load("search_[!v]*.json", "r2eng.c")
    new = load("search_v2_*.json", "r2eng_v2.c")
    for r in old:
        r["status"] = ("superseded by v2 (register pruning)" if r["run"] in REGISTER else "stands")
        r["maximal"] = r["run"] in MAXIMAL_OLD
    for r in new:
        r["status"] = "v2 re-run"
        r["maximal"] = r["run"] in MAXIMAL_V2
    final = [r for r in old if r["status"] == "stands"] + new
    tot = {
        "evaluations_all_rows_final": sum(r["tested"] for r in final),
        "evaluations_maximal_rows_final": sum(r["tested"] for r in final if r["maximal"]),
        "cpu_s_first_session_engine": round(sum(r["cpu_s"] or 0 for r in old), 1),
        "cpu_s_v2_reruns": round(sum(r["cpu_s"] or 0 for r in new), 1),
        "pass_n4_any": sum(r["pass_n4"] for r in final),
        "survivors_any": sum(r["survivors"] for r in final),
        "min_fail4_over_all": min(r["min_fail4"] for r in final if r["min_fail4"] is not None),
        "best_distinct5_over_all": max(r["best_distinct5"] for r in final if r["best_distinct5"] is not None),
    }
    with open(os.path.join(OUT, "search_summary_final.json"), "w") as f:
        json.dump({"totals": tot, "final_rows": final, "superseded_rows": [r for r in old if r["status"] != "stands"],
                   "note": "evaluations = complete programs whose n=4 map is injective (r2eng: every prefix "
                           "state-injective; v2: final map injective, prefixes pruned only on equal (state, register)); "
                           "rows overlap (reruns, nested boxes), maximal rows still overlap partly"}, f, indent=1)
    print("| run | engine | direction | alphabet (ops) | depth | cost | programs tested | pass n=4 | fewest n=4 failures (of 42) | best n=5 distinct valid (of 387) | CPU s |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(final, key=lambda r: (r["direction"], r["run"])):
        if not r["maximal"]:
            continue
        print(f"| {r['run']} | {r['engine']} | {r['direction']} | {r['family']} ({r['alphabet']}) | {r['maxdepth']} | "
              f"{r['maxcost']} | {r['tested']:,} | {r['pass_n4']} | {r['min_fail4']} | {r['best_distinct5']} | {r['cpu_s']} |")
    print(json.dumps(tot, indent=1))
    print("non-maximal final rows:", ", ".join(f"{r['run']}({r['engine']}, {r['tested']:,})" for r in final if not r["maximal"]))
    print("superseded:", ", ".join(f"{r['run']}({r['tested']:,})" for r in old if r["status"] != "stands"))


if __name__ == "__main__":
    main()
