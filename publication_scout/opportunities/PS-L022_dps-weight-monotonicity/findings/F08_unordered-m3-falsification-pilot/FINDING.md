# F08 — unordered-weight M=3 falsification pilot

**Label:** `OBSERVED_PATTERN` (negative search; not a proof)  
**Date:** 2026-10-04

## Question
Google Scholar snippets suggest Kim (2022) may pose the DPS monotonicity conjecture without requiring each weight vector itself to be ordered. Does allowing arbitrary positive weights immediately create an M=3 counterexample?

## Two independent bounded attacks

1. **Broad floating search.** Seed `202610040223`; 300,000 independently sampled stable M=3 systems. Service rates were ordered, loads sampled inside rho<1, and each of the three weights sampled independently over 8 log10 decades. We evaluated both local ratio derivatives dE[N]/dx_m using the FMI linear system/adjoint implementation already cross-checked in this opportunity. **No negative derivative was found.** The smallest normalized derivative observed was about `8.46e-16`, occurring in a highly ill-scaled near-degenerate instance; this is not treated as evidence of equality or positivity because of floating conditioning.

2. **Exact rational grid.** `work/A2_search/unordered_M3_exact_grid.py` uses the canonical exact `Fraction` FMI solver. It tests 3 ordered service-rate vectors, 27 stable arrival-rate vectors, all 125 arbitrary weight triples from `{1/4,1/2,1,2,4}^3`, and both tail-ratio moves (multiply weights 2..3 or weight 3 by 2). **20,250 exact comparisons; 0 violations.** Exact zeros occur in symmetric equal-service cases, as expected. Among positive deltas the smallest was `3389647876/65451460216505 ≈ 5.1788728086e-05`.

## Interpretation
The easy falsification route failed. Arbitrary/unordered weights do **not** appear to destroy the M=3 monotonicity statement on this substantial pilot. This raises the value of determining Kim 2022's exact wording: if it is the unordered variant, the existing ordered-weight M=3 proof draft is not enough, but the broader statement now has nontrivial computational support rather than an obvious counterexample.

## Adversarial caveats
- This is finite computation, not a proof and not ladder-advancing by itself.
- The floating search can miss thin counterexample regions and is numerically unreliable near singular/degenerate regimes.
- The exact grid uses a fixed factor-2 ratio move and a finite rational parameter set; it does not certify derivative positivity everywhere.
- The likely unordered wording remains snippet-level until the owner supplies Kim (2022) / Kim-Kim-Kim (2013) text.

## Next falsifiable step
Derive the M=3 derivative numerator without imposing `g1>=g2>=g3`, then use exact symbolic sign decomposition or CAD/SOS-style positivity/counterexample search. In parallel, owner reads the 2022 three-page note to settle statement fidelity.
