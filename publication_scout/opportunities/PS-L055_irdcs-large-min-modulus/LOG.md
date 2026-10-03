# PS-L055 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (claude/admiring-einstein-lp41gq)
- Did: block blow-up construction; coarse planning by CP-SAT; explicit run absorber; proof; verification; red-team.
- Found: Theorem M (F01). Negative: many coarse models infeasible (exploration §6).
- Commits / CI: 44cf2ca … aa1ff33 (Agentic_maths PR #131).
- Next: citation search, Lean formalisation, lengths not of the form 45t.


## 2026-10-02 (Codex, research/2026-10-02-mps-extension)
- Reviewed latest main in both repositories (353305b / 335b629). No mathematical-project PR was open; governance PR #134 remains separate.
- Found explicit 61t and 65t families using the existing gadget method (F02). No improved asymptotic constant.
- Verified all finite plan inequalities, 102 t values per family, four negative controls per plan, and ten checks with the existing P05 verifier. Original Theorem M also independently rechecked at 100 t values.
- Six stronger-ratio searches timed out at 40 seconds each. Archived UNKNOWN without turning it into INFEASIBLE.
- Retrieved Myerson's direct MathOverflow answer, overcoming the earlier parent-URL failure. Novelty audit still incomplete.
- Next: full citation audit and formalization of the core gadget lemmas; do not treat further easy plan/table extensions as separate publications.

## 2026-10-03 (claude/jolly-faraday-w0hui6, finish slot, Part C step C9 + §9.6 statement fidelity)
- Did: read the MPS 2009 author manuscript, IWOCA 2007, WCNT 2006 006:13 and Emanuel's thesis (Ch. 1, 2, 5) in full or at
  targeted depth; pulled MO answer 499017, its comments and all answers to 462981 through the StackExchange API; re-queried
  OpenAlex, Semantic Scholar and Crossref; searched arXiv, Zenodo and the web with discovery terminology. Wrote
  `literature/STATEMENT_FIDELITY_2026-10-03.md` and `literature/PRIOR_ART_AUDIT_2026-10-03.md`. Added
  `verification/fidelity_check.py`, which re-checks the definitions from the congruences: 66 admissible t ≤ 200 pass,
  and 4 of 4 negative controls are rejected (about 1 CPU-minute).
- Found: fidelity confirmed. Theorem M answers "Can the smallest modulus of an IRDCS be arbitrarily large?", which is
  the second part of MPS09 problem (1). No prior answer found. MO 499017 does not ask or answer it; its Q2 is a
  different question. Cautions for the write-up: the problem is compound and its numbering differs between versions;
  Conjecture 5.1 (length 4M − 3) and "every M" are NOT claimed. The task text's expansion "irredundant distinct" is wrong.
- Negative / blocked: published DM version (403), Google Scholar (302), OpenAlex citing list (daily budget),
  Semantic Scholar search (429), GitHub-wide search (scoped token). These are owner actions O1–O3.
- Level 7 → 8. Next: CI reproduction package and Lean for Lemmas 1–5 (level 9).

## 2026-10-03 (C8 red-team reconstruction, claude/jolly-faraday-w0hui6)
- Did: rebuilt Theorem M using only the write-up in research/P05_MPS1_CONSTRUCTION_2026-10-02.md, without reading any
  project code. Re-derived every lemma and plan inequality by hand. Wrote my own stdlib checker (congruence expansion,
  multiplicity array, a witness point for each class, exact moduli interval):
  verification/reconstruct_2026-10-03/.
- Found: no gap. All 3332 admissible t in [5, 10000] plus t = 100001 and 100003 PASS (15.6 CPU-min). 28/28 negative
  controls fail as expected (drop one class, shift a residue, 3 | t, even t, (9,27) as Z-type, absorber moved). One
  cosmetic finding: t = 1 also works, so the hypothesis t ≥ 5 is not sharp. One unstated absorber condition,
  e + 1 ≤ K − 1, holds in the plan. Report: red_team/RECONSTRUCTION_2026-10-03.md. Same-model caveat applies.
- Next: human review; the STATUS/README/opportunity.json updates belong to the owning agent.

## 2026-10-03 — run claude/jolly-faraday-49ssgh
- Integrated the stranded k2ueab gate into main (PR #143). The workflow `ps-l055-publication.yml` ran green on commit
  `7b9dd28` (Actions runs 37133102441 push and 37133112965 pull_request; run 37120266840 on k2ueab `28f371f` also
  green). Local run: PASS in 190 s. Level 8 → 9.
- Next: C10 manuscript and C11 packet (started this run), C12 freeze, C13 checklist.
- Later in run 49ssgh: Part C workflow (4 agents): manuscript `manuscript/theorem_m.md`, HARVEST.md, packet,
  checklist, author brief, venue fit; hostile referee (manuscript only, own checker, t = 1, 5, 7, 11, 13 brute force):
  SURVIVES with 6 minor issues, all fixed; fidelity audit FAITHFUL. Gate green on main `1c217edc` (run 37134217129)
  and `e25e81b5` (run 37134847128). Tag push refused by the git proxy; command handed to owner. Level 9 → 10 → 11
  (`EXPERT_REVIEW_READY`), status awaiting_human.
