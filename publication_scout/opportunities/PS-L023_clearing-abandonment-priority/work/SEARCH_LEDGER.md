# PS-L023 search ledger

Every region, range, parameter set and method explored, with outcome. Normalisations: γ2 = 1 or µ2 = 1 (time unit)
and w2 = 1 (reward unit), both WLOG. "Domain" = box [0..N]² ∪ strips {min(n1,n2) ≤ 2, max ≤ L} unless stated.
All verdicts are exact (gmpy2 rationals) unless marked float.

| date | attack | region / parameters | domain | method | outcome |
|---|---|---|---|---|---|
| 2026-10-03 | A1 baseline | CGL Table 1 (3 vectors, 4-decimal rationals) | box 40² | exact DP + independent verifier | reproduced; first violations (1,3), (1,3), (10,1) (F01) |
| 2026-10-03 | A1 baseline | µ1 = µ2 = 1, γi ∈ {1/4,1/2,1,2,4}, w1 ∈ {1/2,…,3} (220 pts) | box 30² | exact DP | consistent with Theorem 1; 0 inconsistencies (F01) |
| 2026-10-03 | A1 grid G | γ1 = γ2 = 1, µ1, µ2 ∈ M13, w1 ∈ W15 + boundary points (3,090 distinct pts) | box 80², strips L = 800 | exact DP | 0 counterexamples; 13 (C)-false pts violate outside D (11 witnessed on edge n2 = 1) (F02) |
| 2026-10-03 | A1 grid W | w1 = w2 = 1, γ2 = 1, µ1, µ2, γ1 ∈ M13 + boundary points (2,457 pts) | box 60², strips L = 300 | exact DP | 0 counterexamples (F03) |
| 2026-10-03 | A1 grid O | µ2 = 1, µ1 ≥ 1, w1 ≥ 1, γ1, γ2 ∈ {1/8..8} + C2-boundary points (2,470 pts) | box 60², strips L = 300 | exact DP | 0 counterexamples (F05) |
| 2026-10-03 | A2 bound | 6 parameter vectors with C1 false | strip (1, n ≤ 3000) | exact bound B(n) | necessity mechanism confirmed (F04) |
| 2026-10-03 | float scan | γ-common C1-boundary family, µ1 ∈ {1.1,…,20}, µ2/µ1 ∈ {1.01,…,10} (42 pts) | strip (1, n ≤ 20000) | float64 (screening) | Δ(1,n) > 0 throughout, decaying to 0 (F06) |
| 2026-10-03 | A4 edges | γ1 = γ2: edge formulas vs DP (5 pts, n ≤ 40); edge-B closed form (6 pts, n ≤ 30); float scan 380 (µ1, µ2) pairs, n ≤ 600; sympy n ≤ 16 all parameters | edges | exact / symbolic / float | identities exact; edge B proved; edge A proved for n ≤ 16 (F07) |
| 2026-10-03 | A4 edge B general | general rates: 40 random rational points + Table 1 row 3, n ≤ 15 | edge n2 = 1 | exact identity check | closed form exact at 372 states; reproduces Table 1 (10,1) (F07) |
| 2026-10-03 | A3 random | 4,000 seeded rational points on/just inside the (C) boundary (G 2,000 seed 1; W 1,000 seed 2; O 1,000 seed 3), rates 1/40..40 | box 30² + strips 2000 (float), 554 exact re-checks (box 30² + strips 600) | float screen + exact | 0 counterexamples; all flagged points are exact ties at (1,1) (F06) |
| 2026-10-03 | red team F08 | γ1 = γ2: 480 random rational sets with (C) true (8 categories: general, µ1<µ2, w1<w2, a<1 with κ≤0, a=b+1, a=b, exact (C) boundary, γ ∈ {1/1000,1/97,50,200}); negative controls 60+60+60+40 sets; 14 extreme (a,b) pairs | edge (1,n), n ≤ 60 (DP); sequences n ≤ 1500; bonus box 10² on 40 sets | own exact DP (2 methods, Fractions) + sympy | F08 SURVIVES: 28,800 edge states, 0 failures; predicted first violations hit exactly (60/60) (F09) |
| 2026-10-03 | A5 interior reduction | γ1 = γ2 = 1: 30 random rational sets with (C) true (10 on the boundary), γ rescaled in the DP | box 12² | SP1 policy evaluation vs optimal DP; Beta-binomial closed form | G = w1 L(n1) − w2 B exact at 4,320 states; B closed form at 1,440; D12 identity at 4,320; NC 10/10, 10/10, 12/12 (F10) |
| 2026-10-03 | A5 lemma scan | γ1 = γ2: 222 (a, b) pairs (14×13 grid over 1/50..40 + 40 random rationals) | box 50² | exact | strict betweenness of T and monotone-in-n2 hold at 555,000 states; monotone-in-n1 fails at 197,436 (F10) |
| 2026-10-03 | A5 strips | 12 (a, b) pairs | n1 ≤ 6, n2 ≤ 400 | arb 400-bit | betweenness + monotone-in-n2 certified at 28,800 states, 0 uncertified; T(n1, 400) → c0 slowly when a < 1 (F10) |
| 2026-10-03 | A5 interchange | 228 pairs (incl. a = b + 1/1000, b + 1, b + 2) | box 45² (D12), 20² (E1) | exact | D12 ≥ 0 at all 251,100 states with a > b, fails at 160,999/210,600 with a < b; E1 fails for a < b (36,641/44,000) (F10) |
| 2026-10-03 | A5 recurrence | n1 = 1, 2, 3 symbolic in (a, b); n1 ≤ 4 numeric at (7/3, 2/5) | n2 ≤ 9 (sym), ≤ 40 (num) | sympy rational-function field / exact fit | first-order n2-recurrence, κ of degree n1; (a−b−1)(a−b−2) denominators at n1 = 3 (F10) |

M13 = {1/8, 1/4, 1/3, 1/2, 2/3, 3/4, 1, 4/3, 3/2, 2, 3, 4, 8}; W15 = {1/4, 1/3, 1/2, 2/3, 3/4, 4/5, 9/10, 1, 10/9, 5/4,
4/3, 3/2, 2, 3, 4}. Boundary points: the binding parameter set exactly at the (C) boundary and at relative slack
+1/1000, +1/100 (inside (C)) and −1/100 (outside (C)).

Dead approaches: exact-rational witness search at n ≳ 10^3 (too slow; use arb balls). Done since: (ii) on the edges min(n1, n2) ≤ 1 for γ1 = γ2 (F07, F08). Dead approaches for the interior: monotonicity of T in n1; plain pairwise interchange (D12) or post-type-2 comparison (E1) when µ1 < µ2 (F10). Not yet tried: a probabilistic proof of Lemma M; a derivation of the n1 = 2 recurrence; LP or SOS certificates.
