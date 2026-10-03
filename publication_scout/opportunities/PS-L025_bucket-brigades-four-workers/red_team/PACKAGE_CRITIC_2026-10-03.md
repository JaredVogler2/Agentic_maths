# PS-L025 package critic (hostile completeness check before EXPERT_REVIEW_READY), 2026-10-03

Run `claude/jolly-faraday-ajtslt`. Reviewer: a separate AI agent of the **same model family** as the authors, referees
and packager, so this check is correlated with theirs and is not independent. Nothing was committed, tagged, pushed or
sent. No manifest-listed file was touched: after the edits, `sha256sum -c verification/manifest.sha256` gave 8/8 OK.

**Read in full:** `manuscript/MANUSCRIPT.md`, `expert_review/{EXPERT_REVIEW_PACKET,HANDOFF_CHECKLIST,AUTHOR_BRIEF,VENUE_FIT}.md`,
`manuscript/THEOREM_A_WRITEUP.md` (all 682 lines), `red_team/STATEMENT_FIDELITY_2026-10-03.md`,
`literature/SOURCES.md` and `literature/NOVELTY_REAUDIT_2026-10-03.md`.

**Spot-checked:**
- `red_team/REFEREE_F07_2026-10-03.md` (issues m1–m6 and the run summary);
- the verdict lines of `red_team/REFEREE_WRITEUP_2026-10-03.md`, `REDTEAM_2026-10-03.md` and `C8_BLIND_RECONSTRUCTION_2026-10-03.md`;
- `findings/F03`, `F04` and `F07`;
- `literature/FORWARD_CITATIONS_2026-10-03.md` (OpenAlex rows);
- `publication_scout/CONTRIBUTION_LOG.md`;
- for floating point in `verification/*.py`: none found.

**Checked externally:**
- `gh run view 37140337785`: `success` on head `fb14b7b05a5f66ac6c2f740d78891a5040545412`, created 2026-10-03T17:23:41Z.
  - Python 3.11.16. S4 rejected 10 controls, S5 found 8/8 files hash-identical, and the log ends `runtime: 24s` / `PASS`.
  - The individual asserted counts match the counts quoted in the manuscript (C0 3000, C1 11, C2 11, C4 28 gaps and 7
    decompositions, C4T 70 and 4, C5 240/960/4805/4962, C5N 40/160/1132/3063, C5T 74/6457).
- Artifact 11279974517 is named `ps-l025-verification-fb14b7b…` and expires 2027-01-01T17:23:41Z.
- Run 37138664416: `success` on 5238dbc.
- The repository `JaredVogler2/Agentic_maths` is private (`gh api`: `private: true`).
- arXiv html of 2604.17127v1, re-fetched today, for the author affiliations and the Sec. 3.3 quote.

Legend: FIXED = edited by me in MANUSCRIPT.md or expert_review/*.md. OPEN = not fixed (reason given).

## (1) Claims stronger than the write-up or the fidelity memo allows

| id | where | issue | status |
|---|---|---|---|
| O1 | MANUSCRIPT §2; packet §2 and §9; brief; VENUE_FIT §1 | "generic outcome / generic case" for landing on the standard cycle. The fidelity memo (d) lists "generic" as not honest, because no measure statement is proved. | FIXED. Now "typical outcome" / "case 1 of Theorem A", with the observed basis given (all but 1 of 960 C5 starts) and "no measure statement is proved". |
| O2 | MANUSCRIPT, Theorem A′ tag | C5T was called a "tie certificate". C5T is a true-map cross-check, not a proof certificate (W§8A; the manuscript's own §4). | FIXED. The tag now reads C4T certificates plus a C5T cross-check. |
| O3 | AUTHOR_BRIEF | ADLM "settled three workers with the fastest worker first". This is broader than [S1, Thm 1.3], whose hypothesis is v3 ≤ v2 < v1 (fastest-first would also include v1 > v3 > v2). | FIXED. |
| O4 | AUTHOR_BRIEF | "two hostile AI referees who found no gap". The write-up referee's verdict was MINOR_FIXES (10 issues, including the foundation of Prop. 2.1), and F07 left m1–m6. | FIXED. Now "no fatal or major gap", with the fixes and the open dispositions named. |
| O5 | AUTHOR_BRIEF | "tens of thousands of hand-offs". The recorded maximum is about 26,000, near v2 ≈ v4 or v1 ≈ v4. "Very likely" was also used for the unproved measure-zero statement. | FIXED. Now "more than 20,000" and "plausible, not proved". |
| O6 | MANUSCRIPT §2 | "None of these treats n ≥ 4 …" included [S9], which was never read (paywalled; metadata only). | FIXED. The sentence now separates what was read from what was not; [S9] is marked not read. |
| O7 | Packet §11 | Bartholdi and Eisenstein called "co-inventor(s) of bucket brigades"; Lim "knows the unpublished work of the group". Neither is supported by any read source. | FIXED. Now "co-author of the foundational paper [S3]" and "student of the originating group (advisers per [N1])". |
| O8 | MANUSCRIPT title | "Asymptotic behaviour of four-worker bucket brigades with decreasing speeds" reads as covering all decreasing speed vectors. v2 = v3 = v4 (where the statement fails) and v1 = v2 are excluded. The abstract and §1.3 do state the exclusions. | OPEN. The title is the owner's decision. Suggested wording: "… with strictly decreasing speeds (and two tie families)". Not a blocker. |

No use of "resolves", "solves", "first", "breakthrough" or "almost every" as a claim remains in the five files (grep). The
words "solved" and "new" occur only in negations or in the mandated phrase "proposed new result pending …".

## (2) Citations against SOURCES.md and the re-audit

**Verified correct as cited:**
- [S1] arXiv:2604.17127v1, 18 Apr 2026, math.DS.
- [S2] Operations Research **47(3)**:488–491 (1999), doi 10.1287/opre.47.3.488.
- [S3] Operations Research **44(1)**:21–34 (1996), doi 10.1287/opre.44.1.21. Neither the wrong "Management Science
  42(12)" nor "47(4)" appears anywhere in the package.
- [S4] ORL 37(3):159–162 (2009).
- [S5] EJOR 172(1):213–229 (2006).
- [S6] NRL 56:293–299 (2009), doi 10.1002/nav.20337.
- [S8] POM 18(1) (2009).
- [S9] JIM 16(2):139–158 (2005).
- [S11] teaching note, 26 Feb 1998, URL.
- [S12] = re-audit N5, Childress NYU Feb 2005.
- [N1] Lim, PhD thesis, Georgia Tech, 2005.
- [N11] POM 23(7), doi 10.1111/poms.12091.
- The verbatim Sec. 3.3 quote matches the arXiv html re-fetched today.

| id | issue | status |
|---|---|---|
| C1 | [S2] Sec. 7 was quoted as "counterexamples to convergence 'are easily found'" (MANUSCRIPT §2, packet §2). The recorded wording is "examples to the contrary are easily found", in the context "fastest worker last is not sufficient for n ≥ 4" (SOURCES; F04). The source is the 1996 author preprint; the published scan was not text-checked. | FIXED in both files: verbatim quote, context and source version given. The same paraphrase is in `findings/F02` and `findings/F04`, which are outside my write paths. OPEN for the orchestrator (cosmetic). |
| C2 | "[S3] introduced bucket brigades". SOURCES has S3 only skimmed, and the historical-priority claim is unsupported. | FIXED ("the foundational analysis"). |
| C3 | The packet gave Meunier's affiliation as "CERMICS, École des Ponts / ENPC, …; corresponding author of [S1]". The arXiv html prints "CERMICS, ENPC, Institut Polytechnique de Paris, Marne-la-Vallée, France", and corresponding-author status was not visible. | FIXED. The printed text is now quoted verbatim, and corresponding-author status is marked "not checked". The three co-authors' affiliation was quoted verbatim and checked. |
| C4 | The piecewise-contraction claim in MANUSCRIPT §2 had no citation. | FIXED as a placeholder. [N12] was added, marked "search snippets only; to be confirmed and chosen by the human author". OPEN for the human author. |
| C5 | The re-audit (§4 matrix) says to cite S11/N4 as folklore. N4 (bbwh.pdf, 1996) was not cited. | FIXED (added [N4]). |
| C6 | "[S1] has 0 citing works in … OpenAlex". OpenAlex was checked only by a single-work `cited_by_count` (FORWARD_CITATIONS Q2); citing lists were blocked. | FIXED in the packet (qualifier added). MANUSCRIPT §2 wording is acceptable as is. |
| C7 | SOURCES.md still marks the S2 DOI string UNVERIFIED_FROM_MEMORY, although re-audit A1 and A6 resolved it (Semantic Scholar DOI lookup, Crossref). SOURCES also lists S11, a teaching note, as "peer reviewed: yes". | OPEN. Outside my paths; record-keeping for the orchestrator. |

## (3) Checklist ticks without real evidence

| id | item | finding | status |
|---|---|---|---|
| K1 | C12 "Commit SHA and CI run recorded; tag … handed to the owner" was ticked | The SHA and run are real (re-verified with `gh`). But the tick cited `EXPERT_REVIEW_PACKET.md` §6–§7, which is uncommitted. That is the same reason C10 and C11 were left unticked, so the checklist was inconsistent. | FIXED: unticked with reason; the handoff condition now counts four open boxes. |
| K2 | C4, C5, C6 and CI-gate ticks | Re-verified against the CI log: S1 counts, S3 `CHECK_MINIMAL PASS`, S4 "10 controls rejected", S5 "8/8 files hash-identical". `check_minimal.py` imports only `random, sys, fractions, itertools`. No floats in the verifiers. | Evidence real. |
| K3 | Statement-fidelity tick | Edits 1–5 are visible in W @fb14b7b. Two caveats. Edit 4 was applied imperfectly: W line 649 now attributes the "invariant open sets" to experiments as well, whereas [S1] exhibits Σ and only the 63,667 cycle is experimental. Edit 6 is only partial in W; MANUSCRIPT §3 now completes it. | The tick stands. The W wording is OPEN for the post-review revision (frozen file). |
| K4 | C3 (red team) unticked | Correct. The m1–m6 dispositions are proposed but not recorded. MANUSCRIPT now discloses the m1/m2 deviations from W explicitly (see M5). m6 (F07 "Not yet refereed separately") is outside my paths. | OPEN, blocker B1. |
| K5 | Stress-test tick (33 vectors, 3300 + 502 starts, 94 slow orbits resolved, up to about 26,000 resets) | Matches `REFEREE_F07` lines 100–135. | Evidence real. |

## (4) Proof-architecture summary against the write-up

**Checked line by line against W§2–§8A; consistent:**
- Prop. 2.1: any positive speeds; existence and uniqueness by a squeeze argument.
- Lemma 1: needs only r nonincreasing.
- The face table: 11 sets, 4 classes, periods 1/4/4/2.
- χ_∅, χ_1 (with T = 2r1r3 + r2² − r2r3² and D = r1²r2), χ_adj = λ − r1r3, χ_opp = λ + r2.
- Lemma E_4: hypotheses r1 > r2 ≥ r3 ≥ 1, and r2 > 1 for the opposite class.
- Cor. 5, the existence section and the closed forms (x*, b = r2/(1+r2), a = r1(r3−1)/(r1r3−1), Γ, N_G, N_H).
- The example v = (4,3,2,1): x* = (2/5, 7/10, 9/10) was re-derived by hand; the O_opp, O_adj and O_1 states are as in W§9.
- Prop. S (the neutral cycle, as in W§8A).
- The statement that no proof step depends on [OBSERVED] material or on floats.

| id | issue | status |
|---|---|---|
| P1 | Lemma 4 was summarised as "a bounded forward orbit … is its unique fixed point". This is imprecise. W says the unique fixed point exists, and a point with a bounded forward orbit equals it. | FIXED. |
| P2 | Lemmas 2 and 3 were stated without their hypothesis (F07 referee m1). W states it only in §8A step 2. | FIXED: "(r1 ≥ r2 ≥ r3 ≥ 1)" added to both rows. |
| P3 | The "Idea" paragraph said all four candidate fixed points are admissible, which is false for Theorem A′ at v3 = v4 (O_adj degenerates; W§8A step 5). | FIXED. |
| P4 | MANUSCRIPT §6 item 3 deliberately departs from W§8A ("near ties" → "near v2 = v4 or v1 = v4", m2). The manuscript also says W is authoritative "if the two disagree", and it did not disclose the departure. | FIXED. A "Known deliberate deviations" note now sits in the header. |

No misstatement of a logical step was found.

## (5) What a referee would immediately ask that was missing

| id | issue | status |
|---|---|---|
| M1 | Which initial states are covered (post-reset, x1 = 0), and how Δ is identified with ADLM's △ (fidelity memo edit 6). | FIXED (MANUSCRIPT §3). |
| M2 | "Does your method reprove ADLM Thm 1.3 (n = 3)?" The write-up withdrew that claim (referee issue 6), but the manuscript was silent. | FIXED (limitation 6: not claimed). |
| M3 | OR readers will ask about throughput and the design consequences of each orbit. | FIXED as a stated limitation (7). No new mathematics added. |
| M4 | The slow-landing record cited only the resolved F07 runs. It omitted that C5T left 40/420 starts undecided at a 400-reset cap and that C8 left 32 orbits undecided after 3000 resets. | FIXED (limitation 3, with an explanation of why undecided runs are not counterexamples). |
| M5 | Deviations from the authoritative write-up were undisclosed. | FIXED (header note; see P4). |
| M6 | The manuscript is not self-contained: the proofs are only summarised and live in W. A journal referee needs them inline. | OPEN. Acceptable for expert review, because the packet directs readers to W§1–§8A. Must be done in the post-review revision. |
| M7 | "Why not finish v2 = v3 = v4?" The F07 referee sketched a complete classification there (m4); it is recorded only as an observation (limitation 5). | OPEN, future work. Not a blocker. |
| M8 | No figure of the four exceptional orbits or of the glue mechanism. | OPEN, presentation. Not a blocker. |

## Verdict

**NOT_READY**: the blockers are procedural only. I found no mathematical or statement-fidelity defect, and every
substantive presentation, citation and scope issue in the five package files has been fixed or marked OPEN with a
reason. The remaining blockers are:

1. **B1.** Record the F07 referee dispositions m1–m6 in the folder (proposed in `HANDOFF_CHECKLIST.md`; m1 and m2 are
   now also reflected in MANUSCRIPT). The C3 box is open until then.
2. **B2.** Commit the new and edited files: MANUSCRIPT.md, expert_review/*.md and this report. Then tick C10, C11 and C12
   citing that commit, and either let the path-filtered CI go green on it or declare it metadata-only (the manifest files
   are unchanged).

Once B1 and B2 are done, the package meets the autonomous conditions for **READY_FOR_EXPERT_REVIEW**. The human gates
stay open: expert reading, bibliographic check of the re-audit §5 sources, an independent human run, authorship/AI
disclosure, venue, and the tag `ps-l025-expert-review-v1`.

The OPEN items O8, C1 (findings files), C4, C7, K3 (W wording), M6, M7 and M8 are not blockers. All of this evidence,
including this critique, comes from one model family.
