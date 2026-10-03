# PS-L075 deep dive: Connelly's conjecture for ternary triangulated disc packings

Run claude/jolly-faraday-7qhvlh, 2026-10-03, deep-dive agent. Sources: `literature/SOURCES.md` (S1-S10, D1).

## 1. Frozen statement
Source S1 (Fernique-Pchelina, SoCG 2023), Conjecture 3: **"(Connelly, 2018). If a finite set of discs allows a
triangulated saturated packing, then the density of packings by these discs is maximized on a triangulated packing."**
Definitions there: a packing is *triangulated* "if the graph formed by connecting the centers of every pair of
tangent discs is a triangulation"; *saturated* if "no more discs from this set can be added". A "packing by a set
of discs" may use any subset of the sizes. This is how the authors' counterexamples are built: they use two sizes only.

Ternary instance: the 164 pairs (r, s), 1 > r > s, of Fernique-Hashemi-Sizova 2021 (S6), numbered 1-164. 15 have no
saturated triangulated packing, which leaves 149. Classification as of the thesis (S3, Oct 2023) and the survey (S4,
Feb 2026):
* the conjecture holds with a ternary optimum in 16 cases (53, 54, 55, 56, 66, 76, 77, 79, 93, 108, 115, 116, 118,
  129, 131, 146);
* it holds with a binary triangulated optimum in 16 cases (1-15, 19). The SoCG version had 15 and listed 19 as a
  counterexample; the thesis moved 19 to b6;
* it fails in 45 cases (thesis Thm 3.2 list);
* 72 cases are open (thesis Sec. 5.1): 18 "two coronas" (16, 17, 18, 36, 49, 52, 57, 58, 65, 78, 90, 114, 120, 148,
  155-158), 50 "empty polyhedra" (21, 22, 23, 26, 27, 34, 35, 46, 48, 50, 59, 61, 67-69, 71, 72, 74, 82, 83, 85-89, 91,
  94, 101-103, 105, 107, 109, 112, 113, 121-125, 127, 128, 130, 134, 140, 143, 145, 147, 149, 150), and 4 "mysterious"
  (45, 62, 75, 144).
Ambiguity noted: Fernique's 2025 survey (S7) counts "40 ... 18 binary ... 75 open", following the SoCG numbers.
The thesis numbers (45/16/72) are newer.
A solution for one case is either (a) a packing by these discs that is denser than every triangulated packing, which
is a counterexample, or (b) a proof that some triangulated packing is optimal.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | S6 FHS21 (intro, metadata); S9 Fernique 2019 (first page); S8 FP21 (metadata), 2026-10-03 | 164 cases; first counterexample, case 110 (FP21) |
| strongest current work | yes | S3 thesis Ch. 3, Sec. 3.6, App. 3.B, Ch. 5.1 (full text); S1/S2 (full text) | 16+16 proven, 45 refuted, 72 open; App. 3.B groups the counterexamples by source packing b1, b3-b9, bA, bB, with **none from b2** |
| papers citing the strongest work | yes | Semantic Scholar citations of arXiv:2211.02905 and 2107.14079; OpenAlex cites of S1 (1 citation) | only S4 (2026 survey), S7 (2025 survey), a 2025 3D paper, unrelated algorithm/simulation papers |
| exact equations / distinctive numbers | yes | the case-73 numbers 0.924545 / 0.920565 located in S3 and S4; our values for 78/123 (0.91159, 0.91136) are not in any source read | no hit |
| equivalent formulations / older terminology | yes | "compact packings" (Fejes Toth term used in S6/S7), "flip and flow", "Connelly conjecture", via arXiv API + web search | nothing beyond S1-S9 |
| recent preprints (last 24 months) | yes | arXiv API by date: "disc packings", ternary+packing+density, au:Pchelina, au:Fernique; web search (extended), 2026-10-03 | Pchelina 2025 (3D binary tetrahedra) only; no ternary-disc update |
| theses / dissertations | yes | S3 read (chapters above) | open list taken from Sec. 5.1 |
| code and data repositories | yes | D1 (github tooticki/ternary_triangulated_disc_packings, last commit 18 Jul 2023) read in full for part c; arXiv ancillary files of S5 | the authors' b2 deformation formula evaluates the b2 packing at 0.5999 instead of 0.9116 (F01 diagnosis) |
| author pages / errata | partial | Fernique LIPN page (no relevant update found); Pchelina ENS Lyon page (thesis PDF) | no errata found |
| negative results that could rule out the idea | yes | S3 Sec. 3.6: "Our method is not universal: there might be other deformations for certain cases to obtain even higher density and even more counterexamples ... (notably, among the cases discussed in Sections 5.1.2)" | the authors invite exactly this |
| source that poses the question verbatim (quote it) | yes | S3 Sec. 3.1-3.6: "The remaining 72 cases which are not covered by Theorems 3.1 and 3.2 are discussed in Chapter 5." S7: "Lower bounds could be obtained by efficiently applying the flip and flow method to triangulated ternary packings of [FHS21]" | posed in print by the authors |
| competition: forum/AI pages, AI-assisted preprints (date checked) | yes, 2026-10-03 | arXiv/web search; no problem-list forum exists for this question | none found. The original group (Fernique, Pchelina, now at ENS Lyon) is the only likely competitor |
| "assume it is already solved": 2-3 theses/surveys read in full | yes (relevant sections) | S3 thesis, S4 survey (2026), S7 survey (2025) | S4 (Feb 2026) still says "at least 45 counterexamples" |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for the 72 cases, as of the latest public sources (Feb 2026). The audit was
written after about 5 CPU-minutes of compute, which is below the 1 CPU-hour threshold.

## 3. Feasibility pilot
1. **Reproduction (F02)**: `work/A1_binary_flow_competitors/compare.py` recomputes δ_T for all 164 cases. It matches the
   csv to 1.5e-6 and thesis Table 3.1 (case 53: 0.909307). The port of the binary flows of Fernique 2022 reproduces the
   9 binary densities and the case-73 counterexample (0.924545). Run time about 1 minute.
2. **Sweep of binary flows over all cases** (same script): the best flow density at the ratios r, s and s/r, plus the
   hexagonal packing, beats δ_T in all 45 published counterexample cases, in all 16 binary-optimal cases, and in none
   of the 16 ternary-proven cases. Among the 72 open cases it beats δ_T in 5: 16, 17, 18, 78 and 123.
   * 16, 17, 18 (s = r5 exactly; case 16 also has r = r4 = √2-1): the winner is the *triangulated* binary packing b4
     or b5, so this is no counterexample. The conjecture there is equivalent to "b4 (case 16) / b5 (17, 18) stays
     optimal when a third size is allowed". The csv's 'density' column already records 0.920063 (b5). For case 16,
     b4 at 0.920151 is denser than the 0.920063 listed. That is a small observation, recorded in F03.
   * 78 and 123: the winner is a **non-triangulated** b2 flow (ratio 1:s ≈ r2 ≈ 0.54515). This became F01.
3. **Certification (F01)**: rational certificates, two independent verifiers, a corona enumeration bounding every
   triangulated packing, a positive control (case 73) and 12 negative controls. All of these checks pass, in under a minute in total.
4. **Small-cell periodic search** (`work/A4_small_cell_search/`, SLSQP with random restarts; binary cells of up to
   3+3 discs; 17 near-miss open cases × 3 ratios). This is exploratory and floating point. Results are in F03.
5. Not done: the implicit flows r6<->1 and rx<->r5 (a naive port gave overlapping configurations, `work/A3_b6_flow/`),
   ternary flip-and-flow, and anything on the proof side.

## 4. Scores (0-5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | 72 cases are listed as open in S3 Sec. 5.1 and S4 (Feb 2026); our sweep produced 2 certified refutations not in the 45-case list within one run. |
| Significance / impact if correct | 4 | Refuting the conjecture for additional named triplets answers a question posed in print (S3 p. 52: "The remaining 72 cases ... are discussed in Chapter 5"). The conjecture itself is already disproved in general (S1 Thm 4(c)), so each new case is a substantial special case rather than a first disproof. |
| Agent comparative advantage | 4 | The win came from a systematic re-run of published flows that exposed a formula slip in the authors' search code. Mechanical breadth plus exact certification is exactly the agent's edge. |
| Verification strength | 5 | Periodic packings with algebraic radii are certified in exact rationals in under a second. The triangulated upper bound is a finite ball-arithmetic enumeration. |
| Compute feasibility | 5 | Everything so far took under 10 CPU-minutes on one core. |
| Data accessibility | 4 | The case table and code are public (D1, no licence file, so it is fetched and not committed). The papers are CC BY 4.0. |
| Time to first falsifiable result | 5 | The first certified result came within this run. |
| Path to minimum publishable unit | 3 | Two extra counterexamples plus the b2 diagnosis make a short note or an addendum. A paper needs either many more cases (ternary flip-and-flow) or proofs. |
| Prior-art saturation (5 = low risk) | 4 | There is one small group, and their latest public word (Feb 2026) does not contain these cases. They could have unpublished updates. |
| Venue fit | 3 | Experimental Mathematics, Discrete & Computational Geometry (short note), or a SoCG/EuroCG abstract. A note with 2 cases is thin on its own. |
| Reproducibility | 5 | `sh verification/verify_all.sh` re-runs everything in about a minute after fetching the public data. |
| Human-expert dependency (5 = low) | 4 | A counterexample needs no expert to check. The framing and the statement-fidelity question ("packing by these discs" may use 2 sizes) are best confirmed by the authors' own usage, which we followed. |

Lead class (§5.1): computational counterexample search for a published conjecture in a small community. Gates for track P:
comparative advantage 4 ≥ 3 and verification 5 ≥ 3, so both pass. EV per run: P(correct and novel) is high for F01 (exact
certificates; the remaining risk is unpublished overlap). Value is moderate (2 cases now, with a realistic route to more
via ternary flows and further binary families). P(terminal) is high, and only a few runs remain to an expert-review
note. This makes it one of the better EV/run leads at this ladder level.

## 5. Decision
Gates: safety PASS (pure mathematics); data ethics n/a; IP none; licences: the papers are CC BY 4.0, the repository has
no licence, so its data is not redistributed (fetch script with a pinned commit and sha256).

High-ceiling test: significance 4 for each newly decided case. A full 149-case status table would be stronger but
needs the proof side, which is not agent-cheap. Not added to the high-ceiling shortlist.

**Decision: GO**. The run produced a certified signal (F01, two new counterexample cases). The next steps are cheap
and falsifiable: a statement-fidelity check and a red team of F01, then a broader competitor sweep (implicit binary
flows, ternary flip-and-flow from neighbouring ternary triangulated packings, a better small-cell search) on the
near-miss open cases (67, 87, 90, 82, 127, ... margins -2e-4 to -1.5e-3).

Pre-registered kill criteria (2026-10-03):
1. F01 is withdrawn if any independent re-check finds an overlap in either certificate, a triangulated packing for case
   78 or 123 with density ≥ the competitor, or a misreading of the conjecture (for example, competitors must use all
   three sizes). In that case the label becomes FALSIFIED and the project re-scopes.
2. If cases 78/123 turn out to be already published (an erratum, a talk, an updated thesis or repository), the label
   becomes PRIOR_ART_COLLISION and the project continues only if new cases are found.
3. PARK the extension if, after 3 runs of broader sweeps (implicit flows + ternary flip-and-flow + small-cell search
   with ≥ 4+4 discs), no further open case is refuted. The proof side is out of scope without a new idea.


## 6. Red-team note (2026-10-03, appended by the red team; decision unchanged: GO)
F01 survived independent replication (`red_team/REDTEAM_2026-10-03.md`); ladder 3 -> 5, label
`INDEPENDENTLY_VERIFIED_CANDIDATE` (AI-only, correlated). Score adjustments: Significance 4 -> 3 (the conjecture is already
refuted for 45 triplets; two more plus a code slip is addendum-sized unless more cases follow); Verification strength 5 is now
backed by a second agent's replication. Prior-art audit gap: the journal version (Computational Geometry 115, 2023, 102032)
was missing from §2 and has been read only at metadata level. Data caveat: csv rows 49/147/152 have inconsistent triangle
counts, so the near-miss margins of those open cases are suspect.
