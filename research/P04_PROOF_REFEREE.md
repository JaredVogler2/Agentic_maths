# Referee report on `P04_PROOF_ATTEMPT.md`

**Date:** 2026-09-23. **Role:** adversarial referee. I tried to break every claim marked PROVED and re-ran the cheap
CHECKED claims.
**Code:** `src/p04/referee_checks.py` is the self-contained checker (exact integer and `Fraction` arithmetic, pure
Python, no code shared with `proof_checks.py`). Scratch scripts and raw outputs are in `/tmp/p04_ref/`.
**Labels:** **VERIFIED** means I re-derived the argument independently and found no gap, with computational
confirmation where one was possible. **GAP** means the argument is incomplete. **FALSE** means there is a
counterexample. **NOT RE-RUN** means I did not repeat the computation.

## Verdict summary

| Claim | Verdict |
|---|---|
| (0.1) and Lemma 1.1 (positions: 3a ≤ n, 3e ≥ 2n+3, and consequences) | VERIFIED. One sub-bullet ("m ≤ n/c ⇒ k ≥ c") is false for non-integer c; it is only used with c = 5, so it is harmless (§1). |
| Lemma 1.2 (lcm ≤ n ⇒ disjoint in Z; finer version) | VERIFIED. The finer version needs the hypothesis a ≡ a' (mod g), which the text leaves implicit. |
| Lemma 1.3 (restriction) and Corollaries (a), (b), (c) | VERIFIED, including the exception case {1,(n+1)/2,n} and the range j ≤ q. |
| Lemma 1.4 (maximal extension, via Mirsky–Newman) | VERIFIED. |
| Lemma 1.5 (lanes for moduli 2 and 3; so q ≥ 4 in a minimal counterexample) | VERIFIED. |
| Lemma 1.6 (reflection) | VERIFIED. |
| **Theorem A** (not all classes can have exactly 3 elements) | **VERIFIED.** Hand proof re-derived. Independent complete searches find none for n ≤ 150. |
| **Theorem B** (every H=3 cover uses a modulus ≤ n/5) | **VERIFIED.** Lemma B1 re-proved case by case and by exact vertex enumeration. The Farkas logic is correct and sums a per-modulus bound. The tail n ≥ 56 is analytic, 10 ≤ n ≤ 400 is exact, and n ≤ 9 is by hand and by brute force. |
| Corollaries B2, B3 | VERIFIED. B3 was also tested on every IRDCS with n ≤ 27 (1,656 covers), on all quoted certificates, and by targeted refutation searches (§3.6). |
| CHECKED data (§4 and the "Sharpness" paragraph of §3) | Everything I re-ran reproduces. The LP infeasibility claims for thresholds n/5 and n/6 are now backed by **exact** rational Farkas certificates (§5). |

**No FALSE claim and no substantive GAP was found in anything marked PROVED.** The issues are minor: wording, one
over-general sub-bullet, and one heuristic sentence stated as if it were a theorem (§6).

---

## 1. Structural lemmas (§0–§1 of the attempt)

**(0.1).** A class is S = {a, a+m, …, e} with a ≤ m (so it is the *full* residue class in [1,n]) and e+m > n.
From n−1 = (e−a) + (a−1) + (n−e) = (k−1)m + s + t with 0 ≤ s,t ≤ m−1 we get (k−1)m ≤ n−1 ≤ (k+1)m − 2.
VERIFIED.

**Lemma 1.1.** VERIFIED.
* 3a ≤ a+2m ≤ n.
* e = a+(k−1)m ≥ 2m+1 and m ≥ n−e+1, so e ≥ 2(n−e+1)+1, i.e. 3e ≥ 2n+3.
* The consequences follow:
  * starts lie in [1,⌊n/3⌋] and ends in [n+1−⌊n/3⌋, n];
  * r ≤ ⌊n/3⌋;
  * x ≤ q ⇒ x is a start, since x−m ≤ 0;
  * the bound (n+1)/(k+1) ≤ m ≤ (n−1)/(k−1).

*Minor defect.* The last bullet, "if m ≤ n/c then k ≥ c", only follows for **integer** c. (0.1) gives
k+1 ≥ (n+1)/m > c, i.e. k > c−1.

*Counterexample for c = 4.5:* n = 45 and the class (10,10) = {10,20,30,40} has m = n/4.5 but k = 4.

The attempt only uses c = 5 (Theorem B ⇒ a class with k ≥ 5), where the statement is correct. Fixable by writing
"k > c−1".

**Lemma 1.2.** VERIFIED.
* If a ≡ a' (mod g), the common elements form one class mod L = lcm. Its least positive element c ≤ L lies in
  both S(a,m) and S(a',m'), because both are full classes of [1,n]. So c > n, hence L > n.
* Finer version: j₀ ∈ [0, m'/g − 1] is the least index of a common point. A common point in [1,n] exists iff
  j₀ ≤ k−1, so disjointness gives k ≤ j₀ ≤ m'/g − 1.
* *Wording:* "in particular k < m'/g" holds **only when a ≡ a' (mod g)**. Otherwise there is no j₀ and no
  constraint. The text places it under that hypothesis only implicitly.

**Lemma 1.3 (restriction).** VERIFIED.
* S ∩ [u,v] = {x ∈ [u,v] : x ≡ a (mod m)} is the full residue class of [u,v]. After translation its
  normalized start is its first element, and that is ≤ u−1+m. So traces are full classes with the same moduli.
* Covering and disjointness are inherited. Empty traces are dropped, and distinct moduli stay distinct.

**Corollaries (task item 3).**
* **(a)** VERIFIED. This is a tautology.
* **(b) One-sided, j ≤ q.** VERIFIED.
  * Two points of one class differ by at least its modulus, which is ≥ q. The j points of (n−j, n] differ
    pairwise by ≤ j−1 < q, so they lie in j distinct classes.
  * Restricting to [1, n−j] removes exactly one point from each of those classes. Every other class is unchanged.
  * Each affected class keeps ≥ 2 points. It becomes 2-hit iff it had exactly 3 points.
  * So the result is an IRDCS of length n−j with ≤ j two-hit classes, and no class disappears. Moduli are unchanged.
  * The hypothesis j ≤ q is needed. For j = q+1 the points n−q and n can share the modulus-q class, which then
    loses 2 points.
* **(b) Two-sided, [2, n−1].** VERIFIED.
  * If 1 and n lie in different classes, each of those loses one point, so there are ≤ 2 two-hit classes.
  * If they lie in the same class, it has modulus m with m | n−1, so the class is {1, 1+m, …, n}. It loses 2 points.
  * It keeps only 1 point iff k = 3, i.e. the class is {1,(n+1)/2,n}. That is exactly the stated exception.
  * If k ≥ 4, it keeps ≥ 2 points, and the bound improves to ≤ 1 two-hit class.
* **(c)** VERIFIED. If the class of 1 has ≥ 4 points, restricting to [2,n] changes only that class and it keeps
  ≥ 3 points. That gives an H=3 cover of length n−1. The case of n is symmetric.

**Lemma 1.4.** VERIFIED.
* h is periodic, with period the lcm of the moduli.
* h ≡ 1 on Z would be an exact covering system of Z with distinct moduli ≥ 2. The Mirsky–Newman
  (Davenport–Rado) theorem excludes this.
* So every period contains a point with h ≠ 1, and the maximal interval [u,v] ⊇ [1,n] with h = 1 is finite.
* On [u,v] the congruences are full classes, they partition [u,v], and hit counts can only grow.

**Lemma 1.5.** VERIFIED.
* *p = 3.* If 3 ∤ m, the three points b, b+m, b+2m (which exist because k ≥ 3) hit all residues mod 3. The
  modulus-3 class covers every point of [1,n] in its residue, so a double cover follows.
* *p = 2.* Two consecutive points of an odd-modulus class have opposite parity.
* *Lane map.* Lane ρ = {ρ, ρ+p, …} is mapped by y = (x−ρ)/p + 1. The condition x ≡ b (mod m) becomes
  y ≡ (b−ρ)/p + 1 (mod m/p), which is a full class with modulus m/p ≥ 2 (since m ≠ p). Hit counts are unchanged.
* The lane length is ⌊(n−ρ)/p⌋+1 = ⌈(n−ρ+1)/p⌉ < n.
* *Cosmetic:* the lane residue is called r, which clashes with r = number of classes.
* The consequence "a minimal counterexample has q ≥ 4" is VERIFIED.

**Lemma 1.6.** VERIFIED (trivial).

## 2. Theorem A (task item 1)

**Re-derivation.** VERIFIED.
* If every class has k = 3, then n = Σk = 3r. So **only n ≡ 0 (mod 3) can occur**, and the question "does 2T
  force {T,2T,3T} for other residues" does not arise. For n ≡ 1, 2 (mod 3) the hypothesis is impossible by
  counting.
* With n = 3T, Lemma 1.1 puts the r = T distinct starts in [1,T] and the ends in [2T+1,3T]. So [T+1,2T]
  consists of middle points.
* *Step 1.* 2T = a+m with a ≤ T and a+2m ≤ 3T. Then m ≤ T and a ≥ T, so (a,m) = (T,T).
* *Step 2* (T ≥ 2). 2T−1 = a+m with m ≤ T+1, so a ∈ {T−2, T−1, T}.
  * a = T is taken, because T's successor is 2T.
  * a = T−1 gives m = T, which is a repeated modulus.
  * a = T−2 gives the class {T−2, 2T−1, 3T}, which collides at 3T. (For T = 2 this would need a = 0, which is
    not allowed anyway.)
* *T = 1* would need m = 1.

No gap.

**Computation.** Scripts: `/tmp/p04_ref/exact_search.py`, `leftmost.py`, `thmA_steps.py`; also
`referee_checks.py thmA`.

| Check | Result |
|---|---|
| Complete MRV exact-cover search over all classes with exactly 3 hits and distinct moduli, **every** n = 1..150 (all residues mod 3) | 0 covers |
| Complete leftmost-point search (no MRV; a different search order), n = 1..60 | 0 covers (up to 53,532 nodes at n = 60) |
| Both proof steps, literally, for T = 2..100 | At the root, 2T has exactly one 3-hit option, namely (T,T). After fixing it, 2T−1 has no option. |

For n ≢ 0 (mod 3) the MRV search dies at the root, because some point lies in no exactly-3-hit class. That is
consistent with the counting argument.

The leftmost searcher was validated on H=2. It reproduces the IRDCS counts 2, 4, 6, 18, 14, 26, 84 for
n = 11, 17..22.

## 3. Theorem B (task item 2)

### 3.1 Lemma B1 (continuous class bound)

**Re-derived by hand. VERIFIED.**

*Setting.* k ∈ {3,4,5}, because α+2μ ≤ 1 < α+5μ. The bounds used are w ≤ 1, w(ξ) ≤ 5ξ, w(ξ) ≤ 5(1−ξ) and
w(ξ) ≤ 5|ξ−½|.

*Case k = 3.* The middle point is ½ + (α−β)/2.
* This gives F ≤ 1 + (5/2)(α+β) = 7/2 − 5μ.
* For μ ≥ 2/5 we have α, β ≤ 1/5, which gives 15/2 − 15μ.
* 7/2 − 5μ ≤ 5 − 10μ iff μ ≤ 3/10. So F ≤ Ū on every piece.

*Case k = 4* (μ ≤ 1/3). There are three sub-cases by the position of ½ relative to p₁ and p₂, and they are
exhaustive. The bounds are 5 − 10μ and 9/2 − 10μ. On [3/10, 1/3] we have 5 − 10μ ≤ 7/2 − 5μ.

*Case k = 5* (μ ≤ 1/4).
* p₁ = ¼ + σ/4 + t lies in [¼, 2/5), because t ≤ σ/2 and σ < 1/5.
* This gives F ≤ 9/4 + 15σ/4 = 6 − 15μ ≤ 5 − 10μ, since μ ≥ 1/5.

*Also checked:* the integrals ∫w = 3/5 and ∫Ū = 1/2 (exact), continuity at 3/10 and 2/5 (values 2 and 3/2),
and that Ū is decreasing and ≥ 0.

**Exact vertex check** (own implementation, `thmB_cont.py`).
* Lines: α + jμ = b for j = 0..7 and b ∈ {0, 1/5, 3/10, 1/2, 7/10, 4/5, 1}; the Ū breakpoints; and the four
  domain edges.
* There are **30** vertices in the closed domain 1/5 ≤ μ ≤ 1/2, 0 ≤ α ≤ 1−2μ. The minimum of Ū − F is 0.
* *Cosmetic correction:* the gap 0 is attained at **14** vertices, not only at (0, 1/5). For example it is also
  attained at (1/5, 1/5), (1/10, 3/10), (1/5, 2/5) and (0, 1/2). So Ū is tight.
* **Random stress test** (no arrangement assumption): 200,000 random rational points with denominators up to 10⁶.
  No violation.

**Uniformity in n (the "n ≥ 401" question).** Lemma B1 is a statement about all real (α, μ) in the domain. It
applies to W(a,m) = F(a/n, m/n) for **every** n, because a ≤ m and a+2m ≤ n give 0 < α ≤ 1−2μ. Nothing in it
depends on n ≤ 400. The finite class-by-class check is only a sanity check.

### 3.2 Discrete class bound and the inequality A(n) > B(n)

Independent exact check, `thmB_ref.py` and `referee_checks.py thmB`. Everything is scaled by 10n, which makes
all quantities integers:
* 10n·w(x/n) = min(10n, 50x, 50(n−x), 25|2x−n|);
* 10n·Ū(m/n) is one of 50n−100m, 35n−50m, 75n−150m.

| n | Result |
|---|---|
| 1..400: every admissible class (1 ≤ a ≤ m, a+2m ≤ n) with m > n/5 | 1,354,569 classes. **No violation of W(a,m) ≤ Ū(m/n).** |
| 1..400: A(n) > B(n) | Holds for every n with an admissible modulus > n/5, **except n = 9** (A−B = −1/9). |
| 10 ≤ n ≤ 400 | Minimum of A−B is 1/2, at n = 14. |
| 10, 56, 100, 400 | A−B = 2.5, 6.5, 11.5, 41.5, exactly as claimed. |
| 5, 6, 7, 8 | A−B = 3/2, 3/2, 13/14, 3/8 (all > 0). |
| n ≤ 4 | No admissible class exists. |

The bound is per class tight. For example Σ_m max_a W(a,m) = B(n) at n = 400.

At n = 9 even the best per-modulus weights give Σ_m max_a W(a,m) = A(9) exactly. So the certificate cannot
handle n = 9, as the attempt says.

### 3.3 Logic of the Farkas step

This addresses the question "per modulus, max over residues, summed over moduli?". **The logic is correct.**

1. B(n) = Σ_{m = ⌊n/5⌋+1}^{⌊(n−1)/2⌋} Ū(m/n) contains **one term per modulus**. By Lemma B1, Ū(m/n) is an upper
   bound for max_a W(a,m).
2. In an integral cover each modulus occurs at most once. In a fractional cover Σ_a y_(a,m) ≤ 1. Either way,
   Σ_S y_S W(S) ≤ Σ_m Ū(m/n)·Σ_a y_(a,m) ≤ B(n). The last step uses Ū ≥ 0 to add the unused moduli.
3. Every x lies in exactly one chosen class (or has total weight 1 fractionally), so Σ_S y_S W(S) = A(n).
4. Every H=3 class has m ≤ (n−1)/2, so "all moduli > n/5" means all classes lie in the summed range.
5. Hence A(n) > B(n) contradicts "all moduli > n/5". Some class has m ≤ n/5, and by (0.1) it has k ≥ 5.

### 3.4 Tail n ≥ 56 (analytic, uniform)

**VERIFIED.**
* w is 5-Lipschitz. On each cell [(x−1)/n, x/n] we have |w(x/n) − n∫w| ≤ 5/(2n), so |A(n) − 3n/5| ≤ 5/2.
* Ū is decreasing and ≥ 0, so Ū(m/n) ≤ n∫_{(m−1)/n}^{m/n} Ū for m ≥ m₀+1. The first term is ≤ Ū(1/5) = 3.
  So B(n) ≤ 3 + n/2.
* Hence A − B ≥ n/10 − 11/2 > 0 for n ≥ 56.
* Both intermediate inequalities were also confirmed exactly for every 10 ≤ n ≤ 3000.

So the exact finite check is needed only for 10 ≤ n ≤ 55, and it was done independently for all 10 ≤ n ≤ 400.

### 3.5 Base case n ≤ 9

**VERIFIED.**

*Hand argument for n = 9.*
* 2 is a start, because every modulus is ≥ 2. Its class needs 2+2m ≤ 9, so it is (2,2) or (2,3).
* (2,2): by the lane lemma the odd lane {1,3,5,7,9} needs an H=3 cover of length 5 with moduli m/2 ≥ 2. That
  would be {1,3,5} alone, which is impossible.
* (2,3) = {2,5,8}: the class of 1 is (1,2) or (1,4) (it cannot use 3, and 1+2m ≤ 9). Both contain 5.

*Computational confirmation.*
* A complete leftmost search (`referee_checks.py h3`) finds **no H=3 cover for any n ≤ 30**.
* An exact rational Farkas certificate shows that even the LP with all moduli is infeasible at n = 9 (§5).

### 3.6 Testing the conclusion computationally

* **H=3 covers with all moduli > n/5** (`endsearch -H 3 -m ⌊n/5⌋+1`, built to `/tmp/p04_ref/es2`):
  * UNSAT for **every n = 10..108 and n = 110**;
  * n = 109, 111 and 112 exceeded the 120 s cap (search growth is about 1.5× per n).
  * This is consistent with Theorem B but weak, since no H=3 cover of any kind is known for these n.
* **Refutation searches for Corollary B3.** B3 says an IRDCS whose moduli all exceed n/5 has
  ≥ ⌈(A−B)/2⌉ two-hit classes. I searched (`es2 -H 2 -m ⌊n/5⌋+1 -t T -L 3`) for such IRDCS with only
  T = ⌈(A−B)/2⌉ − 1 two-hit classes. Any hit would refute B3.
  * **UNSAT** at n = 40 (T = 2) and at n = 50 (T = 3).
  * Timed out at 100 s, with no counterexample, at n = 57, 60, 70, 80, 90 and 100 (T = 2, 3, 4, 4, 5, 5).
  * Tightness at n = 40 (moduli ≥ 9): the true minimum is **7** two-hit classes. UNSAT for T ≤ 6; SAT at
    T = 7. B3 only guarantees 3, so it is valid but weak at small n.
* **Does the statement fail at a larger threshold?** The integral statement cannot be tested, because no H=3
  covers are known. For the LP relaxation, which is what the method actually proves:
  * infeasibility holds at n/5 and n/6 (exact certificates, §5);
  * it fails at n/6.5 for n = 25, 31, 32, 37, 38, 43, 44, 45, 49, 50, 51, 56, 57, 58, 62, 63, 64, 69, 70
    (and at n = 12, where n/6.5 < 2 excludes nothing);
  * it fails at n/7 for every 43 ≤ n ≤ 70.

  So an argument of the Theorem B type cannot go beyond roughly n/6.5. That matches the attempt's claim.

### 3.7 Corollaries B2 and B3

**VERIFIED.**
* **B2.** It splits A = Σ_S W(S) into the classes with m > n/5 (at most B) and the rest (W ≤ |S| since w ≤ 1).
  * The θ-versions are valid for θ ≥ 1/5, the range where Ū is proved.
  * The exact coefficients are 3/5 − ∫_θ^{1/2} Ū = 19/80 ≈ 0.2375 for θ = 1/4 and 149/360 ≈ 0.414 for θ = 1/3.
    These match "≈ 0.24n" and "≈ 0.41n".
* **B3.**
  * A 2-hit class has (k+1)m ≥ n+1, so m ≥ (n+1)/3 > n/5, and W ≤ 2.
  * The ≥3-hit classes with m > n/5 use distinct moduli in the summed range.
  * So n/20 − 3 follows from n/20 − 11/4.
* **Tested exhaustively.** For every IRDCS with 11 ≤ n ≤ 27 (1,656 covers): Σ_S W(S) = A(n) exactly, the per-class
  bound holds, and the aggregate B3 inequality holds. It also holds on every certificate in §4 of the attempt.

## 4. Restriction corollary (task item 3)

See §1. The corollary is VERIFIED:
* the traces are full residue classes;
* the hit counts are as stated;
* j ≤ q is the right range;
* the exception is exactly the class {1,(n+1)/2,n};
* the minimality statement (c) is correct.

## 5. CHECKED claims re-run (task item 4)

| Claim | Re-check | Result |
|---|---|---|
| Table 4.1: all IRDCS, histogram of 2-hit classes | Own enumerator, n ≤ 27 | **Identical** for every n = 11..27, including the zeros for n = 12..16. n = 28..30 NOT RE-RUN. |
| n = 53, 55, 57 IRDCS with exactly two 2-hit classes | `verifiers/p04_verify.py --min-hits 2` plus own verifier | ACCEPT. The 2-hit classes are exactly as listed. n = 57 satisfies the positional constraints and has hit histogram {2:2, 3:9, 4:2, 5:2, 8:1}, as claimed. |
| n = 53 positional IRDCS (§4.3) | Both verifiers | ACCEPT. Positional constraints hold. It has 3 two-hit classes, consistent with "min = 3 at n = 53". |
| Exact covers of [1, 2M+1] with moduli ≤ M for M = 21..37 | All 17 certificates in `/tmp/p04_proof/qprime.txt` | All valid: n = 2M+1, max modulus ≤ M, and 3–8 two-hit classes each. The quoted n = 43 certificate is accepted by `p04_verify.py --min-hits 2` and has four 2-hit classes. |
| L(M) table, M = 2..16 | Own leftmost search | **Identical** (1, 3, 5, 7, 8, 8, 13, 15, 16, 18, 20, 26, 26, 26, 31). The L(13) = 26 certificate was verified. |
| "[1, 2M+1] infeasible for M ≤ 20" | L(17..20) = 31, 32, 37, 39 | All ≤ 2M. Confirmed independently of CP-SAT. |
| LP infeasible for moduli > n/c, c = 4, 5, 6, n = 12..70 | Own LP plus a **rationalized Farkas certificate checked exactly** (`lp_ref.py`) | Exact certificates for c = 5 (n = 9..70) and c = 6 (n = 12..70). c = 4 follows from c = 5. Now rigorous, not merely floating point. |
| c = 6.5 feasible for 25, 31, 37, 43, 49, 56; c = 7 feasible for all n ≥ 43 | Own primal LP (GLOP), residual ≤ 1e-14 | Confirmed, with the full lists in §3.6. The certificate routine correctly fails to certify at c = 7. |
| Unrestricted LP feasible for all n ≥ 15 | Own primal LP, n = 10..30 | True, but not sharp: it is feasible for every 11 ≤ n ≤ 30. It is infeasible at n = 10, and at n = 9 (exact certificate). |
| No positional IRDCS for n ≤ 30 (§4.3) | Own enumeration | Confirmed for n ≤ 26. |

**NOT RE-RUN** (CP-SAT or long runs, not needed for any PROVED claim):
* the CP-SAT minima for n = 31..39;
* `endsearch -t 2` UNSAT at n = 52 and 54;
* the positional minima table for n = 53..64;
* the positional existence claims for n = 54 and 57..75, apart from the certificates checked above;
* §4.4 (two-sided Q, cores);
* the pair-clique and one-sided LPs;
* the continuum dual-LP margins;
* the orchestrator's sweep data.

## 6. Minor issues and overstatements (none affects a PROVED result)

1. **Lemma 1.1, last bullet.** "m ≤ n/c ⇒ k ≥ c" is false for non-integer c (n = 45, class (10,10), c = 4.5).
   Replace it with "k > c−1".
2. **Lemma 1.2, finer version.** State the hypothesis a ≡ a' (mod g) explicitly.
3. **Lemma 1.5.** The letter r is used both for the lane residue and for the number of classes.
4. **Vertex check comment.** The zero gap is attained at 14 vertices, not only at (0, 1/5).
5. **"So no linear or weighting argument can reach small moduli"** (§3) and "defeated by LP feasibility" (§5.2)
   are **overstated**.
   * What is shown: *this* LP relaxation has no Farkas certificate for n ≥ 15 (in fact n ≥ 11). The relaxation
     consists of exact point rows, one class per modulus, and pair cliques.
   * Linear certificates for **stronger** relaxations are not excluded. Examples: lane or Mirsky–Newman-type valid
     inequalities, larger cliques, Chvátal–Gomory cuts.
   * For any fixed n with no H=3 cover the integer hull is empty, so some linear certificate does exist.
   * Suggested rephrasing: "no certificate for this LP relaxation exists".
6. **"The certificate above is essentially optimal (continuum margin ≈ 0.1)"** and **"threshold about n/6.3"** are
   unverified remarks based on scripts in `/tmp/p04_proof/`. They are not PROVED, and they are consistent with the
   n/6.5 LP feasibility found above.
7. **Unrestricted LP.** "feasible for all n ≥ 15" is true but not sharp (feasible from n = 11).

## 7. Reproduction

```
python3 src/p04/referee_checks.py all          # thmB(400), lemmaB1(3000), thmA(150), h3(30), irdcs(10..22), certs
python3 src/p04/referee_checks.py irdcs 10 27  # table 4.1 plus B3 plus positional (about 2 min)
python3 /tmp/p04_ref/lp_ref.py infeas 12 70 6  # exact Farkas certificates, moduli > n/6
python3 /tmp/p04_ref/lp_ref.py feas 12 70 13/2 # LP feasibility, moduli > n/6.5
python3 /tmp/p04_ref/lm.py 2 20                # L(M)
python3 /tmp/p04_ref/qprime_verify.py          # M = 21..37 certificates
gcc -O3 -march=native -DW=2 -o /tmp/p04_ref/es2 src/p04/endsearch.c
for n in $(seq 10 110); do /tmp/p04_ref/es2 -H 3 -m $((n/5+1)) $n; done
```

Raw outputs are in `/tmp/p04_ref/`:
* `es_m5.txt`
* `b3_es.txt`
* `lp_infeas.txt`, `lp_feas.txt`
* `lm_out.txt`
* `thmA_out.txt`
