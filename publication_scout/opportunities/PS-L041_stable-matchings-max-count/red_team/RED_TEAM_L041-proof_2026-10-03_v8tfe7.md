# RED TEAM L041-proof — helix theorem proof (F06/PROOF_helix_family.md)

Date: 2026-10-03 · Red-team agent v8tfe7 · Target: `findings/F06_helix-family-odd-orders/PROOF_helix_family.md`
(label PROOF_DRAFT) and `verification/check_helix_proof_lemmas.py`.

## Verdict: **SURVIVES**

I assumed the result was false and could not break it. I re-derived every lemma by hand and found no mathematical
gap, off-by-one or hidden assumption. My own code does not use the authors' checker, their counters or rotation
theory, and it agrees with the claim wherever I could compute it. The editorial items below (E1-E5) do not change
any statement or step of the proof. The only outside input is still (T1), "every stable matching can be reached from
M0". It is classical, but the exact theorem numbers are still UNVERIFIED_FROM_MEMORY (see E1).

## 1. Line-by-line audit of the proof (by hand)

| Step | What I checked | Result |
|---|---|---|
| §1 initial slots | Rotation t<k takes initial couples (2t,2t) for track 0 and (2t+1,2t+1) for track 1. Rotation k takes (2k,2k) for track 1 only. This matches the code's `next(nxt_init)` order (X is requested before Y), and all n couples are used | OK |
| Lemma 1 | Initial cases: (j-k) mod n = j+k+1 gives nu = 2j. (j-2k-1) mod n = j gives nu = 2j+1, or 2k when j=k. Induction: woman of C^0_t = nu(t-n) = nu(t); woman of C^1_t = nu(t-k) | OK |
| Lemma 2 | Track 0: the interval has length 2k^2+k = kn, so CRT with gcd(k,n)=1 gives injectivity. Track 1: length 2k^2+k+1 < (k+1)n. Lag-(k+1) men: (k+1)(2k-1)+2 slots in total, so each has 2k-1 or 2k | OK |
| §1 women rank by index | A woman nu(c) has track-0 indices ≡ c and track-1 indices ≡ c+k (mod n). These classes differ, so all her indices are distinct. She is in at most one new couple per rotation, and her initial slot is negative | OK |
| Lemma 3 | Woman of a consumed C^0_t goes to C^1_{t+k}; woman of a consumed C^1_s goes to C^0_{s+k+1}. Men keep their track. Every step is a generating relation of H | OK |
| Lemma 4 | Exactly one alive slot per person. In (b), the consumers u+k and u+k+1 are not in I because I is an ideal not containing u. In (c), each residue class mod k is exactly the 2k-element chain of the lag-k man mu0(r) | OK |
| Lemma 5 | Blocking (m,w) forces w to be an earlier partner of m. That slot is created and not alive, so it was consumed, and w's alive slot is later. Non-partners come after all partners on both sides | OK |
| Lemma 6 | (i) A man in his last slot sees only non-partners after it. (ii) y's alive slot has index < v ≤ u, so y prefers m. In the equality case v = u, both inputs of u are alive, so u is in Min(I) (negative indices count as created) | OK |
| Prop. 7 | phi is non-increasing along a next-cycle, hence constant on it. A 1-cycle is impossible because s_M(m) comes after M(m) | OK |
| Thm 8 / Cor. 9 | Uses only T1. The poset definition in Cor. 9 ("eliminated on every sequence to a matching where sigma is exposed") is the Irving-Leather / G-I definition, as several arXiv papers restate it (snippets seen, not re-read in full). The strict down-set {x : x ≺ u} is an ideal | OK |
| Transitive reduction | Two or more steps go down at least 2k > k+1 when k ≥ 2 | OK |

## 2. Independent machine checks (my own code, not importing any project module)

Files are in `red_team/L041proof_v8tfe7/`:
- `rt_indep_check.py` and its output `rt_indep_check.out` (`rt_indep_check.partial.out` is an earlier k ≤ 5 run);
- `rt_indep_k7.py` and its output `rt_indep_k7.out`.

1. **Instance rebuild.** I rebuilt S_k from the textual rule alone. For k = 1..9 it is identical to `findings/F06/instance_helix_n{3..19}.txt` (9 instances).
2. **All stable matchings, no rotation theory.** I enumerated every stable matching by backtracking with
   blocking-pair pruning over the full lists, for k = 1..7. This replaces T1 at these orders.
3. **Set equality.** I counted the ideals of H by brute recursion and built each M_I by applying the swaps in
   increasing order (I assert every swap's input pair is present). The enumerated stable set equals {M_I}, and
   I -> M_I is injective:

| k | n | stable matchings | ideals of H | set equal |
|---|---|---|---|---|
| 1 | 3 | 3 | 3 | yes |
| 2 | 5 | 16 | 16 | yes |
| 3 | 7 | 81 | 81 | yes |
| 4 | 9 | 388 | 388 | yes |
| 5 | 11 | 1790 | 1790 | yes |
| 6 | 13 | 8048 | 8048 | yes |
| 7 | 15 | 35525 | 35525 | yes |

   In total I checked 45851 stable matchings and 45851 ideals.
4. **Rotation poset via Birkhoff, independent of the rotation machinery.** For k ≤ 6 I ordered the stable matchings
   by man-dominance and found the join-irreducibles, i.e. elements with exactly one lower cover, from the cover
   matrix. There are exactly R = 2, 8, 18, 32, 50, 72 of them (182 in total). Each one is M_{↓u} for a distinct u.
   Their dominance order equals the order of H on all pairs. So the rotation poset is H for k ≤ 6 without using G-I
   type-1/type-2 precedences.

All checks PASS. Runtime is under 15 s in total on at most 2 threads.

## 3. Issues (itemised)

None of these is a mathematical error.

- **E1 (citation, open).** T1 is the only outside input, and its theorem numbers are still UNVERIFIED_FROM_MEMORY.
  arXiv snippets (for example 1705.09218 and 1711.01032) restate T1 and T2 in the same form and attribute them to
  Irving-Leather 1986 and Gusfield-Irving 1989. That supports the substance, but I did not re-read the primary
  sources, so the numbers stay UNVERIFIED. Before calling this a proof, re-read G-I Ch. 2 (or I-L 1986) and fix the
  numbers. My check 2 replaces T1 by exhaustive enumeration for k ≤ 7 only.
- **E2 (s_M definition).** The proof uses the full-list definition of s_M. That is the G-I definition, and stable
  M makes it well-defined. The proof already flags this as not re-read, so it belongs under E1.
- **E3 (cosmetic, k = 1).** The transitive-reduction paragraph calls the k = 1 case "vacuous". In fact 1 covers
  0 = u-k there, and the Hasse statement "u covers u-k and u-k-1 (when ≥ 0)" also holds for k = 1, so the restriction
  "k ≥ 2" in Theorem part 3 can be dropped.
- **E4 (consistency).** FINDING.md defines H by covers ("t covers t-k and t-k-1"), while the proof defines it by
  generating relations. The two agree for all k ≥ 1 (see E3), but the documents should use one definition.
- **E5 (stale caveat).** FINDING.md still says that "every S_k realises H ... is verified for k ≤ 9, not proved".
  If the orchestrator accepts the proof, update this to point to the PROOF file, keeping the PROOF_DRAFT and
  independent-read caveats.
- **N1 (checker scope, for information).** For k > 5 the authors' checker tests L5-L7 only on sampled ideals
  (452 per k for k ≥ 13). This does not matter for the proof, which is general, but the table should not be read
  as exhaustive.
- **N2 (literature).** Results that every finite poset is a rotation poset are classical (Irving-Leather; Gusfield-Irving;
  see also Cheng-Rosenbaum arXiv:2008.08480, read only through a fetched-abstract summary). They do not touch this
  specific statement, which is that the explicit order-(2k+1) instance realises H(2k^2;k,k+1). Whether this
  efficiency or this family is new is the F06 novelty question, not part of this proof. I did no further search.

## 4. What would have broken it, and why it did not

- **Woman indices colliding**, which would break "rank by index": ruled out by the residue classes c and c+k.
- **A woman in two initial slots, or a missing initial couple**: the hand-out uses all 2k+1 couples exactly once.
- **Type-2 precedences**: none, because every move is to the next woman on the list (Lemma 6(ii)). My Birkhoff check
  confirms this independently for k ≤ 6.
- **Stable matchings outside {M_I}**, which is the only place T1 is used: none exist for k ≤ 7 by exhaustive
  enumeration.
