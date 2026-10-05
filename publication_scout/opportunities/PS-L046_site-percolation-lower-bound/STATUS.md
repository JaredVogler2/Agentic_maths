# PS-L046 status

Track(s): P · Ladder level: 7 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Role: none (GO queue) · Lead class
(brief §5.1): C, rigorous numerics / certified constant bounds
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** van den Berg & Ermakov 1996, Theorem 2.1: "The critical
probability for site percolation on the square lattice is larger than 0.556." Goal: a rigorous p_c^site(Z^2) ≥
0.556 + δ. Any meaningful δ must beat the method's own value 0.5560829.

**Why an agent can win here (§5):** the record rests on a hand-made 8-vertex comparison that its authors chose not
to extend (Remark iv). Exact automated belief propagation over all histories, with rational certificates, is cheap.

**Strongest prior art (with inspection level):** vdBE 1996 (full text, Ermakov thesis Ch. 2); Menshikov–Pelikh
1989 (not read); Riordan–Walters 2007 (confidence intervals only; §I–II read); Oberly–Wierman 2024/25 (upper bounds;
snippet and abstract). See `literature/SOURCES.md`.

**Attack strategies:**
* A0 reproduce vdBE: DONE (F02).
* A1/A2 full-history single-parent comparison with box certificate: DONE, certified 0.556788 (F01). The method is
  exhausted (F03.1).
* A5 exact BBW 1-independent boxes: DEAD (F03.3).
* A6 multi-parent / adaptive exploration with separator conditioning: NEXT.
* A7 other comparison subgraphs of S* (ceiling ≈ 0.576 for L): idea only.

**Kill criteria (pre-registered 2026-10-03):**
* K1: a flaw in the F01 reduction ⇒ withdraw F01, PARK.
* K2: a prior-art collision ⇒ PRIOR_ART_COLLISION.
* K3: A6 fails to certify ≥ 0.5575 within 3 work blocks ⇒ stop extending; finish F01 as a short note or PARK.

**High-value signal (brief §9.6):** none (small gain).

**Evidence so far:**
* `work/A0_reproduce_vdbe.out`, `work/A2_certify_box.out` (CERTIFIED 0.556788), `work/A3_polygon_float.out`.
* `verification/check_histories_bruteforce.out`, `verification/manifest.sha256`.

**Next gate:** level 8 human/probabilist proof review + primary-source/forward-citation bibliography; then expert-review packaging. A fresh 2026-10-05 search again found current sources describing 0.556 as the best known rigorous square-site lower bound and found no deterministic lower-bound collision; see `literature/PRIORITY_RECHECK_2026-10-05.md`. This strengthens priority evidence but does not replace the specialist citation audit. A6 multi-parent exploration is an optional significance upgrade, not a prerequisite for the present 0.556788 note.

**Human-only items:** probabilist review of Lemmas 2.1, 4.2 and 5.4; specialist bibliography/priority check (Menshikov–Pelikh, vdBE forward citations, Yu–Wierman); authorship/AI-disclosure decision before any external use.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | Openness checked: no rigorous lower bound above 0.556 after 1996 (deep_dive §2; caveat: citation APIs blocked) |
| 2026-10-03 | 1 → 2 | vdBE reproduced exactly (F02) |
| 2026-10-03 | 2 → 3 | New signal: exact-rational certificate of p_c ≥ 0.556788 (F01) |
| 2026-10-03 | 3 → 4 | Red team (`red_team/RED_TEAM_L046-dive_2026-10-03_v8tfe7.md`): SURVIVES_WITH_FIXES; its own exact certificate (no shared code) certifies 0.556788 (slack 1.6e-7) and fails at 0.556789; 60026/60026 real Z² histories inside the boxes |
| 2026-10-03 | 4 → 5 | independently reproduced: the red team's own exact certificate (no shared code) certifies 0.556788; self-contained exact checker `verification/check_boxes_exact.py` (218 containments, 599 inequalities, 4/4 negative controls fail); full reduction proof `findings/F01_full-history-bound-0556788/PROOF_reduction.md` (Theorem A, PROOF_DRAFT, not yet red-teamed); fidelity memo `verification/FIDELITY.md` |
| 2026-10-04 | 5 → 7 | Full reduction hostile-refereed (`red_team/HOSTILE_REFEREE_REDUCTION_2026-10-04.md`) and SURVIVES_WITH_FIXES; two rigor-writing defects fixed in the proof; refreshed novelty audit found no collision; private manuscript note drafted. Exact certificate remains independently reimplemented. |

**High-value signal (brief §9.6):** 2026-10-03, F01 p_c^site(Z²) ≥ 0.556788 (first improvement of the 1996 rigorous lower
bound 0.556 found; small), next milestone: full written reduction proof + self-contained exact box certificate (level 5–6),
then human expert/bibliography review (level 8); A6 remains an optional larger-gain extension. Significance: improves a rigorous bound on a classical constant
(the 0.556 has stood since 1996); the size of the improvement is small (7.9e-4 over the vdBE method's exact value).
