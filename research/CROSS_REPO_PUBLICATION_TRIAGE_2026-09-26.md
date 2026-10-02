# Cross-repository publication triage — 2026-09-26

This file records the portfolio decision after reviewing Agentic_maths and Agentic_solvers. Labels mean publication potential, not whether the parent open problem is solved.

## YES — proceed toward publication
### P05 IRDCS minimum modulus >=3
Reason: candidate all-n theorem for every n>=17; 351 finite certificates; three verifiers; clean regeneration; multiple adversarial proof audits; primary-source audit found no prior statement of the main theorem and the MathOverflow question remained open at the audit date. This is the shortest path to a conventional mathematics paper.
Remaining gates: external subject-expert review; optional MathSciNet/zbMATH audit; archive/check nonexistence DRAT artifacts for stronger M3 characterization; formalize recursive proof core if cost-effective; final manuscript polish.

## MAYBE — retain, targeted work only
### P04 H>=3 IRDCS
Novel finite extension over Emanuel is only n=106..108 with two code bases; structural Theorems A/B/B6/C may be publishable if expert judges them nontrivial. Do not spend large brute-force compute extending n by a few units.
### P03 Earth-Moon N10>=20
Subcases t=12,15 have proof drafts and a SAT-refuted t=16 subcase, but major leaves remain. Potentially high value, still incomplete.
### P06 Gog-Magog
No k=3 bijection. Multiple natural route families have been killed; possible subsidiary publishable items include the fibre obstruction, Bettinelli extension repair, or a counterexample to the printed BC14 alpha statement, but each needs a dedicated novelty audit.
### P02 rational Diophantine septuple
No septuple/new almost-septuple. Broad mining is stopped. The 19/21 order-4 consequence is apparently unstated but likely too small alone; retain only for a focused structural note if combined with more.
### Agentic_solvers TLE general support-guided preprocessing
DP-only reduction is killed by Feliu prior art. General TLE detector + degree bound + exact certificate pipeline remains a candidate methods paper, but novelty versus GP/SAGE/lattice-width/sparse elimination still requires expert judgment.
### Agentic_solvers tree-labeling certified bounds
Promising computational-verification paper if completed bounds truly exceed current literature and all certificate streams/checker artifacts are archived. Prior-art audit is favorable but not exhaustive (MathSciNet/zbMATH/Chinese-language gap).
### Agentic_solvers rational-distance coloring
Good exact-certificate search target but only baseline/scouting so far.

## NO — stop as current publication route
### P01 Baillie-PSW pseudoprime
Selected construction route judged computationally infeasible; no discovery.
### Agentic_solvers graph reconstruction generic exhaustive extension
Published frontier through n=13 makes naive next-order enumeration infeasible. Only pursue a sharply restricted structural class.
### Agentic_solvers graceful-tree generic exhaustive extension
Published exhaustive frontier far beyond our baseline; generic census is reproduction only.
### Agentic_solvers dual-phosphorylation DP-only dimensional-reduction manuscript
Feliu et al. already give complete kinetic classification and a one-variable boundary reduction. Retain DP only as an application of a broader theorem.
### Agentic_solvers generic small-CRN enumeration
Existing classifications cover obvious small classes; no current novel bounded class selected.
### Agentic_solvers three-body broad numerical search
Insufficiently targeted and too validation/compute-heavy for present publication objective.
### Agentic_solvers Hadwiger-Nelson record attack
Exact and interesting but current record-breaking route has low expected yield on available compute; no substantive new result yet.
### Agentic_solvers Barnette generic search
Active 2026 prior-art/collaboration collision; no non-colliding target selected.

## NOT INVESTIGATED / discovery infrastructure only
P07 OEIS miner, P08 graph-invariant engine, P09 extremal graph factory, P10 Diophantine miner, P11 frontier scout, P12 new-problem generator have guides but no completed research target. They are infrastructure, not publication candidates yet.

## Allocation decision
1. P05: publication completion — highest priority.
2. Tree-labeling certified verification: finish verification/package if active runs/results are recoverable.
3. TLE general theorem: only literature/theorem work that can resolve novelty; no more DP-only benchmarking.
4. P03/P04/P06 subsidiary results: revisit after the first two packages reach expert-review state.
All other lanes are paused unless a new externally verified lead changes this triage.

## Addendum 2026-09-27 (scheduled run)
* **Allocation item 2 has reached expert-review state.** The Agentic_solvers tree-labelling package is
  `EXPERT_REVIEW_READY` (Agentic_solvers PR #10, merged): certified C1 super edge-magic trees for n ≤ 22, C2
  odd-graceful trees for n ≤ 24, and, new this run, **Truszczyński's graceful-unicyclic conjecture for n ≤ 17**. The
  unicyclic result has its own independent checker, and no computational bound for that conjecture was found in the
  literature. Paper draft: `agentic_science/labeling_conjectures/paper/PAPER_DRAFT.md`. The one remaining gate item
  is a MathSciNet/zbMATH or expert prior-art check.
* P05 remains `EXPERT_REVIEW_READY` and is unchanged. P03 and P06 are claimed by other sessions and were not touched.

## Addendum 2026-09-27, about 04:30 UTC (scheduled run)
* **P05 supplementary DRAT certification (PR #100, carried by PR #101).** The M3 and N3 non-existence side results
  now have DRAT proofs.
  * All 92 archived proofs were re-checked independently: 92 OK.
  * A new SAT-free backtracker confirms M3 = ∅ for n ≤ 55.
  * The frozen Main Theorem package is unchanged.
* **Tree-labelling package, prior-art correction.** Truszczyński's conjecture already has a prior exhaustive bound,
  **n ≤ 9**: Doma's 1991 McMaster M.S. thesis, as reported by Arumugam–Bagga (J. Indones. Math. Soc. 2011).
  * The earlier "no computational bound found" statement (addendum above) is therefore withdrawn.
  * The claim is now an extension from 9 to 18. It is still the largest relative extension in the package.
* **Tree-labelling package, n = 18.** PR #11 extended the Truszczyński result to n ≤ 18. It is merged together with
  main's parallel EXP-004 line, and n = 18 was re-run with the second pipeline and checker (Agentic_solvers,
  branch `claude/adoring-davinci-bl1mxn`).
* **Tree-labelling package, C1 to n = 23** (Agentic_solvers PR #13, merged 2026-09-27). Super edge-magic trees were
  certified for n = 23 (14,828,074 trees, phase-1 binary, Rust checker PASS). EXP-004 also finished its n = 18 run.
  Package headline: C1 n ≤ 23, C2 n ≤ 24, T n ≤ 18.

## Addendum 2026-09-27, afternoon (scheduled run)
* **New P05 side results in the opposite direction** (the frozen P05 package is unchanged). Every IRDCS of length n
  has minimum modulus ≤ ((2√10 − 4)/9)(n + 1) + 2.16.
  * This is proved by an explicit LP-dual ("tent") certificate. It is `PROOF_DRAFT`: analytic for n ≥ 376, exact
    certificates below that.
  * It raises the lower bound on the least length L(M) from 2M + 6 (Emanuel 2011, Lemma 5.1) to about 3.87·M.
  * Exact L(M) for 10 ≤ M ≤ 25 shows that the 4M − 3 pattern of Emanuel's table fails from M = 18 (e.g. L(18) = 68,
    L(24) = 91).
  * Emanuel's Conjecture 5.1 (existence at length 4M − 3) was checked for 10 ≤ M ≤ 60, including M = 20, which the
    thesis left open.
  * New conjecture: L(M) ~ ((6 + 3√10)/4)·M.
  * Decision: **YES, expert-review candidate** (a short note, or a section of the P05 paper). Remaining gates: human
    review of the proof, and a specialist prior-art check. The single step where the LP is feasible
    (M = 17, n = 64) now has an exact branch-and-bound proof.
  * Details: `research/P05_MINMOD_LOWER_BOUND_2026-09-27.md`.
* Agentic_solvers was reviewed. Its packages are unchanged and are being extended by other sessions (tree labelling:
  C1 ≤ 23, C2 ≤ 24, T ≤ 18).

## Addendum 2026-09-27, evening (scheduled run)
* **MPS question (1) (large least modulus), lane-template route: closed as a route.**
  * A sound greatest-fixed-point search over self-referential family systems found no system reaching least
    modulus 5. It covered 525 types by 2- and 3-adic valuation pattern, and 875 types with mod-5 residue cosets added.
    Templates had L | 72.
  * The fixed point contains only the known N3/M3/Q4 variants, with maximum 4.
  * Two short remarks were added: block inflation of a base IRDCS is impossible, and unbounded packings of disjoint
    IRDCS would answer the question.
  * Decision: **NO** as a publication item by itself; it is a supporting remark for the P05 paper's "why 4?" question.
  * Details: `research/P05_TYPE_SYSTEM_BARRIER_2026-09-27.md`.

## Addendum 2026-10-02 (scheduled run)
* **P05 side package, Theorem LB: Lean-verified in rational form.** `P05.LB.mainLB`: every IRDCS of [1, n] with
  n ≥ 1 has a modulus m with 120m ≤ 31(n + 1) + 260. It is kernel-checked with Mathlib and uses only the standard
  axioms. The cases n < 100 are kernel-evaluated; n ≥ 100 uses closed forms and `nlinarith`.
  * The consequence L(M) > 3.87·M − 9.4 is therefore formally verified.
  * The irrational-constant form stays `PROOF_DRAFT`.
  * Decision: the side package stays **YES, expert-review candidate**, and its proof-review burden is now lower.
    Remaining gates: human review of the definitions and of the least-length table, and a specialist prior-art
    check.
  * Details: `research/P05_LB_LEAN_FORMALISATION_2026-10-02.md`.
* PR #113 (another session, the same day) is still extending the least-length table: L(32) ∈ {122, 123}, plus the
  M = 40 DRAT run. This run did not touch that work.
