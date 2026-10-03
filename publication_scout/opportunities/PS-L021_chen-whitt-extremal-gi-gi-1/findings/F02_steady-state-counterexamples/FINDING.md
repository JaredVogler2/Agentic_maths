# F02 Steady-state (n = ∞) counterexamples to display (1), line 1: upper side for k = 2, 3, 4; lower side for k = 2

Opportunity: PS-L021 · Date found: 2026-10-02 · Label: `CANDIDATE_COUNTEREXAMPLE` · Track(s): P

## Claim
Same setting and definitions as F01, stationary waiting time W (n = ∞). Computationally certified with rigorous
enclosures (exact integer arithmetic with directed rounding):

* **S1 (upper side, k = 2, 3, 4).** c² = 1/10, M = 7/5, ρ = 9/10, G = {27/50: 19/55, 109/100: 36/55},
  F_C = {0: 511/5661, 51/50: 50/459, 111/100: 800/999} ∈ P_2(1, 1/10, [0, 7/5]):
  E[W(F_C,G)^2] ∈ [1.3148952192935, 1.3148952192936] > E[W(F_0,G)^2] ∈ [1.3090761362147, 1.3090761362148];
  k = 3: 3.938483006080 > 3.925127052277; k = 4: 15.650014947174 > 15.616971140407 (lower bound of left vs upper
  bound of right). Relative gaps 0.44 %, 0.34 %, 0.21 %.
* **S2 (lower side, k = 2).** c² = 1/10, M = 6/5, ρ = 9/10, G = {0: 1/5, 9/8: 4/5}, F_B = {1/5: 5/37, 9/8: 32/37}:
  E[W(F_B,G)^2] <= 3.1379923842761 < 3.1907394376839 <= E[W(F_u,G)^2] (relative gap 1.65 %).
* **S3 (lower side, k = 2).** Same G, F_A = {2/5: 5/23, 7/6: 18/23}: E[W(F_A,G)^2] <= 3.18845674375669 <
  3.19073943768396 <= E[W(F_u,G)^2].
* Not violated in these instances: lower side for k = 3, 4 (F_A, F_B lie above F_u), and E[W(F_u)^k] <= E[W(F_0)^k]
  for k >= 2 (the extremal pair is in the claimed order at n = ∞ here, unlike n = 2..6 in F01).
The k = 1 entries (also enclosed) reproduce the already-known failure for the mean (F_C, F_A beat F_0).

## Evidence
`verify_steady_state.out`, `ss_enclosures_N8000_it6000.json` (exact rational enclosures as strings).
Method (`work/A2_steady_state/ss_certify.py`): on the lattice Z/L, the survival function s(j) = P(W > j/L) is the
minimal fixed point of (Ts)(j) = Σ_d p_d s(j−d) with s(i) = 1 for i < 0. Lower chain: T^6000 applied to 0 (=
P(W_6000 > ·) from W_0 = 0) on a grid of N = 8000 points, outside-grid values set to 0, rounding down. Upper chain:
T^6000 applied to b(j) = exp(−θ j/L) where θ is a rational with E[exp(θX)] <= 1 checked by interval arithmetic
(Kingman); T b <= b, so values beyond the grid are bounded by b; rounding up; plus an analytic upper bound of the
tail sum beyond the grid. Moments via E[W^k] = Σ_j s(j)((j+1)^k − j^k)/L^k. Enclosure widths are 1e−15 to 3e−8.

## Verification
* Independent float method (Spitzer's identity for the cumulants of W, a random-walk computation that does not use the
  Lindley iteration; `ss_spitzer_check.out`): all 28 values (7 laws × k = 1..4) fall inside the rigorous enclosures.
* A third float method (plain float Lindley iteration on the lattice, `work/A2_steady_state/ss_C3.txt`,
  `lattice_F1.txt`) agrees to about 1e−12.
* Only ONE rigorous implementation exists so far; a second rigorous one (e.g. exact Wiener–Hopf factorisation with
  certified polynomial roots, or an interval-arithmetic port in another language) is the next verification step.
* No steady-state Monte Carlo was run for S1 (gap too small for affordable MC); S2 (1.65 %) could be checked by MC.

## Novelty
As in F01 (same gaps in the audit). The original line of work only reports k = 1 failures at n = ∞.

## Caveats and open questions
* If the published Theorems 1–3 restrict G (e.g. a density, or a shape condition), S1–S3 use atomic G and F; a
  smoothing argument like F01's is possible for n = ∞ but has not been written (the Lindley map is a contraction only
  in a weak sense, so the bound needs care).
* Is there a steady-state counterexample to the lower side for k >= 3? Not found yet (not searched systematically).

## Provenance
Found 2026-10-02 by an agent session (PS-L021). Reproduce: `python3 verification/verify_steady_state.py 8000 6000`
(about 2.5 minutes).

## Promotion
Not promoted.
