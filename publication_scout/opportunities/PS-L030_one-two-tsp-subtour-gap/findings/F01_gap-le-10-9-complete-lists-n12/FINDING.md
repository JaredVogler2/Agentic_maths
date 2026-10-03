# F01 The 1,2-TSP subtour-LP gap for n ≤ 12, recomputed over the complete Cook–Hougardy–Petrich vertex lists

Opportunity: PS-L030 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Let gap_n be the largest ratio OPT(c)/LP(c), where LP is the subtour LP and c ranges over all cost functions on K_n
with every c_e in {1,2}. Over the complete lists of vertex classes of S^n published by Cook, Hougardy and Petrich
(bonndata doi:10.60507/FK2/JK95PC, v3.0), the following holds:

| n | vertex classes checked | gap_n | classes attaining gap_n | method |
|---|---|---|---|---|
| 6 | 2 | 16/15 | 1 | Z (exact) + Python V2 |
| 7 | 3 | 16/15 | 1 | Z + V2 |
| 8 | 13 | 18/17 | 3 | Z + V2 |
| 9 | 56 | 10/9 | 1 | Z + V2 + B(10/9) |
| 10 | 462 | 11/10 | 4 | Z + B(11/10), B(10/9): none ≥ 10/9 |
| 11 | 4,973 | 12/11 | 8 | Z + B(12/11), B(10/9): none ≥ 10/9 |
| 12 | 68,342 | 13/12 | 50 | B(13/12), B(10/9): none ≥ 10/9 |

So gap_n ≤ 10/9 for every n ≤ 12, with equality only at n = 9. The values agree with Table 1 of Qian, Schalekamp,
Williamson and van Zuylen (arXiv:1107.1630v3: 8/7.5, 8/7.5, 9/8.5, 10/9, 11/10, 12/11, 13/12). The vertex classes
missing from the older lists (1 at n = 11, 22 at n = 12, per CHP 2026) therefore do not change the published gaps
or the n ≤ 12 evidence for the 10/9 conjecture. Status: computationally certified with exact integer arithmetic, and
conditional on the completeness of the CHP lists.

## Evidence
* Reduction (proved in `work/README.md`): gap_n = max over vertex classes x and E1 ⊆ supp(x) of
  (2n − F(E1))/(2n − x(E1)), where F(E1) = n if E1 has a Hamiltonian cycle and otherwise the largest linear forest in E1.
* `work/gap12.c`. Mode Z enumerates all 2^m subsets exactly (n ≤ 11). Mode B is a sound branch and bound with an
  exact leaf DP (n ≤ 12). All arithmetic is in integers, scaled by the vertex's common denominator. Every vertex's
  degree equations are checked as it is parsed.
* Outputs: `work/runs/Z_n{6..11}.out`, `work/runs/B_n{9,10,11}_*.out`, `work/runs/B_n12_10-9_s{0,1}.out` and
  `work/runs/B_n12_13-12_s{0,1}.out` (two shards, idx mod 2, 34,171 + 34,171 = 68,342 classes).
* CPU time: n = 12 at threshold 10/9 took 2 × 1.2 min; at threshold 13/12 it took 2 × 16 min. n = 11 Z took 71 s.

## Verification
* Cross-algorithm (same file, different algorithm): B agrees with Z exactly on the set of attaining classes and on
  their ratios. Checked for n = 10 at thresholds 11/10 (4 classes) and 18/17 (42 classes), and for n = 11 at 12/11
  (8 classes). With threshold 1, B reproduces every per-n maximum for n = 6..9.
* `verification/check_small.py` → `verification/check_small.out` (Python and numpy, written separately; ALL CHECKS
  PASSED):
  * V1: all 74 classes for n = 6..9 satisfy the degree and all subtour constraints, checked exactly.
  * V2: per-vertex maxima for n = 6..9, recomputed by explicit enumeration of all (n−1)!/2 tours, equal the Z output
    for all 74 classes.
  * V3: for 19 witness instances (n = 9: 1, n = 10: 4, n = 11: 8, n = 12: 6), a GLOP subtour LP with exhaustive cut
    separation gives LP = c·x, and Held–Karp gives OPT = the claimed numerator. Each witness is therefore a genuine
    instance with gap exactly (n+1)/n.
  * Negative controls N1a (corrupted vertex rejected) and N1b (wrongly claimed ratio rejected).
* Caveat: this is correlated verification. Both codes were written by the same agent in one session. V2 covers only
  n ≤ 9, and V3 uses a floating-point LP tolerance of 1e-7. The n = 12 "none ≥ 10/9" result rests on the branch and
  bound alone, cross-checked against Z only at n ≤ 11.

## Novelty
Searched as described in `literature/SOURCES.md` (2026-10-03). No public recomputation of the 1,2-TSP gap over the
corrected lists was found: CHP 2026 treats only the metric 4/3 conjecture, and the 8 Semantic Scholar citers of QSWV
do not revisit the computation. Novelty class (§10): stronger verification of a known claim. This is a
re-verification with the complete lists, and it confirms QSWV's published numbers. It is not a new result.

## Caveats and open questions
* The result depends on the completeness of the CHP lists (they cross-checked with lrslib and Normaliz up to n = 14/15).
* It is not known which of the 50 n = 12 classes attaining 13/12 were among the 22 previously missing classes. We
  did not obtain Boyd's old lists to compare.
* Extension: at threshold 10/9, the extrapolated cost for n = 13 (1,050,837 classes) is about 75 CPU-min. For n = 14
  (17.7M classes) it is likely days. n = 15 and 16 are infeasible with this code. Williamson's 9k family makes
  n = 18 the next case where 10/9 is attained, which is beyond every existing list.

## Provenance
PS-L030 novelty-gate agent, 2026-10-03, automated workflow run (no owner direction beyond the program brief).
Reproduce: `cd work && gcc -O2 -o gap12 gap12.c && ./gap12 Z 11 data/vertices11.txt | tail -1`. For n = 12, download
vertices12.txt (see `work/README.md`) and run `./gap12 B 12 10 9 vertices12.txt`. Then
`python3 verification/check_small.py`. Disclosure status: private.

## Promotion
Not promoted. It is not a minimum publishable unit on its own: it confirms published numbers. At most it is one
paragraph of a note covering n ≥ 13.
