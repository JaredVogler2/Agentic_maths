# PS-L041 red team and independent replication, wave 2 (F06 helix family), 2026-10-03

Role: red team plus independent replicator (brief §9.4). Agent: Claude (AI), the same model family as the discovery
agent and the wave-1 red team, so agreement is **correlated evidence**, not independent human confirmation.
I did not read the discovery's builder, counters or verifiers (`work/`, `verification/`, `rp.c`, `smp.py`,
`helix_explicit.py`, `helix.py`) or the wave-1 red-team code. I read only the F06 FINDING.md (prose construction and
claims), STATUS.md, the instance files and stable-matching listings, and the local OEIS / Ong et al. text copies.
No git commands were run and no public actions were taken. I changed no labels.

## Verdict

**SURVIVES.** Every certified number in F06 is reproduced exactly by two new counters with different algorithms (an
exhaustive pruned DFS in C and a Gale-Shapley + rotation-elimination lattice BFS in Python). For n <= 11 a third
counter, a brute force over all n! matchings with no pruning, also agrees. The instance files are byte-for-byte the
instances that I rebuilt from the prose description alone. The rotation poset of every file instance with k <= 9
(n <= 19) is H(2k^2; k, k+1), established by my own rotation computation and isomorphism test. None
of this uses rp.c. The published comparison values are correct as quoted. A literature search, capped at 25 minutes,
found no collision. I recommend that level 4 (`CANDIDATE_CONSTRUCTION`) stand, as the label already claims no more
than "verified for k <= 9, not proved".

## 1. Independent recount (code in `red_team/wave2/`)

* `rt2_dfs.c`: assigns side-A people in index order to unused side-B people. It prunes a partial matching as soon as
  any pair among the assigned people blocks it. The pruning is exact because such a pair blocks every completion, so
  the search is an exhaustive, definition-level enumeration over all n! matchings and needs no Gale-Shapley or
  rotation theory. The input parser checks that every row is a permutation of 1..n and that there are exactly 2n rows.
* `rt2_heap.c`: Heap's algorithm over all n! matchings with the full O(n^2) blocking-pair test and no pruning.
* `rt2_struct.py`: rebuilds S_k from the FINDING.md prose. For counting it runs Gale-Shapley for the man-optimal
  matching, then a BFS over the lattice, eliminating every exposed rotation; each matching it reaches is re-tested
  against the definition. It then computes the rotation poset from definitions, and the ideal count of H(R; k, k+1)
  by a transfer over 0/1 strings.

| n | instance sha256 prefix | claimed | rt2_dfs | lattice BFS | brute n! (tested) | ideals of H(2k^2;k,k+1) |
|---|---|---|---|---|---|---|
| 3 | 4124c5925db1 | 3 | 3 | 3 | 3 (6) | 3 |
| 5 | 8f47fb6208ae | 16 | 16 | 16 | 16 (120) | 16 |
| 7 | fd71456d311e | 81 | 81 | 81 | 81 (5040) | 81 |
| 9 | 4ea5c3174e12 | 388 | 388 | 388 | 388 (362880) | 388 |
| 11 | b257d9558eee | **1790** | 1790 | 1790 | 1790 (39916800) | 1790 |
| 13 | d896f0454e00 | **8048** | 8048 | 8048 | – | 8048 |
| 15 | e2362f878a7f | **35525** | 35525 | 35525 | – | 35525 |
| 17 | 04d910e17cbd | 154684 | 154684 | 154684 | – | 154684 |
| 19 | 7b51f72ce516 | **666498** | 666498 (3 s) | 666498 | – | 666498 |

(sha256 prefixes of the preference-list files `instance_helix_n{n}.txt`, computed per file.)

Outputs: `rt2_heap.out`, `rt2_struct.out`, `rt2_struct_n17_19.out`, `rt2_controls.out`, `rt2_Hcounts.out`.
For n = 19 there are now two counters outside the discovery's code, which closes attack target (4).

## 2. Negative controls and format attacks (`rt2_controls.py`, 0 FAILS)

* **Role swap.** Swapping the two sides leaves every count unchanged (1790, 8048, 35525, 154684, 666498).
* **Transposition attack.** If the files are misread as rank tables, the counts collapse to 10, 12, 22, 21 and 39. So
  the claims hold only under the preference-list reading, which is the one the file header and the construction
  declare. The files are preference lists, not Ong-style rank tables. That convention difference matters for anyone
  feeding these files to the MiniZinc model of the Ong et al. file, which expects `rankMen`/`rankWomen`.
* **Listings.** My own enumeration of n = 11 (1790) and n = 13 (8048) is set-equal to the discovery's
  `*_stable_matchings.txt`.
* **Mutants.** 100 adjacent-transposition mutants were tested (n = 9, 11, 13). The count changed in 95, and no mutant
  exceeded its base instance. At n = 9, the pruned DFS equals the n! brute force on 40/40 mutants.
* **Trivial controls.** Identical lists on both sides give exactly 1 stable matching (n = 11, 19). On a cyclic n = 7
  instance, DFS and brute force agree (7).

## 3. Construction and poset (attack target 3)

* Rebuilding S_k from the prose in FINDING.md gives exactly the file instances for k = 1..9 (side A = the first n
  rows). Initial couples are consumed in the order X then Y at each t < k+1, and exactly n of them are used. My
  builder confirms that no couple is ever formed twice for k = 1..40.
* I computed the rotation poset without rp.c. Rotations are collected from all exposed rotations met during the
  lattice BFS. A rotation counts as eliminated in M when every man in it is at or below his post-rotation partner, and
  rho <= sigma holds iff every stable matching that eliminates sigma also eliminates rho. The number of distinct
  eliminated-sets equals the count (so the map to ideals is a bijection). There are exactly 2k^2 rotations, all of
  size 2. A backtracking isomorphism on Hasse diagrams, checked on both down-covers and up-covers, finds the poset
  isomorphic to H(2k^2; k, k+1) for k = 1..9. k = 9 (n = 19): lattice BFS 666498 (each re-tested), 162 rotations of size 2, poset isomorphic to H(162; 9, 10).
* This is still verification for finitely many k. **The statement "S_k realises H(2k^2;k,k+1) for every k" remains
  an unproved conjecture.** F06 says so correctly. No written proof is in the folder yet (next gate item 2 is open).

## 4. Statement fidelity and comparison values (attack target 2)

* Model: A357269 "Maximum number of stable matchings in the stable marriage problem of order n" (offset 1). It has n
  men and n women with complete strict lists, and stability means no blocking pair. All instance rows are verified
  permutations, so the instances are in this model, and my counters use exactly this definition.
* A357271 (live fetch on 2026-10-03, same data as the local copy, offset 1) gives a(11)=1231, a(13)=6720,
  a(15)=25011, a(17)=200832 and a(19)=637336. Its comment points to the Ong et al. 2025 file, whose header states
  lb(11)=1690, lb(13)=7123 and lb(15)=27059, and which the wave-1 red team recounted. So the claims 1790 > 1690,
  8048 > 7123, 35525 > 27059 and 666498 > 637336 compare against the correct best published values that I could find.
  The related sequences A069156 (a(19)=637336), A371810 (a(19)=650736, flagged as likely incorrect) and A069124
  (618576) are all below 666498.
* **Composition sanity check.** No simple disjoint-union product f(a)f(b) with a+b = n, using best-known values,
  beats the claims. Example for n = 19: 3*195472 = 586416, 81*6472 = 524232, 1690*268 = 452920; all < 637336 <
  666498. I did not check Thurber's more elaborate composition rules with the new values plugged in; that would give
  new bounds, not prior art.
* Ideal counts of H for k = 10, 11 (n = 21, 23) are 2848096 and 12089418, both below A357271 (3506880, 15481956). This
  confirms the "small-n phenomenon" remark.

## 5. Literature-collision search (about 20 min)

Searched for: a live OEIS A357271 fetch; web "stable matchings" with 1790 / 8048 / 35525 / 666498; web for Eilers and
the Biola group 2025-2026 follow-ups; web for rotation-poset constructions with many stable matchings and explicit
2-rotation families; the arXiv API (abs "stable matchings" AND maximum AND number, newest 15); and arXiv:2609.17418
(Ishida, shield number; it has no stable-matching counts). Result: **no collision**. Nothing found gives these
instances, a helix-type rotation poset family, or counts at or above 1790, 8048, 35525 or 666498. Not reachable or not
read: Thurber 2002 full text (core.ac.uk 403; A357271 already takes Appendix C row maxima, so its values cannot exceed
these), the Ong et al. poster (JSTOR), the Gusfield-Irving 1989 book, Gusfield-Irving-Leather-Saks 1987 ("every
finite distributive lattice is the lattice of stable matchings of some instance", from memory: UNVERIFIED). That
realisation theorem is classical, so realising a poset by an instance is not new in itself. What F06 adds is the
specific small-n-efficient helix poset with n = 2k+1, the explicit instances and the counts. The write-up must cite
the realisation literature and should not claim the poset-realisation idea itself.

## 6. Residual risks

* All counters (discovery, wave 1, wave 2) are AI-written by one model family. Level 5 still needs an uncorrelated
  counter, for example MiniZinc stable-marriage.mzn on rank tables converted from these preference lists (mind the
  transposition, §2), or a human check.
* The general-k statement is unproved. The counts that support the new bounds are for fixed explicit instances and
  do not depend on it.
* The 1790 instance is a lower bound only and is easy to beat in principle (the non-helix 85 at n = 7 shows defects
  help). Someone else's unpublished hill climbing (the Biola group or Eilers) may already have higher values. That
  cannot be checked from public sources, so it is a timing risk, not a refutation.

## Compute

About 15 CPU-minutes in total on at most 2 cores; the n = 19 Python lattice BFS was the largest part.
