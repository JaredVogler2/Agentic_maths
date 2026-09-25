# Research Status

**Initialized:** 2026-09-23. **Last updated:** 2026-09-25, about 09:35 UTC. A web-enabled prior-art audit
(`research/PRIOR_ART_AUDIT_2026-09-25.md`) updated the portfolio overview and the P05 and P04 openness and novelty
entries. Its citations and labels were then carried into the P05 and P04 documents. The P05 section was otherwise
written by the P05 session (2026-09-25). The P03 section dates from about 23:40 UTC on 2026-09-24. The P02 section was
last changed at about 05:00 UTC on 2026-09-24, when the active target switched to P02 after the P01/P02/P03/P06 triage.
The P04 sections date from 2026-09-23 22:45 to 2026-09-24 04:20 UTC; see the Audit and Fact-check logs of
`results/P04/REPORT.md`.

No problem is claimed `SOLVED`, and no result has had human expert review. **P05 has a candidate solution:** a
`PROOF_DRAFT` resting on 351 `VERIFIED_FINITE_RESULT` certificates. After reading the primary sources, its prior-art
status is `NO_PRIOR_STATEMENT_FOUND_2026-09-25` for the Main Theorem, and `PARTIAL_PRIOR_ART` for the
"every modulus divisible by 3" statement (see the P05 section). **P02, P03 and P04 are open and NOT solved.**

## Portfolio overview (2026-09-25, about 09:35 UTC)
| problem | state | strongest result | details |
|---|---|---|---|
| P01 Baillie–PSW pseudoprime | triaged 2026-09-24; not pursued | three independent BPSW verifiers (`src/p01/`); the Pomerance / Chen–Greene route was judged infeasible (expected number of solutions 2^-24 to 2^-265) | `research/TRIAGE_2026-09-24.md` |
| P02 rational Diophantine septuple | **active** (branch `claude/optimistic-babbage-asvdof`); phase 1: extension-engine review fixes F1–F12 done, censuses stored (`results/P02/censuses/`), structure-census report in progress; septuple search not started | no septuple. Gibbs 2016 seeds 1 and 2 have no sextuple extension beyond the two known ones up to canonical height 4000 (`src/p02/EXTEND_README.md`: rank certified, saturation checked at primes < 1000). Structure census of all five known almost-septuples (`research/P02_STRUCTURE.md`) | below; `research/P02_STATUS.md` |
| P03 Earth–Moon | claimed 2026-09-24 (branch `claude/practical-noether-655iz3`); in progress | sub-goal N10 >= 20 (every biplanar graph on 19 vertices is 9-colourable). Leaves t = 12 and t = 15 closed by hand (`PROOF_DRAFT`, audit pending); leaf 16, sub-case α(F+) = 2, refuted by SAT (1522 graphs); leaf 11 and the rest of leaf 16 open | P03 section below; `research/P03_SMALL_ORDER_NOTES.md`, `results/P03/` |
| P04 IRDCS with >= 3 hits | work complete, background runs stopped; open (MathOverflow Q1, checked 2026-09-25) | no H = 3 cover for n <= 108 (two independent code bases). n <= 105 was already reported by Emanuel's 2011 thesis (Ch. 4); P04 re-verifies it independently and extends it. Theorems A, B, B6, C | below; `results/P04/REPORT.md`; `research/PRIOR_ART_AUDIT_2026-09-25.md` F7 |
| **P05 IRDCS with minimum modulus >= 3** | **candidate solution** (branch `claude/optimistic-euler-em45dv`); awaiting expert review; Q2 still open on MathOverflow (checked 2026-09-25) | Main Theorem (`PROOF_DRAFT`): such a cover exists for every n >= 17. No earlier statement found in MPS 2007/2009, Emanuel 2011/2012 or MathOverflow | next section; `research/P05_PROOF.md`; `research/PRIOR_ART_AUDIT_2026-09-25.md` |
| P06 Gog–Magog bijection | triaged 2026-09-24 (runner-up); not pursued | generators reproduce the known counts for n <= 10; at (7,3) the target is heavily underdetermined (76,505 objects). Probe code not committed | `research/TRIAGE_2026-09-24.md` |
| P07–P12 discovery engines | not started | – | source guides in `research/P07_*/` … `research/P12_*/` |

## P05 (branch `claude/optimistic-euler-em45dv`): candidate theorem, phase complete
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
  MathOverflow (`OPEN_CONFIRMED_AS_OF_2026-09-25`).
* **Methods:** CP-SAT base searches and a lane-split search; lane lifting with a 3-adic separation (N3 covers closed
  under doubling, M3 covers under a three-lane step); two strong inductions from finite bases; three verifiers
  (Python, C, Rust); CaDiCaL/Kissat and exhaustive enumeration for the non-existence side.
* **Strongest result:** candidate theorem (`research/P05_PROOF.md`): for every n >= 17 an IRDCS of length n with
  minimum modulus >= 3 exists, and for every n >= 109 one with every modulus divisible by 3. `PROOF_DRAFT`,
  conditional on (H), 351 certificates (N3 41–81, M3 109–326, P 17–108), a `VERIFIED_FINITE_RESULT`. Stronger
  candidate (`research/P05_M3_THEOREM.md`): all moduli divisible by 3 for 98 <= n <= 107 and every n >= 109; candidate
  characterisation "exactly n >= 98 except 108", whose non-existence side is a `TWO_SOLVER_FINITE_RESULT`. Novelty
  (since 2026-09-25):
  * the Main Theorem is `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, hence `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`; only
    expert review is pending;
  * the divisible-by-3 statement is `PARTIAL_PRIOR_ART`, since existence at n = 99 and n = 129 was known.

  The earlier label was `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`. Publication status:
  `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`.
* **Verification status:** five agent audits (A1–A5) found no mathematical error; their minor findings were applied
  (`research/P05_PROOF.md` §13). All 351 (H) files were regenerated from scratch in a clean clone and accepted by four
  checkers (A3). Constructed covers were verified for every n <= 10^5 and at sizes up to 10^8. No human expert review
  yet.
* **Compute spent (estimate):** about 8–10 CPU-hours in total: 2.5 CPU-hours of ledgered base searches, about
  2.7 for A3's regeneration, and the rest in audits, SAT runs and enumerations.
* **Next three experiments:** (1) review and archive the DRAT proofs of M3 non-existence (n = 3..97 and 108) reported
  by an unmerged re-run of audit A4, and add DRAT proofs for the N3 non-existence (a <= 40); (2) a Lean formalisation
  of the lane lemma, the two recursion steps and the inductions (the finite part stays with the verifiers);
  (3) exploratory: MPS question (1), large minimum modulus for all large n, by the same lane-lifting method.
* **Blockers:** human expert review is pending. The bibliographic blockers were resolved on 2026-09-25 by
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
* **Current objective:** phase 1.
  * Two independent exact verifiers.
  * Reproduction of the known objects: Euler, Gibbs 1999, the Gibbs 2016 almost-septuples, regular extensions.
  * A certified Mordell–Weil extension engine.
* **Next:**
  * a height-certified census of the known almost-septuples;
  * almost-septuple mining through shared-quintuple extensions;
  * one-parameter families of almost-septuples;
  * a clique search over the corpus.

## Parallel target (session `claude/practical-noether-655iz3`): P03, Earth–Moon small order
*Last updated 2026-09-24, about 23:40 UTC.* Claim file: `research/P03_STATUS.md`. Notes: `research/P03_SMALL_ORDER_NOTES.md`.
* **Active target:** SG-B, i.e. every biplanar graph on 19 vertices is 9-colourable, so N10 >= 20.
  * This is conditional on EpsilonPhoenix's unrefereed <= 18 result (2026-09-18) and on Szeider's α <= 2 theorem
    (arXiv:2609.28102).
* **Open-status check (2026-09-24):**
  * Web search and the offline dossier show no claim of N10 >= 20.
  * The dossier's "n <= 13" baseline is stale: EpsilonPhoenix claims <= 18 and Szeider proves α <= 2.
  * A final prior-art check is required before any claim.
* **Current objective:** close the two remaining α >= 3 leaves at n = 19, namely t = 11 (H = K6 ∨ C5) and t = 16
  (G = K1 ∨ J). Then referee all four leaves.
* **Methods:**
  * the Gallai independent-triple reduction;
  * hand proofs by counting, singleton colourings, the diamond lemma and no dominated non-neighbour;
  * exact, structure-specific SAT encodings (pysat/CaDiCaL), with DRAT via drat-trim where feasible;
  * SMS and nauty base enumerations.
* **Strongest result so far (PROOF_DRAFT, not yet audited):**
  * Leaves t = 12 and t = 15 closed by hand; see `research/P03_N19_T12_T15_PROOF_DRAFT.md`.
  * Leaf 16, sub-case α(F+) = 2: 1522 candidate graphs all refuted by SAT.
  * Independent check of the <= 18 claim: the (16,3) Gallai case is empty by SMS.
* **Verification status:**
  * Adversarial referee agents are auditing t = 12/15 now and will audit t = 11/16 when those drafts exist.
  * The certificate checker `src/p03/check_cuts.py` is work in progress (14 self-test failures, unresolved).
* **Negative results:** the lazy colour-cut CEGAR engines (`src/p03/attach_fast.cpp`, `static_attach.py`) do not
  converge in practical time on these leaves.
* **Compute:** 4-core container. Multi-hour runs are killed by container restarts, so runs must be resumable.
* **Next three experiments:**
  1. A written hand proof of leaf 11 plus an independent exact SAT closure on K6 ∨ C5.
  2. For leaf 16, α(F+) >= 3: enumerate F+ = K7 ∪ T ∪ W5 and refute each attachment.
  3. A computational closure of t = 15 over all 10 bases, with a DRAT certificate.
* **Blockers:**
  * none technical;
  * subagent session limits interrupted two theorist runs (reasoning lost; scripts preserved), and the runs were
    relaunched with proofs written to disk as they go.

## Previous target (work complete, background runs only): P04
### P04 target
**P04: exact congruence cover with every class hit at least three times.**
* Question: does [1,n] have, for some n, an exact cover by congruence classes with pairwise distinct moduli m >= 2 in
  which every class contains at least 3 points?
* The H = 2 case is the ordinary IRDCS (Myerson–Poon–Simpson 2009).
* The frozen statement is in `research/P04_SOURCE_DOSSIER.md`. The artifact index is `results/P04/README.md`.

P05 (the min-modulus >= 3 variant) is worked on by another session; see `research/P05_STATUS.md`. Its candidate result
is summarised in the P05 section above.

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
5. P05: congruence-cover family [claimed by another session; candidate solution, see "Candidate result: P05" above].
6. P06: Gog/Magog. Program synthesis / bijection discovery [triaged 2026-09-24 as the runner-up; not pursued].
7. P07–P12: continuously feed and improve the portfolio [not started].
