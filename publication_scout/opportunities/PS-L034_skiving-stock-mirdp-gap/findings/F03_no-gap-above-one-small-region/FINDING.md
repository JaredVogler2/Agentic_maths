# F03 No SSP instance with gap > 1 for L <= 16 and at most 8 items

Opportunity: PS-L034 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Every SSP instance with target length L in [3,16] and n in [2,8] items (counted with multiplicity), each of length in
[1, L-1], has Delta(E) = z_LP - z <= 1. (1,307,361 multisets in 98 (L,n) cells.) Computed by one exhaustive
implementation; not yet a VERIFIED_FINITE_RESULT (no second exhaustive implementation, no per-instance certificates).

## Evidence
work/search_exhaustive.py (run: `python3 search_exhaustive.py 3 16 2 8 1 exhaustive_L3-16_n2-8.json`, 856 s, 1 core);
output work/exhaustive_L3-16_n2-8.json (0 hits, per-cell counts) and .log. Soundness of the skip rule: z_LP <= l.b/L
and z >= (bins of a feasible heuristic), so l.b/L - heuristic <= 1 implies Delta <= 1; otherwise exact z and z_LP.

## Verification
Evaluator cross-checked on 300 random instances from this region against HiGHS + CP-SAT (0 mismatches). No second
exhaustive enumeration yet. Correlated-verification caveat: the search code, the checker and the cross-check were all written by agents of the same model family in one session; they are AI-written algorithmic cross-checks, not independent human verification.

2026-10-03 red team (RT_F03_2026-10-03.md): CONFIRMED. Independent C++ enumeration (exact z by bitmask subset DP) plus exact rational dual certificates (b.u <= z+1, feasibility checked by unbounded-knapsack DP over all patterns) for all 357,665 residual instances; 1,307,361 multisets, per-cell counts identical to the discovery output; 0 instances with gap > 1; gap 1 is attained (e.g. L=12, (1,4,4,6,10)). Negative controls passed (E1 43/42 flagged, mutated z and shrunk duals rejected, z cross-check 3,000/3,000). Probe L<=13, n=9: also no gap > 1. CSP analogue in print (Ripatti-Kartak 2020, IRUP for all L<=15); no SSP analogue found. Same-model-family caveat applies.

## Novelty
Not searched specifically; Kartak-Ripatti-style exhaustive enumerations of small instances (CSP/BPP literature) may
already cover this region. Novelty class (§10): new result (minor; likely implicit in prior computations; not a
publishable unit).

## Caveats and open questions
Items of length >= L excluded; instances with n >= 9 or L >= 17 not covered (the smallest published gap > 1, E1, has
L = 42 and 9 items).

## Provenance
Agent session 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
