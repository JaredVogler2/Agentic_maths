# PS-L055 harvest (Part C, step C0), 2026-10-03

This lists every distinct contribution the project honestly supports, with its novelty class (§10) and whether it is
a minimum publishable unit on its own. Splitting one result into several papers is not allowed. The headline is
finished first. Nothing here is SOLVED, NEW or FIRST. The headline is a *proposed new result pending independent
expert review and bibliographic confirmation*. Every agent check is correlated evidence (same model family).

| # | Contribution | Evidence (files) | Label | Novelty class if it survives review | Stands alone? | Disposition |
|---|---|---|---|---|---|---|
| H1 | **Theorem M** (F01): for t ≥ 5, gcd(t, 6) = 1, an explicit IRDCS of [1, 45t] with classes of size 2 or 3 and moduli exactly [12t − h, 31t + h]. Hence the second part of MPS 2009 Problem (1) has a positive answer | `research/P05_MPS1_CONSTRUCTION_2026-10-02.md`; `findings/F01_theorem-m-explicit-family/FINDING.md`; `manuscript/theorem_m.md`; gate green, run 37133112965 on `7b9dd28` | `PROOF_DRAFT` + finite instances certified | new result (answer to a published open question). No prior answer found (`literature/PRIOR_ART_AUDIT_2026-10-03.md`) | **Yes.** Its own question (MPS (1), second part), method (block blow-up with gadgets) and audience (covering systems, combinatorial number theory) | **Headline.** Manuscript drafted (`manuscript/theorem_m.md`) |
| S1 | **F02 extra length families**: lengths 61t and 65t, minimum moduli (31t + 1)/2 and (33t + 1)/2, using the same lemmas | `findings/F02_additional-length-families/FINDING.md`; `work/A4_extension/` (plan checks, 102 t per family) | `PROOF_DRAFT` with finite checks | incremental extension of H1 | **No.** Same question and method; no better ratio | Folded into the manuscript as a remark (§9 item 1), explicitly outside the claim. A future version could state it as a secondary proposition once its plans have the same gate-level checks |
| S2 | **Ratio window**: Theorem M gives n/M < 90/23; with Theorem LB (Lean-verified, separate P05 side result) the best linear rate for these lengths is between 1/3.913 and ≈1/3.871 | manuscript §1, §9 item 3; `research/P05_MINMOD_LOWER_BOUND_2026-09-27.md`; `research/P05_LB_LEAN_FORMALISATION_2026-10-02.md` | ratio: proved; LB: `PROOF_DRAFT`, Lean-verified, no human review | new bound (LB) if it survives review | LB together with the least-length table L(M) (P05 side results) **could** be its own note on least lengths. It is not a PS-L055 finding | Cited as a remark only; **not a dependency** of H1 (C2). Whether LB goes into this paper or a companion is an owner/expert question (packet Q7) |
| S3 | **t = 1 boundary**: the construction also gives an IRDCS of [1, 45] with moduli 12..31; the hypothesis t ≥ 5 is not sharp | `red_team/RECONSTRUCTION_2026-10-03.md` §4; gate stage 6 [D] | certified (informational) | observation | No | Manuscript Remark 1; the statement is kept at t ≥ 5 (frozen) |
| S4 | **Errata in the read copy of MPS 2009**: the length-47 example omits a class (S(31, 15) repairs it); the second length-43 example and the ×3 construction as printed fail and have simple repairs | `red_team/REPLICATION_2026-10-03_mps-quote-fidelity.md` §3 | observed (computational check of printed examples) | correction of a printed example, **possibly already fixed in the published version (not read)** | No | Mentioned in manuscript §8 for the length-47 example only, with the caveat. Tell the expert (packet Q1); do not publish separately |
| S5 | **Design obstruction**: whole-block triples force equal moduli (sum-of-squares argument), explaining the smeared thirds | manuscript §4; `research/P05_MPS1_CONSTRUCTION_2026-10-02.md` "How it was found" | proved | method remark | No | Manuscript §4 |

**Not harvested (and why).** A Lean formalisation of Lemmas 1–5 does not exist yet (an optional confidence item, not a
contribution). OEIS or problem-list updates: none until expert review; if H1 survives, the MathOverflow thread and the
WCNT problem list could be updated by the owner after review, never by an agent. Invention angle: none (pure
mathematics, track P). The least-length table and "Conjecture 5.1 for 10 ≤ M ≤ 60" belong to the P05 side package
(`research/P05_MINMOD_LOWER_BOUND_2026-09-27.md`), not to this opportunity's findings.

**Promotion (§15.1 rule 4).** Only H1 stands alone. It is not promoted to a discovery folder until the human gates
(expert review, bibliographic confirmation) are passed.
