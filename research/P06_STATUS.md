# P06 status (claimed)

**Claimed by:** the session on branch `claude/optimistic-babbage-asvdof`, 2026-09-26 at about 01:35 UTC. The user
asked for this session to work on P06 until it is solved or computationally out of reach.
This session has finished P04 (`results/P04/REPORT.md`) and is wrapping up P02 (`research/P02_STATUS.md`).
**Do not duplicate.** On 2026-09-26 no other branch touches P06. P03 is on `claude/practical-noether-655iz3` and P05
on `claude/optimistic-euler-em45dv`.

**Target:** an explicit, uniform bijection between (n,k) Gog trapezoids and (n,k) Magog trapezoids, with an inverse.
The two families are known to be equinumerous: Mills–Robbins–Rumsey conjectured it and Zeilberger proved it. The
(n,2) case is already solved (Bettinelli 2015; Biane–Cheballah), so the realistic target is k ≥ 3, and the general
problem (k = n, i.e. ASMs vs TSSCPPs) is the headline. The frozen statement will be in
`research/P06_FROZEN_STATEMENT.md`.

**Openness:** the offline dossier (`research/P06_GOG_MAGOG/README.md`) calls it a longstanding open bijective-proof
challenge. A web-enabled current-status check is part of phase 1.

## Plan
1. **Foundation:**
   * freeze the definitions from the primary sources, and check prior art;
   * build two independent exact generators and counters (Python, and C or Rust) for Gog/Magog trapezoids and
     triangles, checked against the published count tables;
   * write a bijection-certificate verifier.
2. **Reproduce the known results:** Bettinelli's (n,2) bijection, Biane–Cheballah's constructions and the
   Schützenberger involution, each verified exhaustively for small n.
3. **Feature algebra:** statistics on both families, looking for joint equidistributions that constrain an (n,3) map.
4. **Bijection synthesis,** with several independent approaches:
   * extend the k = 2 structure diagonal by diagonal;
   * a constraint/SAT search for statistic-preserving maps of low description length;
   * rule learning inside the refined statistic classes;
   * routes through intermediate objects.
5. **Falsification** on unseen n, with an explicit inverse required; then proof extraction.

## Status (2026-09-26, 06:25 UTC)
No bijection candidate yet; nothing is claimed as novel or solved.
* **Openness:** `OPEN_CONFIRMED_AS_OF_2026-09-26` for both the general problem and the (n,3) case
  (`research/P06_PRIOR_ART_2026-09-26.md`). The newest status statement found is Bansal–Striker (Apr 2026): "no
  satisfying explicit bijection … is known". Solved: k = 1, which is trivial, and k = 2 (Cheballah–Biane 2012,
  Bettinelli 2016).
* **Frozen target** (`research/P06_FROZEN_STATEMENT.md`), tier A. Explicit maps Magog(n,3) → Gog(n,3) and back.
  * The rule is uniform in n and runs in polynomial time. It uses no enumeration, no solver and no growing tables.
  * It is fitted on n ≤ 7, then frozen and verified exhaustively for n ≤ 9 (30,353,908 objects).
  * Two independent implementations are required, plus a proof draft.
* **Foundation** (`VERIFIED_FINITE_RESULT`, reproducing known numbers):
  * Two independent exact counters, a Python Gog DP and a Magog DP, agree for all (n,k) with n ≤ 20
    (`results/P06/counts/`). An independent Rust counter and certificate checker are in `verifiers/p06/`.
  * Full enumeration covers 148 M objects.
  * They reproduce A005130, the Catalan numbers, OEIS A006947 (k = 2) and Zeilberger's example (5,3) = 387.
  * The (n,3) counts 7, 42, 387, 4862, 76505, 1426308, 30353908, … are not in the OEIS.
* **Fibre test** (`research/P06_FIBRES.md`). The diagonal-by-diagonal route is impossible.
  * `PROOF_DRAFT`: no (n,k) bijection is compatible with any (n,k−1) bijection under truncation, for any k ≥ 2 and
    n ≥ k+2. A Gog fibre never has size 3, while Magog fibres of size 3 exist.
  * Every other natural restriction pair tested also fails, several of them for all n.
  * Bettinelli's k = 2 map is "crossed", not fibred.
* **Technique survey** (`research/P06_TECHNIQUES.md`). Candidate rule families R1–R7.
  * The best supported is R1, the Biane–Cheballah standard procedure. It subtracts, from each entry, the number of
    inversions covering it, then applies Schützenberger.
  * On (n,3) it is already injective and lands in the right set on 91.5 / 86.1 / 82.1 % of objects at n = 5 / 6 / 7.
  * It fails on only 4 of the 8 inversion patterns of the new diagonal. For k = 2, CB12's single repair rule fixes
    the one failing pattern.
* **Running:**
  * the foundation's reconcile stage, then the Bettinelli/BC reproductions, the features and the review;
  * the adversarial check of the scouting results;
  * synthesis round 1: R1 (a repair-rule search) and R2 (3-row tail-swap programs), with held-out falsification.
