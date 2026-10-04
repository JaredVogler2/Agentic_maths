# PS-L027 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-04 (claude/jolly-faraday-koc9k0, run started 04:21 UTC)
- Did: folder created from templates. Read in full Shmalo arXiv:2609.25084v1 (HTML; sha256 of fetched file
  9845537d…8b51) and Leskelä arXiv:2204.11856v1 (PDF; sha256 dd9b9ab0…a45e); abstracts/metadata of Bäuerle–Rolski 1998,
  Miyoshi–Rolski 2004, Hordijk 2001; GitHub repo summary; citation and preprint searches (arXiv export API rate-limited,
  OpenAlex budget exhausted, Semantic Scholar 429 after two calls). Novelty gate written in deep_dive.md before
  > 15 CPU-min of compute. Baseline reproduction; light-traffic searches (n = 3, 4, 6, 19–24; cycles 20–24);
  arb and exact-rational certificates; independent quadrature and definition-level CTMC verifiers with negative
  controls; 3-state second-order proof (analytic + arb branch-and-bound); 3-state finite-traffic CTMC probe (v1
  discarded as a truncation artifact, v2 with peak load < 1 and adaptive truncation).
- Found: F01 open (dated) with high AI competition; F02 2-state case settled in literature; F03 baseline reproduced;
  F04 certified 24-state counterexample (Δ = 1.0121e-5, ε ≤ 2⁻²²; U[0.995,1.005] ε ≤ 2⁻²³; 28-state Erlang-200 exact
  rational Δ = 8.6492e-5, ε ≤ 2⁻¹⁹; CTMC shows the reversal at ε = 0.01); F05 cyclic-family threshold m = 24 and
  null searches below 24; F06 service-law reduction (proof draft); F07 3-state environments never reverse at second
  order (proof draft, 439-box arb certificate); F08 3-state finite-traffic probe: no reversal in 1104 cases (float).
  Hashes: certificate_cycle24.txt 2dd4e4fe129052e57b4e1cc03171e3ab73a96a6d45b80393281e5a9984558238;
  work/A2_certify/Delta_exact_m28_k200.txt 9233bdaad7fab38a883cb3ba5f2685f84128cf00a2b70f981efbc83cdf59a262.
- Mistakes caught: scan3 v1 "rises" were truncation artifacts (top-k mass up to 0.19, peak load > 1) — kept as
  scan3_v1_TRUNCATION_ARTIFACT.out, not used.
- Commits / CI: none by this agent (orchestrator commits).
- Next: red-team F04/F07; n = 4 second order; certified moderate-traffic search n = 3..6 (STATUS.md next gate, K3).

## 2026-10-04 (claude/jolly-faraday-koc9k0, run started 04:21 UTC): red team + integration
- **Red team:** RT01 (`red_team/RT01_20261004.md`) returned SURVIVES_WITH_CORRECTIONS. Its independent DFT closed
  form, truncation-free G-matrix and 25,461-box F07 re-certification all agree with discovery.
- **Integrator corrections:**
  - F04: Remark 3.4 quote made exact, tan(π/23) = 0.137447, CTMC speed mismatch noted (Δ = 8.6507e-5 at the CTMC
    speeds), fragility caveat added, high-value-signal flag withdrawn (also in STATUS.md);
  - F01: wording changed to "unaddressed, not posed", search gaps listed, and Shmalo v1 date corrected to
    2026-09-19 (also in deep_dive.md);
  - F07: noted "red-team re-certified (RT01)";
  - "## Red team" notes added to F01–F08.
- **Rejected:** RT01's d* = 0.1334670. A new check, `verification/int01_dstar_closedform.py/.out` (600,000-point grid,
  42 evaluations of max D, 3 quadrature cross-checks), gives d* = 0.1334820856. RT01's 1/20 grid misses a spike
  about 0.015 wide at c ≈ 7.683, where D = +5.8e-5 at d = 0.13348. Reasons are in
  `red_team/RT01_integrator_response.md`.
- **No discovery bug found**, so no discovery check was re-run.
- **Decision:** KEEP_SCOUTING, level 3 kept (based mainly on F07), K3 next block.
- **Commits:** none by this agent.
