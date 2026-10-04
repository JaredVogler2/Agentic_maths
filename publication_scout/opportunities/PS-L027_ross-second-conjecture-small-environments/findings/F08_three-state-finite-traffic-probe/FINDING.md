# F08 Three-state finite-traffic probe: no reversal in 1104 cases (and one discarded artifact)

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (observed, float64; not proved)
For 368 random irreducible 3-state environments (half pushed toward a directed 3-cycle, i.e. strongly
non-reversible; some with a zero-intensity state), Erlang-10 service with mean 1, and peak loads ε·max f ∈ {0.3, 0.6,
0.9}, the stationary mean workload w(c), computed by the truncated (environment × Erlang-phase) CTMC with adaptive
truncation (top-k mass < 1e-13), is nonincreasing along 25 log-spaced speeds c ∈ [0.03, 30]: largest relative rise
0.0 over 1104 (environment, load) cases. Together with F07 this is evidence (not proof) that no 3-state environment
violates Leskelä's (1) at any traffic level.

## Evidence
`work/A3_finite_traffic_small_n/scan3.py` (v2) → `scan3.out` (1201 s, 1 core, seed 1).

## Verification
Same model as the independent verifier `verification/independent_ctmc_check.py` (which reproduces the F04 reversal and
its negative controls), but re-implemented with vectorised assembly. Float64; a 25-point c-grid can miss a narrow
non-monotone window; random environments are not an exhaustive search; Erlang-10 only.

**Discarded artifact (v1).** An earlier version with fixed truncation and *mean* load 0.3/0.6/0.9 reported "rises" of
up to 41% for 3-state environments. The top-k stationary mass was up to 0.19 and the peak load exceeded 1, so slow
environments were truncated more than fast ones: a truncation artifact, not a reversal. Output kept as
`scan3_v1_TRUNCATION_ARTIFACT.out`; nothing from it is used.

## Novelty
Observation only.

## Caveats and open questions
Peak load < 1 excludes environments with locally unstable states (allowed by Leskelä's Problem 1, which only needs
overall stability); those need a different numerical method (larger truncation or matrix-analytic G-matrix).

## Red team
RT01 (`red_team/RT01_20261004.md`): a truncation-free spot check (`verification/rt01_three_state_finite.py/.out`) covered 60 environments × Erlang-1 and Erlang-10 × 12 speeds, 1,440 evaluations in all. w was never increasing (largest relative step −7.4e-6), which is consistent with F08. No change.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted.
