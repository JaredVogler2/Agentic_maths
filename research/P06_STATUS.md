# P06 status (claimed)

**Claimed by:** the session on branch `claude/optimistic-babbage-asvdof`, 2026-09-26 at about 01:35 UTC. The user
asked for this session to work on P06 until it is solved or computationally out of reach.
This session has finished P04 (`results/P04/REPORT.md`). Its P02 work was stopped at the user's request on
2026-09-26 (`research/P02_STATUS.md`), and all resources went to P06.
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
* **Earlier plan (superseded):** the foundation's reconcile stage, the reproductions, features and review, and
  synthesis round 1. See the 2026-09-26 12:30 UTC status below.

## Status (2026-09-26, 12:30 UTC)
No bijection candidate; nothing is claimed as novel or solved.

**Synthesis round 1 (R1 done; R2 writing up).**
* **R1** (`research/P06_SYNTH_R1.md`): repairing the Biane–Cheballah standard procedure on (n,3). The route is killed:
  * CB12 is reproduced for k = 2 (n = 3..8, both checkers).
  * The defect/hole sets have sizes 1, 33, 675, 13707, 297323 for n = 4..8 (`VERIFIED_FINITE_RESULT`).
  * **U′-imbalance obstruction** (`VERIFIED_FINITE_RESULT`, n ≤ 7): every bijection Gog(n,3) → GOGAm(n,3) changes
    the d = 0 diagonal of the standard procedure on at least 2, 59 and 1419 objects for n = 5, 6 and 7. This rules
    out every repair family that keeps that diagonal standard, including the verbatim CB12 generalisation.
  * The best partial map, NAT, is explicit and has an explicit inverse. It covers 99.48 / 98.66 / 97.62 % of objects
    at n = 5 / 6 / 7. Kill criteria K1–K4 were reached, and there is no held-out candidate.
* **R2** (3-row Bettinelli-type tail-swap programs in frame F1). About 1.05 × 10⁹ programs were tested, and none
  passes n = 4. Bettinelli's map is re-verified in F1 for n ≤ 9. The note `research/P06_SYNTH_R2.md` is being
  written. The round-1 falsifier then re-checks both.

**Further restriction checks (2026-09-26, `VERIFIED_FINITE_RESULT`, one implementation).** No bijection is
compatible with any of these "peeling" maps, because the fibre-size multisets differ for every n tested (k = 2, 3;
n ≤ 7 or 8):
* removing the last entry of every row in frame F1, i.e. Gog(n,k) → Gog(n−1,k) and Magog(n,k) → Magog(n−1,k);
* removing the first F1 row: on Gog, drop column 1 and subtract 1, giving Gog(n−1,k−1); on Magog, drop row 1,
  giving Magog(n−1,k−1).

Together with the fibre obstruction (last row), this means that no recursive "peel one row or one column"
construction exists.

**Observation (frame F1).**
* Krattenthaler's statistics read symmetrically in F1:
  * Gog (s, t) = (maxima of the last row, ones of row 1);
  * Magog (s′, t′) = (ones of the last row, maxima of row 1).
* In the limit m → ∞ of Krattenthaler's bound s+m, both families become order polytopes of the same poset, the
  shifted trapezoid.

**Running.**
* Foundation stage 3, relaunched after the usage limit: the Bettinelli and Biane–Cheballah reproductions
  (both well advanced), the feature algebra, then review and plan.
* Round 1: the R2 write-up, then the adversarial falsifier.
* **Round 2** (`wf_b022fb0c-774`):
  * **R8:** SAT/CP-SAT synthesis of finite-state column transducers in F1. It must first rediscover a k = 2
    bijection (positive control) before its k = 3 and UNSAT results count.
  * **R3:** the Tier-B target T2★, an (n,2) bijection preserving (s,t). That would prove the k = 2 case of MRR
    Conjecture 7′, which is open as far as we found.
  * An adversarial falsifier follows each.

**Update (2026-09-26, 16:40 UTC).** A usage limit (13:10–16:20 UTC) and a container restart stopped every P06
agent. Round 2 (R8, R3) was relaunched at 16:30 UTC with resumption notes. To make the usage window last, at most two
agents now run at a time. The falsifiers, the features stage and the review are folded into one referee pass at the
end.
* **R2 finished** (`research/P06_SYNTH_R2.md`). The tail-swap route is not viable in this form:
  * no program passes n = 4 (about 10⁹ evaluations, with the pruning corrected and re-run);
  * no Bettinelli-type end rule exists for the objects that have no conflict, which are 86 / 77 / 69 % of
    Magog(n,3) at n = 5 / 6 / 7;
  * no scanned conflict-position statistic is equidistributed on Magog(7,3) and Gog(7,3).
* **Bettinelli reproduction** (`research/P06_BETTINELLI_NOTES.md`; some sections still to be finalised).
  * Certificates for n = 3..10 are accepted by both checkers. R2's F1 implementation agrees with it object by
    object for n ≤ 9.
  * Bettinelli's §6 extension to (ℓ,n,2) has a gap for ℓ ≥ 1; the repair k := 1 fixes it (PROOF_DRAFT; checked for
    ℓ ≤ 3, n ≤ 7).
  * Structure: Φ = "crossed identity, then slide a pivot slot left by local 3-cell moves until the result is valid"
    (PROOF_DRAFT; checked exhaustively).
  * Krattenthaler's (s,t) moves like the k = 1 identity: (s,t)(Φ(M)) = (t′−δ, s′+ε), an exact swap on 86 % of
    objects.
* **Biane–Cheballah reproduction** (`research/P06_BC_NOTES.md`).
  * CB12 is reproduced for n ≤ 9, and the certificates are accepted by both checkers.
  * Six printed statements fail. The main one is that **BC14 Conjecture 8.1 is false in its α part (n = 6)**;
    the journal version drops that statistic.
  * BC16's refined pentagon conjecture holds for all 120 parameter sets at n = 8.
  * At k = 3, most BC features are count-compatible, but their repair moves are too weak.

**Stopping rule (fixed in advance).** P06 will be declared computationally out of reach for this project, and the
final report written, if both of these hold:
* round 2 and at most one more round, seeded by the falsifiers' recommendations, produce no rule that survives the
  held-out tests;
* no new structural lead appears.

In that case the report will collect every obstruction, partial map and negative search result, each with its
label.
