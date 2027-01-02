# PS-L023 status

Track(s): P · Ladder level: 7 · Label: `PROOF_DRAFT` (part (i)); grids `VERIFIED_FINITE_RESULT` · Status: active ·
Role: none · Lead class (brief §5.1): rank 4 (applied-probability / queueing conjecture), worked as rank 1 (exact
re-check of a published claim)
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** Chen–Gayon–Lemaire, *Operations Research* 71(5) (2023),
author version hal-03824928, §3, Conjecture 1: "(i) The set of conditions (C) is necessary for SP1 to be optimal for
every initial state; (ii) The set of conditions (C) is sufficient for SP1 to be optimal for every initial state if
the two types of jobs share at least one common parameter (µ1 = µ2 or γ1 = γ2 or w1 = w2)", with
(C): w1µ1 ≥ w2µ2 and w1γ1/(µ2+γ1) ≥ w2γ2/(µ1+γ2). Full freeze, model wording and ambiguities: `deep_dive.md` §1. The
w1 = w2 case of (ii) is Argon–Ziya–Righter (PEIS 2008) Conjecture 1.

**Why an agent can win here (§5):** exponential lifetimes and service make the optimal index Δ(n1,n2) a finite
rational recursion, so every claim on a finite domain is decidable exactly and cheaply. Explicit single-type formulas
turn the asymptotic ("many jobs") part into closed forms (F04, F07).

**Strongest prior art (with inspection level):** S1 (author version, full text; VoR blocked 403); S2 ROADEF 2021
abstract (full text: unpublished proofs of "necessity with preemption" and "sufficiency for three jobs"); S3 AZR 2008
(full text of §§1, 3–4: their Prop. 7 proves the w1 = w2 case on min(n1,n2) ≤ 1). Citing works S5–S9: passing
citations only. Not read: Jacobson–Argon–Ziya 2012 and Jacobson's 2010 thesis (closed).

**Attack strategies:** A1 exact DP grids: done (F01–F03, F05); A2 explicit necessity bound: proof draft of (i) (F04);
A3 random rational boundary search: done (F06); A4 edge reduction for γ1 = γ2 to explicit sequences: identities
proved and checked (F07); A5 (next) proof of the edge inequalities / interior structure. Ledger:
`work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** (a) a prior published or posted proof or refutation of Conjecture 1(i)
or (ii), found in Jacobson et al. 2012, the authors' later work or a thesis → PRIOR_ART_COLLISION for the affected
part; (b) an error in F04's Lemmas A–E not repairable → F04 falsified; (c) for (ii), no proof progress on the edges
within 3 further runs → PARK the proof attempt and keep only the finite results.

**High-ceiling budget and milestones:** n/a (not a campaign).

**High-value signal (brief §9.6):** 2026-10-03, F04: proof draft that Conjecture 1(i) (published as open in OR 2023)
holds. Next milestone: separate red-team session on F04 plus a fully written Lemma E, then a statement-fidelity check.
Flagged for the orchestrator. This run did not change the portfolio role.

**Evidence so far:** F01 (Table 1 and Theorem 1 reproduced exactly). F02/F03/F05: exact grids of 8,017 points and
51,142,320 exact Δ values, 0 counterexamples. F04: proof draft of (i); the bound was checked at 591 states and 4
witnesses were confirmed by the verifier. F06: 4,000 random boundary points, 554 exact re-checks, 0 counterexamples.
F07: edge identities exact at 322 + 690 checks; edge B proved; edge A symbolic for n ≤ 16. Spot certificates: 60
grid certificates, 2,328 states, 0 failures. Verifier:
`verification/verify_independent.py` (different algorithm), `verification/cross_check.py`.

**Combined statement (level 6, 2026-10-03, run 8pbn9a):** `manuscript/COMBINED_THEOREM.md`: Theorem 1 (F04) Conjecture 1(i) for all positive rates; Theorem 2 (F07 + F08, both red-teamed SURVIVES; F08 red team F09) for γ1 = γ2 under (C), SP1 is optimal (weakly) from every state with min(n1,n2) ≤ 1, sharp on {n1 ≤ 1}; Theorem 4 (F10, not red-teamed) the interior for γ1 = γ2 reduces to Lemma M (T = B/L monotone in n2), verified at 555,000 exact states. This answers (i) as stated and only a sub-case of (ii).

**Wave 2 (run 8pbn9a):** F11 red team of F10 + COMBINED_THEOREM.md SURVIVES (one wording flaw, two gaps; required edits 1–4 applied); F12 (`PROOF_DRAFT`, not red-teamed): (ii) for γ1 = γ2 on the strip n1 ≤ 2 except two bands (µ2 < µ1 < γ; µ2 + γ < µ1 < µ2 + 2γ), with positivity certificates; B(n1, n) shown affine in F08's edge-A sequence for every n1.


**Wave 3 (2026-10-05, randomized high-ceiling run):** F13 (`PROOF_DRAFT`) closes two additional portions of F12's open n1<=2 bands by a one-sign recurrence induction. In normalized variables a=µ1/γ, b=µ2/γ, the new regions are (A*) 0<b<a<=1/2 and (B*) b+1<a<b+2 with a(a-b-1)>=2. Symbolic certificates have 24/192 and 11/223 nonnegative terms respectively; a direct signed-Beta-mixture evaluator checked 44,000 exact rational states with 0 failures. No ladder promotion: F13 is not yet hostile-red-teamed.

**Next gate:** red-team F13; then attack the smaller residual bands left after F12+F13. Level 8 still requires the specialist novelty re-audit (OR version of record; Jacobson et al. 2012 and the 2010 thesis, S15) and human/expert proof review; C0 harvest remains open.

**Human-only items:** expert review of F04; access to the OR version of record and Jacobson et al. 2012 (paywalled);
authorship and AI-disclosure decision.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness gate written (deep_dive §2), OPEN_CONFIRMED_AS_OF_20261003 |
| 2026-10-03 | 1 → 2 | Table 1 and Theorem 1 reproduced exactly, independent verifier agrees (F01) |
| 2026-10-03 | 2 → 3 | new signal: proof draft of Conjecture 1(i) (F04); exact grids for (ii) (F02, F03, F05) |
| 2026-10-03 | 3 → 4 | hostile red team (run 49ssgh, own exact solver, 3 transition-law methods): F04 SURVIVES (60,000 exact states, n ≤ 200, 300 parameter sets incl. μ1<μ2, w1<w2; Lemma E replaced by Lemma E′ with explicit constants), F07 SURVIVES (edge identities at ~26,000 states each; n1 = 1 symbolic check extended n ≤ 16 → 40). `red_team/REDTEAM_F04_F07_2026-10-03.md`; correlated-evidence caveat |
| 2026-10-03 | 4 → 5 | blind independent replication in Node.js with exact BigInt rationals, written only from deep_dive §1 and the Claim sections: F01 Table 1 (4,800 Δ values), F04 (60,000/60,000 exact checks, 333/333 predicted violations), F07 edge identities (14,139 checks), and an F02 slice (611,820 Δ values). 0 disagreements (`verification/blind_replication_2026-10-03/`) |
| 2026-10-03 | 5 → 6 | F08 survived a separate hostile red team (F09: own sympy re-derivation of 23 identities, independent exact DP on 480 parameter sets, 28,800 edge states, n ≤ 1500 sequence checks, negative controls); combined result stated precisely with per-part labels and fidelity notes (`manuscript/COMBINED_THEOREM.md`, run 8pbn9a); correlated AI-only evidence |
| 2026-10-03 | 6 → 7 | headline (Theorems 1–2 of `manuscript/COMBINED_THEOREM.md`: (i) for all rates; (ii) for γ1 = γ2 on min(n1,n2) ≤ 1) has written proofs that survived three separate red teams (F04/F07, F09, F11) and a blind BigInt replication; fidelity and weak-optimality reading checked (F11); Theorem 4 and F12 remain drafts outside the headline; correlated AI-only evidence |
