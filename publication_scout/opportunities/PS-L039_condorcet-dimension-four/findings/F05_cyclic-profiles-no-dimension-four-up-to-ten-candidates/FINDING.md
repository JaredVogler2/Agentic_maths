# F05 No rotation-invariant (cyclic) profile on 8, 9 or 10 candidates has Condorcet dimension >= 4; a cyclic dimension-3 profile exists on 7 candidates

Opportunity: PS-L039 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
**Restricted class.** Candidates are Z_m = {0,...,m-1}; rho is the relabelling v -> v+1 (mod m) applied to every
candidate in a ranking. A profile (equivalently a probability distribution x on the m! strict rankings; any finite
electorate is a rational x) is *cyclic* (rotation-invariant) iff x(s) = x(rho s) for every ranking s. A committee W
is overthrown iff some c not in W has P_x(c above every member of W) >= 1/2 (this is the negation of Geist's CWS
condition "> n/2 prefer some member of W"). Dimension >= k+1 iff every k-set is overthrown.

(a) Computationally certified (exact integer Farkas-tree certificates): for m = 8, 9, 10, **no cyclic profile on m
candidates has Condorcet dimension >= 4** (every cyclic profile has a Condorcet winning set of size 3).
Positive-control part: for m = 5, 6 no cyclic profile has dimension >= 3.

(b) Explicit construction (exact check): a cyclic profile on m = 7 candidates with 14 voters (two rotation orbits,
weight 1/14 each) has Condorcet dimension exactly 3: all 21 pairs are overthrown and no 3-set is overthrown.
Rankings (top five shown; the bottom two are irrelevant for overthrowing pairs and are completed in increasing order
for the check):
`06254 10365 21406 32510 43621 54032 65143` and `06541 10652 21063 32104 43215 54326 65430`.

Domain certified: exactly m in {8, 9, 10} for dimension >= 4 (k = 3) and m in {5, 6} for dimension >= 3 (k = 2),
cyclic class only. Nothing is claimed for m = 11 (run started, no tree: `run_m11.log` has only the header) or for
m >= 11, nor for non-cyclic profiles at m >= 8 (see F04 for all profiles with m <= 7, F06 for m = 8 general).
Note the class is not closed under the obvious reductions: a cyclic profile on m candidates does not induce a
cyclic profile on m-1 candidates, so the m = 8, 9, 10 statements are independent of one another.

## Evidence
Search `work/A4_cyclic_profiles/search_cyclic.py m k out.json` (HiGHS, single thread, presolve off). For cyclic x,
P_x(c,W) = P_x(c+j, W+j), so P_x(c,W) = (1/m) <x, v_{W,c}> with v_{W,c}(s) = sum_j [c+j above W+j in s]; it suffices
to choose an overthrowing challenger for one committee per rotation orbit. The tree branches on orbit representatives
W (children: all c not in W); leaves carry integer y >= 0 on pair rows (W, f(W)) of the path and on aggregated rows
sum_{c not in W} (valid because max_c P >= 1/2 implies sum_c P >= 1/2) with
2 * max_s sum_r y_r v_r(s) < m * sum_r y_r, contradicting P >= 1/2 on every row. No symmetry fixing at the root.

| file | m | k | status | internal / certificate leaves | search time |
|---|---|---|---|---|---|
| cyc_k2_m5.json | 5 | 2 | refuted | 3 / 7 | <0.1 s |
| cyc_k2_m6.json | 6 | 2 | refuted | 10 / 31 | <0.1 s |
| cyc_k2_m7.json (+ .candidate.json) | 7 | 2 | candidate found | - | <0.1 s |
| cyc_k3_m8.json | 8 | 3 | refuted | 5 / 21 | 0.05 s |
| cyc_k3_m9.json | 9 | 3 | refuted | 7 / 36 | 1.0 s |
| cyc_k3_m10.json | 10 | 3 | refuted | 5 / 31 | 20 s |
| run_m11.log | 11 | 3 | incomplete (no tree) | - | - |

SHA-256 of the tree files: `verification/HASHES.txt`.

## Verification
* `verification/check_cyclic_tree.py` (v1, written by the previous agent): all five refutation trees VALID; output
  `verification/out/check_cyclic_trees.txt`. v1 uses top-(m-k) prefixes for m >= 9 (each prefix class = k! full
  rankings with identical coverage). Its negative controls rejected 12/12 mutations for m = 5, 6, 8, 9 and 11/12 for
  m = 10; the one acceptance was inspected: the "truncate certificate to its first row" mutation hit a certificate that
  already had a single row, so the mutated tree was identical to the original (weak control, not a checker defect).
* `verification/check_cyclic_tree_v2.py` (fixed version, this session): enumerates **all m! full rankings** for every
  m (120; 720; 40320; 362880; 3628800), computes the cyclic coverage by relabelling the ranking rather than rotating
  the committee (a different code path from both the search and v1), checks branching completeness against the set
  of all c not in W, path membership of every pair row, and the strict exact integer inequality. All five trees VALID.
  Negative controls (mutations guaranteed to change the tree: dropped child, leaf certificate replaced by a single
  aggregated row, pair-row challenger moved off the path, heaviest row of a multi-row certificate dropped):
  12/12 rejected for m = 5, 6, 8, 10 and 11/12 for m = 9, where the accepted mutation was "drop the heaviest row"
  on a certificate whose remaining rows are still a valid certificate (redundant row), i.e. a semantically valid tree.
  Output `verification/out/check_cyclic_trees_v2.txt`.
* Positive control (b): `check_cyclic_tree_v2.py --candidate` expands the 2 orbit representatives into the 14
  rankings with exact rational weights, confirms rotation invariance, and checks from the definition:
  21/21 pairs overthrown, 0/35 3-sets overthrown. This also shows the cyclic search is not vacuous.
* Correlated-verification caveat: search, v1 and v2 were written by agents of the same model family on the same day;
  the validity of the cyclic reduction (P_x(c,W) = (1/m)<x, v_{W,c}>) is a two-line argument that both checkers
  share, so it should be read by a human.

## Novelty
Searched (2026-10-03, see `work/SEARCH_LEDGER.md`): arXiv API and web queries for Condorcet winning sets /
Condorcet dimension; read 2604.19851v1 and 1402.4303v2 in full. Neither reports results restricted to
rotation-invariant profiles; Geist's SAT approach fixes the number of voters. Not searched: MathSciNet/zbMATH (human
item). Dimension-3 profiles are known to exist (Geist 2014, 6 candidates 6 voters), so (b) is a rediscovery-type
positive control; (a) is a certified result for a restricted class that, as far as the inspected literature shows,
has not been stated.
Novelty class: new result (a, restricted class, small domain; minor); rediscovery (b, dimension 3 is known).

## Caveats and open questions
* The cyclic class is a strong restriction: most candidate dimension-4 constructions need not be rotation-invariant
  under a single m-cycle. The result says nothing about general profiles with m >= 8.
* Threshold convention ">= 1/2" (the harder-to-satisfy reading of dimension >= 4); under strict majority the claim
  follows a fortiori.
* m = 11 cyclic: 15 committee orbits, 604800 prefix orbits; the LP is large and the run produced no tree. m = 11 would
  need ~4x the m = 10 memory and a faster LP (or a dihedral/affine-invariant subclass with fewer orbits).
* Pre-registered milestone M2 (structured class to m >= 12) is not met.

## Provenance
2026-10-03, PS-L039 pilot (search by the first agent, cut off by a usage limit; verification v2, positive control and
this write-up by the continuation agent). Reproduce:
`python3 work/A4_cyclic_profiles/search_cyclic.py 10 3 t.json && python3 verification/check_cyclic_tree_v2.py t.json --negative-controls`.
Disclosure status: private.

## Promotion
Not promoted (stepping stone; would be a table row in a note together with F04).
