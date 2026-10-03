---
title: "A conjectured Birnbaum-importance pattern for linear consecutive-k-out-of-n:F systems fails for every k ≥ 3"
author: "[Author(s) to be decided by the human researcher — see publication_scout/CONTRIBUTION_LOG.md. An AI system is not listed as an author.]"
date: "Draft of 2026-09-27, revision 2 (after an independent red-team review). Not peer reviewed; not yet checked by a human expert."
---

<!-- Claim labels used in this draft:
[PROVED] proof given here, not yet independently refereed by a human;
[COMPUTER-ASSISTED] proof combining exact computation with a certified (interval-arithmetic) bound;
[CERTIFIED] finite statement verified by exact computation with independent programs;
[OBSERVED] pattern seen in computations, not proved. -->

## Abstract

For linear consecutive-k-out-of-n:F systems, patterns of the Birnbaum importance (BI) are orderings of component
positions that hold for all system sizes n or all component reliabilities p. They underlie heuristics for the component
assignment problem. One conjectured structural pattern (p = 1/2), listed as open by Yao (2011) and attributed there to
Chang, Chen and Hwang (2002), states that component i is more important than component tk + 1 whenever i > tk + 1 and
t ≥ 2, with both components in the first half of the system.

We show that this conjecture fails for every k ≥ 3.
* **[PROVED]** For every k ≥ 3 there are infinitely many t such that, in all sufficiently large systems, the middle
  component is strictly less important than component tk + 1. There are also infinitely many t such that component
  tk + 2 is strictly less important than its neighbour tk + 1.
* **Mechanism.** At p = 1/2 the comparison reduces to products of k-bonacci numbers. The sign of the relative error of
  their Binet approximation at multiples of k rotates with t; we control it through the root geometry of
  y^k − y^{k−1} − ⋯ − 1.
* **[COMPUTER-ASSISTED]** For 3 ≤ k ≤ 40 we determine exactly the set of n at which the conjecture fails, under both
  readings of "first half" that appear in the literature. With two exceptions it is an interval [N_k, ∞).
* **[CERTIFIED]** The smallest counterexample is n = 72 for k = 3 (n = 65 under the other reading) and n = 3127 for
  k = 40.
* **Size.** The violations are exponentially small, with relative BI differences from about 10^{−13.7} down to
  10^{−463.5}.

All finite claims are certified in exact arithmetic by independent programs in three languages and were replicated by
an independent review. The other conjectured patterns of the same list pass all our exact tests.

**Keywords:** Birnbaum importance; structural importance; consecutive-k-out-of-n system; component assignment;
k-generalized Fibonacci numbers; Binet formula.

## 1. Introduction

A linear consecutive-k-out-of-n:F system (Lin/Con/k/n:F) has n components in a line and fails if and only if at least
k consecutive components fail. With independent components of reliabilities p_1, …, p_n, the Birnbaum importance of
component i is I_n(i) = ∂R_n/∂p_i. This is the probability that component i is critical. BI rankings guide heuristics
for the component assignment problem (CAP) [Kuo & Zhu 2012; Yao, Zhu & Kuo 2011].

Because I_n(i) depends on n, i, k and p, the literature has looked for patterns: orderings between positions that hold
uniformly in p (≻u) or at p = 1/2 (the structural case, ≻c).
* Chang, Chen and Hwang (2002) studied the structural BI of consecutive-k systems.
* Yao's dissertation (2011, §2.3.2) collects eight conjectured patterns, (2.32)–(2.39), for 2 < k < n/2. Six of them
  are attributed to Chang et al. Yao writes: "We neither prove nor find counterexamples to disprove them".
* The corresponding journal article is Zhu, Yao and Kuo (2012).

We settle conjecture (2.34):

> i ≻c tk + 1 for i > tk + 1 and t ≥ 2 (components in the first half of the system).

## 2. Contribution

1. **[PROVED] Theorem 1.** For every k ≥ 3, (2.34) fails for all sufficiently large n. For infinitely many t,
   I_n(⌊n/2⌋) < I_n(tk + 1) at p = 1/2 once n is large.
2. **[PROVED] Theorem 1′.** For every k ≥ 3 and infinitely many t, I_n(tk + 2) < I_n(tk + 1) for all large n. Hence
   (2.34) fails even if i is restricted to the next block of k positions, and even for adjacent positions.
3. **[COMPUTER-ASSISTED] Theorem 2.** For 3 ≤ k ≤ 40, the exact set of n at which (2.34) fails, under both readings of
   the first-half convention (Section 6).
4. **[CERTIFIED]** Smallest counterexamples for 3 ≤ k ≤ 40 under both readings (Table 1).
5. **[CERTIFIED] Negative result.** In exact arithmetic, and uniformly in p ∈ (0, 1) for the ≻u patterns, none of the
   other conjectures (2.32), (2.33), (2.35)–(2.39) fails:
   * for 3 ≤ k ≤ 20 and n ≤ 10k + 1;
   * for 3 ≤ k ≤ 12 and n ≤ min(30k + 1, 400).

The reduction of structural BI to counts of binary strings without k consecutive zeros (Section 4) is standard, and
so is Lemma 0. The case k = 2, which is outside the conjecture's scope, follows from known patterns (Remark 1). Our
contribution is the sign analysis of the Binet error, the theorems above, and the certified computations.

## 3. Related work

* **BI of consecutive-k systems.**
  * Chang, Chen and Hwang (2002) is the origin of (2.32)–(2.36) and (2.38) according to Yao (2011). We could not
    access it.
  * Zhu, Yao and Kuo (2012), the journal version of Yao's chapter, is also inaccessible to us (paywall).
  * Kuo and Zhu (2012) is a monograph on importance measures.
  * Yao (2011, §2.2–2.3) lists proved and disproved patterns. Among them are k + 2 ≻u k + 1 (n ≥ 2k + 3) and the
    complete k ≤ 2 case (Lemma 1). The uniform analogue (2.22) of (2.34) was disproved by Chang et al. for t ≥ 3.
* **k-generalized Fibonacci numbers.**
  * Classical facts on the roots of y^k − y^{k−1} − ⋯ − 1: Miles (1960), Miller (1971), Wolfram (1998).
  * Dresden and Du (2014): the dominant Binet term rounds to the sequence.
  * We found no work on the sign of the Binet error at multiples of k, or connecting it to BI.
  * The literature audit is recorded, with inspection levels, in `NOVELTY_AUDIT.md`. The novelty status is
    **unconfirmed** until the 2002 and 2012 sources are read.

## 4. Formulation and reduction

Components 1..n are i.i.d. with reliability p (q = 1 − p). R(m) is the reliability of a Lin/Con/k/m:F system, with
R(m) = 1 for m < k. The relations are:
* i ≻c j iff I_n(i) > I_n(j) at p = 1/2 (Yao 2011, p. 3);
* i ≻u j iff I_n(i) > I_n(j) for all p ∈ (0, 1).

By symmetry I_n(i) = I_n(n + 1 − i).

**First half.** Yao (2011, p. 10) writes "i ≤ ⌈n/2⌉ … i.e., n ≥ 2i". These differ for odd n. We therefore report both:
* reading **(F)**: n ≥ 2i;
* reading **(C)**: i ≤ ⌈n/2⌉, which admits the middle component of an odd system.

**Scope.** 2 < k < n/2 (Yao 2011, p. 15). The range of t in (2.34) is unbounded (Yao 2011, p. 39).

**Lemma 0 (standard).** I_n(i) = (R(i − 1) R(n − i) − R(n))/q.

At p = 1/2, R(m) = N(m)/2^m, where N(m) = N_k(m) counts binary strings of length m without k consecutive zeros:
N(m) = 2^m for m < k and N(m) = N(m − 1) + ⋯ + N(m − k) for m ≥ k. With P_n(i) := N(i − 1) N(n − i),

  2^{n−1} I_n(i) = 2P_n(i) − N(n),   I_n(i) − I_n(j) = (P_n(i) − P_n(j))/2^{n−2}.  (1)

**Remark 1 (k = 2; out of scope).** For k = 2, N(m) = F_{m+2}, and the Vajda-type identity
F_{c+r}F_{c+s} − F_cF_{c+r+s} = (−1)^c F_rF_s gives P_n(i) − P_n(2t + 1) = F_{i−2t−1}F_{n−i−2t} > 0. So (2.34) holds
for k = 2 under both readings. This also follows from Yao's Lemma 1(ii).

## 5. Theory for k ≥ 3

Let ψ(y) = y^k − y^{k−1} − ⋯ − 1 and Φ(y) = (y − 1)ψ(y) = y^{k+1} − 2y^k + 1.

**Lemma 2 (roots).** Let k ≥ 2.
* (a) ψ has one root φ ∈ (1, 2); all other roots satisfy |y| < 1.
* (b) All roots are simple.
* (c) y^k(2 − y) = 1 at every root.
* (d) Roots of equal modulus are equal or conjugate.
* (e) The only real roots are φ, plus for even k one negative root; every non-real root has larger modulus than the
  negative root.
* (f) For k ≥ 3, the non-φ roots of maximal modulus form a unique non-real conjugate pair {y*, ȳ*}.

*Proof.*
* (c): Φ(y) = y^k(y − 2) + 1.
* (a): Descartes' rule and Rouché on |y| = 1 + ε with −2y^k dominant; on |y| = 1, (c) forces y = 1, which is not a
  root of ψ.
* (b): φ is simple by the Rouché count. Any multiple root satisfies Φ' = y^{k−1}((k + 1)y − 2k) = 0, so y = 2k/(k + 1).
  Then (c) would force (2k/(k + 1))^k = (k + 1)/2, but the left side is ≥ (4/3)^k > (k + 1)/2 for k ≥ 2.
* (d): the circles |z| = s and |z − 2| = s^{−k} meet in at most a conjugate pair.
* (e): Descartes' rule on Φ(−x), and |2 − y| = |y|^{−k}.
* (f): follows from (d) and (e). ∎

**Lemma 3 (Binet coefficients).** N(m) = Σ_j C_j y_j^m with C_j = y_j^k/ψ'(y_j). Hence C_j ≠ 0, C_1 > 0, and conjugate
roots have conjugate coefficients. (Partial fractions of Σ N(m)x^m = (1 + ⋯ + x^{k−1})/(1 − x − ⋯ − x^k), and
y^{k−1} + ⋯ + 1 = y^k at roots.)

Write N(m) = C_1 φ^m (1 + e(m)). Then e(m) = Σ_{j≥2} d_j (y_j/φ)^m with d_j = C_j/C_1.

**Lemma 4.** e(tk + s) = Σ_{j≥2} d_j (y_j/φ)^s w_j^t, with w_j = (2 − φ)/(2 − y_j). The dominant pair
w* = |w*|e^{iθ} satisfies 0 < |θ| < π/2.

**Lemma 5.** For k ≥ 3:
* (i) e(tk) > 0 for infinitely many t;
* (ii) e(tk + 1) < e(tk) for infinitely many t.

*Proof.* e(tk + s) = 2|d*||w*|^t Re(e^{iψ_t} z^s) + O(ρ^t), with ψ_t = tθ + ϑ_0, z = y*/φ and ρ < |w*|. The sequence
ψ_t advances by |θ| < π/2, so it enters every arc longer than |θ| infinitely often. Apply this to the arcs
{cos ψ > 1/2} and {cos(ψ + arg(1 − z)) > 1/2}. ∎

**Lemma 6.** Fix j.
* If i, n − i → ∞, then (P_n(i) − P_n(j))/(C_1²φ^{n−1}) → −e(j − 1).
* If i is also fixed, the limit is e(i − 1) − e(j − 1).

**Theorem 1 [PROVED].** For k ≥ 3 and every t ≥ 2 with e(tk) > 0 (infinitely many): I_n(⌊n/2⌋) < I_n(tk + 1) for all
large n, under both readings.

**Theorem 1′ [PROVED].** For k ≥ 3 and every t ≥ 2 with e(tk + 1) < e(tk) (infinitely many): I_n(tk + 2) < I_n(tk + 1)
for all large n.

**Remark 2.** For k = 2 the only non-dominant root, −1/φ, is real, and e(2t) < 0 for all t. The rotation behind
Lemma 5 needs a non-real dominant pair, which exists exactly when k ≥ 3.

## 6. Exact thresholds (computer-assisted)

**Theorem 2 [COMPUTER-ASSISTED].** For 3 ≤ k ≤ 40 the set of n at which (2.34) fails is:
* reading (F): [N_k, ∞) for k ≠ 11, and {256} ∪ [270, ∞) for k = 11;
* reading (C): [N_k^C, ∞) for k ∉ {3, 11}; {65} ∪ [71, ∞) for k = 3; {255, 256, 257} ∪ [270, ∞) for k = 11.

The values are in Table 1. N_k^C = N_k except for k ∈ {3, 4, 5, 7, 11, 12, 14, 16, 20, 28, 29, 30, 31, 32}.

*Proof method.*
* An exact integer scan uses suffix minima of P_n over i, covering all t ≥ 2 and all admissible i at once.
* For large n, fix j = t*k + 1 with e(t*k) > 0. The normalised difference satisfies ≤ −e(t*k) + B(n), where
  B(n) = D r^{i−1} + D r^{n−i} + D²r^{n−1} + D r^{n−j}(1 + D r^{j−1}), D = Σ_{j≥2}|d_j| and r = max_{j≥2}|y_j|/φ.
* B is non-increasing in n. Arb ball arithmetic certifies B(N') < e(t*k) at a computed N'. The n in [N_k, N') are
  checked exactly.
* An independent PARI/GP program re-verifies every (k, reading) row with its own scan and root computation. ∎

**Table 1 [CERTIFIED].** Smallest counterexamples. The full tables are in `tables/`.

| k | N_k (F) | witness (i, j = tk+1, t) | N_k^C (C) | witness (C) | log10 rel. BI gap (F) |
|---|---|---|---|---|---|
| 3 | 72 | (36, 34, 11) | 65 | (33, 31, 10) | −13.71 |
| 4 | 78 | (39, 37, 9) | 77 | (39, 37, 9) | −13.83 |
| 5 | 96 | (48, 46, 9) | 95 | (48, 46, 9) | −15.97 |
| 6 | 114 | (57, 55, 9) | 114 | (57, 55, 9) | −18.54 |
| 7 | 134 | (67, 64, 9) | 133 | (67, 64, 9) | −20.93 |
| 8 | 166 | (83, 81, 10) | 166 | (83, 81, 10) | −25.83 |
| 9 | 188 | (94, 91, 10) | 188 | (94, 91, 10) | −28.98 |
| 10 | 227 | (113, 111, 11) | 227 | (114, 111, 11) | −34.78 |
| 11 | 256 | (128, 122, 11) | 255 | (128, 122, 11) | −39.11 |
| 12 | 298 | (149, 145, 12) | 297 | (149, 145, 12) | −44.19 |
| 20 | 770 | (385, 381, 19) | 769 | — | −113.16 |
| 40 | 3127 | (1563, 1561, 39) | 3127 | — | −463.53 |

![Figure 1](figures/fig1_smallest_counterexamples.png)

*Figure 1.* Smallest failing n under reading (F) with the curve 2k(k − 1) (left), and the relative BI gap at that
counterexample (right).

![Figure 2](figures/fig2_binet_error_k3.png)

*Figure 2.* For k = 3, e(3t)/|w*|^t = 2|d*| cos(tθ + ϑ_0) with θ ≈ −0.2455. Red bars mark the t for which component
3t + 1 is more important than the middle component in all large systems. Near the run edges, finite-n corrections
matter: for example t = 37, 49, 62, 63 and 88 have a few non-failing n just after onset.

**[OBSERVED].** The first failing t equals the first t ≥ 2 with e(tk) > 0, under reading (F), for every k = 3..40
except k = 11. That t is 11, 9, 9, 9, 9, 10, 10, 11, 12, 12, 13, 14, 15 for k = 3..15, and k − 1 for 16 ≤ k ≤ 41
(certified signs for t ≤ 40). The smallest counterexample then has n ≈ 2k(k − 1).

**Why the failures were not found earlier.**
* Yao's tests (n ≤ 10k + 1) lie entirely below the thresholds.
* Yao reports that Chang et al. (2002) computed k = 3..8 at n = 60, 70, …, 200. That grid does contain failing n (for
  example k = 3, n = 80, 90). For k = 3 and 4 an independent review found that a plain double-precision computation
  detects these failures; for k ≥ 5 the gaps are below double precision.
* So we cannot explain the miss for k = 3 and 4 without the 2002 paper. Possible reasons include untested pairs, a
  numerical tolerance, or a differently worded original statement.

**Other conjectures [CERTIFIED].** The same exact machinery finds 0 failures of (2.32), (2.33), (2.35)–(2.39):
* ≻c by exact evaluation at p = 1/2;
* ≻u by exact root counting of I_n(i) − I_n(j) on (0, 1);
* 125,934 checks for k ≤ 20, n ≤ 10k + 1;
* 774,792 checks for k ≤ 12, n ≤ min(30k + 1, 400); all 24,476 failures in this run are failures of (2.34).

## 7. Independent verification

* **Certificates.** Three standalone verifiers in Python, PARI/GP and Node.js check all 76 certificates (38 k × 2
  readings). They use three different formulas for N:
  * an order-(k + 1) recursion;
  * a transfer matrix;
  * a k-term recursion.
  The Node verifier also recomputes every BI with a counting DP that does not use Lemma 0. The Python verifier
  self-tests Lemma 0 against the definition of BI by enumeration.
* **Minimality and thresholds.** These were re-verified by an independent GP program. Two bugs in that program's first
  versions were caught before any claim relied on it, and fixed:
  * a vacuous pass (a function definition swallowed the loop body);
  * insufficient fixed precision for k ≥ 37.
  It now counts the rows it processes.
* **Search.** The search was run with two algorithms, polynomial BI with exact root counting and integer suffix minima,
  which gave identical results for k ≤ 12. All 24,476 failures found for k ≤ 12 are strict.
* **Lemmas.** Lemmas 2–5 were checked in Arb ball arithmetic for 3 ≤ k ≤ 60, with certified signs of e(tk) for
  t ≤ 40.
* **Independent review.** A separate agent re-derived the BI computation from the definition before reading our code.
  * Its three methods (enumeration, a counting DP, and the closed form) agree.
  * It confirmed all certificates and minimality under reading (F), and found the reading (C) and history issues now
    incorporated.
  * It mutation-tested our verifiers: all reject all mutants.
  * It found no fatal error in the proofs.

## 8. Sensitivity to conventions

* **Strictness.** All counterexamples are strict, so they refute both ≻c and its non-strict version.
* **First half.** Theorems 1, 1′ and 2 are stated for both readings; only the finite thresholds differ.
* **Range of t.** Counterexamples need t ≥ 9 in the computed range, and Yao states that t is unbounded. A version of
  (2.34) restricted to small t would not be refuted by our finite data for small k.
* **Narrow reading.** Theorem 1′ refutes (2.34) even when i is restricted to (tk + 1, (t + 1)k].
* **Floating point.** An exploratory floating-point probe produced spurious "failures" of other conjectures at small p
  through catastrophic cancellation. Exact checks removed them. Every claim here rests on exact or certified
  arithmetic.

## 9. Limitations

* **The 2002 original and the 2012 journal version have not been read.** If they state (2.34) with additional
  qualifiers, the statement refuted here is Yao's (2011) restatement.
* **Theorem 1 is not effective for k > 40.** It does not give n_0(k, t) or the first failing t; the pattern
  "t = k − 1" is observed, not proved.
* **Practical significance is nil.** The violations are below 10^{−13} relative. The contribution is to the theory of BI
  patterns and to the reliability of numerical evidence for such patterns.

## 10. Reproducibility statement

The committed certificates are verified first. Regeneration writes to a scratch path, and the output is compared with
the committed file.

```
cd publication_scout/ACTIVE_PROJECTS/PS-A01_birnbaum_234
python3 verify/certify.py certificates/first_counterexamples.json          # and ..._ceil.json
node verify/certify.mjs certificates/first_counterexamples.json            # and ..._ceil.json
gp -q -f verify/certify.gp < /dev/null                                       # both readings (76 records)
gp -q -f verify/exact_threshold.gp < /dev/null                               # Theorem 2, independent re-verification
python3 verify/exact_threshold.py 3 40 && python3 verify/exact_threshold.py 3 40 ceil
python3 verify/lemma_checks.py 60 40 && python3 verify/narrow_reading.py 3 40
python3 verify/find_first.py 3 40 floor /tmp/ff.json                        # compare with the committed certificates
```

## 11. Data and code availability

No external data are used. Code, certificates and logs are in the repository. They are to be archived with a DOI at
submission.

## 12. AI-use disclosure (draft; adapt to the venue's policy)

> The computations, the proofs and a first draft of this manuscript were produced with the assistance of an AI system
> (Anthropic's Claude, used as an autonomous research agent, including a separate instance acting as an independent
> reviewer) under the direction of the author(s). The author(s) checked [to be completed]. All numerical claims are
> backed by exact or certified computations that can be re-run with the code provided. The AI system is not an author.

## 13. Conclusion

Conjecture (2.34) on the structural BI of Lin/Con/k/n:F systems fails for every k ≥ 3, including its narrowest reading.
For k ≤ 40 we know exactly where it fails. The mechanism is the rotating sign of the Binet error of k-bonacci numbers at
multiples of k, which makes the violations exponentially small and pushes them to n ≈ 2k². The remaining patterns,
including the uniform ones used by CAP heuristics, are consistent with all our exact tests. Their proofs remain open.

## References

(Verified via Crossref or the journal/repository pages on 2026-09-27; inspection level in brackets.)

* H.-W. Chang, R.J. Chen, F.K. Hwang (2002). The structural Birnbaum importance of consecutive-k systems. *J. Combin.
  Optim.* 6(2):183–197. doi:10.1023/A:1013803728112. [metadata; not read]
* G.P. Dresden, Z. Du (2014). A simplified Binet formula for k-generalized Fibonacci numbers. *J. Integer Sequences* 17,
  Art. 14.4.7; arXiv:0905.0304. [metadata]
* W. Kuo, X. Zhu (2012). *Importance Measures in Reliability, Risk, and Optimization.* Wiley.
  doi:10.1002/9781118314593. [metadata; not read]
* E.P. Miles (1960). Generalized Fibonacci numbers and associated matrices. *Amer. Math. Monthly* 67(8):745–752.
  doi:10.1080/00029890.1960.11989593. [metadata]
* M.D. Miller (1971). On generalized Fibonacci numbers. *Amer. Math. Monthly* 78(10):1108–1109.
  doi:10.1080/00029890.1971.11992952. [metadata]
* D.A. Wolfram (1998). Solving generalized Fibonacci recurrences. *Fibonacci Quart.* 36(2):129–145.
  doi:10.1080/00150517.1998.12428948. [metadata]
* Q. Yao (2011). *Birnbaum Importance Patterns and Their Applications in the Component Assignment Problem.* PhD thesis,
  University of Tennessee. https://trace.tennessee.edu/utk_graddiss/1043/ [full text]
* Q. Yao, X. Zhu, W. Kuo (2011). Heuristics for component assignment problems based on the Birnbaum importance. *IIE
  Trans.* 43(9):633–646. doi:10.1080/0740817X.2010.532856. [metadata]
* X. Zhu, Q. Yao, W. Kuo (2012). Patterns of the Birnbaum importance in linear consecutive-k-out-of-n systems. *IIE
  Trans.* 44(4):277–290. doi:10.1080/0740817X.2011.566909. [metadata; not read]

## Supplementary material

* S1. Certificates for both readings; threshold certificates; narrow-reading pairs (`supplementary/`, copies of the
  project files).
* S2. Verifier listings: `certify.py`, `certify.gp`, `certify.mjs`, `exact_threshold.py`, `exact_threshold.gp`.
* S3. Certified sign tables of e(tk), 3 ≤ k ≤ 60, 2 ≤ t ≤ 40.
* S4. Exhaustive-check logs for all eight conjectures.
* S5. The independent review report (`RED_TEAM/PS-A01_RED_TEAM.md`) and its replication code.
