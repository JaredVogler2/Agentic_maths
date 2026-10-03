# PS-L025 search ledger

| attack | method | status (2026-10-03) | where |
|---|---|---|---|
| A1 | exact rational reset map (closed form min_{j>=i}(x_j + r_j(1-x_n))), float period detection + exact certification of cycles, exact enumeration of periodic orbits by pattern words | done for baselines (F01), n=4 sweep (F02), decreasing-speed experiments (F03) | work/A1_exact_reset_map/ |
| A2 | linearisation at the fixed point; Jury/Schur-Cohn; flip hyperplane | done (F04) | work/A2_linear_theory/ |
| A3 | glue-count monotonicity + rotating-face return maps (symbolic) for decreasing speeds | n = 4 proof draft (F03); n >= 5 numerical only | work/A3_glue_monotonicity/ |

Explored regions: n = 4, 24 orders x 5 speed multisets x 30 starts (sweep4); decreasing speeds n = 3..6 random
rationals; BBE99 Region-k ray r2 = 0.75.

Dead ends / caveats:
- Exact iteration of attracting non-superstable cycles never closes (denominator growth): use float detection then exact
  solve of the composed affine map (cyc.py).
- Speed multisets in arithmetic progression put many orders on the flip hyperplane (non-generic); avoid in sweeps.
- ADLM's 63,667-cycle at v = (1.2,3,1) not found from 8 starts (inconclusive).
- Semantic Scholar / OpenAlex forward-citation lookups blocked by rate limits (retry next run).
