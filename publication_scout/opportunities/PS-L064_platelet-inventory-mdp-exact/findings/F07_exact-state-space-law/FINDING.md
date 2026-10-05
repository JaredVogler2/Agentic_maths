# F07 exact state-space count

Date: 2026-10-05. Label: PROOF_DRAFT.

For m-1 nonnegative integer inventory coordinates with total inventory at most C, the number of inventory vectors is binomial(C+m-1,m-1). With seven weekday states the count is 7*binomial(C+m-1,m-1).

Proof: for total q, stars-and-bars gives binomial(q+m-2,m-2) vectors. Summing q=0..C and applying the hockey-stick identity gives binomial(C+m-1,m-1).

At C=20 this gives 74,382 states for m=5 and 6,216,210 for m=8, matching the previously computed F03/F06 counts. For fixed C, the state count is polynomial in m (degree C), rather than the independent-box count 7*21^(m-1). Scope: this is a state-count result for the released code's total-capacity convention, not a general complexity claim.

Current-source check on 2026-10-05 found no later indexed work reporting this exact count together with exact m=5/m=8 optima; priority remains unclaimed pending specialist citation review.

Selection seed: 2026-10-05T20:59:02-04:00|PS-L064|PS-L073|PS-L113|PS-L120. Draw set: PS-L064, PS-L073, PS-L113, PS-L120. Selected PS-L064; no redraw.

Next: independently enumerate the released-code state set for m=3,5,8 and compare cardinalities with the closed form; then finish the remaining m=8 settings and independently reproduce a kappa=100 m=5 optimum before ladder promotion.
