#!/usr/bin/env python3
"""Merge every lead file in publication_scout/LITERATURE/*.jsonl into RAW_LEADS.md and raw_leads.json.

Permanent IDs: a lead keeps its PS-Lnnn ID forever. The mapping (source file, scout_id) -> PS-Lnnn is stored in
LITERATURE/lead_id_map.json; new leads get the next free number, existing ones are never renumbered.

Usage: python3 publication_scout/tools/build_leads.py   (run from the repository root or anywhere)
"""
import json, pathlib, collections, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIT = ROOT / "LITERATURE"
MAP = LIT / "lead_id_map.json"
# Order in which source files are numbered the first time they are seen.
ORDER = ["orchestrator_leads.jsonl", "scout_scheduling.jsonl", "scout_stochastic_manufacturing.jsonl",
         "scout_reliability_combopt.jsonl"]
REQUIRED = ["title", "field", "subfield", "tier", "question", "sources", "strongest_known_result",
            "why_maybe_unresolved", "minimal_publishable_improvement", "public_data_or_benchmarks",
            "independent_verification_possible", "required_tools", "compute_scale", "literature_saturation",
            "likely_publication_type", "reasons_to_reject_quickly"]
IEOR_WORDS = ("schedul", "queue", "queueing", "manufactur", "reliab", "inventory", "supply", "operations",
              "optimi", "logistic", "routing", "flow line", "production", "staffing", "maintenance",
              "integer program", "combinatorial optimization", "cutting", "packing", "project", "assembly",
              "simulation", "stochastic", "facility", "network design", "game")


def load_all():
    files = sorted(LIT.glob("*.jsonl"), key=lambda p: (ORDER.index(p.name) if p.name in ORDER else 50, p.name))
    # repository seed leads go last so external leads get the low numbers
    files.sort(key=lambda p: 99 if p.name == "repo_seed_leads.jsonl" else 0)
    out = []
    for f in files:
        for n, line in enumerate(f.read_text().splitlines(), 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                raise SystemExit(f"{f.name}:{n}: invalid JSON: {e}")
            rec["_file"] = f.name
            out.append(rec)
    return out


CANON = [  # (substring in field/subfield, canonical field), first match wins
    ("queue", "Queueing and stochastic systems"), ("stochastic and manufacturing", "Queueing and stochastic systems"),
    ("stochastic scheduling", "Queueing and stochastic systems"),
    ("bucket", "Manufacturing systems and supply chain"), ("manufactur", "Manufacturing systems and supply chain"),
    ("supply chain", "Manufacturing systems and supply chain"), ("flexib", "Manufacturing systems and supply chain"),
    ("schedul", "Scheduling"), ("reliab", "Reliability engineering"),
    ("integer programming", "Integer programming / combinatorial optimization"),
    ("combinatorial optimization", "Integer programming / combinatorial optimization"),
    ("benchmark", "Integer programming / combinatorial optimization"),
    ("game", "Algorithmic game theory, social choice, fair division"), ("social choice", "Algorithmic game theory, social choice, fair division"),
    ("fair division", "Algorithmic game theory, social choice, fair division"),
    ("online", "Online algorithms"), ("celestial", "Celestial mechanics / dynamical systems"),
    ("physics", "Computational physics (rigorous numerics)"), ("number theory", "Number theory"),
    ("combinatorics", "Combinatorics and graph theory"), ("graph", "Combinatorics and graph theory"),
    ("optimization", "Continuous optimization / certificates"), ("operations research", "Queueing and stochastic systems"),
]


def canon(rec):
    text = (rec.get("field", "") + " | " + rec.get("subfield", "")).lower()
    for key, name in CANON:
        if key in text:
            return name
    return "Other: " + rec.get("field", "")


def is_ieor(rec):
    if rec.get("tier") == "A":
        return True
    text = (rec.get("field", "") + " " + rec.get("subfield", "")).lower()
    return any(w in text for w in IEOR_WORDS)


def main():
    recs = load_all()
    idmap = json.loads(MAP.read_text()) if MAP.exists() else {}
    nxt = 1 + max([int(v[4:]) for v in idmap.values()] or [0])
    for r in recs:
        key = f"{r['_file']}::{r.get('scout_id', r['title'])}"
        if key not in idmap:
            idmap[key] = f"PS-L{nxt:03d}"
            nxt += 1
        r["lead_id"] = idmap[key]
    MAP.write_text(json.dumps(idmap, indent=1, sort_keys=True) + "\n")
    recs.sort(key=lambda r: r["lead_id"])
    problems = []
    for r in recs:
        miss = [k for k in REQUIRED if not r.get(k)]
        if miss:
            problems.append(f"{r['lead_id']} ({r['_file']}): missing {miss}")
    (ROOT / "raw_leads.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False) + "\n")

    by_field = collections.Counter(r.get("subfield") or r.get("field") for r in recs)
    n_ieor = sum(is_ieor(r) for r in recs)
    n_new = sum(not r.get("in_existing_repos") for r in recs)
    for r in recs:
        r["canonical_field"] = canon(r)
    fields = collections.Counter(r["canonical_field"] for r in recs)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = [f"# Raw research leads\n",
         f"Generated by `tools/build_leads.py` on {now} from `LITERATURE/*.jsonl`; the machine-readable version is "
         f"`raw_leads.json`. **Leads, not claims of openness or novelty** (prompt §7). IDs are permanent "
         f"(`LITERATURE/lead_id_map.json`).\n",
         f"**Counts.** {len(recs)} leads; {len(fields)} canonical fields ({len(by_field)} distinct subfield labels); "
         f"{n_ieor} IE/OR (tier A or IE/OR field); {n_new} not represented in the two earlier repositories.\n"]
    if problems:
        L.append("**Records with missing required fields:** " + "; ".join(problems) + "\n")
    L.append("## Summary table\n")
    L.append("| canonical field | leads |")
    L.append("|---|---|")
    for f_, c_ in sorted(fields.items(), key=lambda x: -x[1]):
        L.append(f"| {f_} | {c_} |")
    L.append("")
    L.append("| ID | title | field / subfield | tier | status | promise (scout) | competition 2024–26 | in repos | source file |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in recs:
        L.append(f"| {r['lead_id']} | {r['title']} | {r.get('field','')} / {r.get('subfield','')} | {r.get('tier','')} | "
                 f"`{r.get('initial_status','LEAD')}` | {r.get('scout_promise','')} | "
                 f"{str(r.get('competition_2024_2026',''))[:60]} | {'yes' if r.get('in_existing_repos') else 'no'} | "
                 f"`{r['_file']}` {r.get('scout_id','')} |")
    L.append("\n## Lead records\n")
    for r in recs:
        L.append(f"### {r['lead_id']} — {r['title']}\n")
        L.append(f"* **Field:** {r.get('field','')} / {r.get('subfield','')} (tier {r.get('tier','')}). "
                 f"**Status:** `{r.get('initial_status','LEAD')}`. **Scout:** `{r['_file']}` {r.get('scout_id','')}; "
                 f"confidence open: {r.get('scout_confidence_open','')}; promise: {r.get('scout_promise','')}/5.")
        for k, lab in [("question", "Exact question or gap"), ("strongest_known_result", "Strongest known result located"),
                       ("why_maybe_unresolved", "Why it may be unresolved"),
                       ("minimal_publishable_improvement", "Minimally publishable improvement"),
                       ("public_data_or_benchmarks", "Public data / benchmarks"),
                       ("independent_verification_possible", "Independent verification"),
                       ("required_tools", "Required tools"), ("compute_scale", "Rough compute scale"),
                       ("literature_saturation", "Apparent literature saturation"),
                       ("competition_2024_2026", "Competition 2024–2026"),
                       ("likely_publication_type", "Likely publication type"),
                       ("reasons_to_reject_quickly", "Reasons to reject quickly")]:
            L.append(f"* **{lab}:** {r.get(k,'')}")
        L.append("* **Sources** (date checked = `accessed`):")
        for s in r.get("sources", []):
            L.append(f"  * {s.get('authors','')} ({s.get('year','')}), *{s.get('title','')}*, {s.get('venue','')}. "
                     f"{s.get('doi_or_arxiv','')} <{s.get('url','')}> — accessed {s.get('accessed','')}; "
                     f"inspected: **{s.get('inspection','')}**; peer reviewed: {s.get('peer_reviewed','')}. "
                     f"{s.get('relevance','')}")
        for q in r.get("quotes", []) or []:
            L.append(f"  > {q}")
        L.append("")
    (ROOT / "RAW_LEADS.md").write_text("\n".join(L) + "\n")

    F = ["# Field map\n", f"Generated {now} by `tools/build_leads.py`.\n",
         "| field | subfield | leads | lead IDs |", "|---|---|---|---|"]
    groups = collections.defaultdict(list)
    for r in recs:
        groups[(r.get("field", ""), r.get("subfield", ""))].append(r["lead_id"])
    for (f, s), ids in sorted(groups.items()):
        F.append(f"| {f} | {s} | {len(ids)} | {', '.join(ids)} |")
    F.append("\n| canonical field | leads |\n|---|---|")
    for f_, c_ in sorted(fields.items(), key=lambda x: -x[1]):
        F.append(f"| {f_} | {c_} |")
    F.append(f"\n**Totals:** {len(recs)} leads, {len(fields)} canonical fields, {len(groups)} field/subfield pairs, "
             f"{n_ieor} IE/OR, {n_new} new (not in earlier repositories).\n")
    (ROOT / "FIELD_MAP.md").write_text("\n".join(F) + "\n")
    print(f"{len(recs)} leads; canonical fields {len(fields)}; IE/OR {n_ieor}; new {n_new}; problems {len(problems)}")
    for f_, c_ in sorted(fields.items(), key=lambda x: -x[1]):
        print(f"   {c_:3d}  {f_}")
    for p in problems:
        print("  ", p)


if __name__ == "__main__":
    main()
