# F02 S1 Examples 1-5 and the stated properties reproduced exactly

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Computationally certified (exhaustive, exact integers):
1. For each of S1's Examples 1-5 the following agree with the printed values:
   - the optimal total completion time;
   - the two printed optimal sequences, which are exactly the optimal V-shapes (2 per example);
   - |V_I|;
   - |V_II| (20; 1,066; 2,060; 1,214; 3,380).

   The exact optima of Examples 4 and 5 (printed to 7 significant digits) are 802,256,260,296,011,006,014 and
   23,112,226,885,971,486,920,103,464. In Example 1 a brute force over all 9! = 362,880 orders confirms exactly two
   optimal orders.
2. On 990 random instances (N = 4..16 jobs; integer, rational and near-tie rates), with 430 of them brute-forced over all
   orders:
   - Properties 1-3 hold;
   - Theorem 1(i) (1 < m < n) holds;
   - every optimum lies in V_II;
   - Theorem 3(i) (d_n < m < g_n) holds for every V_II member.
3. Statement-level remarks on S1:
   - Theorem 3 is stated for any V-shaped schedule but holds only on V_II (the increasing order behind a_0 = 10 in
     Example 1 has m = 1 < d_n = 1.92);
   - Example 2's a◦ has a typo ("15, 13, ...");
   - the examples use "n" for the number of coefficients including a_0.

## Evidence
- `verification/verify_examples.py` → `verify_examples_output.txt` (ALL_EXAMPLES_REPRODUCED; 412,160 objects evaluated;
  972 transposition mutants rejected).
- `work/A1_exact_enum/examples_out.txt` (C).
- `work/A1_exact_enum/crosscheck_small.txt` and `crosscheck_large.txt`.
- `reproduction/REPRODUCTION.md`.
- One command: `bash verification/verify_all.sh`.

## Verification
- Two implementations: Python from the definition, and C enumeration with a different objective formula and a
  different V_II test. They agree on all 990 instances and on all 5 examples.
- Negative controls: mutants rejected, and an index-shifted V_II test changes a count.
- Correlated-verification caveat: both implementations were written by one agent in one session.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (an exact re-computation of published
numbers; nothing new about (P) itself).

## Caveats and open questions
S1's Octave code is not public, so agreement is with the printed numbers only.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce: `bash verification/verify_all.sh`.

## Promotion
Not promoted.
