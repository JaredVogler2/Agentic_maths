# Independent replication of the PS-L032 record k=3, n=72, i=36, j=34 (2026-10-03)

**Claim attacked:** `work/PS-A01_birnbaum_234/certificates/first_counterexamples.json` has the record k=3, n=72, i=36, j=34
(t=11). For Lin/Con/3/72:F at p=1/2 it gives I_n(36) < I_n(34), a counterexample to Yao (2011) conjecture (2.34)
"i ≻c tk+1 for i > tk+1, t ≥ 2".

**Verdict: reproduced, not refuted.**

## Definitions used
I took these from the frozen statement in `work/PS-A01_birnbaum_234/README.md` §1, which quotes Yao 2011. I did not
fetch the source again.

- The system fails iff at least k consecutive components fail.
- Components are i.i.d. with reliability p.
- Birnbaum importance is I_n(i) = ∂R/∂p_i = Pr(works | i up) − Pr(works | i down).
- The relation is i ≻c j iff I_n(i) > I_n(j) at p = 1/2.

At p = 1/2 this gives 2^(n−1)·I_n(i) = #working states with i up − #working states with i down. That is an exact
integer.

## Independent methods
I did not import or copy any of the discovery agent's or the earlier red team's code. I used the certificate JSON only
as input data.

1. **`replication_2026-10-03/dp_count.py` (Python):** a forced-state DP over the trailing failure run (states 0..k−1)
   that counts working strings with component i forced up or down. It uses exact big integers and does not use the
   k-bonacci / Lemma-0 formula.
2. **`replication_2026-10-03/decomp.rb` (Ruby):** a different algorithm. With component i up, it uses the product
   N(i−1)·N(n−i). With component i down, it sums over the left and right failure runs touching i (a+b ≤ k−2). N(m) is
   the count of strings with no k-run of zeros.
3. **Validation (negative control):** I compared the DP against brute-force enumeration over all 2^n states for
   k ∈ {2,3,4}, n ≤ 14 and every i. All 315 cases agree.

## Results
- **The record itself:** 2^71·I(36) = 3055959636680796705 and 2^71·I(34) = 3055959636680856699. The difference is
  I(36) − I(34) = −59994/2^71 < 0, so the claim holds.
  - The relative gap is 10^−13.707. This matches the certificate's `log10_rel_gap_BI = −13.7070…`.
  - j = 34 = 11·3+1 (t = 11 ≥ 2), i = 36 > j, and n = 72 is even, so readings F and C coincide here. The scope
    2 < k < n/2 holds.
- **Ruby:** the decomposition gives the same 59994. All **76 records** in both certificate files (38 floor, 38 ceil)
  pass the pair check with I(j) > I(i) and the structural conditions.
- **Minimality and boundaries:** I ran an exhaustive scan of all n ≥ 2k+1, all first-half i and all t ≥ 2 with
  tk+1 < i. Ties were counted as violations, since ≻c is strict.

  | k, reading | pairs checked | first violating n | violations found |
  |---|---|---|---|
  | k=3, F | 3145 | 72 | only (36, 34, t=11) |
  | k=3, C | 2304 | 65 | only (33, 31, t=10) |
  | k=4, F | 2720 | 78 | (39, 37), matches the certificates |
  | k=4, C | 2720 | 77 | (39, 37), matches the certificates |

  No ties were found before these values of n.
- **Neighbouring controls:**
  - At n = 71: I(35) − I(34) = +42984/2^70 (no violation).
  - At n = 72: I(35) − I(34) = +85968 (in units of 2^−71) and I(36) − I(31) = +826966 (also 2^−71). Only the pair
    (36, 34) fails.
  - Symmetry holds: I(i) = I(n+1−i).

## Hidden assumptions and residual risks
- **The source definitions were not re-checked.** I rely on the frozen statement's reading of Yao 2011: p = 1/2,
  strict >, first half, and t unbounded. A qualifier in the unread 2002 original (Chang–Chen–Hwang) or in Zhu–Yao–Kuo
  2012 could exclude this instance. That is the pre-registered kill criterion and it is still open.
- **The arithmetic is not in doubt.** It is exact integer counting with a margin of 59994 units.
- **The evidence is correlated.** My check, the discovery agent's and the earlier red team's all come from the same
  model family. Our agreement is correlated evidence, not independent human verification. A CAS check by a human (for
  example PARI/GP or Mathematica) is still advised.

**Compute:** under 2 CPU-seconds in total. Logs are in `replication_2026-10-03/*.log`.
