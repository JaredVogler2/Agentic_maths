# P04 proof attempt 2: non-existence line (second attempt)

**Date:** 2026-09-23. **Builds on:** `P04_PROOF_ATTEMPT.md` (cited as [A1]) and `P04_PROOF_REFEREE.md` ([REF]).
**Code:** `src/p04/proof2_checks.py`. Scratch files (enumerators, LP scripts, raw outputs) are in `/tmp/p04_proof2/`.
**Labels:** **PROVED** means a complete proof is written here. A proof may use an exact rational computation, and
then it says so. **CHECKED** means computational, with the exact range stated. **CONJECTURE** means heuristic.

## Summary

* **P04 is not resolved.** No H=3 cover was found and no non-existence proof was found.
* **PROVED (Theorem B6, exact computer-assisted certificate).** Every H=3 cover of [1,n] has a class with modulus
  ≤ n/6, so it has a class with **at least 6 hits**. This improves Theorem B of [A1], which gave ≤ n/5 and ≥ 5 hits.
  Quantitative form: for n ≥ 54, the classes with modulus ≤ n/6 contain > 0 points; for n ≥ 686 they contain
  ≥ 0.01389·n − 9.53 points.
* **PROVED (Theorem C: target (1) in the large-moduli regime).** Let an IRDCS of length n have t two-hit classes,
  and let P be the number of points in its classes with modulus ≤ n/6. Then 2t + P ≥ A(n) − B(n).
  * For **n ≥ 192**, every IRDCS with **at most one** 2-hit class has a modulus ≤ n/6.
  * So "≥ 2 two-hit classes" holds for every IRDCS of length n ≥ 192 whose moduli all exceed n/6.
  * If all moduli exceed n/6, then t ≥ 0.0069·n − 4.8, so t → ∞.
* **CHECKED: the weighting/LP method stops here.**
  * The LP relaxation using only classes with ≤ 6 hits is **feasible** for n = 43, 50, 60, …, 150. With ≤ 5 hits
    it is infeasible. *[Referee: the ≤ 5 part is in fact PROVED for every n; see Referee notes R5.]* So "≥ 6 hits"
    is exactly the reach of LP duality over this relaxation.
  * The continuum dual LP has positive margin at θ = 1/6 (0.0148) and θ = 1/6.25 (0.0020). The margin is 0
    (numerically) at θ = 8/51 ≈ 1/6.375.
  * At n = 120, a fractional H=3 cover with all moduli ≥ 18 (> n/6.67) exists in which **every class has weight
    ≤ 0.057**.
  * So per-modulus weightings cannot prove "some class has ≥ 7 hits". Clique-type cuts on ≤ 17 classes cannot
    help in the band (n/6.7, n/2) either, because the fractional solution is spread thin.
    Chvátal–Gomory/odd-set cuts were not tested.
* **CHECKED (target (1) data).**
  * Complete enumeration of IRDCS with ≤ 2 two-hit classes:
    * n = 53: 1 cover up to reflection;
    * n = 54: none;
    * n = 55: 1;
    * n = 56: none;
    * n = 57: 3;
    * n = 58: 1.
  * Complete enumeration of all IRDCS for n ≤ 36 (new totals for n = 31..36), with the distribution of the number
    t of 2-hit classes.
  * The fractional (LP) minimum of t is 0 whenever the H=3 LP is feasible, which holds for all tested n ≥ 11
    ([A1], [REF], and §1.3 for n = 40..80). With all moduli > n/6 it is only 0.40–1.83 for n = 40..80.
    So **the observed t_min ≥ 2 (n ≤ 68) is a purely integral phenomenon**: no Farkas certificate over *this*
    LP relaxation (exact point rows, at most one class per modulus) explains it. *[Referee: scope narrowed. Linear
    certificates over stronger relaxations, with lane, Mirsky–Newman or Chvátal–Gomory cuts, are not excluded.
    See Referee notes R7.]*
* **Killed conjectures (CHECKED counterexamples):**
  * "every IRDCS has a 2-hit class of crossing type (start ≤ n/3, end ≥ (2n+3)/3)" fails at n = 20, 23, 29, 32,
    34, 35 and 44;
  * "t_min(n) = 2 for odd n and 3 for even n" (true for 53..57) fails at n = 58 (§1.1);
  * "fixing the minimum-modulus class makes the LP infeasible" fails at n = 60 for q = 4, 6, 8 and 9.
* **CHECKED (two-ended obstruction, target (3)).**
  * The two-sided relaxation of [A1] §4.4 requires exact cover only on [1,Q] ∪ [n−Q+1,n]. Its least infeasible
    Q stays at about **0.26n–0.31n** for n = 50, 60, 70 (and n ≤ 40 in [A1]). At n = 80, Q = 0.35n is already
    infeasible.
  * **CONJECTURE (would settle P04 negatively):** for every n ≥ 18, the two-sided relaxation with
    Q = ⌈0.35n⌉ is infeasible.
* **Assessment.** A proof of target (1) for all n is out of reach with present tools. Every obstruction found so
  far is either linear (and then capped at the n/6.3 threshold) or integral and finite. §1.4 discusses whether
  t ≤ 1 covers should be expected at n ≈ 70–120.

---

## 0. Notation

Classes, S(a,m), k, e, (0.1), H-covers and IRDCS are as in [A1] §0. Write t for the number of 2-hit classes of an
IRDCS. Two facts from [A1] §1 are used repeatedly:

* In an H=3 cover every class has 1 ≤ a ≤ m and a + 2m ≤ n.
* A class with modulus m has k hits with (k+1)m ≥ n+1. So m ≤ n/c implies k > c−1, and k ≥ 6 when c = 6.

---

## 1. Target (1): "every IRDCS has at least two 2-hit classes"

Recall the refereed reduction: an H=3 cover of length n restricts to an IRDCS of length n−1 with t ≤ 1
([A1] Lemma 1.3(b), verified in [REF]). The target statement is known for n ≤ 68 (orchestrator sweep,
`results/P04/sweeps/live/min_two_hit_t1_55_100.txt`, together with the ≤ 2 sweep).

### 1.1 Complete enumeration of IRDCS with t ≤ 2 (CHECKED)

**Method.** `/tmp/p04_proof2/enum_all.c` is `src/p04/endsearch.c` with one change: in count mode (`-c`) it prints
every cover. It was run as `enum_all -H 2 -c -t 2 -L 3 n`, with no symmetry breaking, so every cover and its
reflection are listed. Every listed cover was accepted by **both** `verifiers/p04_verify.py --min-hits 2` and
`verifiers/p04_verify` (C). All were rejected with `--min-hits 3`, as expected.

| n | covers with t ≤ 2 | up to reflection | nodes | seconds |
|---|---|---|---|---|
| 53 | 2 | 1 | 4.9e7 | 65 |
| 54 | 0 | 0 | 7.6e7 | 100 |
| 55 | 2 | 1 | 1.1e8 | 154 |
| 56 | 0 | 0 | 1.7e8 | 236 |
| 57 | 6 | 3 | 2.8e8 | 387 |
| 58 | 2 | 1 | 4.5e8 | 618 |

The covers, one per reflection pair, as (a,m;k), with the 2-hit classes in bold:

* **n = 53:** (6,9;6) (9,10;5) (10,11;4) (4,12;5) (5,13;4) (8,14;4) (11,15;3) (14,16;3) (3,17;3) (17,18;3)
  (7,20;3) **(13,21;2)** (1,22;3) (2,23;3) **(12,26;2)**.
  This is the reflection of the n = 53 certificate in [A1] §4.1, which is therefore the unique one.
* **n = 55:** (4,9;6) (7,10;5) (8,11;5) (12,13;4) (6,14;4) (14,15;3) (10,16;3) (16,17;3) (3,18;3) (5,19;3)
  (15,20;3) (11,21;3) (1,22;3) (2,26;3) **(9,27;2)** **(18,28;2)**.
* **n = 57, cover (i):** (4,7;8) (10,10;5) (5,11;5) (12,12;4) (8,13;4) (9,17;3) (15,18;3) (3,19;3) (17,20;3)
  (14,21;3) (1,22;3) (6,23;3) (7,24;3) **(19,25;2)** (2,26;3) **(13,29;2)**. This is the [A1] certificate.
* **n = 57, cover (ii):** (6,9;6) (10,10;5) (5,11;5) (11,12;4) (13,13;4) (4,14;4) (14,15;3) (2,17;4) (7,18;3)
  (3,19;3) (17,20;3) (12,22;3) (8,23;3) **(21,24;2)** (1,27;3) **(9,39;2)**.
* **n = 57, cover (iii):** (4,8;7) (6,9;6) (9,10;5) (2,12;5) (8,13;4) (3,14;4) (10,15;4) (16,16;3) (5,18;3)
  (18,19;3) (1,21;3) (13,22;3) (7,23;3) **(27,27;2)** **(11,35;2)**.
* **n = 58:** (9,9;6) (10,10;5) (5,12;5) (8,13;4) (7,15;4) (12,16;3) (15,17;3) (6,18;3) (19,19;3) (3,20;3)
  (14,21;3) (11,22;3) (2,23;3) (1,25;3) **(13,26;2)** (4,27;3) **(16,30;2)**.

**Observations** (types as in [A1]: *cross* means start ≤ n/3 and end ≥ (2n+3)/3, *startmid* means a start in
the middle third, *endmid* means an end in the middle third):

1. Every t = 2 cover has **at least one** 2-hit class of cross type. The other 2-hit class is endmid (n = 53, 55,
   58), cross (57 i) or startmid (57 ii, iii). (The analogous law for all IRDCS is false; see §3.)
   *[Referee correction: the n = 58 cover's second 2-hit class {13,39} is endmid, not cross, since
   3·39 = 117 < 2·58+3 = 119. All types refer to the orientation listed above; reflection swaps endmid and
   startmid.]*
2. All moduli lie in a band from about n/8 to n/2 (minimum modulus 9, 9, 7, 9, 8, 9).
   * n = 53 has minimum modulus 9 > n/6, so every class has ≤ 6 hits. n = 55 has minimum modulus
     9 > n/6.2 but 9 < n/6 ≈ 9.17. There, modulus 9 would allow 7 hits ((1,9) = {1,10,…,55}), and the maximum of
     6 hits holds only by inspection. *[Referee correction: the original text inferred "≤ 6 hits" from
     "9 > n/6.2" for both n.]*
   * The heft Σ1/m is 1.0008–1.011.
   * Pairs with lcm ≤ n (which must be ℤ-disjoint) occur only between moduli with a common factor, such as
     (9,18), (10,15) and (13,26). So these near-misses live in the "geometric" band that the LP of §2.4 allows,
     with essentially no arithmetic interaction. *[Referee: a common factor is forced in every cover by [A1]
     Lemma 1.2, since coprime moduli with lcm ≤ n always collide in [1,n]. The factor need not be large:
     (8,10) and (8,14) in 57 (iii) have gcd 2.]*
3. In every cover listed, h(0), h(n+1) ∈ {0, 2, 3}, where h(x) counts the classes whose residue contains x.
   Neither value is ever 1. So none of them extends by even one point on either side: all are already maximal in
   the sense of [A1] Lemma 1.4.

### 1.2 All IRDCS for n ≤ 36 and the distribution of t (CHECKED)

`enum_all -H 2 -c n` for n = 11..36. It is exhaustive. For n ≤ 30 the totals and histograms agree with [A1]
Table 4.1 and [REF] §5.

| n | 31 | 32 | 33 | 34 | 35 | 36 |
|---|---|---|---|---|---|---|
| number of IRDCS | 5554 | 9244 | 25384 | 62092 | 68176 | 85762 |
| mean t | 8.09 | 8.14 | 8.64 | 8.89 | 9.41 | 9.22 |
| #{t ≤ 4} | 4 | 6 | 20 | 30 | 14 | 38 |
| #{t ≤ 5} | 174 | 182 | 284 | 508 | 420 | 362 |

For comparison, #{t ≤ 3} is 2, 14, 12, 0, 6, 4, 10, 14, 30 for n = 37..45 (`enum_all -t 3 -L 3`).

The lower tail grows far more slowly than the total. The total grows by about ×1.7 per step, #{t ≤ 5} by about
×1.2, and #{t ≤ 4} is almost flat. The known values of t_min(n), combining this file,
`results/P04/sweeps/min_two_hit_cap.txt` and [A1], are:

| n | t_min |
|---|---|
| 17, 19 | 5 |
| 18, 20–23, 27–29, 31–36 | 4 |
| 24–26, 30, 37–39, 41–50 | 3 |
| 40 | ≥ 4 |
| 51, 52 | ≥ 3 (t ≤ 3 search timed out) |
| 53, 55, 57 | 2 |
| 54 | 3 |
| 56 | ≥ 3 |
| 58 | 2 |
| 60, 61 | ≤ 2 ([A1] §4.1, positional table; *[Referee: n = 61 is certified by a tabu cover, but no certificate for n = 60 is stored, so that entry is UNVERIFIED]*) |
| 61, 68, 77, 81, 82, 84, 85, 86, 88, 90 | ≤ 2 (see below) |
| everything ≤ 68 | ≥ 2 (t ≤ 1 sweep) |

The "≤ 2" entries for n ≥ 61 come from t = 2 covers found by the construction agent's tabu search
(`results/P04/construct/tabu_T1hunt_58_120.log.a/.b`). I re-verified all of them at the definition level, and the
n = 88 and 90 ones also with both verifiers (`/tmp/p04_proof2/tabu_*.json`). That search found **no** t ≤ 1 cover
for 58 ≤ n ≤ 120. It is heuristic, so this says nothing definite. *[Referee: all 13 `tabu_*.json` covers are now
accepted by both verifiers at `--min-hits 2`, each with t = 2.]*

### 1.3 No certificate for t ≥ 2 from this LP relaxation (CHECKED)

`/tmp/p04_proof2/lpmin_t.py` computes the LP minimum of Σ y over 2-hit classes, subject to the fractional IRDCS
constraints (exact point rows, and at most one class per modulus).

| n | 40 | 44 | 48 | 52 | 53 | 55 | 56 | 57 | 59 | 60 | 61 | 63 | 64 | 65 | 67 | 68 | 69 | 72 | 76 | 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all moduli | 0 | 0 | 0 | 0 | – | – | 0 | – | – | 0 | – | – | 0 | – | – | 0 | – | 0 | 0 | 0 |
| moduli > n/6 | 0.42 | 0.94 | 1.54 | 0.60 | 0.41 | 1.34 | 1.12 | 0.88 | 0.47 | 1.67 | 1.43 | 0.94 | 0.75 | 0.58 | 1.51 | 1.27 | 1.02 | 1.83 | 0.91 | 1.43 |
| moduli > n/5 | 5.60 | 3.15 | 4.17 | 5.24 | | | 6.27 | | | 7.32 | | | 4.85 | | | 5.89 | | 6.93 | 8.00 | 9.06 |

Even inside the regime of the n = 53 near-miss (moduli > n/6), the LP only forces t > 0.4. The observed
t_min = 2 is therefore an integrality effect relative to this relaxation. *[Referee correction: the original said
"the n = 53 and 55 near-misses". The n = 55 near-miss has the modulus 9 < 55/6 and is not in this regime.]* With moduli > n/6 the LP minimum is still below 1 at n = 76
(0.91). Theorem C (§2.3) shows that it exceeds 1 for every n ≥ 192 and grows at least like 0.0069n.

### 1.4 Assessment of target (1)

**What is proved.** Target (1) is proved (Theorem C) only in the regime "all moduli > n/6, n ≥ 192". The
extension to all IRDCS would need a genuinely integral argument for covers that use classes with ≥ 6 hits.

**What the data suggest** (CONJECTURE / heuristic).

* The t = 2 near-misses have exactly the shape that the LP allows: a dense band of moduli from about n/8 (about
  n/6 for n = 53, 55, 58) to n/2, and essentially no arithmetic interaction.
* In that band, fractional H=3 covers exist with all y ≤ 0.057 (§2.4). So nothing local distinguishes integral
  from fractional solutions.
* t ≤ 2 covers occur at 4 of the 6 lengths 53..58 (1, 0, 1, 0, 3, 1 up to reflection), so they are no longer
  sporadic.

Two readings of t_min(n) fit the data:

* **(a)** Plateaus of roughly constant length. The "4" plateau lasts from 17 to 36, the "3" plateau from 37 to
  52, and the "2" plateau has already lasted from 53 to at least 68. This reading predicts t = 1 at n ≈ 69–75 and
  H=3 at n ≈ 85–95.
  * The second prediction is contradicted by the exhaustive search: there is no H=3 cover for n ≤ 113.
    *[Referee: CHECKED. It rests on at least two independent solvers only for n ≤ 98 and n = 100; n = 99 and
    101..113 rest on `dlx` fast mode alone (`results/P04/ledger.jsonl`).]*
  * The tabu search keeps finding t = 2 but never t ≤ 1 up to n = 90–120, which is weak evidence against the
    first prediction too.
* **(b)** Geometrically growing onsets (t ≤ 4 at 11, t ≤ 3 at 24, t ≤ 2 at 53, ratio ≈ 2.2). This predicts
  t = 1 at n ≈ 115 and t = 0 at n ≈ 250, both beyond every exhaustive computation so far.

**Conclusion.** The data do not discriminate between "t ≥ 2 forever" and reading (b). Given that no LP mechanism
exists (§1.3) and the fractional solutions are spread (§2.4), I do not recommend investing further in a proof of
target (1) until the t ≤ 1 sweep has passed n ≈ 90.

---

## 2. Target (2): Theorem B6 and the limit of weighting arguments

### 2.1 The certificate

* **Weight w.** w: [0,1] → ℚ is continuous and piecewise linear, with nodes i/60 (i = 0..60) and
  w(i/60) = w((60−i)/60) = W_i, where W_0 … W_30 are:

  0, 67/500, 457/2000, 311/1000, 1551/4000, 473/1000, 2253/4000, 1297/2000, 367/500, 3253/4000, 3571/4000,
  377/400, 3969/4000, 249/250, 1, 1941/2000, 114/125, 1667/2000, 2949/4000, 491/800, 1907/4000, 617/2000,
  217/2000, −73/1000, −873/4000, −1481/4000, −387/800, −2253/4000, −2579/4000, −2857/4000, −1473/2000.

  So w(0) = w(1) = 0 and max w = 1, attained at 14/60 and 46/60. w is negative on roughly (0.37, 0.63). The
  weight rewards points near n/4 and 3n/4 and penalises the centre. Theorem B's weight was ≥ 0.
* **Bound U.** U: [1/6, 1/2] → ℚ is continuous and piecewise linear, with nodes 1/6 + j/60 (j = 0..20) and
  values U_0 … U_20:

  2167/1000, 246/125, 7511/4000, 277/160, 1239/800, 591/400, 2761/2000, 5113/4000, 4993/4000, 1171/1000,
  4327/4000, 539/500, 4199/4000, 3709/4000, 3097/4000, 2091/4000, 501/2000, 1/4000, 1/4000, 1/4000, 1/4000.

  All U_j ≥ 1/4000 > 0, so U > 0.
* **Exact constants.**
  * ∫₀¹ w = 14189/40000 and ∫_{1/6}^{1/2} U = 54533/160000, so the margin is δ := 2223/160000 ≈ 0.013894.
  * Lip(w) = 12, Lip(U) = 3267/200 and max U = 2167/1000.
* **Provenance.** Found by maximising ∫w − ∫U in the continuum vertex LP of §2.4 (GLOP, grid Q = 60 and R = 20,
  |w| ≤ 1, Lipschitz cap 12 on w). The LP output was rounded to 1/4000 and then re-checked **exactly**. The rounded certificate needed
  a uniform lift of U by 1/4000, which is already included above.
* **Reproduction.** The certificate is embedded in `proof2_checks.py` (`B6_W`, `B6_U`), and
  `python3 src/p04/proof2_checks.py verifyB6 900` re-checks it without any LP (15 s).

Let D = {(α,μ) : 1/6 ≤ μ ≤ 1/2, 0 ≤ α ≤ μ, α + 2μ ≤ 1}, and for (α,μ) ∈ D put

  F(α,μ) = Σ_{j ≥ 0, α + jμ ≤ 1} w(α + jμ).

**Lemma B6.1 (class bound). PROVED.** F(α,μ) ≤ U(μ) for all (α,μ) ∈ D.

*Proof.*

1. **F is continuous on D.** The index set {j : α + jμ ≤ 1} changes only where α + jμ = 1, and there the term
   that enters or leaves is w(1) = 0. Each term is continuous.
2. **The line family.** Let 𝓛 consist of:
   * the lines α + jμ = i/60 for 0 ≤ j ≤ 7 and 0 ≤ i ≤ 60;
   * the lines μ = 1/6 + j/60 for 0 ≤ j ≤ 20;
   * the line α = μ.

   The boundary of D lies on lines of 𝓛: μ = 1/6 and μ = 1/2 (j = 0 and j = 20 in the second family), α = 0
   (j = i = 0), α + 2μ = 1 (j = 2, i = 60), and α = μ. Also α + jμ ≥ 7/6 > 1 on D for j ≥ 7, so only j ≤ 6
   ever contributes.
3. **F − U is affine on each face.** Let P be a connected component of D minus the union of 𝓛. On P, each
   α + jμ with j ≤ 6 stays in one closed interval [i/60, (i+1)/60] or stays above 1, and μ stays in one interval
   [1/6 + j/60, 1/6 + (j+1)/60]. So F − U is affine on P, and by continuity on its closure P̄.
4. **P̄ is a polygon with vertices on 𝓛.** P̄ is a compact convex polygon, since D is convex and P is cut out by
   lines. Each vertex of P̄ is the intersection of two non-parallel lines of 𝓛. The finitely many sets P̄ cover
   D, because D is the closure of its interior and the lines have empty interior.
5. **Reduction to finitely many points.** An affine function on a compact convex polygon attains its maximum at
   a vertex. Hence sup_D (F − U) = max over V, where V is the finite set of points of D that lie on two
   non-parallel lines of 𝓛.
6. **Exact computation.** `class_bound_check` enumerates V in exact rational arithmetic: |V| = 1167 and
   max_V (F − U) = 0. ∎

*Independent sanity checks* (`stressB6`):

* 10⁵ random rational points of D give max(F − U) = −1.7·10⁻⁵.
* Every admissible class (a,m) with m > n/6 was checked for n = 60, 97, 113, 150, 211 and 300, a total of
  12,641 classes. The maximum of W − U is 0.

### 2.2 Theorem B6

For n ≥ 1 let A(n) = Σ_{x=1}^{n} w(x/n) and B(n) = Σ_{m=⌊n/6⌋+1}^{⌊(n−1)/2⌋} U(m/n).

**Lemma B6.2 (tail). PROVED.** A(n) − B(n) ≥ δn − 38113/4000, where 38113/4000 = 9.52825. So A(n) > B(n)
for n ≥ 686, and A(n) − B(n) > 2 for n ≥ 830.

*Proof.*

* **A(n).** On the cell C_x = [(x−1)/n, x/n] we have |w(x/n) − n∫_{C_x} w| ≤ n·Lip(w)·∫_0^{1/n} s ds = 6/n.
  Summing over x gives A(n) ≥ n∫w − 6.
* **B(n), setup.** For ⌊n/6⌋+2 ≤ m ≤ ⌊(n−1)/2⌋ let I_m = [(m−½)/n, (m+½)/n]. These intervals are disjoint and
  lie in [1/6, 1/2]: the left end is > (n/6 + ½)/n, and the right end is ≤ ((n−1)/2 + ½)/n = 1/2.
* **B(n), one term.** |U(m/n) − n∫_{I_m} U| ≤ Lip(U)/(4n).
* **B(n), the sum.** There are at most n/3 such m, and U ≥ 0. The first term (m = ⌊n/6⌋+1) is at most max U.
  So B(n) ≤ max U + n∫U + Lip(U)/12.
* **Conclusion.** Subtracting, A(n) − B(n) ≥ δn − (6 + 2167/1000 + 3267/2400) = δn − 9.52825. ∎

**Lemma B6.3 (finite range). PROVED by exact computation** (`verifyB6 900`). For every 7 ≤ n ≤ 900 that has an
admissible modulus in (n/6, (n−1)/2], A(n) > B(n) except at n ∈ {10, 11, 16, 17, 22, 23, 28, 29, 35, 41, 47, 53}.
Moreover, A(n) − B(n) > 2 for every 192 ≤ n ≤ 900.

Sample values of A−B:

| n | 54 | 100 | 113 | 150 | 200 | 300 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| A − B | 1.81 | 1.03 | 0.84 | 3.15 | 3.14 | 5.25 | 7.31 | 13.53 |

**Theorem B6. PROVED.** Every H=3 cover of [1,n] contains a class of modulus m ≤ n/6. Such a class has at least
6 elements.

*Proof.* Suppose C is an H=3 cover of [1,n] with all moduli > n/6.

* **Case n ≥ 54.**
  1. For (a,m) ∈ C we have 1 ≤ a ≤ m and a + 2m ≤ n, so (a/n, m/n) ∈ D. The elements of S(a,m) are a + jm ≤ n,
     so W(a,m) := Σ_{x∈S(a,m)} w(x/n) = F(a/n, m/n) ≤ U(m/n) by Lemma B6.1.
  2. The classes of C partition [1,n] and have distinct moduli in (n/6, (n−1)/2]. Since U ≥ 0,
     A(n) = Σ_{S∈C} W(S) ≤ Σ_{S∈C} U(m_S/n) ≤ B(n).
  3. This contradicts Lemmas B6.2 and B6.3 (A(n) > B(n) for all n ≥ 54).
* **Case 6 ≤ n ≤ 53, n ≠ 11.**
  * For each such n, `smallB6` produces an exact Farkas certificate for the LP relaxation with moduli
    ≥ ⌊n/6⌋+1. The certificate consists of weights w_x ∈ (1/840)ℤ ∩ [−1,1] and
    u_m = max(0, max_a Σ_{x∈S(a,m)} w_x), with Σ_x w_x > Σ_m u_m. The same Farkas argument then excludes C.
  * This is independent of [REF] `lp_ref.py infeas 12 70 6`, which gives the same result.
* **Case n = 11.** Moduli > 11/6 means all moduli, so the claim is that no H=3 cover of [1,11] exists. The
  brute-force search `h3_exists_bruteforce(11)` returns False. [REF] also checked all n ≤ 30.
* **Case n ≤ 5.** There is no admissible class for n ≤ 4. For n = 5 the only admissible class is (1,2) = {1,3,5}.

The hit bound follows from (k+1)m ≥ n+1 ([A1] (0.1)): k+1 ≥ 6(n+1)/n > 6. ∎

(Independently, there is no H=3 cover at all for n ≤ 113 (CHECKED, `results/P04/ledger.jsonl`). So the
theorem only has content for n ≥ 114, where the analytic certificate applies. *[Referee: for n = 99 and
101..113 that finite result rests on `dlx` fast mode alone.]*)

**Corollary B6.4. PROVED.** In an H=3 cover of length n ≥ 54, the classes with modulus ≤ n/6 contain at least
A(n) − B(n) > 0 points. For n ≥ 686 this is ≥ (2223/160000)·n − 38113/4000 ≥ 0.01389·n − 9.53.
*[Referee correction: the original "0.013894·n − 9.53" rounded δ = 0.01389375 **up**. Lemma B6.2 does not imply
that bound for n > 7000.]*

*Proof.* Σ_S W(S) = A(n). Classes with m > n/6 contribute ≤ B(n), as above. A class with m ≤ n/6 contributes
W(S) ≤ |S|·max w = |S|. ∎

### 2.3 Theorem C: the IRDCS form (target (1) for large moduli)

**Theorem C. PROVED.** Let C be an IRDCS of [1,n] with t two-hit classes, and let P be the number of points
lying in classes of C with modulus ≤ n/6. Then

  2t + P ≥ A(n) − B(n).

Consequences:

* For **n ≥ 192**, every IRDCS of length n with t ≤ 1 has a modulus ≤ n/6, i.e. a class with ≥ 6 hits.
* For n ≥ 192, an IRDCS whose moduli all exceed n/6 has **at least two 2-hit classes**.
* If all moduli exceed n/6, then t ≥ (A(n) − B(n))/2 ≥ 0.00694·n − 4.77.

*Proof.* Split Σ_{S∈C} W(S) = A(n) into three kinds of classes:

* **≥ 3 hits, m > n/6.** Then (a/n, m/n) ∈ D, because a ≤ m and a + 2m ≤ n. So W ≤ U(m/n). Their moduli are
  distinct and lie in (n/6, (n−1)/2], so their total is ≤ B(n).
* **2-hit classes.** W ≤ 2·max w = 2.
* **m ≤ n/6.** These have ≥ 6 hits and W ≤ |S|.

Hence A(n) ≤ B(n) + 2t + P.

For the consequences: if n ≥ 192 then A(n) − B(n) > 2 (Lemma B6.3 up to 900, Lemma B6.2 beyond). So t ≤ 1 and
P = 0 are incompatible. ∎

*Sharpness remarks* (CHECKED).

* The n = 53 near-miss has all moduli > n/6 and t = 2. This is consistent with Theorem C, since
  A(53) − B(53) = −0.003 < 4 = 2t. *[Referee correction: the original also listed n = 55. That cover has the
  modulus 9 < 55/6 (the class (4,9) with 6 points), so P = 6 and Theorem C reads 2t + P = 10 ≥ A(55) − B(55) =
  1.45.]*
* At n = 76 the fractional minimum of t with moduli > n/6 is 0.91 (§1.3). So no certificate over this LP
  relaxation gives t ≥ 2 there, and the constant 192 cannot drop below 77 by any argument of this kind. The
  certificate used here is optimised for H=3, not for t. **CONJECTURE** (not tested): a t-optimised certificate
  would lower 192 somewhat.

### 2.4 The limit of weighting/LP arguments (CHECKED)

**Continuum dual LP.** `proof2_checks.py scan θ Q R` maximises ∫w − ∫U over PL w (grid 1/Q, |w| ≤ 1) and PL U ≥ 0
(R cells on [θ, 1/2]), subject to F ≤ U at the exact vertex set of Lemma B6.1. This is the exact continuum
analogue of the LP Farkas dual.

| θ | 1/5 | 1/6 | 1/6 | 5/31 (=1/6.2) | 4/25 (=1/6.25) | 8/51 (≈1/6.375) | 2/13 (=1/6.5) |
|---|---|---|---|---|---|---|---|
| Q, R | 20, 6 | 60, 20 | 120, 20 | 120, 40 | 120, 40 | 120, 40 | 120, 40 |
| margin | 0.1000 | 0.0141 | 0.0148 | 0.0045 | 0.0020 | 0.0000 | 0.0000 |

* At θ = 1/5 the LP reproduces exactly Theorem B's weight and bound, which is a good sanity check.
* The threshold of the method is θ* ∈ [8/51, 4/25) ≈ [1/6.375, 1/6.25). This is a numerical grid-LP value (a
  finer grid could move the lower end slightly). *[Referee: reproduced. With the grid doubled (Q = 240, R = 60)
  the margin is still 0 at 8/51 and at 5/32. Both ends remain float-LP values with no exact certificate. The grid
  LP only gives a lower bound on the true continuum margin, so "margin 0 at 8/51" is numerical evidence, not
  proof. The positive margin at 4/25 was not rationalised.]*
* The discrete primal LP with moduli > n/6.5 is feasible for many n ([REF] §3.6). With moduli > n/7 it is
  feasible for all 43 ≤ n ≤ 70 ([REF]).
* **Sharp form (CHECKED, `/tmp/p04_proof2/lp_kmax.py`).** Take the LP relaxation using only classes with
  3 ≤ k ≤ K hits (exact point rows, ≤ 1 class per modulus):
  * with K = 5 it is infeasible;
  * with K = 6 it is feasible, for every n ∈ {43, 50, 60, 70, 80, 90, 100, 120, 150}.

  So "some class has ≥ 6 hits" (Theorem B6) is exactly what LP duality can give. **No Farkas/weighting argument
  over this relaxation can prove that some class has ≥ 7 hits.**
  *[Referee: "K = 5 infeasible" is PROVED for every n, not just the tested ones. A class with k ≤ 5 hits has
  m ≥ (n+1)/6 > n/6, so this LP is a restriction of the "moduli > n/6" LP, which Theorem B6's certificates exclude
  for every n ≠ 11. For n = 11 there is an exact Farkas certificate (Referee notes R5). "K = 6 feasible" is a
  float-LP result.]*

**Spread fractional covers** (`/tmp/p04_proof2/primal.py`). At n = 120 with all moduli ≥ 18 (i.e. > n/6.67), the
fractional H=3 cover LP is feasible. After minimising max_S y_S, **every class has y_S ≤ 0.0568**. The support has
601 classes on 32 of the 42 moduli. With moduli ≥ 20 (= n/6) it is infeasible (consistent with Theorem B6).

Consequences:

* Any valid inequality of the form Σ_{S∈K} y_S ≤ 1 with |K| ≤ 17 is satisfied automatically. This covers every
  clique of pairwise-intersecting classes of that size, including clique cuts that are not point or modulus
  cliques.
* So in the band (n/6.7, n/2) small clique-type cuts cannot close the integrality gap. A proof must use a more
  global integral property (for example exact rigidity at the two ends; see §3). Chvátal–Gomory/odd-set cuts
  were not tested.

**Minimum-modulus LPs** (`/tmp/p04_proof2/lpq.py`). Fix the class (c,q) of the minimum modulus and allow only
moduli > q, so that the lane structure of [A1] Lemma 1.5 is built in automatically. At n = 60:

* infeasible for q = 5 and q = 10 (every c);
* infeasible for q = 7 when c ≤ 4;
* feasible for q = 4, 6, 8, 9 and for q = 7 with c ∈ {5,6,7}.

So small-modulus lane structure alone does not close the LP either.

---

## 3. Target (3): other restrictions, tested against the data

* **Crossing 2-hit class law: FALSE (CHECKED).** The claim was that every IRDCS has a 2-hit class {a, a+m} with
  3a ≤ n and 3(a+m) ≥ 2n+3. It is true for all near-misses in §1.1, but the following IRDCS have **no** such class:
  * 2 at n = 20, 4 at n = 23, 6 at n = 29, 12 at n = 32, 2 at n = 34 and 50 at n = 35 (out of all IRDCS);
  * 2 of the 14 IRDCS with t ≤ 3 at n = 44.
* **Parity of t_min: FALSE.** It holds for 53..57 (2, 3, 2, ≥3, 2), but t_min(58) = 2 (§1.1). [A1] §4.1 also
  found t = 2 at n = 60 under the positional constraints.
* **Two-ended obstruction (CHECKED, with a CONJECTURE).** The relaxation of [A1] §4.4 keeps all classes ≥ 3 hits,
  distinct moduli and disjointness, but requires exact cover only on [1,Q] ∪ [n−Q+1,n]. Least infeasible Q
  (CP-SAT, 1 worker, 60–150 s per probe):

  | n | 40 [A1] | 50 | 60 | 70 | 80 | 90 |
  |---|---|---|---|---|---|---|
  | Q_min | 12 | 13 | 17 | 20–22 (Q = 20 UNKNOWN) | ≤ 28 (Q = 28 INFEASIBLE, Q = 22 UNKNOWN) | Q = 32: UNKNOWN (300 s) |
  | Q_min/n | 0.30 | 0.26 | 0.28 | 0.29–0.31 | ≤ 0.35 | |

  * Q_min/n is stable at about 0.3, well below 1/2.
  * With Q ≥ n/3 the two exact windows contain every start and every end of every class (Lemma 1.1 of [A1]). So
    the relaxation is "two coupled boundary layers".
  * **CONJECTURE T.** For every n ≥ 18 the two-sided relaxation with Q = ⌈0.35n⌉ is infeasible.
    * It would imply P04 negatively, since an H=3 cover is feasible for every relaxation.
    * It is falsifiable at each n by one solver run.
    * Status: CHECKED for n = 18..40 (from the [A1] table, since Q_min ≤ ⌈0.35n⌉ at every such n, and
      infeasibility is monotone in Q) and for n = 50, 60, 70, 80 here. At n = 90, Q = 32 was UNKNOWN after
      300 s of CP-SAT.
    * It is not cheaper to decide than P04 itself: the n = 80 probe needed about 150 s of CP-SAT.
  * A proof would still need an integral argument: the LP of the two-sided relaxation is feasible whenever the
    full LP is, i.e. for n ≥ 11. *[Referee: full-LP feasibility is CHECKED only on finite ranges (11 ≤ n ≤ 30 in
    [REF], plus the n of §1.3), not proved for all n ≥ 11.]*

---

## 4. What failed, and why

1. **Proving t ≥ 2 by LP duality.** This is impossible over this relaxation (exact point rows, one class per
   modulus). The unrestricted fractional t_min is 0 for every n tested (§1.3). *[Referee: scope as in R7.]*
2. **Proving "some class has ≥ 7 hits" by weights.** This is impossible. The LP restricted to classes with
   ≤ 6 hits is feasible (n = 43..150 tested), and the continuum margin vanishes below about n/6.3 (§2.4).
3. **Clique, odd-set or local cuts in the band (n/6.7, n/2).** These are defeated by spread fractional solutions
   with y ≤ 0.057 (§2.4).
4. **Fixing the smallest modulus (lane structure) in the LP.** This is still feasible for composite q (§2.4).
5. **Local structural laws** (crossing 2-hit class; parity of t_min). These are false (§3).

## 5. Files and reproduction

* **`src/p04/proof2_checks.py`**
  * `verifyB6 900` — LP-free exact proof check of Lemma B6.1 and Lemma B6.3 (about 15 s).
  * `smallB6` — exact per-n Farkas certificates for 6 ≤ n ≤ 53, plus brute force at n = 11.
  * `stressB6` — random and all-class stress test.
  * `thmB6 Q R` — re-derives a certificate from the LP.
  * `scan θ Q R` — continuum margins.
  * `certs` — definition-level check of the §1.1 covers.
  * `referee 2000 400` — the referee's independent re-check of Theorem B6 (added by the referee; see the Referee
    notes; about 15 s).
* **`/tmp/p04_proof2/`**
  * `enum_all.c` — endsearch that prints all covers.
  * Raw outputs: `t2_5{3..8}.txt`, `t3_{37..45}.txt` and `all_{11..36}.txt`.
  * Certificates `cert_t2_n*.json`, accepted by both verifiers at `--min-hits 2`.
  * `lpmin_t.py` (§1.3), `primal.py` and `lpq.py` (§2.4), `twosided_scan.py` and `twosided*.txt` (§3),
    `contlp.py`, `cross_stats.py`, `analyze.py`.
* **Compute used.** About 55 CPU-minutes in total, at most 2 cores, with no single run over 11 minutes:
  * t ≤ 2 enumeration for n = 53..58: 26 min;
  * two-sided / Conjecture T probes: 13 min;
  * everything else (LPs, certificate checks, n ≤ 45 enumerations, CP-SAT calibration): about 16 min.

---

## Referee notes (adversarial referee, 2026-09-23)

**Role.** I tried to break every statement marked PROVED, re-ran the cheap CHECKED statements with independent
code, and corrected errors in place. Every in-place change is marked *[Referee …]*.

**Code.**
* `python3 src/p04/proof2_checks.py referee 2000 400` is a self-contained re-check of Theorem B6. It shares no
  function with the author's code: it parses the certificate from **this markdown file**, checks that it equals
  `B6_W`/`B6_U`, rebuilds the arrangement, uses scaled-integer arithmetic for all n-loops, and re-derives the
  small-n Farkas certificates. It takes about 15 s.
* Further referee scripts, all exact or integer unless marked float, are in the session scratchpad
  (`…/scratchpad/ref2/`):
  * `ref_b6.py`: vertex check, constants, A−B to 2000, all classes to n = 1000;
  * `ref_farkas.py`: Farkas certificates for 5 ≤ n ≤ 60;
  * `ref_enum.py`: dlx re-enumeration and a Theorem C test on every cover;
  * `ref_t2.py`: the t ≤ 2 / t ≤ 3 files and the tabu certificates, with both verifiers;
  * `ref_lp.py`: own LP / CP-SAT models (float).

**Labels.**
* **VERIFIED**: re-derived independently, no gap found.
* **GAP**: the argument is incomplete.
* **FALSE**: a counterexample exists.
* **CORRECTED**: a factual error, fixed in place.
* **NOT RE-RUN**: not repeated.

### Verdict summary

| Statement | Verdict |
|---|---|
| **Lemma B6.1** (class bound F ≤ U on D) | **VERIFIED** (R1) |
| **Lemma B6.2** (tail A − B ≥ δn − 38113/4000) | **VERIFIED** (R2) |
| **Lemma B6.3** (exact A(n) > B(n), 54 ≤ n ≤ 900; A − B > 2 for 192 ≤ n ≤ 900) | **VERIFIED** (R2) |
| **Theorem B6** (every H=3 cover has a modulus ≤ n/6, hence a class with ≥ 6 hits) | **VERIFIED** (R3) |
| **Corollary B6.4** | **VERIFIED**, with a **CORRECTED** constant (R4) |
| **Theorem C** (2t + P ≥ A(n) − B(n) for every IRDCS) and its consequences | **VERIFIED** (R6) |
| "LP with classes of ≤ 5 hits is infeasible" (stated as CHECKED) | **Upgraded to PROVED** for every n (R5) |
| CHECKED data of §1.1–§1.3, §2.4, §3 | Everything I re-ran reproduces. Four small factual errors are **CORRECTED** (R8, R9), and one t_min table entry (n = 60) is marked UNVERIFIED (R8) |
| "no linear / LP argument can give t ≥ 1" (summary, §1.3, §4) | Overstated. It holds **for this LP relaxation only** (R7) |

**Nothing in the attempt claims a resolution of P04 or of target (1), and nothing should.**
* P04 remains open.
* "Every IRDCS has ≥ 2 two-hit classes" remains open. It is known only for n ≤ 69 (exhaustive t ≤ 1 sweep;
  n = 69 finished UNSAT during this review) and, by Theorem C, for IRDCS of length n ≥ 192 whose moduli all
  exceed n/6.

### R1. Lemma B6.1: VERIFIED

* **Logic.** Re-derived.
  * F is continuous because w(1) = 0.
  * For j ≥ 7, α + jμ ≥ 7/6 on D.
  * All five edges of D (μ = 1/6, μ = 1/2, α = 0, α = μ, α + 2μ = 1) lie on lines of 𝓛.
  * On each open cell the index set {j : α + jμ ≤ 1} is constant, each α + jμ stays inside one w-cell, and μ stays
    inside one U-cell. So F − U is affine on each closed cell, and its maximum is attained at a vertex.
  * No gap.
* **Independent vertex check** (own line list and own evaluation of F and U). There are 510 lines and **1167**
  vertices in D, and max(F − U) = **0**. It is attained at 4 vertices, for example (α, μ) = (1/20, 41/180).
* **Refined arrangement.** Lines α + jμ = i/120 (j ≤ 8), μ = i/120, α = μ and α = μ/2: 1132 lines, **4577**
  vertices, max(F − U) = 0. A missing line in the original family would show up here as a positive value.
* **Discrete check with no arrangement assumption.** Every admissible class (1 ≤ a ≤ m, a + 2m ≤ n) with
  m > n/6, for **every 7 ≤ n ≤ 1000**, in scaled-integer arithmetic: **23,175,920 classes**, and
  max(W(a,m) − U(m/n)) = 0. There is no violation, and the bound is tight (at n = 60, for example).
* **Certificate text.** The W_i and U_j printed in §2.1 are identical to `B6_W`/`B6_U` in the code.
  * w(0) = w(1) = 0, max w = 1, min U = 1/4000 > 0.
  * ∫w = 14189/40000, ∫U = 54533/160000, δ = 2223/160000.
  * Lip(w) = 12, Lip(U) = 3267/200, max U = 2167/1000. All exact.

### R2. Lemmas B6.2 and B6.3: VERIFIED

* **B6.2, re-derived.**
  * The midpoint-cell estimate gives |A(n) − n∫w| ≤ Lip(w)/2 = 6.
  * The intervals I_m (m ≥ ⌊n/6⌋+2) are disjoint and lie in [1/6, 1/2]. Each term errs by ≤ Lip(U)/(4n), there
    are fewer than n/3 terms, and U ≥ 0, so B(n) ≤ max U + n∫U + Lip(U)/12.
  * The constant 6 + 2167/1000 + 3267/2400 = 38113/4000 is correct, and the lemma holds for **every** n ≥ 1.
  * The thresholds are right: δn > 38113/4000 iff n ≥ 686, and δn − 38113/4000 > 2 iff n ≥ 830.
  * As a sanity check, the inequality A − B ≥ δn − 38113/4000 holds exactly for every n ≤ 2000.
* **B6.3, independent integer computation for 1 ≤ n ≤ 2000.**
  * A ≤ B exactly at n ∈ {10, 11, 16, 17, 22, 23, 28, 29, 35, 41, 47, 53}, the same list as the author's.
  * A − B > 0 for all n ≥ 54. The minimum over n ≥ 54 is **0.0849, at n = 59**: thin but exact.
  * The largest n with A − B ≤ 2 is **191**.
  * The sample values in the §2.2 table and A(53) − B(53) = −0.0027, A(55) − B(55) = 1.4455 reproduce.

### R3. Theorem B6: VERIFIED

* **Farkas logic.** The classes partition [1,n]. Every class with ≥ 3 hits has m ≤ (n−1)/2. "All moduli > n/6"
  puts every class in the summed range, and U ≥ 0 lets the unused moduli be added. The same argument works for
  fractional covers.
* **n ≥ 54.** By R2.
* **Small n.** I recomputed the Farkas certificates with my own LP formulation, rationalised them to (1/5040)ℤ,
  and checked them in integer arithmetic.
  * An exact certificate exists for **every 5 ≤ n ≤ 60 except n = 11**. So the per-n certificates also cover
    every n where A ≤ B other than 11.
  * `smallB6` (the author's code) also reports "missing only at 11".
  * n = 11 (and n = 5, 6): my own exhaustive search finds no H=3 cover with moduli > n/6. For n = 11 that means no
    H=3 cover at all, consistent with [REF].
  * n ≤ 4 has no admissible class.
* **Hit bound.** k + 1 ≥ (n+1)/m > 6, as stated.
* No gap.

### R4. Corollary B6.4: VERIFIED, constant CORRECTED

* The splitting argument is correct, since w ≤ 1.
* The stated "≥ 0.013894·n − 9.53" rounded δ = 0.01389375 *up*. Lemma B6.2 does not imply that bound for
  n > 7000. It is replaced in place by (2223/160000)n − 38113/4000 ≥ 0.01389n − 9.53.
* The summary's "0.01389·n − 9.53" was already correct.

### R5. Upgrade: "the LP over classes with ≤ 5 hits is infeasible" is PROVED for every n

* A class with k ≤ 5 hits has (k+1)m ≥ n+1, so m > n/6. The LP over such classes is therefore a restriction of the
  LP "all moduli > n/6". That LP is infeasible for every n ≥ 5 with n ≠ 11, by R2 and R3: the certificates of
  Theorem B6 are fractional Farkas certificates.
* For n = 11 there is an exact certificate: point weights (1260, −3780, 5040, 5040, 5040, −2520, 5040, 5040,
  5040, −3780, 1260)/5040 over the classes with 3 ≤ k ≤ 5 give gap 3780/5040 > 0.
* For n ≤ 4 there is no admissible class.
* "K = 6 feasible" is a float-LP result. I reproduced it at n = 60, 100, 150 (residuals ≤ 1e−14), and also at
  n = 11.

### R6. Theorem C: VERIFIED

* **Proof re-derived.** The three kinds of classes are exhaustive and disjoint: a 2-hit class has m ≥ (n+1)/3 and
  a class with m ≤ n/6 has k ≥ 6. The (≥ 3 hits, m > n/6) classes satisfy (a/n, m/n) ∈ D and have distinct
  moduli in (n/6, (n−1)/2].
* **Consequences.**
  * For n ≥ 192: A − B > 2 by R2, so t ≤ 1 and P = 0 are incompatible. So every IRDCS of length n ≥ 192 with
    all moduli > n/6 has t ≥ 2.
  * t ≥ (A − B)/2 ≥ 0.006946n − 4.764 holds for all n, so "0.00694n − 4.77" is correctly rounded.
* **Tested on every IRDCS for n = 11..36** (262,646 covers from the dlx enumeration), on the 6 near-misses of §1.1,
  and on the 13 tabu covers. There is no violation of 2t + P ≥ A − B, and no violation of W ≤ U on any class with
  ≥ 3 hits and m > n/6.
* **Scope.** Theorem C proves target (1) **only** for IRDCS whose moduli all exceed n/6, and only for n ≥ 192. It
  does not bear on the near-misses, which have P > 0 except at n = 53.

### R7. Overstatement: LP scope (same issue as [REF] §6.5 for [A1])

* The summary said "no linear or weighting argument can give t ≥ 1". §1.3 was titled "No linear mechanism". §4
  item 1 said "This is impossible".
* What is shown is narrower: **the LP relaxation with exact point rows and at most one class per modulus has
  fractional t_min = 0** at every tested n. So no Farkas certificate *over this relaxation* gives t ≥ 1.
* Linear certificates over stronger relaxations are not excluded. Examples are lane or Mirsky–Newman-type valid
  inequalities, Chvátal–Gomory or odd-set cuts, and larger cliques. Also, for any fixed n at which t ≤ 1 is
  integrally infeasible, the integer hull is empty, so some linear certificate exists by definition.
* The text is rephrased in place. "No Farkas/weighting argument over this relaxation can prove ≥ 7 hits" (§2.4)
  was already correctly scoped.

### R8. CHECKED data re-run

* **§1.2 (all IRDCS, n = 11..36).** I re-enumerated with `dlx --min-hits 2 --all-certs`, a separately written
  solver.
  * The **cover sets are identical** to `all_{n}.txt` for every n = 11..36: 262,646 covers in total.
  * The totals, histograms, means, #{t ≤ 4} and #{t ≤ 5} agree with the §1.2 table and with [A1] Table 4.1 for
    n ≤ 30.
* **endsearch 2-hit cap (`-t T -L 3`).** Validated against the dlx histograms for every n = 20..36 and T = 2..6:
  85 cases, 0 mismatches.
* **§1.1 (t ≤ 2, n = 53..58).** Re-checked, with one limit:
  * All 12 listed covers (6 up to reflection) pass my verifier and both repository verifiers at `--min-hits 2`,
    and are rejected at `--min-hits 3`.
  * The counts agree with the status lines (2, 0, 2, 0, 6, 2).
  * h(0), h(n+1) ∈ {0, 2, 3} and never 1. Every cover has a cross 2-hit class. The minimum moduli are 9, 9, 7, 9,
    8, 9.
  * The complete enumeration itself was **NOT independently re-run**. It rests on one code base (`endsearch`; the
    `enum_all.c` diff is a single `printf`), whose cap logic is validated as above.
  * t_min(58) = 2 is solid: a verified certificate plus the t ≤ 1 sweep.
* **§1.2 t ≤ 3, n = 37..45.** Counts 2, 14, 12, 0, 6, 4, 10, 14, 30 reproduce from the files, and 2 of the 14
  covers at n = 44 lack a cross 2-hit class.
* **§3 crossing-law counterexamples.** Reproduced from the *independent* dlx enumeration: 2, 4, 6, 12, 2, 50 IRDCS
  without a cross 2-hit class at n = 20, 23, 29, 32, 34, 35.
* **t_min table.**
  * It is consistent with `results/P04/sweeps/min_two_hit_cap.txt`: t ≤ 3 is UNSAT at 27–29, 31–36 and 40, and
    SAT at 24–26, 30, 37–39 and 41–50.
  * It is also consistent with the live t ≤ 1 sweep, which is UNSAT to n = 68, and to n = 69 as of this review
    (`results/P04/sweeps/live/min_two_hit_t1_55_100.txt`).
  * The entry "t_min(60) ≤ 2" rests on the [A1] CP-SAT positional run. No certificate is stored anywhere in the
    repository or in `/tmp`. My attempt to reproduce it (`endsearch -H 2 -S -t 2 -L 3 60`, node cap 2.5e8, 8 min
    wall at nice 15 on a loaded machine) was killed by the timeout without output. That is **inconclusive**, and
    the entry is marked UNVERIFIED in the table. Nothing depends on it: the parity conjecture is already killed by
    the verified n = 58 cover.
* **Tabu certificates.** **All 13** `/tmp/p04_proof2/tabu_*.json` (n = 61, 68, 68, 77, 81, 82, 84, 85, 85, 86,
  88, 88, 90) are accepted by both verifiers at `--min-hits 2` and have t = 2. The text had said "n = 88 and 90
  with both verifiers". This is a heuristic search, so it says nothing about t ≤ 1.
* **LP values (own formulation, float, GLOP).**
  * lpmin t: 0 with all moduli at n = 53, 60, 76, 80. With moduli > n/6: 0.4049 (53), 1.6718 (60), 0.9107 (76),
    1.4301 (80). All match §1.3.
  * Spread LP at n = 120: moduli ≥ 18 gives min max y = 0.0568, with 601 classes on 32 of 42 moduli (matches).
    Moduli ≥ 19 gives 0.1775. Moduli ≥ 20 is infeasible, and ≥ 21 is infeasible by Theorem B6.
  * The spread result is a single-n observation about the *restricted* LP (moduli ≥ 18). Its extension to "the
    band (n/6.7, n/2)" in general is heuristic.
* **Continuum margins.** Reproduced: 0.1000 (1/5), 0.0141 (1/6, Q = 60), 0.0020 (4/25), 0.0000 (8/51). With the
  grid doubled (Q = 240, R = 60), the margin is still 0 at 8/51 and at 5/32. These remain float values (see the
  note in §2.4).
* **Two-sided relaxation (own CP-SAT model, 1 worker).**
  * n = 50: Q = 12 feasible (witness verified), Q = 13 INFEASIBLE.
  * n = 60: Q = 16 feasible (witness verified), Q = 17 INFEASIBLE. Both match.
  * CP-SAT INFEASIBLE carries no checked proof.
  * n = 70, 80, 90 and the [A1] table for n ≤ 40 (which underlies "Conjecture T CHECKED for 18..40") were NOT
    RE-RUN here, and [REF] did not re-run that table either.
* **"No H=3 cover for n ≤ 113."** The ledger has at least two independent solvers only for n ≤ 98 and n = 100.
  n = 99 and 101..113 rest on `dlx` fast mode alone. The wording is qualified in place.

### R9. Factual errors CORRECTED in place (none affects a PROVED result)

1. **§1.1 Observation 1.** The n = 58 cover's second 2-hit class {13,39} is **endmid**, not cross
   (3·39 = 117 < 119).
2. **§1.1 Observation 2.** "minimum modulus 9 > n/6.2, so every class has ≤ 6 hits" is a non-sequitur at n = 55,
   where modulus 9 permits 7 hits. The bound ≤ 6 holds there only by inspection.
3. **§1.3 and §2.3 sharpness remark.** "the n = 53 and 55 near-misses have all moduli > n/6" is **false for
   n = 55**, since 9 < 55/6 ≈ 9.17 and P = 6. Only the n = 53 near-miss is in the moduli > n/6 regime. So among
   the known near-misses, only n = 53 tests Theorem C with P = 0, and there A − B < 0.
4. **Corollary B6.4.** The constant was rounded the wrong way (R4).
5. **Minor.**
   * The "large common factor" remark on lcm ≤ n pairs is forced by [A1] Lemma 1.2 in every cover. (8,10) and
     (8,14) have gcd 2.
   * "Full LP feasible for n ≥ 11" is CHECKED on finite ranges only.
   * "A t-optimised certificate would lower 192" is untested and is now labelled CONJECTURE.

### R10. Downgrades and labels

* Nothing marked PROVED needed downgrading. The five PROVED items (B6.1–B6.3, Theorem B6, Theorem C) and
  Corollary B6.4 (after correcting its constant) stand.
* **Remain CONJECTURE / heuristic.**
  * Conjecture T.
  * Readings (a) and (b) of t_min and the extrapolations "t = 1 near n ≈ 115, H=3 near n ≈ 250".
  * "a t-optimised certificate would lower 192".
  * The general-band reading of the n = 120 spread LP.
* **Remain CHECKED, numerical only.** The continuum threshold interval [8/51, 4/25), and every CP-SAT
  "INFEASIBLE".

### R11. Referee compute

About 15 CPU-minutes in total, niced, on at most 2 cores:
* the integer and exact checks took about 1 min;
* the dlx re-enumeration and the endsearch cap validation took about 2 min;
* the LPs, CP-SAT probes and continuum scans took about 3 min;
* the node-capped endsearch run at n = 60 took ≤ 8 min.
