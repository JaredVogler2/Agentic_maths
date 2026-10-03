# F03 Probe search over weighted templates: no template above S7's value; search too weak to conclude

Opportunity: PS-L078 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Negative probe outcome (§8.5 step 5: **no signal**). Over m = 6, 8, 10, 12-class templates (clique classes, block
densities in [0,1], free phases, free masses except m = 12), with the block densities optimised exactly for each
(phases, masses) by a convex inner problem and the phases/masses by multi-start Nelder-Mead, no configuration
reached a class-gap margin ≥ 1e−6 at target degree ratio µ0 = 0.6916 (just above S7's 0.6915538). Best margins
(floating point): m = 8 random starts −6.5e−7; m = 8 four-cluster starts −1.4e−6; m = 10 S7-seeded −1.6e−6;
m = 6 S7-seeded −1.9e−6; m = 12 uniform masses −3.6e−5. This is an observation from floating-point optimisation,
not a bound of any kind.

Why it is not evidence of a ceiling: in the calibration run (m = 6, random starts, µ0 = 0.69) the search did not
re-find S7's basin (S7's margin there is 1.9e−5; best found ≈ 4e−8). Near-zero margins come from configurations
near the four-cluster family with phases ≈ kπ/2, whose class gap tends to 0 and which S1 shows are not local
minima. Nelder-Mead in 10-22 dimensions with this ridge is the weak link.

## Evidence
Code: `work/A1_template/inner_margin.py` (inner LP + LMI, CVXPY/Clarabel), `outer3.py` (outer search),
`schedule3.sh` (exact jobs, seeds 21-28, time caps 300 s each), raw outputs `runs3_*.jsonl`, summary
`summary_runs3.json`, log `schedule3.log`. About 40 CPU-minutes on one core.

## Verification
Inner-problem solutions are re-checked in floating point from W (degree, torque < 1e−6, class gap via
`template.py`). Nothing was certified, because nothing positive was found. The rigorous template verifier
(`verification/verify_template.py`) would be the acceptance test for any future positive.

## Novelty
Not applicable (negative pilot). The convex inner problem is a standard observation (constraints linear in the
densities for fixed phases); S7 very probably uses something similar; not claimed as new.

## Caveats and open questions
- A better outer optimiser (gradients from SDP dual variables, continuation in µ0, symmetric ansätze with more
  classes, CMA-ES) must first pass calibration before any further claim.
- The transverse condition was modelled for quasi-random blocks (λ_u ≥ 1e−3); a structured finite realisation
  needs a stronger condition (S2, S7).

## Provenance
Deep-dive agent, run claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `bash work/A1_template/schedule3.sh`
(about 40 minutes, one core). Disclosure: private.

## Promotion
Not promoted.

## Red-team note (2026-10-03, `red_team/REDTEAM_2026-10-03.md`)
- **Survives; label unchanged (`OBSERVED_PATTERN`; floating point; no-signal pilot).** The red team re-evaluated all
  60 committed configurations with its own formulas. None has mu >= 0.6915538 with a positive Euclidean class gap,
  zero torque and positive lambda, so there is no missed positive. The gap sign agrees with the reported class_gap
  on all 60. The magnitudes differ by a factor of 3.6-12 because the class gap here is mass-weighted.
- The calibration failure is confirmed: every mu0 = 0.69 restart has a negative Euclidean gap (best -5e-9).
- A red-team SDP at S7's phases and masses gives margins +3.3e-6, +1.1e-7, +7e-9 and -1.1e-5 at mu0 = 0.69, 0.6915,
  0.69155 and 0.6916. This sign pattern matches. Clarabel's accuracy is about 1e-9, so margins below about 1e-8 are
  not meaningful.
