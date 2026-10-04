# F04 A certified 24-state counterexample to Leskelä's Problem 1 (vs 64 published)

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `CANDIDATE_COUNTEREXAMPLE` · Track(s): P

**High-value-signal flag WITHDRAWN after red team RT01** (brief §9.6 needs significance 4–5; the deep dive scores
it 3). The object is a parameter instance of Shmalo's own cyclic family. His Remark 3.4 reads: "No minimality of 64
states is asserted. Larger cycles also give explicit examples; the endpoint identity makes a separate large-state
construction unnecessary." Smaller cycles are not mentioned. On its own, this result has small novelty value (see
Novelty).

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
  covariance mode e^{−dt}cos t makes the second-order coefficient non-monotone iff d < d* ≈ 0.133482 (re-confirmed by
  `verification/int01_dstar_closedform.py`); tan(π/24) = 0.131653 < d* < tan(π/23) = 0.137447 (F05).

## Verification
1. Independent recomputation of A(c) from the definition (mpmath expm + tanh-sinh quadrature, no shared code):
   `verification/independent_A_quadrature.py` reproduces Δ to < 1e-18 (A(29) = 2.0152123645549897833,
   A(30.4) = 2.0152224859774458801); negative controls (reversible 24-cycle, directed 20-cycle) in its .out file.
2. Independent finite-traffic check without the expansion: `verification/independent_ctmc_check.py` solves the
   truncated (environment × Erlang phases) CTMC from its transition rates for the 28-cycle/Erlang-200 case:
   w(35.94) − w(32.82) = +4.02e-9, +6.55e-10, +8.19e-11 at ε = 1e-2, 3e-3, 1e-3 (normalised 4.02e-5, 7.27e-5,
   8.19e-5 → linear extrapolation 8.65e-5). The CTMC used speeds (32.82, 35.94), not the certificate speeds
   (164/5, 719/20). The light-traffic Δ at the CTMC speeds is 8.6507e-5 (RT01), and the extrapolation agrees with it. Residuals ≤ 2e-14, truncated mass ≤ 4e-11. Negative controls:
   exponential service and a reversible environment both give w decreasing; c1 = c2 gives identical w. 16 solves.
   Float64 evidence (not a certificate), but it shows the reversal at ε = 0.01 (load 0.02), far outside the certified
   range.
3. Certifier negative controls (`work/A2_certify/negative_controls_det.out`): swapped speeds, m = 23, η = 1/1000 and
   c1 = c2 are all rejected.
All checks are agent-written (correlated verification).

## Novelty
Searched (2026-10-04): see F01. No counterexample with < 64 states found. The 24 comes from Shmalo's construction at a
smaller cycle length with rational data; novelty class (§10): *stronger or certified verification of a known claim* /
small new instance — **not** a new idea. RT01: Shmalo's Lemma 3.1 gives E[F(0)F(t)] = 4 + ½e^{−d|t|}cos t
with d = tan(π/m) + η for every m ≥ 3. So "m = 24 works" reduces to the one-variable check tan(π/24) + η < d*. Apparently not published; specialist confirmation required.

## Caveats and open questions
- **Fragility (RT01, `verification/rt01_remainder_and_m24.out`).**
  - The 24-state reversal needs service that is almost deterministic. With Erlang-1000 service the light-traffic
    Δ = −2.23e-5, so there is no reversal.
  - With Erlang-4000 service, Δ = +1.92e-6. There is no finite-traffic reversal at ε = 1e-3 (−6.5e-13), but there is
    one at ε = 1e-4 (+1.7e-14).
  - With deterministic service, the empirical remainder (≈ 4ε³) means the reversal holds only for ε of order 1e-6.
  - The 28-state Erlang-200 variant (c) is robust: it reverses up to ε = 1e-2, confirmed by the truncation-free
    G-matrix check in `verification/rt01_gmatrix_finite_traffic.out`.
- Depends on Shmalo Thm 2.1 (read, not re-proved). The CTMC check supports it numerically at moderate ε.
- Light traffic only is certified. The CTMC check suggests the reversal persists at load 0.02.
- Not a claim about the minimum: nothing below 24 was found (F05), but no lower bound beyond n = 2 (F02) is proved.

## Red team
RT01 (`red_team/RT01_20261004.md`; response in `red_team/RT01_integrator_response.md`) returned
SURVIVES_WITH_CORRECTIONS.
- The DFT closed form reproduces Δ(m = 24) = 1.01214224560968e-5 and Δ(m = 28, Erlang-200) = 8.64921314523349e-5.
- The truncation-free G-matrix finite-traffic computation shows (w₂ − w₁)/ε² → Δ.
- The empirical Shmalo remainder lies inside the Cor 2.4 bound.

Corrections applied:
- the Remark 3.4 quotation;
- tan(π/23);
- the CTMC speed mismatch;
- the fragility caveat;
- the high-value-signal flag, withdrawn.

RT01's proposed d* = 0.1334670 was **rejected**: its grid misses a narrow spike, and the value 0.133482 is
re-confirmed. The label stays `CANDIDATE_COUNTEREXAMPLE`. The red team is the same model family, so its checks are
correlated evidence.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04, autonomous. Reproduce:
`python3 work/A2_certify/certify_det_arb.py 24 1/10000 29 152/5` (≈ 2 s). Private.

## Promotion
Not promoted (a smaller instance alone is not a minimum publishable unit).
