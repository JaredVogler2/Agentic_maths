# RT1 Hostile pass on F01/F02 (agent self-red-team, 2026-10-02)

| attack | result |
|---|---|
| Wrong F_0 / F_u formulas | Formulas copied from preprint Sect. 2.2; they reproduce the correction's own numbers (M = 5, c² = 1 → P(X_u = 5) = 1/17, X_u = 3/4 w.p. 16/17). Membership in P_2(1,c²,[0,M]) checked exactly for F, F_0, F_u in every certificate. |
| Wrong recursion / indexing (W_n vs W_{n+1}) | Three exact implementations with two different path formulas agree; n = 1 matches the theorem. A shift of n by one would not remove the violations (they persist for n = 2..6, table_n6.txt). |
| Initial condition | Display (1) is about E[W_n] ≡ E[W_n | W_0 = 0] (preprint (4)); certificates use W_0 = 0. Steady state (F02) is independent of W_0. |
| Atoms vs densities (Lemma 3 of the correction needs densities) | C1, C2 survive replacement of F and G by laws with continuous densities (exact perturbation bound, `smoothing_bound.out`). Not yet done for C3, C4, S1–S3. |
| M constraint (M > 1 + c²; F_u depends on M) | C1/C2: M = 6/5 > 11/10, all F supported in [0, 6/5]. C3: M = 7/5. F_0 is M-independent, so upper-side violations hold for every M >= max supp F. |
| ρ < 1, bounded support | All G have bounded support, E[V] = ρ ∈ {9/10, 19/20} exactly. |
| Float artefacts | All transient claims exact; steady state uses directed-rounding integer arithmetic with an interval-checked Kingman θ. |
| "Theorems 1–3 might be steady-state only" | F02 gives n = ∞ violations (upper side k = 2, 3, 4; lower side k = 2). |
| "Theorems 1–3 might have extra hypotheses we did not read" | **Open.** The published 2021 paper was not accessible; only the preprint restatement (display (1)) was read. This is the main residual risk and a human-only item (obtain the PDF). |
| Already published? | Not found in the sources read (correction, S2 citation graph, web search); several working papers unread (see literature/SOURCES.md). |
