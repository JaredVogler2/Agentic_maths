# PS-L075 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (run claude/jolly-faraday-7qhvlh, deep-dive agent)
- Did: created the folder; read S1 (SoCG 2023), S2 (arXiv full version), S3 (Pchelina thesis: Ch. 3, Sec. 3.6, App.
  3.B, Sec. 5.1), S4 (2026 survey), S5 (Fernique 2022 + ancillary lower_bound.sage), S7 (Fernique 2025 survey); forward
  citations (Semantic Scholar, OpenAlex), arXiv-by-date and extended web searches; wrote the novelty gate before compute.
  Cloned the authors' repository (commit 9c0e7249; not copied, fetch script + hashes). Ported the binary flows to
  mpmath; recomputed δ_T for all 164 cases; swept binary flows over all cases; built exact certificates for the two
  hits; wrote two verifiers, negative controls, a corona enumeration and bundle upper bound; ran a weak small-cell
  SLSQP search on 17 near-miss open cases. Total compute well under 1 CPU-hour.
- Found: F01: cases 78 and 123 (open) refuted by binary packings from the b2 flows (densities >= 0.9115878 and
  >= 0.9113578 vs bounds 0.9109483 and 0.9094549 on all triangulated packings). Diagnosis: the authors' b2 deformation
  formula evaluates b2 at 0.5999 (true 0.9116). F02: baseline reproduced (case 53 0.909307, case 73 0.924545 >
  0.920565). F03: no further open case beaten; cases 16-18 are dominated by triangulated b4/b5 (not counterexamples).
  The implicit r6<->1 flow port failed (overlapping reading).
- Commits / CI: none by this agent (orchestrator commits).
- Next: red team + statement fidelity for F01; implicit flows; ternary flip-and-flow on near-miss cases 67, 87, 90, 82, 127.

## 2026-10-03 (red team)
- Did: independent replication of F01 from the definitions (red_team/replication/: exact Fraction verifier with sympy root
  isolation and Gauss-reduced translate range; 28 negative/boundary controls; triangulated-density bound via LP over corona
  count vectors with arb-checked rational dual certificates, plus control s := r2); statement-fidelity check against thesis
  Sec. 3.6, Thm 3.2, Sec. 5.1; re-evaluated the authors' b2 formulas; ~25 min novelty attack (web extended, arXiv API,
  Semantic Scholar, git ls-remote); recomputed delta_T for all 164 rows by a sector formula; csv incidence consistency check.
  Re-ran verification/verify_all.sh: passes; manifest OK.
- Found: F01 SURVIVES (densities >= 0.9115878300 / 0.9113578433 reproduced; bounds 0.9109483069 / 0.9094548637 reproduced,
  case 78 tightens to 0.9102079225 with unit-disc coronas; control reproduces delta(b2) = 0.9116274775). Label raised to
  INDEPENDENTLY_VERIFIED_CANDIDATE, ladder 3 -> 4 -> 5. No downgrades. Missing source added: journal version Computational
  Geometry 115 (2023) 102032 (metadata only). csv rows 49, 147, 152 have inconsistent triangle counts (caveat on F02/F03).
  Significance score 4 -> 3 suggested. All evidence is AI-only and correlated.
- Next: exact algebraic form of competitor densities; written averaging proof; read the CG 2023 journal version.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, theorist + certificate agent)
- Did: exact algebraic certification of F01 and a written proof. New code in `verification/exact_algebraic/`.
  * Two independent exact implementations: a python-flint quadratic tower over Q(s), and PARI/GP absolute number
    fields (installed pari-gp 2.15.4 via apt; python-flint, sympy, scipy via pip).
  * Corona enumeration in arb and in mpmath.iv, without the parity filter.
  * An LP with rational dual certificates; exact closure of the special coronas; minimal polynomials of the competitor
    density (alpha) and of the bound (beta); comparison by exact rational isolating intervals and by flint root balls.
  * An all-three-sizes variant and 18 negative controls plus 1 positive control.
  * Wrote `manuscript/F01_proof.md`: definitions, the competitor, Lemma A1 (finite packing check), Lemma 2 (periodic
    density), and Lemmas 1, 3–6 (non-crossing, sectors, admissible coronas, incidence identities with O(R) boundary
    terms, bundle structure). Theorem B covers every triangulated packing; then the main theorem and the gaps G1–G5.
  * Compute: under 25 CPU-minutes in total (PARI about 13 CPU-minutes on 2 threads).
- Found (F04, `PROOF_DRAFT`):
  * Competitor densities are pi*alpha, with alpha of degree 16 (case 78, 0.9115878318359455909) and degree 88
    (case 123, 0.9113578450809871528).
  * Triangulated bounds are pi*beta. Case 78: beta of degree 4 (6656X^4+1471488X^3+81951072X^2+807807744X-240959673),
    B78 = 0.9102079224696123022, the red team's sharper LP value, now exact with a closed form. Case 123: beta of
    degree 11, equal to the csv minpoly of delta_T, so B123 = delta_T = 0.9094548637038017570, attained (the ternary
    packing is densest among triangulated packings).
  * pi(alpha - beta) > 1.37e-3 and > 1.90e-3.
  * r is in Q(s) in both cases. Each disc size admits exactly 2 coronas (hexagonal + 1 special); all 6 special coronas
    close exactly.
  * A packing using all three sizes (one unit disc shrunk to r per 9x9 / 8x8 block) still beats every triangulated packing.
  * The two exact implementations agree on everything. All controls behaved as expected.
- Problems: the first iv run used 15-digit endpoints (fixed; it had wrongly excluded a closing corona). One
  wrong-target control (relabelling a disc that was already a unit disc in case 123) was fixed to relabel an s-disc.
  The evidence is correlated: all agents are from the same model family.
- Commits / CI: none by this agent (orchestrator commits).
- Next: an independent red-team reading of `manuscript/F01_proof.md` (needed for level 7); a figure; read the
  Comput. Geom. 2023 journal version (level 8).

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, discovery)
- Did: a new optimiser, `work/A6_ternary_slp_search/`. Each step solves a linearised LP (HiGHS) and then rescales the
  lattice so the configuration is feasible again; this is an adaptive-shrinking-cell scheme.
  * Calibration: it recovers hexagonal packing, the case-73 counterexample, the 6-disc b2 competitors of 78/123 (which
    the A4 SLSQP could not), and the triangulated cells of 82/87/134/127.
  * Sweep: all 70 remaining open cases, every non-unary cell with 2-4 discs plus the ternary cells with 5 discs,
    2N+2 deterministic starts each (18,620 runs).
  * Phase 2 (ternary flip-and-flow) on 12 near-miss cases: supercells of the best cells with size flips, jitter and
    expansion, plus ternary cells with 6 discs (1,284 runs).
  * Pipeline controls: case 73 is flagged; case 53 is not.
  * Compute: about 62 CPU-minutes on 2 cores.
  * The b6 implicit-flow port was not attempted; its small-cell optimum is covered only if it fits in 4 discs.
- Found (F05, `OBSERVED_PATTERN`): no open case has a found packing above δ_T + 1e-7. The only flag is case 16 (b4,
  known from F03).
  * δ_T is re-found in the 11 open cases whose triangulated cell has at most 5 discs.
  * In 24 cases the best small cell equals the A1 binary-flow value.
  * Case 57 has a non-triangulated 5-disc packing (13 contacts) at 0.909382320, which is 8.9e-7 below δ_T.
  * No exact verification was needed, because there was no candidate. The verifiers support radii {1, s} only.
- Problems: the evidence is a floating-point local search over a bounded cell size. The 5-disc recovery rate is low
  (1 of 16 starts in one control). The evidence is correlated: same model family as the other agents.
- Next: run SLP/flip moves starting from the authors' own triangulated packings (c/packings3discs.py); search cells of
  6-12 discs on 57, 67, 87, 90; extend the verifiers to three radii before any ternary claim.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, red team: hostile referee of manuscript/F01_proof.md)
- Did:
  * Read the primary sources myself (SoCG 2023 PDF, arXiv:2211.02905, arXiv:1808.10677v2 Annexe A, thesis §5.1 and
    Thm 3.2).
  * Wrote new code in `red_team/replication_F01proof/`, importing no project code:
    * radii re-derived from the FHS21 coronas;
    * unpruned corona enumeration (48,042 vectors, asin angle formula, arb at 400 bits);
    * exact incidence cone and extreme rays for Theorem B;
    * competitor rebuilt from the prose of §4, with a tangency-free exact rational certificate;
    * consistency checks of the minimal polynomials;
    * a 164-case soundness control.
- Found (F06, `INDEPENDENTLY_VERIFIED_CANDIDATE`): all four items SURVIVE, with no FLAW.
  * Lemma 4 is reproduced exactly.
  * B78 = 0.9102079224696123022, and B123 = δ_T.
  * δ − B = 1.3799e-3 and 1.9030e-3, certified in arb.
  * The competitor tables match to 4e-30.
  * Controls: 22/22 rejected.
  * One minor text GAP: S1 and S2 define density over squares, and §2 only asserts that this is ≤ δ⁺. The averaging
    paragraph in the report closes it.
  * Minimal-polynomial degrees are consistency-checked only.
  * Side observation: the csv rows of cases 49 and 147 are internally inconsistent, and their csv densities exceed the
    incidence bound.
  * Report: `red_team/REDTEAM_F01_proof_2026-10-03.md`. I appended "Red team" sections to F01 and F04.
- Problems: the evidence is correlated, since the red team is the same model family as the authors. The 2026 survey
  (S4) and the Comput. Geom. 2023 version were not read in this run.
- Next:
  * add the density-over-squares paragraph to `manuscript/F01_proof.md` §2 and Lemma 2;
  * then move to ladder 7, with F04 labelled `INDEPENDENTLY_VERIFIED_CANDIDATE`;
  * read the Comput. Geom. 2023 counterexample list (ladder 8).

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, novelty auditor)
- Did:
  * Ran the level-8 novelty re-audit (§12 steps 2-12) for F01/F04, cases 78 and 123.
  * Checked arXiv 2211.02905 versions: only v1 exists.
  * Tried to get the CG 115 (2023) 102032 full text from ScienceDirect, the Elsevier API, SSRN, HAL and Unpaywall. None worked.
  * Re-read in full text:
    * the thesis (HAL copy): footnote 6, Thm 3.2, App. 3.B and §5.1;
    * S4 §3.3;
    * S7;
    * arXiv v1 §4.
  * Forward citations:
    * OpenCitations for CG 115. One citer is Connelly-Zhang (DCG 2025); I read it in full text, and it cites CG 115 only for the q ≈ 0.651 record.
    * Semantic Scholar for seven seed papers.
  * Searched arXiv 2024-2026 listings (10 queries), the web (discovery terms and the exact densities and radii), GitHub (tooticki repos, code search) and GitLab.
  * Read the authors' pages and talks: Pchelina's slides from Oct 2024, Nov 2024, Dec 2025 and Feb 2026; Fernique's 2026 preprint list.
- Found (F07, verdict `BLOCKED`):
  * No collision in any readable source. Every recent author source says "45 counter examples". None is derived from b2. 78 and 123 are listed as open.
  * The authors' repository is still at commit 9c0e7249.
  * The journal version is known only from metadata, an abstract snippet ("40 pairs"), and later full-text sources by the same authors that cite it. Those sources exclude 78 and 123.
  * Report: `literature/NOVELTY_REAUDIT_2026-10-03.md`.
- Problems:
  * ScienceDirect and SSRN returned 403, and there is no open copy of the journal version.
  * The OpenAlex quota was exhausted (HTTP 429), so OpenAlex citer lists were not obtained.
  * The 4th Crossref citer of CG 115 is unidentified.
  * The evidence is correlated: same model family as the discovery and red-team agents.
- Next:
  * Owner task O1 (about 5 min): check the CG 115 counterexample list for 78, 123 and b2. If they are absent, the verdict becomes `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` (ladder 8).
  * O2 (optional): identify the 4th citer, by the owner or by the next run once the OpenAlex quota resets.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, orchestrator)
- Fixed red-team GAP-1c (density over squares) in manuscript/F01_proof.md §2; F04 → `INDEPENDENTLY_VERIFIED_CANDIDATE`; ladder 5 → 6 (mechanism, F04) → 7 (red-teamed proof + certificates, F06). F07 novelty re-audit label set to `OPENNESS_UNCONFIRMED` (verdict BLOCKED on the paywalled CG 2023 journal version; owner task O1). Role: secondary (signal).
- Next: Part C prep (C0 harvest, pinned CI gate for verification/exact_algebraic/), O1.
