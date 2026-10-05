# F05 Code defect in the published ADP's Monte Carlo greedy step: all replications reuse one shelf-life draw (m = 5, m = 8)

Opportunity: PS-L064 · Date found: 2026-10-04 · Label: `PROOF_DRAFT` · Track(s): P, O

## Claim
(Observed by code inspection; the effect on results is not quantified.) In github.com/INFORMSJoC/2023.0245 @ b9c4b01,
the function `ExpDisCost` estimates the expected one-period cost plus the approximate value for a candidate order. It
is used by `ApproximateDecision`, which makes the ADP ordering decisions for m = 5 iterations 1-10 and for every m = 8
iteration including the iteration-0 "approximate Myopic" policy. Its code has the form

```python
for i in range(rep):                    # src/ m = 5/ADP.py line 183  (m = 8: line 121)
    demand = rng1.negative_binomial(...)
    P = []
    for i in range(m):                  # line 190 (m = 8: line 128) -- reuses the name i
        ...
    y = RV_Multinomial(order, P, U[i])  # line 195 (m = 8: line 133) -- i == m-1 here, every replication
```

so every one of the `rep` = 100 replications uses the same uniform vector U[m-1] for the shelf-life sample. The
demand is still resampled. Because the generators are re-seeded on every call (RandomState(1), RandomState(2)), the
same single shelf-life draw (per order size) is used for every state, weekday and iteration. The estimated cost of
each candidate order therefore conditions on one realisation of the remaining-shelf-life vector, not on its
distribution. A 3-line Python check of the loop semantics shows that only row 7 of U is used when m = 8
(LOG 2026-10-04).

The m = 3 ADP uses exact expectations (`Decision`/`Q`) and is not affected. The m = 5 Myopic baseline (iteration 0,
`ExactDecision`) is not affected, consistent with our bit-exact reproduction of it (F03). The simulation evaluator
`ExpCost` indexes U[rep][t] correctly and is not affected.

## Exact estimator consequence

The code observation has now been promoted to a precise theorem in `THEOREM.md`. If (R) is the number of Monte Carlo replications, the published routine computes a sample average of (g(D_r,Y^*)) with one fixed shelf-life draw (Y^*). Under the usual integrability condition, as (R	oinfty) it converges almost surely to the **conditional** expectation (E_D[g(D,Y^*)]), not the intended joint expectation (E_{D,Y}[g(D,Y)]).

Therefore increasing the replication count cannot average out the missing shelf-life randomness. Numerical policy impact remains a separate experiment.

## Evidence
Line numbers above, grep output in LOG.md (2026-10-04 entry). The source files are not copied into this repository.

## Verification
Single reader plus a toy reproduction of Python's loop-variable semantics. A red team should read the three code
locations independently.

## Novelty
Not reported in S1, S2 (issues not checked; owner task) or S3. Novelty class (§10): correction of a published claim
(implementation defect; impact unknown).

## Caveats and open questions
- Impact unknown. It may partly explain why the final ADP iterate is worse than Myopic in 9 of 36 m = 5 settings and
  why ADP is no better than Myopic in the worst case (F04). To quantify it, re-run the authors' ADP with the loop
  variable fixed (hours of pure-Python compute per setting) and evaluate both policies exactly with our solver
  (policy evaluation is cheap).
- Reporting this to the authors is a public action and needs owner approval (§3.4).

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04, while checking which decision rule produced each published number.

## Promotion
2026-10-05: code observation strengthened to `PROOF_DRAFT` via `THEOREM.md`; the opportunity remains Level 4 because numerical impact and the broader m=5/m=8 campaign have not completed their independent gates.
