# Research Status

> **Legacy log, superseded 2026-10-02.** Scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md` and resume from
> `publication_scout/MASTER_STATUS.md`. Do not update this file. Record new work in `publication_scout/` (opportunity
> folders and `DAILY_REPORTS/`).

**Initialized:** 2026-09-23. **Last updated:** 2026-10-02, scheduled runs. **P03 (late-night run): leaf 16 of the n = 19 Earth–Moon programme is closed** (conditional on the reduction chain; refereed by an independent agent pass; only leaf 11 remains; `research/P03_LEAF16_ALPHA3_2026-10-02.md`). P05 side results (not part of the frozen theorem package): **Latest (late scheduled run): candidate answer to MPS open problem (1).** Theorem M (`PROOF_DRAFT`, explicit, elementary): for every t ≥ 5 with gcd(t, 6) = 1 there is an IRDCS of [1, 45t] whose classes have 2 or 3 points and whose moduli are exactly [12t − h, 31t + h], h = (t − 1)/2; so the minimum modulus (23t + 1)/2 of an IRDCS can be arbitrarily large, at ratio n/min < 90/23 ≈ 3.913 (Theorem LB: ≥ ≈ 3.871). Built by a block blow-up of a 45-block coarse plan with an explicit run absorber; checked literally for every admissible t ≤ 999 and by all three P05 verifiers on 76 certificates; further plans give lengths 46t, 49t, 57t, 58t (t ≤ 301 checked). Awaiting agent red-team and human expert review (`research/P05_MPS1_CONSTRUCTION_2026-10-02.md`). A parallel session independently tried the same blow-up idea with a different gadget library (shifted bands, no run absorber): its design LP is feasible at T = 72, but it found no integral design, so it is superseded by Theorem M. That session also re-checked Theorem M with a third literal checker of its own (all 134 admissible t ≤ 399 and t = 1001, 2003; moduli exactly [12t − h, 31t + h]); see `research/P05_MPS_Q1_BLOWUP_2026-10-02.md`. Evening scheduled run (MPS question (1)): an IRDCS whose classes all have 2 or 3 points (a {2,3}-cover) has minimum modulus ≥ (n + 1)/4, within about 0.008(n + 1) + 2.2 of Theorem LB's upper bound. **{2,3}-covers exist for every 65 ≤ n ≤ 202** (explicit covers, accepted by the Python and C verifiers), and for none of n ≤ 64 with n ≡ 0 (mod 4) (CP-SAT; an independent exhaustive C search confirms n ≤ 35). Conjecture C23: they exist for every n ≥ 65, which would answer MPS (1) positively with minimum modulus ≥ (n + 1)/4. Also an elementary Lemma P: no IRDCS consists only of 2-point classes (`research/P05_MPS1_EXPLORATION_2026-10-02.md` §5; `EXPERIMENTAL`/`CONJECTURE`, nothing claimed). Before that, the late scheduled run: **L(90..95) = 347, 351, 355, 359, 363, 366**, each at the parity threshold, so the least-length table is exact for every 10 ≤ M ≤ 95 (4M − L(M) = 13 for 87 ≤ M ≤ 94, 14 at M = 95). It also reproduced L(86..89) independently, with identical covers. A **sixth integrality gap** appears at (M, n) = (94, 362): the plain LP is feasible, but the parity bounds force S = 27, which is odd, while n is even (two independent checkers). The gaps are at M = 17, 32, 40, 64, 79, 94; the apparent spacing of 15 does not continue (no gap at M = 108, 109, 110 in threshold-only runs). Lower bounds were re-checked by `audit/lp_recheck_independent.py`, and covers were accepted by the Python, C, Rust and from-scratch checkers (`research/P05_PARITY_CUT_2026-10-02.md`, last addendum). Before that, the night scheduled run: **L(86..89) = 332, 335, 339, 343**, each at the parity threshold with no new gaps, so the least-length table is exact for every 10 ≤ M ≤ 89 (4M − L(M) = 12 at M = 86, 13 for 87 ≤ M ≤ 89). Lower bounds re-checked by `audit/lp_recheck_independent.py` (`audit/lp_recheck_86_89.jsonl`); covers accepted by the Python, C, Rust and from-scratch checkers (`research/P05_PARITY_CUT_2026-10-02.md`, last addendum). Before that, the evening scheduled run: **L(78..85) = 301, 305, 308, 312, 316, 320, 324, 328**, each at the parity threshold, so the least-length table is exact for every 10 ≤ M ≤ 85. 4M − L(M) = 11 at M = 78, 79 and 12 for 80 ≤ M ≤ 85. A **fifth integrality gap** appears at (M, n) = (79, 304): the plain LP is feasible but the parity certificate excludes it (two independent checkers). Lower bounds were re-checked by `audit/lp_recheck_independent.py` (`audit/lp_recheck_78_85.jsonl`), and covers were accepted by the Python, C, Rust and from-scratch checkers (`research/P05_PARITY_CUT_2026-10-02.md`, last addendum). Before that, a later scheduled run: **L(71..77) = 273, 277, 281, 285, 289, 293, 297**, each equal to the parity threshold (L(M) = 4M − 11 throughout), so the least-length table is exact for every 10 ≤ M ≤ 77; lower bounds independently re-checked by `audit/lp_recheck_independent.py`, covers accepted by the Python, C and Rust verifiers (`research/P05_PARITY_CUT_2026-10-02.md`, last addendum). Before that, the consolidating run: PRs #118, #119, #120 from parallel sessions merged; the table is now exact for every 10 ≤ M ≤ 70 (L(68..70) = 262, 266, 270, each equal to the parity threshold), and the three parity-cut integrality gaps (17, 64), (32, 122), (40, 153) now have a second, independent certification by LP-probing proofs (`results/P05/minmod_lower_bound/probe/`). A parity cut (the number of odd-size classes of an IRDCS of [1, n] is ≡ n mod 2) closes every integrality gap seen so far. So L(32) = 123 and L(40) = 154, and the least-length table L(M) is exact for every 10 ≤ M ≤ 67 at that time (`research/P05_PARITY_CUT_2026-10-02.md`). L(58) = 223, L(59) = 227 and L(65) = 250 were found by the HiGHS MIP model (`highs_mip.py`), which also cross-checks every gap and threshold instance. An exact SCIP + VIPR certificate pipeline (`vipr_minmod.py`) was added and validated on M = 17. Before that, 2026-09-27, night scheduled run: merged PR #111 (L(26) = 99, L(27) = 103, L(M) = 4M − 6 for M = 33, 35, 37, 38, 39). This run adds **L(34) = 130 and L(36) = 138**, again equal to the LP threshold (`bb_progress.py` covers). It also adds an independent exact re-check of every lower-bound step for M = 26..40, from n = M + 1, so these entries do not depend on Theorem LB. M = 32 is now the only open case with M ≤ 39. Before that, the evening scheduled run: P05 least-length table extended (`research/P05_MINMOD_LOWER_BOUND_2026-09-27.md` §B). The previously open L(26) = 99 and L(27) = 103 are settled by a new one-defect template model (`template_defect.py`). L(M) is now exact for 10 ≤ M ≤ 31 and for M = 33, 35, 37, 38, 39, where it equals 4M − 6. M = 32, 34, 36 are open. At M = 40, CP-SAT finds a second integrality gap (LP feasible at n = 153, CP-SAT finds no cover; not yet exactly certified; L(40) ≤ 155). Before that, the afternoon scheduled run: new P05 side results in the opposite direction (`research/P05_MINMOD_LOWER_BOUND_2026-09-27.md`). Every IRDCS of length n has minimum modulus ≤ ((2√10−4)/9)(n+1) + 2.16, i.e. the least length is L(M) > 3.87·M − 9.4 (`PROOF_DRAFT`; the previous bound was 2M + 6). Exact least lengths for 10 ≤ M ≤ 25 show that L(M) drops below 4M − 3 from M = 18. Emanuel's Conjecture 5.1 holds for 10 ≤ M ≤ 60. Before that, a later scheduled run: the P05 minimum-modulus-≥-4 corollary (Q4) is now Lean-verified (`lean/P05Q4/`, `P05.mainQ4`, all 200 certificates kernel-checked). Earlier the same day (scheduled run): P05 post-freeze strengthening. Minimum modulus ≥ 4 holds for every n ≥ 17 (`PROOF_DRAFT`; `research/P05_MINMOD4_COROLLARY_2026-09-27.md`); the frozen package is unchanged. Before that, 2026-09-26 (P05 expert-review freeze: P05 rows and section only).
Before that, 2026-09-25, about 09:35 UTC: a web-enabled prior-art audit
(`research/PRIOR_ART_AUDIT_2026-09-25.md`) updated the portfolio overview and the P05 and P04 openness and novelty
entries. Its citations and labels were then carried into the P05 and P04 documents. The P05 section was otherwise
written by the P05 session (2026-09-25). The P03 section dates from about 23:40 UTC on 2026-09-24. The P02 section was
last changed at about 05:00 UTC on 2026-09-24, when the active target switched to P02 after the P01/P02/P03/P06 triage.
The P04 sections date from 2026-09-23 22:45 to 2026-09-24 04:20 UTC; see the Audit and Fact-check logs of
`results/P04/REPORT.md`.

No problem is claimed `SOLVED`, and no result has had human expert review. **P05 is `EXPERT_REVIEW_READY`:** a
computer-assisted theorem whose only computational input is 351 explicitly verified certificates (a
`VERIFIED_FINITE_RESULT`), verified by a one-command clean-runner gate; it is a proposed new result pending independent
human expert review and bibliographic confirmation. Prior-art status: the Main Theorem is apparently new (no prior
statement found; specialist bibliographic confirmation required), and the "every modulus divisible by 3" statement is
`PARTIAL_PRIOR_ART` (see the P05 section). **P02, P03 and P04 are open and NOT solved.**

## Portfolio overview (2026-09-25, about 09:35 UTC)
| problem | state | strongest result | details |
|---|---|---|---|
| P01 Baillie–PSW pseudoprime | triaged 2026-09-24; not pursued | three independent BPSW verifiers (`src/p01/`); the Pomerance / Chen–Greene route was judged infeasible (expected number of solutions 2^-24 to 2^-265) | `research/TRIAGE_2026-09-24.md` |
| P02 rational Diophantine septuple | **stopped at the user's request** (2026-09-26 02:23 UTC; resources moved to P06); open, not solved; the final report was not written | no septuple candidate. The only almost-septuples found are publicly known ones; 34 are published. The hub search certified 1,269 hubs with 0 K4. Order-4 R-cycles: 13,522 diagonals, 0 squares; the 19/21 consequence has no prior statement found. Structure/families notes were refereed. Prior art in `research/P02_ORDER4_PRIOR_ART_2026-09-25.md` | `research/P02_STATUS.md` |
| P03 Earth–Moon | claimed 2026-09-24 (branch `claude/practical-noether-655iz3`); in progress | sub-goal N10 >= 20 (every biplanar graph on 19 vertices is 9-colourable). Leaves t = 12 and t = 15 closed by hand (`PROOF_DRAFT`, audit pending). **Leaf 16 closed 2026-10-02** (`VERIFIED_FINITE_RESULT`, conditional on the reduction chain): α(J) ≤ 3, and an exact three-level enumeration finds 1,522 + 42 bases with 0 extensions (`research/P03_LEAF16_ALPHA3_2026-10-02.md`). **Only leaf 11 (K6 ∨ C5) remains open** | P03 section below; `research/P03_SMALL_ORDER_NOTES.md`, `results/P03/` |
| P04 IRDCS with >= 3 hits | work complete, background runs stopped; open (MathOverflow Q1, checked 2026-09-25) | no H = 3 cover for n <= 108 (two independent code bases). n <= 105 was already reported by Emanuel's 2011 thesis (Ch. 4); P04 re-verifies it independently and extends it. Theorems A, B, B6, C | below; `results/P04/REPORT.md`; `research/PRIOR_ART_AUDIT_2026-09-25.md` F7 |
| **P05 IRDCS with minimum modulus >= 3** | **EXPERT_REVIEW_READY** (2026-09-27: all autonomous handoff items closed, including two pre-freeze red-teams (`research/P05_PREFREEZE_REDTEAM_2026-09-26.md`, `research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md`); **Lean 4 formal proof of the Main Theorem, including all 351 certificates, kernel-checked** (`lean/P05/`, `research/P05_LEAN_FORMALISATION_2026-09-26.md`); frozen theorem-artifact commit `a2b0b34` green on a clean runner (publication run 36286192721, Lean run 36286198824), superseding the `becc2e9` freeze after red-team B (`research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md`); tag `p05-expert-review-v1` awaits the owner because the git proxy refuses tag pushes: see `research/P05_EXPERT_REVIEW_PACKET.md` §6–§7); awaiting human expert review; Q2 still open on MathOverflow (see the novelty matrix for the dated check) | Main Theorem (computer-assisted; pending human review): such a cover exists for every n >= 17. **Post-freeze (2026-09-27; computer-assisted, Lean-verified in `lean/P05Q4/`): the same holds with minimum modulus >= 4** (lift M3 and N3 onto the two lanes mod 2; 200 direct certificates for 17..216; `research/P05_MINMOD4_COROLLARY_2026-09-27.md`). No earlier proof found (MPS 2007/2009, Emanuel 2011/2012, LMT 2012, MathOverflow); for n >= 25 it was implied by the unproved LMT 2012 conjecture | next section; `research/P05_PROOF.md`; `research/PRIOR_ART_AUDIT_2026-09-25.md` |
| P06 Gog–Magog bijection | **active** (branch `claude/optimistic-babbage-asvdof`, since 2026-09-26 01:35 UTC; all resources) | the foundation and scouting workflows are running: frozen definitions, two independent generators and verifiers, reproductions of Bettinelli and Biane–Cheballah, feature algebra, a technique survey and a fibre test | `research/P06_STATUS.md` |
| P07–P12 discovery engines | not started | – | source guides in `research/P07_*/` … `research/P12_*/` |

## P05: EXPERT_REVIEW_READY (2026-09-26; developed on branch `claude/optimistic-euler-em45dv`, now on `main`)
* **Active target:** P05 = MathOverflow Q2. Is there, for every n >= 17, an IRDCS of length n (distinct moduli
  m_i >= 2; every x in [1,n] satisfies exactly one congruence; every congruence has >= 2 solutions in [1,n]) whose
  minimum modulus is >= 3?
* **Exact current objective:** done for this phase: fix the audit findings and package the candidate
  (`results/P05/2026-09-24_candidate/`). Next: human expert review. The remaining bibliographic checks were done on
  2026-09-25 (see Blockers).
* **Open-status check date:** 2026-09-23 (dossier: Q2 open on MathOverflow, answer edited 2026-08-17). Web prior-art
  audits on 2026-09-23 and 2026-09-24 (`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`,
  `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`, `research/P05_M3_THEOREM.md` §8) found no statement of the theorem.
  Re-checked on **2026-09-25** from the primary sources (`research/PRIOR_ART_AUDIT_2026-09-25.md`): Q2 is still open on
  MathOverflow (`OPEN_CONFIRMED_AS_OF_2026-09-25`). Re-checked again on **2026-09-26** from the revision history of
  answer 499017 (`research/P05_PRIOR_ART_SEARCH_2026-09-26.md`): Q2 unchanged and unanswered.
* **Methods:** CP-SAT base searches and a lane-split search; lane lifting with a 3-adic separation (N3 covers closed
  under doubling, M3 covers under a three-lane step); two strong inductions from finite bases; three verifiers
  (Python, C, Rust); CaDiCaL/Kissat and exhaustive enumeration for the non-existence side.
* **Strongest result:** computer-assisted theorem (`research/P05_PAPER_DRAFT.md`, `research/P05_PROOF.md`): for every
  n >= 17 an IRDCS of length n with minimum modulus >= 3 exists, and for every n >= 109 one with every modulus
  divisible by 3. The only computational input is the explicitly verified finite Lemma (H), 351 certificates (N3 41–81,
  M3 109–326, P 17–108; `results/P05/verification/H351_manifest.sha256`). Proposed new result pending independent
  human expert review; status `EXPERT_REVIEW_READY` (2026-09-26). Stronger
  candidate (`research/P05_M3_THEOREM.md`): all moduli divisible by 3 for 98 <= n <= 107 and every n >= 109; candidate
  characterisation "exactly n >= 98 except 108", whose non-existence side is a `DRAT_CERTIFIED_FINITE_RESULT` since 2026-09-27 (`research/P05_DRAT_CERTIFICATION_2026-09-27.md`; encoding trusted). Novelty
  (since 2026-09-25):
  * the Main Theorem: no prior proof found (2026-09-25, 2026-09-26). For n >= 25 it was implied by the unproved 2012
    conjecture of Lyman, Morris and Toomey (a Cornell REU report found by the pre-freeze red-team). Apparently new;
    expert review and specialist bibliographic review are pending;
  * the divisible-by-3 statement is `PARTIAL_PRIOR_ART`, since existence at n = 99 and n = 129 was known.

  The earlier label was `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`. Publication status (2026-09-26):
  `EXPERT_REVIEW_READY` — not peer reviewed, not priority-confirmed, not a public solved claim.
* **Side package, Theorem LB (2026-10-02):** the rational form of Theorem LB ("every IRDCS of [1, n] has a modulus
  m with 120m ≤ 31(n + 1) + 260", hence L(M) > 3.87·M − 9.4) is Lean-verified (`lean/P05LB/`, `P05.LB.mainLB`,
  standard axioms only, CI `.github/workflows/p05-lb-lean.yml`); see `research/P05_LB_LEAN_FORMALISATION_2026-10-02.md`.
* **Verification status:** five agent audits (A1–A5) found no mathematical error; their minor findings were applied
  (`research/P05_PROOF.md` §13). All 351 (H) files were regenerated from scratch in a clean clone and accepted by four
  checkers (A3). Constructed covers were verified for every n <= 10^5 and at sizes up to 10^8. No human expert review
  yet.
* **Compute spent (estimate):** about 8–10 CPU-hours in total: 2.5 CPU-hours of ledgered base searches, about
  2.7 for A3's regeneration, and the rest in audits, SAT runs and enumerations.
* **Next three experiments:** (1) done 2026-09-27: DRAT proofs (CaDiCaL 3.0.0, all checked by drat-trim) for
  M3(n) = ∅ at n = 3..97 and 108 and N3(a) = ∅ at a = 2..33, 35, 40, now `DRAT_CERTIFIED_FINITE_RESULT` with the CNF
  encoding trusted; supplementary, not a Main Theorem dependency (`research/P05_DRAT_CERTIFICATION_2026-09-27.md`); (2) done 2026-09-26: Lean formalisation
  of the lane lemma, the two recursion steps, the inductions and the finite part (`lean/P05/`);
  (3) exploratory: MPS question (1), large minimum modulus for all large n, by the same lane-lifting method.
* **Blockers:** human expert review and specialist bibliographic review are pending. The AI bibliographic checks of
  2026-09-25 found no prior statement (the 2026-09-26 search and red-team later added LMT 2012, a conjecture). They were done by
  `research/PRIOR_ART_AUDIT_2026-09-25.md`, which read MPS 2009 (preprint), MPS IWOCA 2007, Emanuel's thesis and the
  current MathOverflow page:
  * the secondhand note is **confirmed**. MPS 2009 Open Problem (3) (= MPS 2007 Open Problem (5)) gives an IRDCS of
    length 129 with every modulus divisible by 3, built by the three-lane step. Emanuel 2011 §2.4.0.1 gives one of length
    99. So the divisible-by-3 statement is `PARTIAL_PRIOR_ART`; its all-n form and the characterisation were not found;
  * the Main Theorem (minimum modulus >= 3 for every n >= 17) appears in none of these sources:
    `NO_PRIOR_STATEMENT_FOUND_2026-09-25`. Q2 is still open on MathOverflow (answer last edited 2026-08-17);
  * side result (`PROOF_DRAFT`): for every n >= 327 the construction contains the consecutive moduli 9, 6, 3. This
    answers an open question of Emanuel's thesis (§2.4.0.2);
  * done 2026-09-25: these citations and labels are now in the P05 documents:
    * `research/P05_PAPER_DRAFT.md` (§3, §9.1, §9.3, Remark 9.7, §12, References);
    * `research/P05_PROOF.md` (§10.1, §12, §13);
    * `research/P05_M3_THEOREM.md` (§8.4);
    * `research/P05_STATUS.md`;
    * `src/p05/README.md`;
    * the package `results/P05/2026-09-24_candidate/` (README §9, `note.md`, `candidate.json` labels, with the old
      labels kept in `label_history`).

## Active target: P02, rational Diophantine septuple (since 2026-09-24)
* **Question:** find seven pairwise-distinct nonzero rationals a1..a7 with a_i·a_j + 1 a rational square for all 21
  pairs.
* **Claim and plan:** `research/P02_STATUS.md`. Frozen statement: `research/P02_FROZEN_STATEMENT.md`.
* **Why P02:** `research/TRIAGE_2026-09-24.md`. That file holds the triage of P01, P02, P03 and P06: a deep assessor
  per problem, then a three-lens judge panel. P06 was the runner-up.
* **Open-status check:** `OPEN_CONFIRMED_AS_OF_2026-09-23`, from the offline dossier (Dujella's open-problems list,
  2026-03-28). Web-search snippets on 2026-09-24 show no newer claim.
* **Current objective (2026-09-25):** phase 2. See `research/P02_STATUS.md` §Status.
  * Phase 1 is done: two verifiers, the frozen statement, the known objects and the certified extension engine, each
    adversarially reviewed and fixed.
  * The structure census is done. It found the type-A/B almost-septuple mechanisms.
  * The mining yield gate is done: 1.51 CPU-h, 2,224 verified sextuples in the corpus, 0 new almost-septuples and 0
    septuple candidates. Broad mining is stopped.
* **Running:**
  * the hub search (K4 search among the coset points of one triple curve);
  * parametric almost-septuple families on the DKP a/b surfaces and the seed-1 curve, with a referee to follow.

## Previous target (work complete, background runs only): P04
### P04 target
**P04: exact congruence cover with every class hit at least three times.**
* Question: does [1,n] have, for some n, an exact cover by congruence classes with pairwise distinct moduli m >= 2 in
  which every class contains at least 3 points?
* The H = 2 case is the ordinary IRDCS (Myerson–Poon–Simpson 2009).
* The frozen statement is in `research/P04_SOURCE_DOSSIER.md`. The artifact index is `results/P04/README.md`.

P05 (the min-modulus >= 3 variant) is worked on by another session; see `research/P05_STATUS.md`. Its computer-assisted theorem
(`EXPERT_REVIEW_READY`) is summarised in the section "P05: EXPERT_REVIEW_READY" above.

## Exact current objective
There are three objectives, in order:
1. Done at about 23:12 UTC: the unconditional endsearch run at n = 100 (and the confirmation at n = 102) raised the
   range backed by two independent code bases from n <= 99 to n <= 102; the confirmations at n = 103..108 (by
   2026-09-24 04:15 UTC) raised it to n <= 108.
2. The endsearch confirmation (n = 109..114) and the "IRDCS with <= 1 two-hit class" scan (n >= 72) are stopped: container restarts at about 12:12 and 18:12 UTC on 2026-09-24 killed the n = 109 confirmation and the n = 72 scan before they finished (the runs restarted at 12:14 were killed at 18:12), and they were not restarted again. The last completed results are n <= 108 and n <= 71.
3. Hand over a verification package: a web-enabled novelty and openness check, an external DRAT re-check, and a
   human or Lean review of Theorems B6 and C.

## Current open-status check date
* **2026-09-23**, from the offline dossier: `OPEN_CONFIRMED_FROM_CURRENT_MATHOVERFLOW_AS_OF_2026-09-23`. The dossier
  reports that the MathOverflow answer was last edited 2026-08-17.
* No P04 agent had network access. A web-enabled audit on **2026-09-25** (`research/PRIOR_ART_AUDIT_2026-09-25.md`, F5
  and F7) found the following:
  * Q1 is still open on MathOverflow (answer last edited 2026-08-17): `OPEN_CONFIRMED_AS_OF_2026-09-25`. It was first
    asked in MPS 2007/2009;
  * **prior art for the finite range.** Emanuel's 2011 thesis (Ch. 4) reports an exhaustive search with "no IRDCS with
    minhits ≥3 for lengths up to and including 105". It also gives a primary-position constraint close to our positional
    lemma, and order bounds. Our finite result therefore goes beyond the thesis only for n = 106..108 (two code bases)
    and 109..114 (one code base); for n <= 105 it is an independent multi-solver re-verification;
  * Theorems A, B, B6 and C were not found in the sources read.
* Done 2026-09-25: `results/P04/REPORT.md` cites the thesis in its abstract, §2, §3(a), the positional-lemma row of
  §3(b), and §8 and §9. `results/P04/README.md` indexes the audit.

## Methods attempted
**Verifiers.** Two independent verifiers: Python, and C with its own JSON parser.

**Five independent exhaustive code bases:**
* CP-SAT (OR-Tools);
* dancing links / bitset exact cover (`dlx.c`: plain engine, and a fast mode with reflection breaking and probe
  pruning);
* MRV bitset backtracker (`endsearch.c`: count mode, work splitting, short-class cap);
* SAT with CaDiCaL/Glucose and a forward DRAT/DRUP proof checker (own checker), including cube-and-conquer;
* plain brute-force counting.

**Proof-side methods:**
* LP/Farkas weight certificates (continuum and discrete, exact rational);
* unsat cores and end-window relaxations;
* periodic / ℤ-disjoint cores;
* symmetric covers;
* lane lemmas, including a restricted mod-4 lane relaxation.

**Construction-side methods:**
* tabu, LNS with exact repair, randomized DFS;
* pencil searches;
* maximal-extension scoring;
* restricted and min-2-hit CP-SAT.

Details are in `results/P04/README.md` and `research/P04_*.md`.

## Strongest result
**Finite (exhaustive).** No H = 3 cover exists:
* for every n <= 108, from at least 2 independent code bases (label VERIFIED_FINITE_RESULT). Both lines are
  unconditional only for n <= 95 and n = 100. For n = 96..99 and 101..108 the second (`dlx.c`) line uses reviewed
  reflection breaking and probe pruning; the endsearch line is unconditional for every n <= 108;
* for every n <= 84, from at least 3, with DRAT/DRUP-checked SAT proofs (unconditional for n <= 80);
* for n = 109..114, from `dlx.c` only (label EXPERIMENTAL_SIGNAL), using only its fast mode with reflection breaking
  and probe pruning.

The DLX frontier was stopped after n = 114. No accepted UNSAT line exists for n > 114.

The numbers are generated by `python3 results/P04/summarize_ledger.py`, which writes `results/P04/COVERAGE.md`.

**Theorems.** These are proved and refereed by independent agents, and are PROOF_DRAFT until reviewed by a human
expert:
* the positional, restriction, lane and maximal-extension lemmas;
* Theorem A: the classes cannot all have exactly 3 points;
* Theorem B: some modulus is <= n/5;
* **Theorem B6** (computer-assisted): every H = 3 cover has a class of modulus <= n/6, hence at least 6 hits;
* Theorem C (IRDCS form): for n >= 192, every IRDCS with at most one 2-hit class has a modulus <= n/6;
* the LP over classes with <= 5 hits is infeasible for every n.

**Near-misses.**
* 36 IRDCS with exactly two 2-hit classes, at 29 lengths from 53 to 107, plus 3 with exactly three (n = 54, 55,
  56), all in `results/P04/construct/near_miss/` (39 files). Each is accepted by both verifiers at H = 2 and
  rejected at H = 3 (all 39 re-checked in the fact-check, about 23:10 UTC). The n = 58 cover of
  `research/P04_PROOF_ATTEMPT_2.md` §1.1 and the construction checker's covers (`research/P04_CONSTRUCTION_NOTES.md`
  §11.3: t = 2 at n = 60, 65, 66; t = 3 at n = 54, 56) were saved as JSON in commit `4ef1deb`.
* No IRDCS with at most one 2-hit class exists for any n <= 71. This is exhaustive but uses one code base for
  n >= 17.
* t_min = 2 exactly at n = 53, 55, 57, 58, 60, 61, 65, 66, 68 and 69 (certificate plus the t <= 1 scan).
  t_min(54) = t_min(56) = 3 (certificate plus N_{<=2} = 0; for n = 56 this rests on endsearch alone, with and
  without its symmetry cut).

## Verification status
**Solver and verifier reviews.** Four adversarial reviews (endsearch, DLX, SAT, CP-SAT with the verifiers) found
**no soundness bug**. Their minor findings were fixed, except for these:
* DLX F5 (latent) is deferred;
* the verifier corpus additions and the Python MALFORMED handling are still to do.

**Proof referees.** Two independent proof referees found no false or gapped PROVED claim. The second referee's
corrections were made in place in `research/P04_PROOF_ATTEMPT_2.md`. The first referee's minor corrections were
applied to `research/P04_PROOF_ATTEMPT.md` in commit `4ef1deb` (Lemma 1.1 now reads k > c−1; §3 and §5.2 now scope
"no Farkas certificate" to that LP relaxation).

**Remaining trust gaps:**
* n = 109..114 rest on a single code base (`dlx.c` fast mode);
* the SAT proofs were checked only by the repository's own checker (`drat-trim` was not run);
* CP-SAT, DLX and endsearch UNSAT results have no checkable certificates;
* endsearch and the plain dlx engine visit the identical MRV tree (in the ledger their node counts differ by exactly
  1 at every n = 1..95), so for n = 85..95 the two code bases are independent code but share one algorithm (at
  n = 100 as well, where both lines are unconditional);
* the "t <= 1" scan rests on one code base (endsearch) for n >= 17;
* provenance: one plain-dlx n = 100 line (unreproducible source revision) is superseded by a committed-source re-run,
  and the DLX n = 114 line postdates the DLX review's provenance check (n <= 113);
* `research/P04_THEORY.md`, cited by the mod-4 lines and `theory_checks.py`, is missing from the repository. The
  restricted mod-4 result (n = 9..260) is therefore conditional on an unrefereed relaxation.

## Compute spent
**About 28–32 CPU-hours** in total. This is an estimate:
* the ledger records 21.4 CPU-hours (Σ seconds × threads; 19.3 before the endsearch n = 100 and 102 lines were
  added at about 23:00–23:13 UTC). These are wall times on a shared, oversubscribed 4-CPU VM, so the figure
  overstates CPU time for loaded runs; for example, DLX n = 114 alone accounts for 4.7 hours;
* the two-hit-class scans took 3.7 hours (sum of every `secs=` field in their logs);
* the killed runs (the t <= 1 scan at n = 72 and endsearch at n = 109) used several more CPU-hours without a result;
* agent-reported proof, review and construction work was about 2.5 hours, plus about 1–3 hours that was not
  reported.

This covers about 6 hours of wall-clock time.

## Next three experiments
1. **endsearch confirmation.** n = 100 is done (641 s wall on 3 parts; two-code-base range now n <= 108 after n = 103..108). Let the
   running `run_frontier.py 101 112` confirmation continue from n = 109; each n costs about 1.3–1.5× the previous
   one.
2. **t <= 1 scan.** Let it continue from n = 72 (about 1.5–1.7× per n), and spot-check n = 55..60 with a second code
   base (CP-SAT or SAT with a cardinality constraint on 2-hit classes). A t <= 1 cover would be the most informative
   object short of an H = 3 cover.
3. **Needle search.** Run tabu/LNS for t <= 1 and H = 3 at n = 110..200, with 10–100× the previous budget, seeded
   with the near-miss structure: a dense run of consecutive moduli, a backbone carrying about 0.19n–0.54n points, and
   heft ≈ 1.

## Blockers
* **No network.** The openness and prior-art check cannot be done, and neither can an external `drat-trim` check of
  the proofs.
* **Hardware.** The 4-CPU VM is shared and oversubscribed (load 5–7).
* **Exponential cost.** Exhaustive search grows about ×1.3–1.5 per unit n in every solver, so n beyond about 120 is
  out of reach with present methods. Weak extrapolations of t_min (CONJECTURE, three data points) would put a first
  H = 3 cover, if one exists, near n ≈ 130–250. The finite range excludes only covers of length <= 114. It is not an
  argument for or against existence.
* **Limit of the LP method.** Farkas certificates over the current LP relaxation (exact point rows, one class per
  modulus) cannot go beyond "some class has >= 6 hits". This is a float-LP finding at the tested n, not a theorem. A
  non-existence proof needs either stronger valid inequalities (lane, Mirsky–Newman or Chvátal–Gomory cuts), which
  have not been excluded, or an integral idea.

## Recommendation for the next agent
1. Objective 1 (endsearch at n = 100) is done. Re-run `python3 results/P04/summarize_ledger.py` whenever a
   background run finishes.
2. The background runs (the endsearch confirmation and the t <= 1 scan) are stopped; restart them only in an environment
   without frequent container restarts. **Never kill running
   processes.** The DLX frontier has already stopped after n = 114.
3. With network access, run the novelty/openness gate on P04 **before** any statement leaves the repository. Include
   the finite range, Theorems B6 and C, and the near-miss certificates.
4. Do not push the DLX frontier further by brute force. Unless a new structural idea appears (Conjecture T,
   integral arguments in the band (n/6.4, n/2), or a t-optimised certificate), move the main effort to the next
   portfolio target.

## Portfolio notes (from initialization; still accurate)
**Seed status review.** At initialization, FrontierMath/Open Problems publicly reported a large set of
computationally verifiable open research problems, and listed Baillie–PSW pseudoprime, rational Diophantine
septuple and Earth–Moon among the unsolved entries. Its changelog also showed why every run must re-check status:
several 2026 targets were solved, removed or reframed.

The MathOverflow computational-open-problems discussion still listed two exact-congruence-cover questions (P04 and
P05) after its August 2026 update. That update solved a separate third question (all moduli divisible by 4). The
discussion also suggested Gog/Magog bijection discovery as a computational target.

**Execution order (initial triage; current state in brackets):**
1. P04: exact congruence cover with >= 3 hits [work complete, background runs stopped; open; see above].
2. P02: rational Diophantine septuple. Strong graph/clique plus arithmetic structure; verification is ultra-cheap
   [active since 2026-09-24; see above].
3. P01: BPSW pseudoprime. An extremely valuable certificate, but the search may be enormous [triaged 2026-09-24; not
   pursued].
4. P03: Earth–Moon. A good SAT/graph-optimisation target once the current record is frozen [claimed 2026-09-24 by
   another session; see `research/P03_STATUS.md`].
5. P05: congruence-cover family [claimed by another session; computer-assisted theorem, `EXPERT_REVIEW_READY`; see "P05: EXPERT_REVIEW_READY" above].
6. P06: Gog/Magog. Program synthesis / bijection discovery [triaged 2026-09-24 as the runner-up; not pursued].
7. P07–P12: continuously feed and improve the portfolio [not started].
