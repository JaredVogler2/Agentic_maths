# PS-L046 priority recheck — 2026-10-05

Purpose: re-check whether a rigorous square-lattice **site** percolation lower bound above the van den Berg–Ermakov 0.556 result has appeared, and distinguish rigorous bounds from numerical/confidence estimates.

## Public-source evidence

The original van den Berg–Ermakov paper remains the canonical rigorous lower-bound source:
- J. van den Berg and A. Ermakov, *A new lower bound for the critical probability of site percolation on the square lattice*, Random Structures & Algorithms 8 (1996), 199–212.
- Publisher/CWI records state the theorem as a lower bound above 0.556.

Sources checked:
https://ir.cwi.nl/pub/4915
https://onlinelibrary.wiley.com/doi/abs/10.1002/%28SICI%291098-2418%28199605%298%3A3%3C199%3A%3AAID-RSA4%3E3.0.CO%3B2-T

A current/recent mathematical source surfaced in the 2026-10-05 search and explicitly describes **0.556 as the best rigorous lower bound known to date** for Bernoulli site percolation on Z^2. A recent Oxford thesis likewise states that the best known rigorous lower bound on square-lattice site percolation is 0.556 due to van den Berg and Ermakov.

The search also surfaced modern numerical estimates near 0.592746 and work on rigorous **upper** bounds, 1-independent models, dependent models and other lattices. None is a rigorous lower bound for the same square-lattice site threshold exceeding 0.556.

## Updated verdict

**NO PRIOR-ART COLLISION FOUND in the bounded 2026-10-05 freshness check.**

This strengthens the premise that a rigorously proved 0.556788 bound would improve the long-standing published lower bound. It does not replace a specialist citation-graph review.

The distinction must remain explicit:
- numerical Monte Carlo estimates near 0.592746 are not rigorous lower bounds;
- confidence intervals are not deterministic rigorous inequalities;
- upper-bound improvements do not collide with the present lower-bound claim.

## Remaining level-8 gate

1. independent probabilist review of the full-history/adaptive-history coupling reduction, especially the manuscript's Lemmas 2.1, 4.2 and 5.4;
2. specialist forward-citation search of van den Berg–Ermakov, including MathSciNet/zbMATH and relevant books/surveys;
3. direct check of Menshikov–Pelikh and Yu/Wierman-related comparison literature where feasible;
4. authorship/AI-disclosure decision before external use.

No ladder promotion is made by this recheck. The optional A6 >=0.5575 extension is not required for publication of the current finite improvement.
