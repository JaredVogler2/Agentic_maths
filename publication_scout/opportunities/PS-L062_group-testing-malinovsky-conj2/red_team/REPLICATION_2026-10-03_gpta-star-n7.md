# Red-team replication: GPTA* for p = (3/10 x4, 3/8 x3)  (PS-L062, 2026-10-03)

**Claim attacked.** For p = (3/10 x4, 3/8 x3), the minimum over all 7! orders of E[GPTA] (returned unit kept at the
front of the order) equals 33135893/5120000 exactly.

**Verdict: REPRODUCED, not refuted.** Two new implementations agree with the claim exactly, and so does the GPTA
recursion printed in the 2025 paper. Neither implementation imports, reads or copies the discovery agent's code.

## Source-fidelity check (I fetched and read the sources myself)
* Malinovsky 2020 (arXiv:1805.01345v3), Def. 1(b): "if the tested unit u_j1 is defective ... units u_j2, u_3, ...,
  u_n remain to be tested. Continue with testing the next pair". This puts the returned unit at the front.
* Malinovsky–Skorniakov 2025 (arXiv:2506.15797v1), Def. 2: the other unit is "returned to the binomial set", and
  Step 1 says "Select the first two units from the binomial set". Their Lemma 1 recursion,
  t_{1:n} = 2 - q1 q2 + p1 t_{2:n} + q1 t_{3:n} (with p1 <= p2), shows that the returned unit u2 heads the
  remaining sequence. So the 2025 paper also confirms the front reading. My recursion has the same form.
* Tie-break: when p values are equal, the choice of which unit to test cannot change the expectation, because the
  two units are exchangeable.
* Range check: 3/10 and 3/8 both lie strictly inside [1-1/sqrt2, (3-sqrt5)/2] = [0.292893, 0.381966].
* Statement-fidelity risk (not about the number): the claim is a statement about fixed-order GPTA. Whether
  Conjecture 2 intends fixed-order GPTA is an interpretive question. The text of both papers ("fixed initial order";
  "applied to the units ... arranged in the (as-yet unknown) optimal order") supports the fixed-order reading.

## Methods (code in `replication_2026-10-03/`)
1. **`gpta_sim.c` (C, exact 64-bit integers).** Labelled enumeration of all 5040 permutations. Each order is run
   through a direct queue simulation of Def. 1 on all 128 defect vectors. Weights are integers, with total
   10^4 * 8^3 = 5,120,000, so E*5120000 is an exact integer. The simulation also checks that every unit ends up
   correctly classified. This is 645,120 simulated runs per reading, under two readings (returned unit to the front,
   returned unit to the end).
2. **`replicate.py` (Python Fractions).** Uses a different algorithm: an analytic recursion on the remaining queue,
   f = 2 - qa qb + p_j1 f(j2 + R) + (qa qb + q_j1 p_j2) f(R), minimised over the 35 distinct value-orders of the
   multiset. It also contains my own nested-optimum DP over type-count states (B counts, D counts), written from
   the Sobel–Groll class definition and Result 1.
3. **Controls.**
   * All 12 EP values of Malinovsky 2020 Table 1, matched to 4 decimals (12/12).
   * Yao–Hwang homogeneous case, GPTA equal to the nested optimum for p in {3/10, 1/3, 3/8, 19/50} and N = 2..8
     (28/28).
   * Negative control out of range: p = 1/10, N = 6. Here the nested optimum 2.9434 beats GPTA 3.8500, as it should.
   * Table 1 instance: nested optimum = GPTA* = 3.8449072.

## Results
| quantity | value | agrees with claim |
|---|---|---|
| GPTA*, front reading (C, 5040 orders) | 33135893/5120000 = 6.4718541016 | yes |
| GPTA*, front reading (Python recursion, 35 value-orders) | 33135893/5120000 | yes |
| GPTA*, end reading (alternative) | 33212123/5120000 = 6.4867427734 | (larger) |
| nested optimum (my type-count DP) | 33126821/5120000 = 6.4700822266 | matches the agent's OPT |
| gap GPTA* - OPT | 567/320000 | matches |

One optimal order is (3/10, 3/8, 3/10, 3/8, 3/10, 3/10, 3/8). The worst order gives 33655541/5120000.

Sensitivity (nested optimum vs GPTA*): for (3/10 x3, 3/8 x3), (3/10 x4, 3/8 x2), (3/10 x5, 3/8 x2) and
(3/10 x3, 3/8 x4) the gap is exactly 0. The violation is therefore specific to some compositions, not a systematic
offset in either evaluator.

Counts checked: 5040 labelled orders x 128 vectors x 2 readings (C); 35 + 35 value-orders (Python); 12 Table-1 rows;
28 homogeneous controls; 1 out-of-range negative control; 5 instances of the nested DP. Total CPU time is under 5 s.

## Issues and caveats
* No error found. The claimed value is reproduced exactly.
* **Correlated evidence.** I am the same model family as the discovery agent. My reading of the definitions
  (especially of the nested class in the DP: tests are a proper subset of D when D is non-empty, otherwise a subset
  of B, and on a positive test D - D' returns to B) may share their blind spots. Agreement is not independent human
  verification.
* The nested-optimum check depends on the nested class allowing D to be a contaminated set of any size, together
  with Result 1. This matches the quoted definition. M-S 2025 note that in this range the optimum never starts with
  more than two units, which is consistent with but not a check of this.
* The claim under attack covers only GPTA*. Whether this disproves Conjecture 2 depends on the fixed-order reading,
  which the source text supports but an expert should confirm.
