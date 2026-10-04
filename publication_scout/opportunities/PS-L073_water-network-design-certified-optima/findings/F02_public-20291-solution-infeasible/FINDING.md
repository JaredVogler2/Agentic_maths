# F02 — apparent 20,291 foss_poly_1 solution fails hydraulic feasibility

**Label:** NEGATIVE_RESULT  
**Date:** 2026-10-04

## Test
A current GitHub search found `nitish-dumoliya/waterNetwork`, which contains the standard `d17_foss_poly_1.dat`, an AMPL Hazen-Williams model, BARON output, and a heuristic output reporting `Final best objective: 20290.99636310803`. If valid under the canonical benchmark, this would dominate the March-2026 CVD UB 27,051 and be immediately important.

## Adversarial verification
The same heuristic output prints per-arc `con2` residuals. Almost all are small, but arc **(29,30)** has residual **0.68126928**, vastly above the 1e-5 feasibility tolerance used in the March-2026 CVD study and far above ordinary numerical feasibility tolerances. Therefore the 20,290.996 result cannot be accepted as a feasible canonical foss_poly_1 upper bound.

The repository's direct BARON run is also not a closure result: after ~3607 s it reports objective 21,376.36755 while the displayed progress/lower-bound information remains weak; moreover its model uses a smoothing variable `eps` in the head-loss equality, so equivalence to the unsmoothed canonical benchmark must not be assumed without a separate check.

## Consequence
- **No upper-bound improvement is claimed.**
- Published CVD UB 27,051 remains the working current benchmark.
- This is a useful false-positive control: objective values from public solver logs must be independently checked against the original hydraulic equations before entering the portfolio.
- Next step remains certificate-oriented reproduction of the 25,709 lower bound and a clean feasible design <= 27,051.

## Sources inspected
- `nitish-dumoliya/waterNetwork/data/d17_foss_poly_1.dat`
- `model/water-nlp.mod`
- `output/heuristic_out/d17_foss_poly_1.heuristic_out`
- `output/baron_out/without-approx/d17_foss_poly_1.baron_out`
- March-2026 Optimization Online paper, Table 6.

No external contact or public claim was made.

## Model-fidelity check (stronger exclusion)
There is also a structural non-comparability. The March-2026 urban benchmark follows the Bragalli/MINLPLib formulation with **binary diameter-choice variables** (the paper reports 112 binaries even for the smallest Shamir instance and describes exactly one diameter selection). The public `waterNetwork/model/water-nlp.mod` instead uses continuous variables `l[i,j,k] >= 0` with `sum_k l[i,j,k] = L[i,j]`, allowing each arc length to be split continuously among multiple commercial pipe sizes. Thus even a hydraulically feasible 20,291 solution from that model would not automatically be a feasible solution to the discrete-diameter benchmark used in Table 6. This model-fidelity mismatch independently disqualifies the apparent improvement.
