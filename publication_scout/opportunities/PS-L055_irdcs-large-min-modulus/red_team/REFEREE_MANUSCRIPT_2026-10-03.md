# Hostile referee report: manuscript/theorem_m.md (Theorem M)

**Date:** 2026-10-03. **Referee:** AI agent (same LLM family as the authors, the construction and every earlier
checker). Everything below is **correlated evidence**. It is not independent human verification.
**Scope:** I read only `manuscript/theorem_m.md`, including the MPS definitions and question it quotes. I did not
read any project code, research file, certificate or CI log. Claims in §7/§10 about CI runs, manifests and hashes
were **not checked** here.
**Starting stance:** I assumed the manuscript was wrong and tried to break it.
**Status wording:** this is a proposed new result pending independent expert review and bibliographic
confirmation.

**Verdict: SURVIVES.** No fatal or major issue was found. There are six minor issues (§4).

---

## 1. Line-by-line check of the mathematics

I re-derived every inequality by hand. "OK" means my derivation agrees with the text.

| item | what I checked | result |
|---|---|---|
| Definition (D1)–(D3) | Matches the quoted [MPS09] wording ("each integer in [1, n] belongs to exactly one class, each class contains at least two members … incongruent if the moduli are distinct") and the quoted WCNT condition 1 < m_1 < … < m_t. The question as quoted ("Can the smallest modulus of an IRDCS be arbitrarily large?") leaves n free, as §2 reads it. Irredundancy does follow from D2 + D3: the traces are disjoint and non-empty, so deleting any class uncovers its points. | OK (checked only against the quotations; the published DM text was not read by anyone) |
| Fact 0 | S(a, d) adds no point below a iff a − d < 1, and none above iff a + kd > n. Pair: 2x ≤ y, 2y − x ≥ N. Triple: f ≤ d, f + 3d ≥ N. | OK |
| Mirror μ | μ(P(b, o)) = N − bt − 1 − o = (K − 1 − b)t + 1 + (t − 1 − o). | OK |
| I(c) tiling | (c + 1)t − h = ct + h + 1. | OK |
| Lemma 1 | π is a permutation because t is odd. δ(j) = j + 1 for j < h, −h at j = h, j + 1 − t for j > h, which is a bijection onto [−h, h]. 2x ≤ y ⇔ (Y − 2X)t ≥ 1 + 2j − π(j), and the right side is 0 or t, so Y ≥ 2X + 1 suffices. 2y − x − N = (2Y − X − K)t + 2π(j) − j ≥ t − j > 0. | OK |
| Lemma 2 | Y′ ≥ 2X′ + 1 ⇔ 2Y − X ≥ K, and 2Y′ − X′ ≥ K + 1 ⇔ Y ≥ 2X + 2 (algebra redone). | OK |
| Lemma 3 | s_j − d_j = P(S − D, h + ρ(j) − j), and h + ρ − j is a bijection onto [0, t). Third = P(S + D, o_j). f ≤ d ⇔ (S − 2D + 1)t + (ρ − 2j) ≤ 0 with ρ − 2j ∈ {0, −t}. Third + d − N = (S + 2D − K)t − (t − 1) + ρ + 2j. Maximum o_j = 2t − 3 − h at j = t − 1, so the third point is ≤ (S + D + 2)t − 2 − h ≤ n when S + D ≤ K − 2. | OK |
| Thirds pattern | o_j = 3j − h (j ≤ h) and 3j − t − h (j > h). Its residues mod t are a bijection iff 3 ∤ t. Closed forms re-derived: t = 6k + 1: lo from j < k, hi from j = 5k + 1 + i (since 3j ≥ 2t + h = 15k + 2); t = 6k + 5: lo from j ≤ k, hi from j ≥ 5k + 4 (since 3j ≥ 15k + 12). Values match. Also lo ⊂ [h + 1, 2h] and hi ⊂ [0, h − 1]. | OK |
| Lemma 4 | Block b receives mid from window b, lo from window b + 1 and hi from window b − 1. Since every o_j ∈ (−t, 2t), nothing lands further away. The free sets and the count 2t are correct. | OK |
| B, T′ | They are complementary in [0, 2t), each of size t. | OK |
| Lemma 5 | I recomputed a + b − 1 on all four intervals in both cases. t ≡ 1: D ranges [1 − h, h − 1], [−h, h], [−h, h], [1 − h, h − 1], all in steps of 2, and D(h + 1 + 3i) = D(t + 1 + 3i) = 2 − h + 6i. t ≡ 5: [−h, h], [1 − h, h − 1], [1 − h, h − 1], [−h, h], and D(h + 1 + 3i) = D(t + 3i) = 1 − h + 6i. Containment hi + t ⊂ [t, t + h + 1) (case 1) and ⊂ [t, t + h) (case 5) also checked. | OK |
| Absorber corollary | Modulus = (s − 1 − X)t + y − σ(y) (or (e − X)t + …) because σ is an involution. 2x′ ≤ 2(X + 2)t ≤ (s − 1)t < y′. 2y′ − x′ ≥ (2(s − 1) − X − 2)t + 2 ≥ Kt + 2 > N. y′ ≤ (e + 2)t ≤ n. | OK |
| §4 (sum of squares) | Σ(α − γ)² = 2Σα² + 2Σγ² − Σ(α + γ)² = 0 when Σα² = Σγ² = Σσ². This section is not used by the proof. | OK |

## 2. The plan (Table 1 / Lemma 6), every inequality redone

* **Z blocks.** All 12 satisfy Y ≥ 2X + 1 and 2Y − X ≥ 46. The slacks (Y − 2X − 1, 2Y − X − 46) are (30,16) (26,11) (27,16) (18,1) (17,5) (13,**0**) (16,24) (3,1) (9,22) (9,25) (6,22) (1,15). Every Y ≤ 44.
* **W (9, 27).** 2Y − X = 45 ≥ 45 (tight), and 27 ≥ 20.
* **Triples.** (20,16) (21,14) (22,12) (23,15) (24,13): 2D ≥ S + 1, S + 2D ≥ 46 ((22,12) is tight), S ≥ D and S + D ≤ 43 all hold. The firsts are 4, 7, 10, 8, 11, the middles 20–24, the windows 36, 35, 34, 38, 37, so s = 34 and e = 38.
* **Absorber X = 14.** 33 ≥ 32, 50 ≥ 45 and 39 ≤ 44 all hold.
* **Blocks.** The union of Z ∪ W ∪ firsts ∪ middles ∪ {33..39} ∪ {14, 15} is exactly {0, …, 44}, with no repeats (24 + 2 + 10 + 7 + 2 = 45).
* **Coarse differences.** They are exactly {12, …, 31}, with no repeats. I(19) and I(24) come from the absorber and are not reused.
* **Collisions.** The firsts, middles, Z/W blocks and absorber lows all avoid the run region 33..39. Inside the run region, the thirds and the absorber highs are complementary by Lemma 4 and B ⊔ T′.
* **Minimum modulus.** 12t − h = (23t + 1)/2 → ∞. Corollary 1 uses t = 6r + 1 (r ≥ 1), which is admissible. For t ≥ 5, every modulus is ≥ 58 ≥ 2.
* **Theorem M vs. 4M − 3.** 4M − 3 = 46t − 1 > 45t, so the statement in §1 is correct.

## 3. Independent implementation (written from the manuscript text only)

File: `red_team/referee_2026-10-03/referee_check.py` (standard library only, about 0.9 s of CPU). Its output is in
`red_team/referee_2026-10-03/referee_check.log`.

* The script builds the Table 1 object from the formulas in §§2–5. It computes lo and hi from the *definition*
  of o_j and compares them with the closed forms.
* The checker works from the definition. For every class it recomputes the full trace of (a mod m) on [1, n] and
  requires that trace to equal the listed points. It then checks exact single coverage of [1, n], that every trace
  has at least 2 points, that the moduli are pairwise distinct, and **irredundancy as a separate test** (no class
  can be deleted). Finally it checks that the moduli equal [12t − h, 31t + h], that the minimum is (23t + 1)/2,
  that there are 20t classes, and that each class has 2 or 3 points. For t = 1, 5, 7, 11, 13 the traces are found by
  a full scan of [1, n], not by stepping through the progression.
* **Positive results:** all 103 tested values pass. These are every admissible t ≤ 301, including the boundary case
  t = 1 (outside the theorem), plus t = 1001 and 2003.
* **Appendix A:** its 100 classes equal my t = 5 build as a set, and on their own form an IRDCS of [1, 225] with
  minimum modulus 58 (full scan).
* **Negative controls:** all 36 were rejected:
  * 3 | t (t = 9, 15): points left uncovered;
  * even t (4, 8): points left uncovered;
  * (9, 27) read as a Z block: the trace is not equal to the listed points, as Remark 2 predicts;
  * the wrong-case (a₁, a₃) for the absorber, and σ = identity: repeated modulus;
  * triple (24, 12) in place of (24, 13): the trace is not equal to the listed points;
  * absorber X = 13: points left uncovered;
  * one class dropped: points left uncovered;
  * one pair shifted by 1: points left uncovered;
  * Z (6, 25) in place of (6, 26): the trace is not equal to the listed points.

  The controls with t ∈ {5, 7, 11, 13} were each run at all four of those values.

## 4. Issues

| # | severity | where | problem | fix |
|---|---|---|---|---|
| 1 | minor | Lemma 6(1) | It names (19, 40) "with Y = 40 = 2X + 2" as a tight case. The Z condition is Y ≥ 2X + 1, so the slack is 1, not 0. That is inconsistent with Remark 2 and §7, which say "three tight": (6,26), W (9,27) and triple (22,12). | Delete (19, 40) from the tight list, or call it "slack 1" (as are (13,30), (3,25) and the 2D ≥ S + 1 conditions of (22,12) and (24,13)). |
| 2 | minor | Lemma 4 / §5 | The "no other windows nearby / no other object uses blocks 33..39" hypothesis is stated after Lemma 6, not in Lemma 4. The lemma is still correct as a statement about these triples alone, and disjointness comes from Lemma 6(6). | Add one sentence to the proof of Theorem M saying that disjointness from the other objects follows from Lemma 6(6), because blocks 33..39 are assigned only to the run. |
| 3 | minor | Theorem M hypothesis t ≥ 5 | Remark 1 admits that t ≥ 5 is unused, and t = 1 also works (checked here). The restriction is harmless but unexplained. | Either state the theorem for all t with gcd(t, 6) = 1, or say that t ≥ 5 only keeps the lo/hi gadgets non-trivial. |
| 4 | minor | Lemma 5, case t ≡ 1 | It writes "lo ⊂ [h, t)", where the sharper fact is [h + 1, 2h − 2]. This is harmless. | Optional tightening. |
| 5 | minor | §8 "Novelty status" | "apparently new" is close to a novelty claim. | Prefer "proposed new result pending independent expert review and bibliographic confirmation", as in the header. |
| 6 | minor (scope) | §2 definitions vs. source | The fidelity of the definition is checked only against the manuscript's own quotations of an author copy of [MPS09] that may be a preprint. The published DM text was never read. A definitional variant in the published version (for example a different restricted condition) would not be caught. | Owner or an expert reads the published §1 and §5 of [MPS09] (the manuscript already lists this as an owner action). |

No fatal or major issues were found. I specifically looked for, and did not find:
* off-by-one errors in Fact 0, Lemmas 1–3 or the absorber;
* a parity gap (t ≡ 1 versus t ≡ 5 mod 6 are both handled, and the (a₁, a₃) choice matters, as the negative control shows);
* a hidden use of 3 ∤ t outside the thirds bijection (3 | t fails, as it should);
* a modulus collision between the absorber intervals I(19), I(24) and the other objects;
* a modulus below 2;
* points outside [1, n] at the top of the run (e + 1 = 39 ≤ 44).

## 5. Caveats

* The referee belongs to the same model family as the authors and all earlier checkers. A shared misreading of the
  MPS definition would survive this report.
* I did not verify the claims about CI runs, the manifest, hashes and the "verified commit" (§7 and §10 of the
  manuscript), or the bibliographic details. Those were outside the brief, which limited me to the manuscript.
* The brute-force checks cover finitely many t. The all-t claim rests on the written proof, which I re-derived above.
