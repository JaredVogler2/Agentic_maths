# F04 A certified 24-state counterexample to Leskelä's Problem 1 (vs 64 published)

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `CANDIDATE_COUNTEREXAMPLE` · Track(s): P

**High-value signal candidate (brief §9.6), with a strong caveat:** fewer states than the published 64, but the
object is a parameter instance of Shmalo's own cyclic family (his Remark 3.4 already says larger/smaller cycles work
"by the endpoint identity"); its novelty value is small unless paired with a lower bound (see F05).

## Claim
Let X be the stationary CTMC on Z/24Z with generator Q = (P − I) + η(Π − I), η = 1/10000 (jump j → j+1 at rate 1, plus
rate η/24 to every other state; all off-diagonal rates positive; invariant law uniform). Let
f_j = 2 + round(10⁶ cos(2πj/24 + π/48))/10⁶ (24 distinct rationals in (1, 3); listed in
`certificate_cycle24.txt`), arrivals Cox with intensity ε f(X_{ct}), unit-rate server.
(a) Deterministic unit service: for every 0 < ε ≤ 2⁻²², w_ε(152/5) > w_ε(29) (faster environment, larger mean
stationary workload). Second-order gap Δ = A(152/5) − A(29) ∈ [1.012142245609679126e-5 ± 3.1e-30].
(b) Continuous service B ~ U[199/200, 201/200]: the same reversal for every 0 < ε ≤ 2⁻²³.
(c) Fully rational variant with continuous Erlang-200 service (mean 1): 28-cycle, η = 1/10000, c1 = 164/5,
c2 = 719/20: Δ = 8.649213145e-5 exactly rational (sha256 of the exact fraction file in LOG), reversal for every
0 < ε ≤ 2⁻¹⁹.
Status: computationally certified (Δ in ball arithmetic for (a,b), exact rationals for (c)) **conditional on Shmalo's
Theorem 2.1 / Corollary 2.4** (uniform nonnegative O(ε³) remainder; unrefereed preprint), which converts Δ > 0 into
the finite-traffic inequality via w(c2) − w(c1) ≥ ε²(Δ − εM³b1²b2/(2(1 − εMb1))). (b) also uses his Lemma 3.3.

## Evidence
- `work/A2_certify/certify_det_arb.py` (arb 256-bit matrix exponential, exact π, exact final inequality) →
  `certificate_cycle24.txt` (sha256 2dd4e4fe…8238).
- `work/A2_certify/uniform_extension.py` → `uniform_extension.out` (L_C = 2 Var f, loss 4.17e-6, Δ_U ≥ 5.95e-6).
- `work/A2_certify/certify_erlang_exact.py` → `certify_erlang_m28_k200.out`, `work/A2_certify/Delta_exact_m28_k200.txt`.
- Mechanism: the least-damped eigenvalue of the directed m-cycle has |Re|/|Im| = tan(π/m); a single damped-cosine
  covariance mode e^{−dt}cos t makes the second-order coefficient non-monotone iff d < d* ≈ 0.13348; tan(π/24) =
  0.13165 < d* < tan(π/23) = 0.13685 (F05).

## Verification
1. Independent recomputation of A(c) from the definition (mpmath expm + tanh-sinh quadrature, no shared code):
   `verification/independent_A_quadrature.py` reproduces Δ to < 1e-18 (A(29) = 2.0152123645549897833,
   A(30.4) = 2.0152224859774458801); negative controls (reversible 24-cycle, directed 20-cycle) in its .out file.
2. Independent finite-traffic check without the expansion: `verification/independent_ctmc_check.py` solves the
   truncated (environment × Erlang phases) CTMC from its transition rates for the 28-cycle/Erlang-200 case:
   w(35.94) − w(32.82) = +4.02e-9, +6.55e-10, +8.19e-11 at ε = 1e-2, 3e-3, 1e-3 (normalised 4.02e-5, 7.27e-5,
   8.19e-5 → linear extrapolation 8.65e-5 = exact Δ). Residuals ≤ 2e-14, truncated mass ≤ 4e-11. Negative controls:
   exponential service and a reversible environment both give w decreasing; c1 = c2 gives identical w. 16 solves.
   Float64 evidence (not a certificate), but it shows the reversal at ε = 0.01 (load 0.02), far outside the certified
   range.
3. Certifier negative controls (`work/A2_certify/negative_controls_det.out`): swapped speeds, m = 23, η = 1/1000 and
   c1 = c2 are all rejected.
All checks are agent-written (correlated verification).

## Novelty
Searched (2026-10-04): see F01. No counterexample with < 64 states found. The 24 comes from Shmalo's construction at a
smaller cycle length with rational data; novelty class (§10): *stronger or certified verification of a known claim* /
small new instance — **not** a new idea. Apparently not published; specialist confirmation required.

## Caveats and open questions
- Depends on Shmalo Thm 2.1 (read, not re-proved). The CTMC check supports it numerically at moderate ε.
- Light traffic only is certified. The CTMC check suggests the reversal persists at load 0.02.
- Not a claim about the minimum: nothing below 24 was found (F05), but no lower bound beyond n = 2 (F02) is proved.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04, autonomous. Reproduce:
`python3 work/A2_certify/certify_det_arb.py 24 1/10000 29 152/5` (≈ 2 s). Private.

## Promotion
Not promoted (a smaller instance alone is not a minimum publishable unit).
