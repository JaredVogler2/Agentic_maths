# Review / publication promotion queue — 2026-10-05

Purpose: convert the strongest current results into independent human review and submission-ready packages without wasting research compute on claims whose remaining blockers are external, bibliographic, or infrastructure-only.

This is an operational snapshot. It does **not** override `prompts/DAILY_DISCOVERY_PROGRAM.md`, the evidence ladder, the human-handoff policy, or any opportunity-specific kill criterion.

## 1. Immediate conclusion

Four projects are already at internal ladder level 11 / `EXPERT_REVIEW_READY`:

- **PS-L049** — P05 IRDCS minimum modulus 3 theorem.
- **PS-L055** — MPS open problem (1), arbitrarily large minimum modulus.
- **PS-L025** — four-worker bucket-brigade classification.
- **PS-L052** — certified tree-labelling bounds.

These projects should receive **no material new compute merely to make them look more complete**. Under the post-handoff drift rule, work is limited to human feedback, error repair, newly discovered prior art, package/export mechanics, and authorized review/outreach.

## 2. PS-L111 — highest-value autonomous promotion target

**Current state:** level 8, `NOVELTY_REAUDITED`.

**Frozen headline:** unrestricted SUBSET-ATOMIC is NP-complete; under the source paper's concise numeric-encoding convention, the constant-bounded reduction also yields strong NP-completeness.

**Evidence already complete:**
- direct MONOTONE-1-IN-3-SAT reduction;
- journal Definition 3/6 and Conjecture 26 fidelity audit;
- F04 independent of the earlier singleton-collapse result;
- hostile arbitrary-`Delta` proof review survives;
- 1,042-formula standard checker: zero mismatches;
- independent arbitrary-`Delta` MILP route: zero mismatches;
- coefficient-6 negative control behaves as required;
- discovery-specific 2026 novelty re-audit found no collision in the bounded search;
- manuscript and expert-review brief already exist.

### CI retry on 2026-10-05

PR **#209** exists only to trigger the clean-checkout publication workflow after the workflow landed on `main`.

The failed PS-L111 run **37279065049** and repository index run **37279064833** were explicitly re-run. Both again **executed no workflow step**. The rerun jobs returned empty step lists. The owner reports the likely cause is exhausted **GitHub Actions minutes/quota**, which is consistent with the observed failure mode but cannot be independently confirmed through the connector. Therefore:

- treat this as **quota-blocked / not executed**, not a verifier failure;
- **do not promote PS-L111 to level 9 from these runs**;
- preserve the independently reproduced local/session verification as supporting evidence only;
- do not repeatedly rerun #209 while the Actions quota is exhausted; rerun after quota/billing is restored.

**Next autonomous gate:** one green clean-checkout run of `.github/workflows/ps-l111-publication.yml`.

**After green CI:** freeze hashes/bibliography/manuscript version, finish the remaining autonomous handoff checklist, then seek independent specialist proof + priority review. Public priority remains unconfirmed until that human check.

## 3. Level-7 promotion queue

These projects have strong results but are **not yet eligible for autonomous external contact** under `HUMAN_HANDOFF_POLICY.md`. Promote them through their remaining ladder gates first.

### Priority A — smallest remaining blockers

1. **PS-L062 — Malinovsky group-testing Conjecture 2**
   - Result: exact N=7 counterexample plus a two-valued family theorem.
   - Already has green clean-checkout CI and a correction-note draft.
   - Remaining gate: inspect the published IEEE TIT 2026 and ASMBI 2020 bodies plus MathSciNet/zbMATH; verify no prior report and exact conjecture wording.
   - Promotion target: level 8+ and then complete handoff packaging.

2. **PS-L037 — maximum Nash equilibria for nondegenerate 4x6 bimatrix games**
   - Result: candidate exact value **29**, with exhaustive upper-bound computation and explicit attaining game.
   - Proof and hostile referee are complete.
   - Remaining gate: specialist bibliography/priority check of Ickstadt/unposted material, von Stengel context, MathSciNet/zbMATH; rerun publication wrapper when Actions is healthy.
   - Promotion target: external expert packet after priority check.

3. **PS-L075 — Connelly ternary disc-packings, cases 78 and 123**
   - Result: two certified b2-flow counterexamples with exact algebraic density certificates.
   - Written proof and hostile red team survive.
   - Remaining gate: read *Computational Geometry* 115 (2023) 102032 and confirm cases 78/123 and the b2 route were not already reported.
   - Promotion target: level 8 immediately if that primary-source check is clean.

### Priority B — high scientific value, needs specialist proof review

4. **PS-L046 — square-lattice site-percolation lower bound**
   - Result: exact-rational certificate for `p_c^site(Z^2) >= 0.556788`.
   - Remaining gate: independent probabilist review of adaptive-history/blockwise coupling/cavity-box induction plus primary-source/forward-citation audit.
   - Optional numerical improvement is **not** required for a paper and should not delay review.

5. **PS-L071 — K4 Kuramoto / four-bus power-flow**
   - Result: certified instance attaining all **20** real equilibria with positive couplings; standard-library checker and integer family exist.
   - Remaining gate: bibliographic checks of Baillieul–Byrnes 1982, Lindberg et al. 2023 and forward citations; finish only the finite-theorem argument needed for the short note.
   - The optional blow-up family should not block the finite 20-real result.

6. **PS-L041 — maximum number of stable matchings**
   - Result: general helix/swap-schedule construction plus new certified lower-bound records.
   - Remaining gate: human primary-source/priority review of Irving–Leather/Gusfield–Irving, Thurber, and current/unpublished competing records; clean CI once Actions recovers.
   - Treat record instances as corollaries of the structural construction rather than the entire paper thesis.

## 4. Strong projects that still need substantive mathematics/replication

Do not confuse these with the review queue:

- **PS-L023** — important OR conjecture work, but central parameter bands / Lemma M remain open.
- **PS-L056** — Earth–Moon n=19 finite leaves are closed, but imported proof dependencies and the assembled chain still need audit.
- **PS-L077** — strong fullerene computations, but original conjecture wording and independent generator replication remain gates.
- **PS-L066** — strong clinical-trial correction candidate; needs independently written second search and source admissibility check.
- **PS-L064** — strong platelet-MDP correction/reproducibility candidate; remaining m=8 work and independent validation are substantive.
- **PS-L048** — improved Klarner bound remains conditional on an external lemma and newest counts need a second implementation.

## 5. Patent / invention disposition

The current publication campaign correctly finds **no leading item with a cleaner patent path than publication**.

- PS-L064 and PS-L066 remain invention-screenable only if a distinct, non-public technical implementation or decision engine is identified.
- Mathematical theorems, counterexamples, benchmark corrections, and scientific findings should stay publication-first.
- Do not publicly disclose an invention candidate before the employment-IP / filing sequence gates in the governing program are satisfied.

## 6. Allocation rule

When choosing work specifically for **publication conversion** rather than the normal randomized discovery rotation:

1. do not spend material compute on level-11 `awaiting_human` packages absent new feedback/prior art;
2. finish PS-L111's quota-blocked CI gate after GitHub Actions minutes/billing are restored;
3. clear primary-source/priority blockers for PS-L062, PS-L037 and PS-L075;
4. obtain specialist proof review for PS-L046 and PS-L071;
5. finish PS-L041 bibliography/priority review;
6. return compute to PS-L023 / PS-L056 / PS-L066 / PS-L064 / PS-L048 only where the next gate is genuinely mathematical or independently reproducible.

## 7. External-contact rule

No new Level-7/8 result is contact-eligible merely because it ranks highly. Automatic researcher discovery/outreach begins only after the opportunity satisfies the repository's `EXPERT_REVIEW_READY` gate and all conditions in `HUMAN_HANDOFF_POLICY.md`.

Existing level-11 packages remain governed by the researcher-discovery pipeline and global contact ledger.
