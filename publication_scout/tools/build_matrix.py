"""Build CANDIDATE_MATRIX (csv, json and a ranked markdown table) from the 12-criterion score tables in DEEP_DIVES/*.md.

Each deep dive carries a table `| criterion | score | evidence |` with the 12 criteria of prompt §8 (the saturation and
expert-dependency criteria are oriented so that 5 = low risk / low dependency). This script only parses and ranks; the
scores and their one-sentence evidence live in the deep dives. Deep dives without a score table (audit incomplete) are
listed as unscored.

Ranking: the primary index is the unweighted total (max 60). To preserve uncertainty (prompt §8), the ranking is also
recomputed under three alternative weightings fixed in this file; a candidate's rank range across the four schemes is
reported. Usage: python3 tools/build_matrix.py (run from publication_scout/)."""
import csv, glob, json, os, re

CRITERIA = [
    ("Novelty opportunity", "novelty"), ("Publication significance", "significance"),
    ("LLM/coding-agent tractability", "tractability"), ("Verification strength", "verification"),
    ("Compute feasibility", "compute"), ("Data accessibility", "data"),
    ("Time to first falsifiable result", "time_to_signal"), ("Path to minimum publishable unit", "path_to_mpu"),
    ("Prior-art saturation risk", "saturation_low"), ("Venue fit", "venue"), ("Reproducibility", "reproducibility"),
    ("Human-expert dependency", "expert_dependency_low"),
]
SCHEMES = {
    "unweighted": {k: 1 for _, k in CRITERIA},
    "impact": {**{k: 1 for _, k in CRITERIA}, "novelty": 2, "significance": 2, "path_to_mpu": 2},
    "rigour": {**{k: 1 for _, k in CRITERIA}, "verification": 2, "reproducibility": 2, "saturation_low": 2},
    "risk_averse": {**{k: 1 for _, k in CRITERIA}, "saturation_low": 2, "expert_dependency_low": 2, "path_to_mpu": 2,
                    "novelty": 0.5},
}


def parse(path):
    text = open(path, encoding="utf-8").read()
    rec = {"file": os.path.relpath(path), "id": re.search(r"PS-L\d{3}", os.path.basename(path)).group(0),
           "title": text.splitlines()[0].lstrip("# ").strip()}
    scores, evidence = {}, {}
    for label, key in CRITERIA:
        m = re.search(r"^\|\s*" + re.escape(label) + r"[^|]*\|\s*([0-5])\s*\|\s*(.*?)\s*\|\s*$", text, re.M)
        if m:
            scores[key] = int(m.group(1)); evidence[key] = m.group(2)
    rec["scores"], rec["evidence"] = scores, evidence
    rec["scored"] = len(scores) == len(CRITERIA)
    m = re.search(r"##\s*5\.\s*Decision\s*\n+(.*?)(?:\n\n|$)", text, re.S)
    dec = m.group(1) if m else ""
    if not dec:
        m = re.search(r"\*\*Decision:\*\*\s*(.*?)(?:\n|$)", text)
        dec = m.group(1) if m else ""
    dm = re.search(r"(PROMOTE|KEEP_SCOUTING|KEEP|PARK|RETIRE|KILL)", dec)
    rec["decision"] = dm.group(1) if dm else "?"
    rec["decision_text"] = re.sub(r"\s+", " ", dec)[:300]
    return rec


def main():
    recs = [parse(p) for p in sorted(glob.glob("DEEP_DIVES/PS-L*.md"))]
    scored = [r for r in recs if r["scored"]]
    for r in scored:
        r["totals"] = {s: sum(w[k] * r["scores"][k] for k in w) for s, w in SCHEMES.items()}
    ranks = {}
    for s in SCHEMES:
        order = sorted(scored, key=lambda r: -r["totals"][s])
        for i, r in enumerate(order):
            ranks.setdefault(r["id"], {})[s] = i + 1
    for r in scored:
        r["ranks"] = ranks[r["id"]]
    scored.sort(key=lambda r: (-r["totals"]["unweighted"], r["id"]))
    with open("candidate_matrix.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "title", "decision"] + [k for _, k in CRITERIA] + [f"total_{s}" for s in SCHEMES]
                   + [f"rank_{s}" for s in SCHEMES] + ["deep_dive"])
        for r in scored:
            w.writerow([r["id"], r["title"], r["decision"]] + [r["scores"][k] for _, k in CRITERIA]
                       + [r["totals"][s] for s in SCHEMES] + [r["ranks"][s] for s in SCHEMES] + [r["file"]])
    json.dump({"criteria": CRITERIA, "schemes": SCHEMES, "scored": scored,
               "unscored": [{k: r[k] for k in ("id", "title", "decision", "decision_text", "file")}
                            for r in recs if not r["scored"]]},
              open("candidate_matrix.json", "w"), indent=1, ensure_ascii=False)
    # markdown table (the narrative sections of CANDIDATE_MATRIX.md are written by hand around this block)
    hdr = "| rank | id | candidate | decision | " + " | ".join(k for _, k in CRITERIA) + \
          " | total /60 | rank range (4 schemes) |"
    lines = [hdr, "|" + "---|" * (len(CRITERIA) + 6)]
    for i, r in enumerate(scored):
        rr = r["ranks"].values()
        lines.append(f"| {i + 1} | {r['id']} | {r['title'][:70]} | {r['decision']} | "
                     + " | ".join(str(r["scores"][k]) for _, k in CRITERIA)
                     + f" | {r['totals']['unweighted']} | {min(rr)}–{max(rr)} |")
    for r in recs:
        if not r["scored"]:
            lines.append(f"| – | {r['id']} | {r['title'][:70]} | {r['decision']} | " + " | ".join("–" for _ in CRITERIA)
                         + " | – | unscored |")
    open("candidate_matrix_table.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
