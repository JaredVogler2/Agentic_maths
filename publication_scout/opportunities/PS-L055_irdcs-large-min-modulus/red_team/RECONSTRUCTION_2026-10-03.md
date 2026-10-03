# PS-L055 C8: independent reconstruction (red team) of Theorem M, 2026-10-03

Scope: re-derive Theorem M from the statement and proof in
`research/P05_MPS1_CONSTRUCTION_2026-10-02.md` (read in full, 2026-10-03) and the definitions only. I did not import
or read any project search or verification code (`explicit_k45.py`, `coarse_check_k45.py`, the P05 verifiers,
the earlier red-team `indep_check.py`) and I did not read the earlier red-team report.
Checker: `verification/reconstruct_2026-10-03/` (standard library only).

**Verdict: reconstruction clean.** Every lemma and every inequality in the plan was re-derived by hand and holds. My
own checker builds the family from the paper's closed forms and checks the literal definition, plus the claim that the
moduli are exactly [12t − h, 31t + h], for every admissible t from 5 to 10000 and for t = 100001 and 100003
(3332 values of t ≤ 10000, plus 2 larger values: 3334 in total, 337,266,720 classes and 758,850,120 covered points, all PASS). All negative controls fail as expected. I found no mathematical gap. The cosmetic remarks are in §4.
Caveat: this check, the construction and all earlier checks were written by instances of the same model family. The
evidence is correlated. It is not a substitute for human review.

## 1. Definitions used

IRDCS of [1, n]: a set of classes a (mod m) with pairwise distinct moduli m ≥ 2. Every x in [1, n] lies in exactly one
class, and every class has at least 2 points of [1, n]. (This is the paper's definition. I did not re-check it against
MPS 2007/2009 here.) Irredundancy, meaning that no class can be removed, follows from this definition: the classes are
disjoint and nonempty, so every point of a class is covered by that class alone. The checker still tests it
explicitly, with one witness point per class.

## 2. Hand re-derivation (all steps hold)

Throughout, t is odd and h = (t − 1)/2, so 2h + 1 = t, and P(b, o) = bt + 1 + o.

* **Fact 0.** If a ≥ 1, the progression a, …, a + (m − 1)d is the whole class a (mod d) in [1, n] iff a − d < 1 and
  a + md > n. These are a ≤ d and a + md ≥ N. ✓ The mirror x ↦ N − x preserves full classes and moduli. ✓
* **Lemma 1.** π(j) = 2j + 1 for j < h (2j + 1 < t ⇔ j < h), π(h) = 0, and π(j) = 2j + 1 − t for j > h. So δ is j + 1 ∈ [1, h], then −h, then
  j + 1 − t ∈ [1 − h, 0]: a bijection onto [−h, h]. ✓ The condition a ≤ d is (Y − 2X)t ≥ 1 + 2j − π(j) ∈ {0, t}, so it
  needs exactly Y ≥ 2X + 1. ✓ The condition 2y − x ≥ N is (2Y − X − K)t + 2π − j ≥ 0, and t − j > 0 gives it. ✓ The moduli are
  ≥ (Y − X)t − h ≥ t − h ≥ 3. ✓ Both point sets are whole blocks because π is a permutation of [0, t), which needs t odd. ✓
* **Lemma 2.** Substituting X′ = K − 1 − Y and Y′ = K − 1 − X into Lemma 1 gives Y′ ≥ 2X′ + 1 ⇔ 2Y − X ≥ K and
  2Y′ − X′ ≥ K + 1 ⇔ Y ≥ 2X + 2. Also Y′ − X′ = Y − X. ✓
* **Lemma 3.** ρ(j) − j is j ∈ [0, h] for j ≤ h and j − t ∈ [−h, −1] for j > h. So the firsts have offsets h + ρ − j ∈ [0, 2h]:
  all of block S − D. ✓ The condition first ≤ d is (S − 2D + 1)t + (ρ − 2j) ≤ 0 with ρ − 2j ∈ {0, −t}, so 2D ≥ S + 1 suffices. ✓
  The condition third + d ≥ N is (S + 2D − K)t − (t − 1) + ρ + 2j ≥ 0, which holds when S + 2D ≥ K + 1. ✓ The offset o_j has max 2t − 3 − h, which is
  ≥ 2h when t ≥ 3, and min −h. So the third lies in blocks S + D − 1 … S + D + 1, and S + D ≤ K − 2 keeps it ≤ n. ✓ The middles
  are block S, since ρ is a permutation (t odd). ✓
* **Thirds pattern.** o_j ≡ 3j − h (mod t) is a bijection iff 3 ∤ t. This is where gcd(t, 3) = 1 is used. I re-derived both closed
  forms. For t = 6k + 1: lo = {h + 1 + 3i : i < k} from j < k, and hi = {1 + 3i : i < k} from j ∈ [5k + 1, 6k]. For t = 6k + 5:
  lo = {h + 1 + 3i : i ≤ k} from j ≤ k, and hi = {3i : i ≤ k} from j ∈ [5k + 4, 6k + 4]. For j ≤ h, o_j ≤ 2h < t, so no j ≤ h
  goes into hi. ✓ The checker also recomputes lo and hi from the definition of o_j and compares them with the closed forms for
  every t it runs.
* **Lemma 4.** Block b gets mid from window b, lo from window b + 1 and hi from window b − 1. The smear is in (−t, 2t), so
  it reaches no other block. With windows s..e, each used once and e ≥ s + 1, the free sets are ([0, t) \ lo, hi, lo,
  [0, t) \ hi), 2t points in all. ✓
* **Lemma 5.** On a reversed interval [a, b), D(y) = 2y − (a + b − 1). σ is an involution, so σ⁻¹ = σ and the absorber
  modulus σ(x) − x equals D(σ(x)). For t ≡ 1 (mod 6), the cuts h and t + h + 1 give D on [0, h) = {1 − h, …, h − 1} step 2 and
  D on [h, t) = {−h, …, h} step 2. D on [t, t + h + 1) and D on [t + h + 1, 2t) are the same two sets. ✓ Matching terms:
  D(h + 1 + 3i) = 2 − h + 6i = D(t + 1 + 3i). For t ≡ 5 (mod 6), the cuts h + 1 and t + h give D(h + 1 + 3i) = 1 − h + 6i =
  D(t + 3i). I checked that lo ⊂ [h, 2h] (resp. [h + 1, 2h]) and that hi + t ⊂ [t, t + h) at the extreme index. ✓ The edge
  case t = 5 (k = 0, lo = {3}, hi = {0}) is fine.
* **Absorber.** Low points are ≤ (X + 2)t and high points are ≥ (s − 1)t + 1. So 2x ≤ y follows from s − 1 ≥ 2X + 4,
  and 2y − x ≥ N follows from 2(s − 1) − X − 2 ≥ K. ✓ High points are ≤ (e + 2)t ≤ n because e + 1 ≤ K − 1. This holds here (39 ≤ 44), but
  the write-up does not state it (§4).
* **Plan (K = 45), checked by hand and in code.**
  * Z pairs: all twelve satisfy Y ≥ 2X + 1 and 2Y − X ≥ 46. The tight cases are (6,26) with 2Y − X = 46 and (19,40) with Y = 39 + 1.
  * W pair (9,27): 2Y − X = 45 ≥ 45 and 27 ≥ 20.
  * Triples: all five satisfy 2D ≥ S + 1, S + 2D ≥ 46, S ≥ D and S + D ≤ 43. The tight cases are (22,12), with 24 = 23 and 46 = 46, and (24,13), with 26 = 25.
  * Windows: {34, …, 38}. Absorber: 33 ≥ 32 and 50 ≥ 45.
  * Blocks: Z 24 + W 2 + triples 10 + run 33..39 (7) + absorber 14,15 (2) = 45, each block used exactly once.
  * Coarse differences: {12, …, 31}, distinct.
* **Theorem M.** The intervals I(c) = [ct − h, ct + h] have width t, so consecutive c tile [12t − h, 31t + h]. That gives
  20t distinct moduli for 13t + 5t + 2t = 20t classes. The minimum is 12t − h = (23t + 1)/2. ✓ The pairs have exactly 2 points
  and the triples exactly 3, by Fact 0. ✓ The ratio is 45t / ((23t + 1)/2) = 90t/(23t + 1). ✓ (Theorem LB is outside the scope of this check.)

Where the hypotheses are used. t odd: h is an integer and π and ρ are permutations. 3 ∤ t: the thirds bijection. t ≥ 5:
not needed by any lemma; see §4.

## 3. Computation

`reconstruct_check.py` regenerates the family from the closed forms only. W-type blocks are built literally as mirrors of
Z-type blocks, and σ is built from the four reversals. Each generated object is turned into a congruence: r = its least
point mod m, with r ∈ [1, m]. The congruence is then expanded arithmetically over [1, n] and must equal the generated
points (this is the full-class test). Coverage and disjointness come from a per-point multiplicity array: every entry must be 1, and the
class sizes must sum to n. Irredundancy: each class has a witness point of multiplicity 1. The checker also verifies:
the sorted moduli equal range(12t − h, 31t + h + 1) exactly, the minimum modulus × 2 = 23t + 1, the class count is 20t,
each object's moduli are exactly I(c) (the absorber halves give I(19) and I(24)), and the lo/hi closed forms hold.

* Full run: all 3332 admissible t in [5, 10000] plus t = 100001 (≡ 5 mod 6) and t = 100003 (≡ 1 mod 6): 3334 values of t, 337,266,720 classes and 758,850,120 covered points, all PASS (log `full_run_t5_10000.log`).
* Negative controls (`negative_controls.py`, log `negative_controls.log`), 28 of 28 as expected:
  * dropping any one class is rejected (all 100 classes at t = 5 and all 140 at t = 7; 25 random classes each at t = 11, 25, 49, 97);
  * shifting a class by +1 is rejected (10 random classes for each t);
  * swapping two classes' residues is rejected;
  * t ∈ {3, 9, 15, 21, 27} (3 | t) are rejected (triple points of multiplicity 3 and uncovered points);
  * even t ∈ {4, 6, 8, 10, 12} are rejected;
  * treating (9,27) as a Z-type block is rejected at t = 5, 7, 11, 13. It violates 2Y − X ≥ K + 1 by exactly 1, so that
    inequality of Lemma 1 is tight and needed;
  * moving the absorber to X = 13 is rejected (overlap).
* Boundary probe outside the claim: t = 1 (n = 45, moduli 12..31) **passes**.

Compute: one core; a few seconds for the controls; the full run took 15.6 CPU-minutes (938 s of checking).

## 4. Issues found (none mathematical)

1. *Cosmetic, hypothesis not sharp.* The construction also works for t = 1: an IRDCS of [1, 45] with moduli exactly 12..31.
   No lemma uses t ≥ 5. Lemma 3's bound "o_j ≤ 2t − 3 − h" dominates 2h only when t ≥ 3, but at t = 1 the only offset is
   o_0 = 0. The theorem is correct as stated. "t ≥ 5" just excludes t = 1 without needing to.
2. *Cosmetic, unstated condition.* The absorber paragraph lists s − 1 ≥ 2X + 4 and 2(s − 1) − X − 2 ≥ K, but it needs the
   high points to be ≤ n, which is e + 1 ≤ K − 1. This holds in the plan (39 ≤ 44), but it should be stated next to the
   other two inequalities.
3. *Presentation.* Irredundancy is not mentioned in the write-up. Under the stated definition it follows from disjointness
   and nonemptiness. It would help to say so in one line, and to say whether the paper's definition matches MPS's
   definition word for word. I did not check that here.

## 5. Status

No step was falsified. The independent computation passed for every admissible t ≤ 10000 and for two t > 10⁵. The proof
steps hold on re-derivation. Suggested label for this check: INDEPENDENTLY_VERIFIED_CANDIDATE. This is agent-level
evidence only: it is correlated with the earlier same-model checks, and human review is still pending.
