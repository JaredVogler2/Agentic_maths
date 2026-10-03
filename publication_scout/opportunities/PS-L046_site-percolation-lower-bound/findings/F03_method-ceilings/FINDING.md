# F03 Ceilings of the available routes: the full-history growth method stops at 0.5567881; exact BBW boxes are out of reach

Opportunity: PS-L046 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Three exploratory, non-rigorous observations that bound what further work can achieve:
1. **Full-history vdBE growth method: optimum 0.5567880904.** The exact convex-hull propagation (A3, inner
   approximation by tree depth) converges to the same critical p = 0.4432119096 as the box outer approximation
   (A1/A2). So the single-parent growth process with worst-case histories cannot give more than about 0.556788, the
   value already certified in F01. Further gains need a different exploration rule (several parents per child, or
   adaptive edge tests) or a different comparison lattice.
2. **Comparison-lattice ceiling.** Any argument through L (Lemma 2.4 of vdBE) gives at most 1 − p_c^site(L). Monte
   Carlo crossing probabilities on n×n boxes (n = 64, 128, 256; 1000–2000 trials) give p_c^site(L) ≈ 0.424. The
   n = 256 crossing probability passes 0.5 between p = 0.421 and 0.424, and the crossing value at p_c is not known
   for L. So the L-route ceiling is about 0.576 (estimate, NOT rigorous). The ceiling of the S* route is p_c(S)
   itself.
3. **Exact Balister–Bollobás–Walters route is out of reach.** A lower bound 1 − q needs S*-site percolation at
   density q; the 1-independent criterion needs P(E_e) ≥ 0.8639 on a 2s×s rectangle. Monte Carlo
   (`work/A5_bbw_route/bbw_mc.out`) at q = 0.443, the density matching a bound of 0.557, gives P(E) = 0.29, 0.35,
   0.63 and 0.92 for s = 17, 24, 48 and 96. So s ≈ 80 is needed, far beyond exact transfer-matrix widths (about 17,
   cf. Akhunzhanov et al. 2022). At s = 17, even q = 0.48 (a bound of 0.52) only reaches 0.59. Rigorous use of the
   route therefore needs Monte Carlo, which gives confidence intervals, as Riordan–Walters did. It cannot produce a
   certified bound.

## Evidence
`work/A3_tree_bp_polygon.py` → `work/A3_polygon_float.out`; `work/A4_mc_pc_L/mc_L.c` → `work/A4_mc_pc_L/mc_L.out`;
`work/A5_bbw_route/bbw_mc.c` → `work/A5_bbw_route/bbw_mc.out` (xoshiro-type generator, seeds in the output lines).

## Verification
Item 1 is a float computation, cross-checked against the exact A2 certificate, which fails at 0.5568 and passes at
0.556788. Items 2 and 3 are Monte Carlo gauges without error analysis beyond binomial noise (±0.01–0.02). Control:
mc_L in mode S gives crossing 0.517 at p = 0.5927 (n = 64), consistent with p_c(S).

## Novelty
Not a publishable result. Planning information only.

## Caveats and open questions
Whether multi-parent exploration (as in Menshikov–Pelikh, which vdBE dropped as "unnecessarily complicated") can
exceed 0.5568 under exact certification is the open question for the next work block.

## Provenance
PS-L046 session, 2026-10-03. Private.

## Promotion
Not promoted.
