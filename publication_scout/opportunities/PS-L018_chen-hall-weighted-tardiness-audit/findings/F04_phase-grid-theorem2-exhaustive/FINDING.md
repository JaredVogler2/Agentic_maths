# F04 Theorem 2, its q-refinement, Lemma 6 and Proposition 3 of Chen-Hall hold on 14.3 million small instances; tightness reproduced for N = 1..9

Opportunity: PS-L018 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
For the phase-grid assignment algorithm of arXiv:2609.28751v1 Sec. 6.2, implemented literally, we checked the following
on every instance of the enumerated classes below:
- (34) F_alg <= F* + (p/(2W))(W^2 - sum w^2);
- (35) Phi_alg/Phi* <= 3/2 - sum w^2/(2W^2) <= 3/2 - 1/(2N);
- the refinement Phi_alg/Phi* <= 3/2 - 1/(2q), q = |{r_j mod p}| (p. 32);
- Lemma 6 (the matching value equals the best phase-a grid schedule).

All checks are in exact integer arithmetic. The enumerated classes, totalling 14,313,963 instances with 0 violations of
any check:

- **N = 1, 2, 3: all multisets of jobs.**
  - N = 1: p <= 5, r <= 6, d <= 12, w <= 3.
  - N = 2: p <= 5, r <= 7, d <= 12, w <= 3.
  - N = 3, first range: p <= 4, r <= 4, d <= 8, w <= 3.
  - N = 3, second range: p <= 4, r <= 14, d - r in [0,5], w <= 2.
- **N = 4: all multisets of jobs.**
  - first range: p <= 3, r <= 7, d - r in [0,3], w <= 2;
  - second range: p <= 3, r <= 3, d <= 6, w <= 2;
  - third range: p <= 4, r <= 13, d - r in [0,4], w = 1.
- **Random instances (uniform):** 300k with N = 5, 100k with N = 6, 20k with N = 7.

The worst ratio found equals 3/2 - 1/(2N) for N = 1, 2, 3, so the bound is attained there. For N = 3 the extreme instance
is p = 3, jobs (0,3,1), (4,7,1), (8,11,1), which is Proposition 3's family.

Proposition 3's family (p = N, r_i = i(2N+1), d_i = r_i + N, w_i = 1) gives F* = 0, F_alg = N(N-1)/2 and ratio exactly
3/2 - 1/(2N) for N = 1..9, as stated.

## Evidence
- C++ auditor: `work/A2_phase_grid_audit/pg_audit.cpp`.
- Python reference (independent code): `pg_ref.py`.
- Outputs: `work/A2_phase_grid_audit/results/exhaustive_N1_N3.txt`, `exhaustive_N3_N4.txt`,
  `exhaustive_N4p4_and_random.txt`, `python_reference.txt`, `negative_controls.txt`.

## Verification
- Two implementations that share no code:
  - C++: Hungarian matching; F* by permutation earliest schedules; Lemma 6 checked by per-phase permutation
    enumeration.
  - Python: exact DP matching; F* by brute force over all integer start vectors, which does not rely on the
    earliest-schedule dominance.
  - They agree on the 6 argmax instances. The Python code passes its own random check: 23,000 tiny instances, 0
    violations, 0 F* mismatches between brute force and permutations.
- Negative controls:
  - (a) A mutant that tests only one phase violates (34) on 460/3000 random instances, so the checks have power.
  - (b) A false strengthened bound 3/2 - 1/(2N) - 1/100 is violated by 8/8 family members.
- Correlated-verification caveat: both implementations were written by the same agent from the same reading of
  Sec. 6.2.

## Novelty
Novelty class (§10): stronger or certified verification of a published (preprint) claim. For these classes the result is
a finite certificate. The theorem itself has a short proof, which we re-derived and found correct (F05).

## Caveats and open questions
- The parameter ranges are small: release dates up to 35 and p up to 7.
- The O(N^5) running-time claim is not tested.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce with
`cd work/A2_phase_grid_audit && g++ -O2 -std=c++17 -o pg_audit pg_audit.cpp && ./pg_audit 3 4 14 5 2 rel`, then
`python3 pg_ref.py family 9`.

## Promotion
Not promoted.
