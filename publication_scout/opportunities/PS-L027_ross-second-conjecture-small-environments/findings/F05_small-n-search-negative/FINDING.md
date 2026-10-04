# F05 No second-order reversal found below 24 states; threshold of Shmalo's cyclic family is m = 24

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (observed, floating point; not proved)
(a) For a single covariance mode K(t) = e^{−d|t|} cos t, the unit-service second-order coefficient
I_d(c) = ∫₀¹(1−u)e^{−dcu}cos(cu)du is non-monotone in c iff d < d* ≈ 0.133482 (bisection on c ∈ (0, 400]).
Directed m-cycles (Shmalo's family with η → 0) have d = tan(π/m): tan(π/23) = 0.13685 > d* > tan(π/24) = 0.13165,
so the family produces a light-traffic reversal exactly for m ≥ 24 (F04 certifies m = 24). With Erlang-k service the
family needs m ≥ 25 (k = 1000), 26 (k = 400), 27–28 (k = 200), 30–32 (k = 100).
(b) Allowing a phase, K(t) = e^{−dt}cos(t − φ) with Bochner positivity, the largest damping with a reversal found on a
grid is d ≈ 0.190 (φ ≈ −0.19), which would correspond to n ≥ 17 via the sector bound if such a mode were realisable
by an n-state chain (not established).
(c) Searches for any n-state environment with a second-order reversal (unit deterministic service is WLOG, F06):
n = 3: 30 random restarts + Nelder–Mead (c-grid 0.05–200) — none; n = 4: 400 restarts — none; n = 6: 263 restarts
(time limit) — none; n = 19, 20, 21, 22, 23: 25 L-BFGS-B restarts each over all n(n−1) rates, f, c1, c2 from perturbed
directed cycles — best values are degenerate (c2 → c1, Δ → 0⁻); n = 20–23 restricted to non-uniform directed cycles,
30 restarts each — none (n = 24 in the same runs: normalised Δ up to 6.3e-5, i.e. the searches do find reversals when
they exist).

## Evidence
`work/A1_lighttraffic_search/` (`lt_float.py`, `search_n.py` + `search_n4.out`, `search_n6.out`; `cycle_scan.py`;
`single_mode.py`, `single_mode_fine.out`; `grad_search.py` + `grad_search.out`, `grad_search2.out`; `grad_cycle.py` +
`grad_cycle.out`). Ledger: `work/SEARCH_LEDGER.md`.

## Verification
Exploratory floating point only; local optimisers; negative results are not evidence of impossibility. The m = 24/23
threshold for the cyclic family is consistent with the certified ball computations (`work/A2_certify/negative_controls_det.out`:
m = 23 gives Δ = −9.9e-5 at the m = 24 speeds).

## Novelty
Not found in S1 (which uses m = 64 and does not discuss the threshold). Novelty class: observation.

## Caveats and open questions
Whether some non-normal n-state chain with n ≤ 23 can reverse at second order is open; the phase-shift analysis (b)
says single-mode arguments cannot exclude n ≥ 17. Finite traffic for small n: F08.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted.
