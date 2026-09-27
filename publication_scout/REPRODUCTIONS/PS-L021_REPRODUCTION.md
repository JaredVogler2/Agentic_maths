# REPRODUCTION — PS-L021 (Chen–Whitt extremal GI/GI/1 moments)

**Label:** `REPRODUCED_BASELINE` (published k = 1 numerical findings, exact arithmetic). **Date:** 2026-09-27.
Nothing here is peer reviewed; no human has checked it.

## 1. What was reproduced and why

The project's counterexamples concern k ≥ 2 moments. No published paper gives k ≥ 2 numbers that we can access (the
2021a paper, which states the withdrawn theorems, is paywalled). What we can reproduce is the published numerical work of
the same authors on the **same model** (k = 1). That is enough to check the conventions every k ≥ 2 claim depends on:
the Lindley recursion and its starting state, the index n, and the parameterisation of F_0, G_0 (means, scv, mass
points). A convention error would change these numbers.

| field | value |
|---|---|
| paper | Y. Chen, W. Whitt, *Applying optimization theory to study extremal GI/GI/1 transient mean waiting times*, Queueing Systems (2022), DOI 10.1007/s11134-021-09725-8 (peer reviewed). Full text read: `Chen_Whitt_Opt_2022.pdf`, sha256 `ebc3996100937397d29c7f32f8a2097d68a0fc7d8ca6cc19ba5e0eb0908887f2` (author's copy, Columbia) |
| supplement | *Supplement to ...*, dated 29 Nov 2021 (not peer reviewed), `Extremal_Opt_App_112921.pdf`, sha256 `97b366dc15c4e63640ef95ea9bd61e07c948431238c0a28624b5ce8814ecf226` |
| preprint | `Extremal_Opt_040421sub.pdf`, sha256 `4212b6c470442e4b70838ad6bd9076a023077079848271f5deed2128d46dfd1f` (model definitions, §2.2) |
| results reproduced | R1: paper Table 1 and §5.1 (limit maximiser of E[W_4(F, G_0)]); R2a: Example 1 (the Corollary 1 linear program at F_0); R2b: Example 1 conclusion (F_0 not optimal) |
| implementation | `DEEP_DIVES/pilots/chen_whitt/reproduce_cw2022.py` (uses `cw_lattice.exact_moment`, which the project's k ≥ 2 results also use) |
| output | `DEEP_DIVES/pilots/chen_whitt/reproduce_cw2022_output.txt` |
| hardware | 4 vCPU Intel Xeon @ 2.10 GHz, 15 GB RAM (cloud container) |
| software | Python 3.11.15; `fractions` (stdlib); sympy 1.14.0 (exact linear solves); scipy 1.17.1 (HiGHS, used only to *propose* the LP support); numpy 2.4.6 |
| seeds | none; the computation is deterministic |
| exact-arithmetic policy | all objective values, gradients, LP primal solutions and dual certificates are exact rationals; floating point is only used by HiGHS to guess which grid points form the LP support, and that guess is then **certified exactly** (primal feasibility with positive masses; a dual quadratic that equals the gradient on the support and dominates it on every grid point) |
| tolerances | none in the certified parts; printed values are rounded |
| runtime | 37 s total (dominated by exact gradients on 501-point grids for n = 3, 4, 5) |

## 2. Results

**R1 (Table 1 limit).** Setting: c_a² = c_s² = 1/2, ρ = 1/2, n = 4, G = G_0 = {0: 1/3, 3/4: 2/3}; maximise E[W_4(F, G_0)]
over F. Published: "our numerical estimate of the extremal distribution ... is actually a two-point distribution with
masses 0.3816 and 0.6184 on 0.1000 and 1.5556". The supplement (§6.2.1) says the lower atom 0.1 is the support-grid point
and b = 1.5556 was solved from the two-point closed form.
Ours, over the two-point family with mean 1 and variance 1/2:
* lower atom free: a* = 0.0977, law {0.0977: 0.3805, 1.5541: 0.6195}, E[W_4] = 0.282576;
* lower atom restricted to the paper's grids (step 0.025, and 0.0125): a* = 0.1000, law {0.1000: 0.3817, 1.5556: 0.6183},
  E[W_4] = 0.282573. **Matches** the published law (0.3817 against 0.3816 is a 4th-decimal rounding difference);
* E[W_4(F_0, G_0)] = 608/2187 = 0.278006, so F_0 is not the maximiser. This agrees with the paper.

**R2a (Example 1, the LP of Corollary 1 at F_0).** Setting: ρ = 0.7, c_a² = c_s² = 1/2, n = 4, G = G_0 = {0: 1/3, 21/20: 2/3},
F = F_0. The gradient functional φ(u) = Σ_i E[W_4 | U_i = u] is computed exactly on a support grid of [0, 10]. The LP
max Σ φ(u) p(u) subject to Σp = 1, Σ p u = 1, Σ p u² = 3/2, p ≥ 0 is then solved.
* Grid step 0.02: exact optimum on support {0.02, 1.5, 1.52}, masses {38/111, 12/37, 1/3} = {0.342342, 0.324324,
  0.333333}, certified by duality.
* Published (from simulation with 5 × 10⁶ samples): "masses 0.3423, 0.3242, 0.3333 on 0.020, 1.500, 1.520".
  **Matches**: same support, and the masses agree to within 1e-4.
* The LP value (2.092419) exceeds the value at F_0 (2.092364). So F_0 is not stationary, as the paper states.
* On the 0.025 grid (401 points, the grid stated for another example) the certified optimum is {0.025, 1.5, 1.525}
  instead. The published support therefore implies a 0.02 grid (501 points) for this example; the paper does not state
  this.

**R2b (Example 1 conclusion).** A two-point law {0.1449: 0.4061, 1.5848: 0.5939} gives E[W_4] = 0.527087, which is
greater than E[W_4(F_0, G_0)] = 0.523091. F_0 is therefore not optimal. This agrees with the paper.

**Controls (does the reproduction discriminate?).**
* Index convention. With n = 3 or n = 5 instead of 4, the certified LP optima are {0.08, 0.22, 1.56} and F_0 itself
  respectively. Both differ from the published support.
  * So the published LP result pins down our convention: W_n is reached after n Lindley steps from W_0 = 0.
  * The R1 test does not pin it down, because the grid-restricted answer is 0.1 for n = 3, 4 and 5.
* G_0 mass point.
  * The paper's text (§5.1) says G_0 has "one mass point on ρ²(1 + c_a²) = 3/8 = 0.375". A two-point law {0, 3/8} cannot
    have mean ρ = 1/2.
  * Using {0: 1/3, 3/8: 2/3} literally, the maximiser is F_0 itself (a* = 0), which contradicts Table 1.
  * With mass point ρ(1 + c_s²) = 3/4 we reproduce Table 1. The text's "ρ²(1 + c_a²)" is therefore a typo in the
    paper: ρ²(1 + c²) is E[V²], not the atom location. It does not affect the paper's numbers.

## 3. Discrepancies

| item | size | explanation |
|---|---|---|
| Table 1 mass 0.3816 against our 0.3817 at a = 0.1 | 1e-4 | rounding/truncation; exact P(0.1) = (b − 1)/(b − 0.1) with b = 14/9 is 50/131 = 0.381679 |
| Example 1 mass 0.3242 against exact 12/37 = 0.324324 | 1e-4 | their LP objective was estimated by simulation; the support, not the masses, is what the objective determines |
| "ρ²(1 + c_a²) = 3/8" | — | typo in the paper, as shown above |
| a* = 0.0977 (continuous) against the published 0.1000 | — | the published value is a grid point; the supplement says so |

## 4. Validation of the k ≥ 2 machinery (not a published-number reproduction)

* `cw_verify.py`: every reported k = 2 violation is recomputed with an independent brute-force enumeration over all
  paths using W_n = max(0, max_j Σ_{i ≥ j}(V_i − U_i)). This uses no recursion and was written separately. Agreement is
  exact (see `cw_verify_output.txt`).
* n = 1: no violation of (a)–(c) in any trial. This is consistent with the classical Tchebycheff-system argument, which
  holds at n = 1 (a positive control on the search).

## 5. Trust assessment

High confidence that our model coincides with Chen–Whitt's, including the index n, W_0 = 0, and the F_0 and G_0
parameterisation. The certified LP solution coincides with a published simulation result to 4 decimals on a 501-point
grid, and the controls show the match is not generic.

Remaining uncertainty is about **hypotheses, not conventions**. The exact hypotheses of Theorems 1–3 of the 2021a paper
(for example, whether F and G must lie in the same support class [0, M] with given M, or have densities) are known only
through the authors' restatement in display (1) of the 2022 paper. An expert with access to 2021a must check this; the
check is listed in the expert-review packet.
