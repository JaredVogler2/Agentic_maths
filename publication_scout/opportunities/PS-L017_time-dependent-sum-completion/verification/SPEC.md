# PS-L017 verification spec

**Objects.** An instance is a list of distinct rationals a_0..a_n > 1 (a = 1 + alpha). A schedule is an order of all of
them. Objective (S1 eq. (1)): C_0 = 1, C_j = 1 + a_{pi_j} C_{j-1}, F = sum_{j=0}^{n} C_j. Equivalent window form
(checked exactly in `lemma_L1_check.py`): F = (n+1) + sum_{1<=l<=r<=n} prod_{k=l}^{r} a_{pi_k}; a_{pi_0} does not enter.

**Checkers.**
| file | checks | independence |
|---|---|---|
| `pdef.py` | objective from the recurrence; brute force over all orders; V-shape test (S1 Def. 1); V_II from S1 (17)/(18) as printed; Theorem 3 bounds as exact integer inequalities | shares nothing with `venum.c` |
| `verify_examples.py` | S1 Examples 1-5 (values, sequences, number of optima, |V_I|, |V_II|); Example 1 by brute force over 9! orders | pdef only |
| `../work/A1_exact_enum/venum.c` | exhaustive V-shape enumeration in unsigned __int128 with overflow guard; V_II by re-evaluating the two swaps of the minimum; flip-local optima | different language, objective formula (scaled K_j) and V_II test |
| `../work/A1_exact_enum/crosscheck.py` | C vs pdef on random instances (opt, #optima, |V_II|), brute-force Properties 1-3, Theorem 1(i), Theorem 3(i) | driver |
| `lemma_L1_check.py` | window identity, swap identity (S), strict improvement under the L1 hypothesis | pdef + own window code |
| `check_local_opt.py` | non-optimal local optima for FLIP / INS / SWAP neighbourhoods on S1 Examples 1 and 4 | pdef only |
| `check_P4.py` | conjecture P4 on small-rate instances outside L1's range | pdef only |

**Negative controls (all must hold; `verify_all.sh` prints them).**
- Every one of the 972 transpositions of the ten published optimal sequences is strictly worse (rejected).
- A mutated V_II test (index-shifted (17)) changes at least one published count.
- A wrong swap identity (1 + w replaced by w) fails on some instance; an explicit V-shaped arrangement (n = 19,
  c_1 = 3/2) shows the swap in L1 does not improve once the hypothesis n - 3 <= c_1 is dropped.
- The monotone order is rejected as a SWAP-local optimum; every global optimum is accepted as local for all three
  neighbourhoods.
- In `check_P4.py` the same test applied to the 3rd/4th largest elements fails (the test can fail).
- `venum` refuses instances whose values could exceed 2^125.5 and non-distinct or a <= 1 inputs (prints ERROR, never
  wraps); drivers count refusals.

**Counts printed** by every checker (objects, instances, mutants). `verify_all.sh` re-verifies the manifest first,
then rebuilds and re-runs everything in about 20 s.

**Build note.** Binaries are not committed. `verify_all.sh` builds `work/A1_exact_enum/venum`
(`gcc -O2 -Wall -o work/A1_exact_enum/venum work/A1_exact_enum/venum.c -lm`) and links it as
`work/A2_structure/venum`, which the A2 drivers expect.
