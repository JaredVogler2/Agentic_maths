# P04 proof attempt: H = 3 covers (partial results and obstructions)

**Date:** 2026-09-23. **Thread:** proof attempt (separate from the exhaustive search and from `P04_THEORY.md`).
**Code:** `src/p04/proof_checks.py` (CP-SAT with `num_workers=1`, the GLOP LP solver, exact `Fraction` checks, and a
definition-level verifier). Scratch C and Python files are in `/tmp/p04_proof/`.
**Labels:** **PROVED** means a complete proof is written here. **CHECKED** means computational, with the exact range
stated. **CONJECTURE** means heuristic only.

## Summary

* **P04 is not resolved.** No proof of non-existence was found. New data (§4.1) makes existence for larger n look
  more plausible than it did at the start of this attempt.
* **PROVED (Theorem A).** No H=3 cover consists only of 3-element classes.
* **PROVED (Theorem B, LP/Farkas certificate).** In every H=3 cover of [1,n], some modulus is ≤ n/5, so some class
  has ≥ 5 elements. The same holds for *fractional* covers when n ≥ 10.
  Quantitative forms: the classes with modulus ≤ n/5 contain ≥ n/10 − 11/2 points. In any IRDCS,
  2·#(2-hit classes) + #(points in classes of modulus ≤ n/5) ≥ n/10 − 11/2.
  So any construction needs a substantial small-modulus backbone.
* **PROVED (reductions).**
  * The restriction lemma. As a consequence, an H=3 cover of length n gives an IRDCS of length n−1 with ≤ 1 two-hit
    class.
  * Maximal extension.
  * The lane lemma for moduli 2 and 3.
  * Z-disjointness when lcm ≤ n.
  * Positional constraints.
* **CHECKED (new negative evidence against natural strengthenings):**
  1. Exact covers of [1, 2M+1] by classes with distinct moduli ≤ M exist for every M = 21..37. So "largest modulus
     < n/2" (a finite Mirsky–Newman statement) is **not** an obstruction on its own.
  2. IRDCS satisfying all *positional* consequences of H=3 exist for n = 53, 54 and 57..75.
     Positional consequences means every start a has 3a ≤ n and every end e has 3e ≥ 2n+3.
  3. **The "≥ 3 two-hit classes" law fails.** IRDCS with exactly two 2-hit classes exist at n = 53, 55 and 57.
     The certificates are in §4.1 and were verified independently.
  4. The LP relaxation is infeasible when all moduli are > n/6 (n = 12..70). With the threshold at n/6.5 it is
     feasible for many n. Without any restriction on the moduli it is feasible for all n ≥ 15, even after adding
     modulus-pair clique cuts (n ≥ 21).

---

## 0. Conventions

* A **class** is a pair (a,m) with m ≥ 2 and 1 ≤ a ≤ m. It is also the set
  S(a,m) = {x ∈ [1,n] : x ≡ a (mod m)} = {a, a+m, …, e}.
* Write k = |S| (the number of hits), e for the last element, s = a−1 and t = n−e.
* An **H-cover** of length n is a set of classes with pairwise distinct moduli that partitions [1,n], with every
  k ≥ H. An IRDCS is an H=2 cover.
* A **fractional cover** is a vector y ≥ 0 on the admissible classes such that Σ_{S∋x} y_S = 1 for every x and
  Σ_a y_{(a,m)} ≤ 1 for every m.

Since S(a,m) is a *full* residue class of [1,n], we have a ≤ m and e > n−m. Hence

  (k−1)m + s + t = n−1,  0 ≤ s,t ≤ m−1,  so (k+1)m ≥ n+1 and (k−1)m ≤ n−1.   (0.1)

## 1. Elementary structure (all PROVED)

**Lemma 1.1 (positions).** Consider a class of an H=3 cover.

* Its start satisfies 3a ≤ n, because a ≤ m and a+2m ≤ n.
* Its end satisfies 3e ≥ 2n+3, because e ≥ 2m+1 and m ≥ n−e+1.

Consequences:

* All starts lie in [1, ⌊n/3⌋] and all ends lie in [n+1−⌊n/3⌋, n].
* Every point of the middle third has a predecessor and a successor in its class.
* The number of classes r is at most ⌊n/3⌋.
* If q is the smallest modulus, then every x ≤ q is a start and every x ≥ n+1−q is an end.
* A class with k hits has (n+1)/(k+1) ≤ m ≤ (n−1)/(k−1).
* If m ≤ n/c then k > c−1: by (0.1), k+1 ≥ (n+1)/m > c. *[Referee correction (P04_PROOF_REFEREE.md §6.1): the
  original "k ≥ c" is false for non-integer c (n = 45, class (10,10), c = 4.5). It is used only with c = 5, where
  both forms agree.]*

**Lemma 1.2 (Z-disjointness).** Let (a,m) and (a',m') be classes of a cover, with g = gcd(m,m') and L = lcm(m,m').

* If a ≡ a' (mod g), their common elements in Z form one residue class mod L.
* Its least positive element c must satisfy c > n. In particular L > n.
* So pairs with L ≤ n are disjoint as residue classes of Z.
* Finer version: the points of (a,m) that lie in the class a' (mod m') are the points a+jm with j ≡ j₀ (mod m'/g).
  Disjointness on [1,n] therefore means j₀ ≥ k, and in particular k < m'/g (and symmetrically k' < m/g).

**Lemma 1.3 (restriction).** Let C be an exact cover of [1,n] by full residue classes with distinct moduli, and let
I = [u,v] ⊆ [1,n].

*Statement.* The nonempty traces S∩I, translated by x ↦ x−u+1, form an exact cover of [1, v−u+1] by full residue
classes with the same distinct moduli. The hit numbers become |S∩I|.

*Proof.* A full residue class of [1,n], intersected with an interval, is a full residue class of that interval.
Disjointness and covering are inherited. ∎

*Corollaries.*

(a) **P04 ⇔ there is an IRDCS with no 2-hit class.** An H=3 cover is such an IRDCS, and conversely.

(b) **An H=3 cover of length n gives an IRDCS of length n−1 with at most one 2-hit class.**
  * Restrict to [1,n−1]. Only the class containing n loses a point, so it keeps ≥ 2 points.
  * It becomes 2-hit exactly when it had 3 points.
  * More generally, let j ≤ q (q the minimum modulus). The j points of (n−j, n] lie in j distinct classes, because
    two points of one class are ≥ q apart.
  * Restricting to [1,n−j] therefore gives an IRDCS of length n−j with ≤ j two-hit classes.
  * Two-sided restriction to [2,n−1] gives an IRDCS of length n−2 with ≤ 2 two-hit classes, *unless* 1 and n lie
    in the same 3-point class {1, (n+1)/2, n}. That class would keep only one point.

(c) **Minimality.** If n is the least length of an H=3 cover, then the classes of 1 and of n have exactly 3 elements.
  Otherwise restriction to [1,n−1] or to [2,n] would give a shorter H=3 cover.

**Lemma 1.4 (maximal extension).**

*Setup.* Let h(x) = #{i : x ≡ a_i (mod m_i)} for x ∈ Z. Then h is periodic and h = 1 on [1,n]. By the
Mirsky–Newman theorem, h is not identically 1, because distinct moduli ≥ 2 cannot exactly cover Z.

*Statement.* Let [u,v] ⊇ [1,n] be the maximal interval on which h = 1. It is finite, and the same congruences form
an H=3 cover of [u,v] (translated), with h(u−1) ≠ 1 ≠ h(v+1).

*Proof.* Each class remains a full residue class of the larger interval, and its hit count can only grow. ∎

So we may assume, without loss of generality, that a cover is maximal.

**Lemma 1.5 (lanes).** Suppose an H=3 cover uses modulus 2 (resp. 3).

*Statement.* Every other modulus is even (resp. divisible by 3). Each lane of residues other than the one taken by
that class carries an H=3 cover of length ⌈(n−r+1)/p⌉ < n, whose moduli are m/p ≥ 2.

*Proof for p = 3.*

1. Let (b,m) be another class with 3 ∤ m. Its points b, b+m, b+2m (it has ≥ 3) represent all three residues
   mod 3. One of them lies in the modulus-3 class, which is a contradiction. So 3 | m.
2. Each remaining class therefore lies in a single lane mod 3.
3. The map x ↦ (x−r)/3 + 1 sends that lane's classes to full residue classes with modulus m/3 ≥ 2 (since m ≠ 3).
   Moduli stay distinct and hit counts are unchanged.

For p = 2 the same argument uses two consecutive points of a class with odd modulus. ∎

*Consequence.* A counterexample of minimal length uses neither modulus 2 nor modulus 3, so q ≥ 4.

**Lemma 1.6 (reflection).** x ↦ n+1−x maps covers to covers with the same moduli and hit numbers.

## 2. Theorem A: not all classes can have exactly 3 elements (PROVED)

**Setup.** Suppose every class of an H=3 cover has k = 3. Then n = 3r = 3T. By Lemma 1.1:

* the starts are r distinct numbers in [1,T], so they are exactly [1,T];
* the ends are exactly [2T+1, 3T];
* every point of [T+1, 2T] is the middle point of its class.

**Step 1 (the point 2T).** Write 2T = a+m. From a+2m ≤ 3T we get m ≤ T, so a = 2T−m ≥ T. Since a ≤ T, we get
a = m = T. So {T, 2T, 3T} is a class.

**Step 2 (the point 2T−1, which needs T ≥ 2).** Write 2T−1 = a+m.

* From a+2m ≤ 3T we get m ≤ T+1, so a ≥ T−2.
* Also a ≠ T, because T is a start whose middle point is 2T.
* This leaves two options, and both fail:
  * (T−1, T) repeats modulus T.
  * (T−2, T+1) ends at 3T, which is already covered.

**Case T = 1.** Then n = 3, and a single class would need modulus 1. ∎

(Theorem B below also implies this, since k = 3 for all classes forces every modulus to be ≥ (n+1)/4 > n/5. The
short direct argument above shows the "top of the middle third" rigidity. In general covers, small moduli remove it.)

## 3. Theorem B: some modulus is ≤ n/5 (PROVED, LP/Farkas certificate)

**Theorem B.**

* For n ≥ 10 there is no fractional cover of [1,n] using only admissible classes (a,m) with m > n/5. Admissible
  means a+2m ≤ n, i.e. ≥ 3 hits.
* For n ≤ 9 there is no integral H=3 cover at all.

Hence every H=3 cover has a class of modulus m ≤ n/5. By (0.1) that class has k ≥ 5 elements.

**The weight.** For ξ ∈ [0,1], let

  d(ξ) = distance from ξ to {0, ½, 1},  w(ξ) = min(1, 5·d(ξ)).

So 0 ≤ w ≤ 1, w(0) = w(½) = w(1) = 0, and w = 1 on [1/5, 3/10] ∪ [7/10, 4/5]. The function w is 5-Lipschitz,
∫₀¹ w = 3/5, and the following hold:

* w(ξ) ≤ 5ξ;
* w(ξ) ≤ 5(1−ξ);
* w(ξ) ≤ 5|ξ−½|;
* w(ξ) = min(1, 5(½−ξ)) on [1/5, ½].

**The bound.** Let

  Ū(μ) = 5 − 10μ  on (1/5, 3/10],
  Ū(μ) = 7/2 − 5μ  on [3/10, 2/5],
  Ū(μ) = 15/2 − 15μ on [2/5, 1/2].

Ū is continuous, decreasing, nonnegative, and ∫_{1/5}^{1/2} Ū = 1/4 + 7/40 + 3/40 = 1/2.

**Lemma B1 (class bound).** Let 1/5 < μ < 1/2 and 0 ≤ α ≤ 1−2μ, and let p_j = α + jμ for the k indices j with
p_j ≤ 1. Then F(α,μ) := Σ_j w(p_j) ≤ Ū(μ).

*Proof.* Note that 3 ≤ k ≤ 5, since α+2μ ≤ 1 < α+5μ. Put β = 1 − p_{k−1} ≥ 0. Reflection ξ ↦ 1−ξ preserves w
and swaps α and β.

*Case k = 3.* Here p₁ = ½ + (α−β)/2 and α+β = 1−2μ.
1. The three terms satisfy F ≤ min(1,5α) + min(1,5β) + (5/2)|α−β|.
2. If α ≥ β this is ≤ 1 + 5β + (5/2)(α−β) = 1 + (5/2)(α+β) = 7/2 − 5μ. The case β ≥ α is symmetric.
3. The bound 7/2 − 5μ is ≤ Ū(μ) for μ ≤ 2/5.
4. If μ ≥ 2/5, then α, β ≤ 1/5, so F ≤ 5α + 5β + (5/2)|α−β| ≤ (15/2)(α+β) = 15/2 − 15μ.

*Case k = 4.* Then μ ≤ 1/3 and α+β = 1−3μ. Let p₁ = α+μ and p₂ = p₁+μ.
* If p₁ ≤ ½ ≤ p₂: w(p₁) + w(p₂) ≤ 5(½−p₁) + 5(p₂−½) = 5μ. So F ≤ 5(α+β) + 5μ = 5 − 10μ.
* If p₂ < ½: F ≤ 5α + 1 + 5(½ − α − 2μ) + 1 = 9/2 − 10μ.
* If p₁ > ½: this is the reflection of the previous case.

So F ≤ 5 − 10μ. This equals Ū on (1/5, 3/10], and 5 − 10μ ≤ 7/2 − 5μ for μ ≥ 3/10.

*Case k = 5.* Then μ ≤ 1/4. Put σ = α+β = 1−4μ ∈ [0, 1/5) and write α = σ/2 + t, β = σ/2 − t. By reflection
assume t ≥ 0.
1. The points are p₀ = σ/2 + t, p₁ = ¼ + σ/4 + t ∈ [1/5, 2/5), p₂ = ½ + t, p₃ (bounded by w ≤ 1), and p₄ = 1−β.
2. The ends give w(p₀) + w(p₄) ≤ 5σ, and w(p₂) ≤ 5t.
3. Since p₁ ∈ [1/5, ½], w(p₁) = min(1, 5/4 − 5σ/4 − 5t).
4. So F ≤ 5σ + 1 + min(1 + 5t, 5/4 − 5σ/4) ≤ 9/4 + 15σ/4 = 6 − 15μ ≤ 5 − 10μ, because μ ≥ 1/5. ∎

(CHECKED independently: `vertex_check_B()` in `proof_checks.py`. F − Ū is affine on each cell of the line
arrangement {α + jμ ∈ breakpoints of w} ∪ {breakpoints of Ū} ∪ {domain edges}. F is continuous because
w(0) = w(1) = 0. The check evaluates F − Ū exactly at all 30 vertices; the minimum gap is 0, attained at
(α,μ) = (0, 1/5). The discrete bound W(a,m) ≤ Ū(m/n) was also verified class by class for every n ≤ 150.)

**Proof of Theorem B.**

*Setup.* Let m₀ = max(2, ⌊n/5⌋+1) and M₁ = ⌊(n−1)/2⌋. Define

  A(n) = Σ_{x=1}^{n} w(x/n),  B(n) = Σ_{m=m₀}^{M₁} Ū(m/n).

*The class bound applies.* Take an admissible class (a,m) with m > n/5. Its elements are a+jm ≤ n, so
W(a,m) := Σ_{x∈S} w(x/n) = F(a/n, m/n) ≤ Ū(m/n) by Lemma B1.

*Farkas step.* Suppose y is a fractional cover using only these classes. Then

  A(n) = Σ_x w(x/n) Σ_{S∋x} y_S = Σ_S y_S W(S) ≤ Σ_m Ū(m/n) Σ_a y_{(a,m)} ≤ B(n),

using Ū ≥ 0. So it suffices to show A(n) > B(n).

*Estimates.*
* w is 5-Lipschitz, so |A(n) − (3/5)n| ≤ 5/2.
* Ū is decreasing and m₀/n > 1/5. Comparing each term Ū(m/n) with n∫_{(m−1)/n}^{m/n} Ū, and bounding the first
  term by Ū(1/5) = 3, gives B(n) ≤ 3 + n∫_{1/5}^{1/2} Ū = n/2 + 3.
* Hence A(n) − B(n) ≥ n/10 − 11/2 > 0 for n ≥ 56.

*Small n.* For 10 ≤ n ≤ 55 (and in fact up to n = 400), A(n) > B(n) was verified in exact rational arithmetic
(`check_theorem_B`). Two cases need separate handling:
* n = 9: the only failure of this certificate. By hand, the class of 2 must be (2,2) or (2,3), and both options
  fail. (GLOP also reports the LP infeasible there.)
* n < 9: no admissible modulus exists, or the check passes.

Sample values of A−B: 2.5 (n=10), 6.5 (n=56), 11.5 (n=100), 41.5 (n=400). ∎

**Corollaries (PROVED).**

* **B2 (small-modulus classes carry many points).** In any H=3 cover of length n, split Σ_S W(S) = A(n) into the
  classes with m > n/5 (bounded by B(n)) and the rest (W(S) ≤ |S|). This gives

    #{points in classes with modulus ≤ n/5} ≥ A(n) − B(n) ≥ n/10 − 11/2.

  The same computation with the threshold θn instead of n/5 gives ≥ (3/5 − ∫_θ^{1/2} Ū)·n − O(1) points:
  * ≈ 0.24n points lie in classes with modulus ≤ n/4;
  * ≈ 0.41n points lie in classes with modulus ≤ n/3.
* **B3 (IRDCS form).** Every 2-hit class has W ≤ 2 and modulus ≥ (n+1)/3 > n/5. So in every IRDCS of length n,

    2·#(2-hit classes) + #{points in classes with modulus ≤ n/5 and ≥ 3 hits} ≥ n/10 − 11/2.

  In particular an IRDCS whose moduli all exceed n/5 has ≥ n/20 − 3 two-hit classes.

**Sharpness and limits (CHECKED).**

* LP infeasibility for "all moduli > n/c":
  * c = 4, 5, 6: infeasible for every n = 12..70;
  * c = 6.5: feasible for many n (e.g. 25, 31, 37, 43, 49, 56, …);
  * c = 7: feasible for all n ≥ 43.
* The continuum dual LP has margin ≈ 0.1 at c = 5 (the certificate above is essentially optimal) and ≈ 0.015 at
  c = 6. Its knot values are in `/tmp/p04_proof/contlp.py`. So Theorem B should extend to "some modulus ≤ n/6"
  with a finer certificate (CONJECTURE, routine; not done).
* One-sided version: requiring the exact cover only on the last ⌊n/3⌋ points (the other points covered at most
  once), the LP with moduli > n/5 is still infeasible at n = 40, 60, 80, 100.
* For unrestricted moduli the LP is feasible for all n ≥ 15. It stays feasible after adding the clique cuts
  "all m-classes plus all m'-classes that meet every m-class" (feasible for n = 21..40).
  **So no Farkas certificate for this LP relaxation reaches small moduli.** *[Referee correction
  (P04_PROOF_REFEREE.md §6.5): the original said "no linear or weighting argument", which is overstated. Linear
  certificates for stronger relaxations (lane or Mirsky–Newman-type valid inequalities, larger cliques,
  Chvátal–Gomory cuts) are not excluded, and for any fixed n with no cover the integer hull is empty, so some
  linear certificate exists. Also, the unrestricted LP is feasible already from n = 11 (§6.7).]* The obstruction
  at small moduli, if any, is integral or needs stronger valid inequalities (of Mirsky–Newman type).

## 4. Computational findings (CHECKED)

### 4.1 Two-hit classes in IRDCS: the "≥ 3" law is false

**Independent enumeration** (all IRDCS, C backtracker `/tmp/p04_proof/enum.c`). Total number of IRDCS, and in
brackets the histogram of the number of 2-hit classes:

| n | total | histogram (count of 2-hit classes: number of covers) |
|---|---|---|
| 11 | 2 | 4:2 |
| 12–16 | 0 | — |
| 17 | 4 | 5:4 |
| 18 | 6 | 4:4, 6:2 |
| 19 | 18 | 5:12, 6:6 |
| 20 | 14 | 4:4, 5:4, 6:6 |
| 21 | 26 | 4:12, 5:12, 7:2 |
| 22 | 84 | 4:14, 5:10, 6:38, 7:16, 8:6 |
| 23 | 88 | 4:12, 5:24, 6:28, 7:18, 8:6 |
| 24 | 46 | 3:2, 4:6, 5:16, 6:6, 7:16 |
| 25 | 176 | 3:2, 4:2, 5:36, 6:86, 7:38, 8:12 |
| 26 | 380 | 3:2, 4:14, 5:70, 6:86, 7:120, 8:86, 10:2 |
| 27 | 812 | 4:16, 5:50, 6:192, 7:272, 8:222, 9:60 |
| 28 | 844 | 4:6, 5:86, 6:180, 7:304, 8:138, 9:106, 10:24 |
| 29 | 1770 | 4:20, 5:126, 6:196, 7:638, 8:456, 9:306, 10:20, 11:8 |
| 30 | 2164 | 3:4, 4:22, 5:42, 6:392, 7:780, 8:366, 9:196, 10:362 |

**CP-SAT minima** (optimal) for the number of 2-hit classes:

| n | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 |
|---|---|---|---|---|---|---|---|---|---|
| min 2-hit classes | 4 | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 3 |

**New: covers with exactly two 2-hit classes.** Each certificate below was verified at the definition level (exact
cover, distinct moduli, all hits ≥ 2):

* **n = 53** (found by `endsearch -H 2 -s -t 2 -L 3`): (1,18), (9,22), (6,23), (2,12), (13,15), (7,20), (5,10),
  (3,9), (8,16), (4,14), (11,11), (17,17), (20,21), (16,26), (10,13).
  Its 2-hit classes are {20,41} and {16,42}.
* **n = 55:** (1,20), (11,22), (9,10), (12,15), (2,26), (14,16), (7,9), (3,21), (4,11), (5,13), (13,19), (20,27),
  (6,17), (17,18), (10,28), (8,14).
  Its 2-hit classes are {20,47} and {10,38}.
* **n = 57** (CP-SAT): (4,7), (10,10), (5,11), (12,12), (8,13), (9,17), (15,18), (3,19), (17,20), (14,21), (1,22),
  (6,23), (7,24), (19,25), (2,26), (13,29).
  Its 2-hit classes are {19,44} and {13,42}.
  This cover also satisfies all positional H=3 constraints: every start is ≤ n/3 and every end has 3e ≥ 2n+3.
  Hit counts: two classes with 2, nine with 3, two with 4, two with 5, one with 8.
* **n = 52 and n = 54:** `endsearch -t 2` returns UNSAT, so the minimum there is 3.
* **Orchestrator data** (exhaustive): "≤ 2" is infeasible for 17..51; "≤ 1" is infeasible for 53..64 (their sweep
  is continuing).

**Types of 2-hit classes in minimal covers** (n ≤ 50). The 2-hit classes are a mixture of three kinds, with no fixed
pattern: classes starting in the middle third, classes ending in the middle third, and "crossing" classes
{a, a+m} with a ≤ n/3 < 2n/3 < a+m.

**Under the positional constraints.** Among IRDCS with all starts ≤ n/3 and all ends ≥ (2n+3)/3 (necessary for
H=3), the CP-SAT minimum number of 2-hit classes is:

| n | 53 | 54 | 55 | 56 | 57 | 58 | 59 | 60 | 61 | 62 | 63 | 64 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| min | 3 | 3 | none | none | 2 | 3 | 3 | 2 | 2 | 3 | 3 | 3 |

("none" means no such IRDCS exists.)

**Interpretation.** The minimum number of 2-hit classes is slowly falling (4 → 3 → 2 over n ≈ 30..57). This is
evidence *against* a rigid obstruction worth "3 defects". Under Lemma 1.3(b), an H=3 cover would show up as an
IRDCS with ≤ 1 two-hit class at the next smaller length.

### 4.2 Exact covers with all moduli ≤ n/2 exist, so the finite Mirsky–Newman bound fails

**Definition.** Let L(M) be the largest N such that [1,N] is exactly covered by classes with distinct moduli in
[2,M]. There is no hit requirement, and feasibility is downward closed in N.

**Exact values** (backtracker `/tmp/p04_proof/findfirst.c`):

| M | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L(M) | 1 | 3 | 5 | 7 | 8 | 8 | 13 | 15 | 16 | 18 | 20 | 26 | 26 | 26 | 31 |

For example, L(13) = 26 = 2M, attained by (1,8), (2,12), (3,4), (4,9), (5,11), (6,6), (8,13), (10,10).

**Is [1, 2M+1] coverable with moduli ≤ M?** (CP-SAT with 1 worker; every certificate re-verified.)
* For M ≤ 20: INFEASIBLE.
* For 21 ≤ M ≤ 37: **feasible**. Example for n = 43 (M = 21): (6,7), (7,8), (1,9), (2,10), (3,11), (9,12),
  (4,13), (8,16), (11,18), (16,19), (18,20), (5,21). It has four 2-hit classes.

**Consequence.** The natural strengthening "no exact cover of an interval of length ≥ 2M+1 by distinct moduli ≤ M"
(which would imply P04) is **false**. Any proof must use a_i + 2m_i ≤ n for *every* class, not just n > 2·max m.

### 4.3 Positional constraints alone are not an obstruction

IRDCS with all starts ≤ n/3 and all ends ≥ (2n+3)/3:

* do not exist for n ≤ 52, 55 or 56;
* exist for n = 53, 54 and 57..75.

Example for n = 53: (9,9), (10,10), (2,11), (7,12), (8,13), (11,15), (16,16), (5,17), (15,18), (4,19), (17,20),
(6,23), (1,24), (3,25), (12,26), (14,30).

(For n ≤ 30, every IRDCS has a start above n/3 or an end below (2n+3)/3. That is only a small-n effect.)

### 4.4 Relaxations localised at the ends

* **Two-sided relaxation.** Require the exact cover only on [1,Q] ∪ [n−Q+1,n], with all other points covered at most
  once, all classes ≥ 3 hits and distinct moduli. The least infeasible Q, and the ratio Q/n, are:

  | n | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | least Q | 5 | 6 | 6 | 7 | 7 | 8 | 5 | 5 | 6 | 6 | 6 | 7 | 7 | 8 | 7 | 9 | 9 | 10 | 10 | 11 | 11 | 12 | 12 |
  | Q/n | 0.28 | 0.32 | 0.30 | 0.33 | 0.32 | 0.35 | 0.21 | 0.20 | 0.23 | 0.22 | 0.21 | 0.24 | 0.23 | 0.26 | 0.22 | 0.27 | 0.26 | 0.29 | 0.28 | 0.30 | 0.29 | 0.31 | 0.30 |

  So Q is proportional to n, not bounded: no finite local end-obstruction was found.
* **Restricted moduli (> n/5 or > n/8).** Minimal infeasible exact-point sets are **one-sided**: an interval of
  roughly the last 0.25n–0.30n points. For example, n = 45 with moduli ≥ 10 gives the core {34,…,44}.
  If disjointness outside the window is dropped, the same one-end problem becomes feasible. So the obstruction
  lies in the collisions of the classes' "tails" in the middle.

## 5. What failed, and why

1. **Newman / roots of unity.** The generating-function identity for a cover of [1,n] only regroups Σ_{x≤n} zˣ.
   * At a primitive M-th root ζ (M the largest modulus) it gives

       k_M ζ^c = (ζ − ζ^{n+1})/(1−ζ) − Σ_{i≠M} (ζ^{a_i} − ζ^{e_i+m_i})/(1−ζ^{m_i}).

   * Every term on the right is a boundary term of size ≤ 1/|sin(π m_i/M)|. Summing only yields n = O(M² log M).
   * By §4.2, *any* argument that uses only n ≥ 2M+1 must fail.
   * Evaluations at roots of unity are linear in the class-indicator vector, so they cannot contradict the feasible
     LP. They must be combined with "one class per modulus" in a non-linear way, as in Newman's pole argument.
     That has no finite analogue here, because the poles are cancelled by boundary terms.
2. **Weights, moments, parity-type linear identities.** Over the LP relaxation of §3 these are defeated by LP
   feasibility (n ≥ 15; in fact n ≥ 11). They work exactly in the large-moduli regime (Theorem B), and the
   threshold is about n/6.3 (unverified remark). *[Referee correction (P04_PROOF_REFEREE.md §6.5–6.6): this
   applies only to that relaxation; stronger relaxations are not excluded.]*
3. **"Top of the middle third" rigidity (Theorem A).** It extends only when points near 2n/3 are forced to be
   2nd points of 3-hit classes. Small-modulus classes cover them in general.
4. **Structural "laws" suggested by small n.** Each turned out false for larger n:
   * ≥ 3 two-hit classes (fails at n = 53);
   * a start or end in the middle third (fails at n = 53);
   * coverable length ≤ 2M (fails at M = 21).

   Because of this pattern, any conjectured invariant should be tested to n ≈ 60–80 before a proof is attempted.

## 6. Assessment and most promising lines

* **Existence now looks plausible.** Every rigid-looking obstruction seen at small n has dissolved around n ≈ 43–57.
  The best proven necessary conditions are soft: Theorem B and Corollary B2.

  The minimum number of 2-hit classes has dropped to 2 at n = 53, 55, 57, 60 and 61. The next milestone would be an
  IRDCS with ≤ 1 two-hit class, which is what an H=3 cover of length n+1 restricts to. The orchestrator's "≤ 1" sweep
  is the decisive experiment. If a cover exists, it should be sought at n ≈ 100–200.

* **Construction guidance** (from Theorem B / Corollary B2 and the near-misses):
  * Use a small-modulus "backbone" that carries ≥ n/10 points. In the n = 57 example it is (4,7), (10,10), (5,11),
    (12,12), (8,13).
  * By Lemma 1.2 the backbone is mostly pairwise Z-disjoint, and it leaves a periodic defect set V.
  * V is then tiled by 3- and 4-hit classes with moduli in (n/4, n/2). These must respect the positional
    constraints and the LP balance w(·) of §3.
  * A seeded CP-SAT search, fixing a Z-disjoint backbone with heft ≈ 0.3–0.5 at n ≈ 100–150 and completing it,
    is the natural next experiment. (The earlier 3000-core test at n = 200 fixed backbones with moduli 4..24 only,
    and was instantly infeasible; backbones should instead be sampled from the near-miss covers above.)

* **If the answer is negative**, a proof has to combine two regimes:
  1. A Newman/Znám-type *integral* argument for the Z-disjoint small-modulus part, showing that its defect set V
     is irregular. Mirsky–Newman makes V nonempty; one needs quantitative irregularity on the scale n.
  2. An LP/Farkas argument, in the spirit of Theorem B, showing that large-modulus 3/4-hit classes cannot tile such
     a V exactly. The one-sided infeasibility in §3/§4.4 suggests this second step exists.

  The truncation reduction (Lemma 1.3(b)) makes the target "no IRDCS with ≤ 1 two-hit class". The data (§4.1)
  says this may be false, so this route should wait for the "≤ 1" sweep.

## 7. Files

* `src/p04/proof_checks.py`. Functions:
  * `min_short_classes`, `exact_cover_maxmod` (§4.2), `two_sided` (§4.4), `h3_minmod`;
  * `window_relax` / `shrink_core` (cores), `lp_feasible`, `lp_phase1_dual`, `lp_with_pair_cliques`;
  * `left_end_pure`, `mt_cover` / `mt_min_short` (§4.3);
  * `vertex_check_B` / `check_theorem_B` (Theorem B).

  CLI: `python3 src/p04/proof_checks.py thmB 400 150` re-runs the exact Theorem B checks.
* `/tmp/p04_proof/`: C enumerators `enum.c` and `findfirst.c`; the continuum LP scripts `contlp.py`,
  `contmargin.py` and `pwl_dual.py`; raw outputs (`*.txt`).
