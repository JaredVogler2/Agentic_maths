---
title: "A Birnbaum-importance pattern conjecture for linear consecutive-k-out-of-n:F systems holds for k = 2 and fails for every k ≥ 3"
author: "[Author(s) to be decided by the human researcher — see publication_scout/CONTRIBUTION_LOG.md. An AI system is not listed as an author.]"
date: "Draft of 2026-09-27 (status: PROOF_DRAFT + computationally certified counterexamples; not peer reviewed; not yet checked by a human expert)"
---

<!-- Claim labels used in this draft: [PROVED] = proof given here, not yet independently refereed;
[CERTIFIED] = finite statement verified by exact computation with independent programs;
[OBSERVED] = pattern seen in computations, not proved; [CONJECTURE] = our conjecture. -->

## Abstract

The Birnbaum importance (BI) of a component in a linear consecutive-k-out-of-n:F system has been studied through
"BI patterns", which are orderings of components that hold for every n (or every component reliability p). Such patterns
are used to design heuristics for the component assignment problem. One conjectured pattern concerns structural
importance, the case p = 1/2. It says that component i is more important than component tk + 1 whenever
i > tk + 1 and t ≥ 2, with both components in the first half of the system. Yao (2011) attributes it to Chang, Chen and
Hwang (2002) and lists it as open.

We show that this conjecture holds for k = 2 and fails for every k ≥ 3.
* For k = 2 it follows from a Fibonacci identity.
* For k ≥ 3, the comparison reduces to products of k-bonacci numbers, and the failure is governed by the sign of the
  relative error of the Binet approximation at multiples of k. We control that sign through the geometry of the roots of
  y^k − y^{k−1} − ⋯ − 1. For every k ≥ 3 there are infinitely many t for which the middle component is strictly less
  important than component tk + 1 in all sufficiently large systems.

We also give the smallest counterexample for each 3 ≤ k ≤ 40, ranging from n = 72 (k = 3) to n = 3127 (k = 40).
* Each is certified in exact integer arithmetic by three independent programs.
* The violations are exponentially small: the relative BI differences run from 10^{−13.7} down to 10^{−463.5}.
* The smallest failing n is about 2k² for large k.

These facts explain why the failures were not detected by earlier numerical studies. The other conjectured patterns of
the same list pass all our exact tests.

**Keywords:** Birnbaum importance; structural importance; consecutive-k-out-of-n system; component assignment;
k-generalized Fibonacci numbers; Binet formula.

## 1. Introduction

A linear consecutive-k-out-of-n:F system (Lin/Con/k/n:F) consists of n components in a line and fails if and only if at
least k consecutive components fail. With independent components of reliability p_1, …, p_n, the Birnbaum importance of
component i is I_n(i) = ∂R_n/∂p_i. This is the probability that component i is critical. BI rankings drive heuristics
for the component assignment problem (CAP): components of different reliabilities are to be placed in the positions of
the system so as to maximise its reliability [Kuo & Zhu 2012; Yao, Zhu & Kuo 2011].

Because I_n(i) depends on n, i, k and p, the literature has sought *patterns*: orderings between positions that hold
uniformly (for all p, written ≻u) or at p = 1/2 (the structural case, written ≻c).
* Chang, Chen and Hwang (2002) studied the structural BI of consecutive-k systems and proposed several patterns.
* Yao's dissertation (2011, §2.3.2) collects eight conjectured patterns, labelled (2.32)–(2.39), and states: "We neither
  prove nor find counterexamples to disprove them".
* The journal version is Zhu, Yao and Kuo (2012).

This paper settles one of them, (2.34):

> i ≻c tk + 1 for i > tk + 1 and t ≥ 2 (components in the first half of the system, n ≥ 2i).

## 2. Contribution

1. **[PROVED]** (Proposition 1) (2.34) holds for k = 2 and every n. In fact i ≻c 2t + 1 for every t ≥ 0 and every
   i > 2t + 1 in the first half.
2. **[PROVED]** (Theorem 1) For every k ≥ 3 there are infinitely many t ≥ 2 such that I_n(⌊n/2⌋) < I_n(tk + 1) at
   p = 1/2 for all sufficiently large n. Hence (2.34) is false for every k ≥ 3.
3. **[CERTIFIED]** The smallest counterexample for every 3 ≤ k ≤ 40 (Table 1), found by exhaustive exact search and
   checked by three independent verifiers in three programming languages.
4. **[OBSERVED]** The first t for which counterexamples appear equals the first t ≥ 2 with e(tk) > 0, where e is the
   relative Binet error of Section 5, for 37 of the 38 values of k checked. For k ≥ 13 this t equals k − 1, so the
   smallest counterexample has n ≈ 2k(k − 1).
5. **[CERTIFIED]** A negative result for the other conjectures: in exact arithmetic, and uniformly in p ∈ (0, 1) for
   the ≻u conjectures, none of (2.32), (2.33), (2.35)–(2.39) fails for 3 ≤ k ≤ 20 with n ≤ 10k + 1, or for
   3 ≤ k ≤ 12 with n ≤ min(30k + 1, 400).

## 3. Related work

* **Structural and Birnbaum importance of consecutive-k systems.** Chang, Chen and Hwang (2002) is the origin of
  (2.32)–(2.36) and (2.38), according to Yao (2011); we have not yet been able to read that paper. Zhu, Yao and Kuo
  (2012) is the IIE Transactions version of the thesis chapter; also not read (paywall). Kuo and Zhu (2012) is a
  monograph on importance measures.
* **Patterns proved or disproved before.** Yao (2011, §2.2–2.3) lists proved patterns, e.g. k + 2 ≻u k + 1 for
  n ≥ 2k + 3, and disproved ones, e.g. (2.18), (2.21), (2.28), (2.29), (2.31). Our exact code reproduces the thesis'
  numerical examples and flags all disproved patterns (Section 7).
* **k-generalized Fibonacci numbers.** The roots of y^k − y^{k−1} − ⋯ − 1 are classical:
  * Miles (1960): a unique root φ_k ∈ (1, 2), the other roots inside the unit disc;
  * Miller (1971);
  * Wolfram (1998): solving the recurrence.
  Dresden and Du (2014) give a simplified Binet formula in which the dominant term rounds to the sequence. We found no
  source that studies the *sign* of the Binet error at multiples of k, or connects it to Birnbaum importance.
  (Literature audit: `ACTIVE_PROJECTS/PS-A01_birnbaum_234/NOVELTY_AUDIT.md`.)

## 4. Problem formulation

Components 1, …, n; component j works with probability p_j, independently. R(m) denotes the reliability of a
Lin/Con/k/m:F system with i.i.d. components of reliability p (R(m) = 1 for 0 ≤ m < k), and q = 1 − p. The Birnbaum
importance of component i in a system of n i.i.d. components is I_n(i) = ∂R_n/∂p_i evaluated at p_1 = ⋯ = p_n = p.

* Relations: i ≻c j iff I_n(i) > I_n(j) at p = 1/2; i ≻u j iff I_n(i) > I_n(j) for all p ∈ (0, 1).
* Convention (Yao 2011, §2.1): statements refer to components in the first half of the system, i.e. n ≥ 2i. The system
  is symmetric, I_n(i) = I_n(n + 1 − i).
* Conjecture (2.34): for every k (the thesis tests 3 ≤ k ≤ 20), every t ≥ 2 and every i with tk + 1 < i ≤ n/2,
  I_n(i) > I_n(tk + 1) at p = 1/2.

**Lemma 0 (standard).** I_n(i) = (R(i − 1) R(n − i) − R(n))/q.

At p = 1/2 all 2^m states are equally likely, so R(m) = N(m)/2^m. Here N(m) = N_k(m) is the number of binary strings of
length m without k consecutive zeros: N(m) = 2^m for m < k and N(m) = N(m − 1) + ⋯ + N(m − k) for m ≥ k. With
P_n(i) := N(i − 1) N(n − i), Lemma 0 gives

  I_n(i) − I_n(j) = (P_n(i) − P_n(j)) / 2^{n−2}  (p = 1/2).  (1)

Structural BI comparisons are therefore comparisons of products of k-bonacci-type numbers.

## 5. Theoretical results

### 5.1 k = 2

For k = 2, N(m) = F_{m+2} (Fibonacci numbers, F_1 = F_2 = 1).

**Lemma 1.** For integers c, r, s ≥ 0: F_{c+r} F_{c+s} − F_c F_{c+r+s} = (−1)^c F_r F_s.
*Proof.* Expand with Binet's formula and use αβ = −1:
5(F_{c+r}F_{c+s} − F_cF_{c+r+s}) = (αβ)^c (α^r − β^r)(α^s − β^s). ∎

**Proposition 1 [PROVED].** For k = 2, t ≥ 0, 2t + 1 < i and n ≥ 2i: I_n(i) − I_n(2t + 1) = F_{i−2t−1} F_{n−i−2t} / 2^{n−2} > 0.
*Proof.* P_n(i) = F_{i+1}F_{n−i+2} and P_n(2t+1) = F_{2t+2}F_{n−2t+1}. Apply Lemma 1 with c = 2t + 2, r = i − 2t − 1 ≥ 1
and s = n − i − 2t ≥ i − 2t ≥ 2, then use (1). ∎

### 5.2 k ≥ 3

Let ψ(y) = y^k − y^{k−1} − ⋯ − 1 and Φ(y) = (y − 1)ψ(y) = y^{k+1} − 2y^k + 1.

**Lemma 2 (root geometry).** Let k ≥ 2.
* (a) ψ has one root φ ∈ (1, 2); all other roots lie in |y| < 1.
* (b) ψ is irreducible over ℚ, with distinct roots.
* (c) Every root satisfies y^k (2 − y) = 1.
* (d) Roots of equal modulus are equal or conjugate.
* (e) The only real roots are φ, plus for even k one negative root; that negative root has the smallest modulus of all
  roots.
* (f) For k ≥ 3, the roots of maximal modulus other than φ form a single non-real conjugate pair {y*, ȳ*}.

*Proof.*
* (c): Φ(y) = y^k(y − 2) + 1.
* (a): Descartes' rule applied to Φ, and Rouché on |y| = 1 + ε with −2y^k dominant, since (1 + ε)^k(1 − ε) > 1 for small
  ε > 0. On |y| = 1, (c) forces |y − 2| = 1, i.e. y = 1, which is not a root of ψ.
* (b): the factor of ψ not vanishing at φ would have all its roots inside the unit disc, but its constant term is ±1.
* (d): by (c), two roots of equal modulus s lie on both circles |z| = s and |z − 2| = s^{−k}, and two distinct circles
  meet in at most a conjugate pair.
* (e): Descartes' rule on Φ(−x). If a root y had |y| = s ≤ r, where −r is the negative root, then
  |2 − y| = s^{−k} ≥ r^{−k} = 2 + r ≥ 2 + s ≥ |2 − y|, which forces y = −r.
* (f): follows from (d) and (e). ∎

Write N(m) = Σ_j C_j y_j^m (Binet), with y_1 = φ.

**Lemma 3.** C_j = y_j^k / ψ'(y_j) ≠ 0 for all j, and C_1 > 0.
*Proof.* Partial fractions of Σ N(m)x^m = B(x)/(1 − x − ⋯ − x^k), where B(x) = 1 + x + ⋯ + x^{k−1}, give
C_j = G(y_j) for one rational function G ∈ ℚ(y). By (b) the Galois group acts transitively on the roots, so one
vanishing C_j would force C_1 = 0. That is impossible because N(m) → ∞ while the other terms tend to 0. ∎

Define the relative error e(m) := N(m)/(C_1 φ^m) − 1. It is real and tends to 0 geometrically.

**Lemma 4.** e(tk) = Σ_{j≥2} d_j w_j^t, where d_j = C_j/C_1, w_j = (2 − φ)/(2 − y_j), and |w_j| = (2 − φ)|y_j|^k.
*Proof.* By Lemma 2(c), y_j^k = 1/(2 − y_j) and φ^k = 1/(2 − φ). ∎

**Lemma 5.** For k ≥ 3, e(tk) > 0 for infinitely many t.
*Proof.*
* By Lemmas 2(f) and 4, a unique conjugate pair w*, w̄* dominates, so
  e(tk) = 2|d*||w*|^t (cos(tθ + α) + o(1)), with d* = |d*|e^{iα} ≠ 0 and θ = −arg(2 − y*).
* Since |y*| < 1 and y* is not real, 0 < |θ| < π/2.
* Steps of size |θ| < 2π/3 cannot jump over the arc (−π/3, π/3), so cos(tθ + α) > 1/2 for infinitely many t. ∎

**Lemma 6.** For fixed j and i = i(n) with i, n − i → ∞: (P_n(i) − P_n(j)) / (C_1² φ^{n−1}) → −e(j − 1).
*Proof.* Write N(m) = C_1 φ^m (1 + e(m)). ∎

**Theorem 1 [PROVED].** Let k ≥ 3. For each of the infinitely many t ≥ 2 with e(tk) > 0 there is n_0 such that
I_n(⌊n/2⌋) < I_n(tk + 1) at p = 1/2 for all n ≥ n_0. In particular (2.34) is false for every k ≥ 3.
*Proof.* Combine Lemmas 5 and 6 with j = tk + 1 and (1). ∎

**Remark.** For k = 2 the only non-dominant root, −1/φ, is real and negative. Then w > 0 and e(2t) keeps one sign;
e(2t) < 0, as it must by Proposition 1. Lemma 5 genuinely needs a non-real dominant pair, which exists exactly when
k ≥ 3.

## 6. Computational experiments

**Exhaustive search.** For each k, we increase n from 2k + 1. For each n we compute P_n(i) for all i ≤ ⌊n/2⌋ and
suffix minima over i. This decides, for every t ≥ 2 at once, whether some i > tk + 1 has P_n(i) ≤ P_n(tk + 1). The
search is exact, in integers.

**Table 1 [CERTIFIED].** Smallest counterexample for each k (excerpt; the full table for k = 3..40 is in
`tables/first_counterexamples.md`). The column "first t" is the first t ≥ 2 with e(tk) > 0, certified by ball
arithmetic.

| k | smallest n | witness i | j = tk+1 | t | first t with e(tk) > 0 | log10 relative BI gap |
|---|---|---|---|---|---|---|
| 3 | 72 | 36 | 34 | 11 | 11 | −13.71 |
| 4 | 78 | 39 | 37 | 9 | 9 | −13.83 |
| 5 | 96 | 48 | 46 | 9 | 9 | −15.97 |
| 6 | 114 | 57 | 55 | 9 | 9 | −18.54 |
| 7 | 134 | 67 | 64 | 9 | 9 | −20.93 |
| 8 | 166 | 83 | 81 | 10 | 10 | −25.83 |
| 9 | 188 | 94 | 91 | 10 | 10 | −28.98 |
| 10 | 227 | 113 | 111 | 11 | 11 | −34.78 |
| 11 | 256 | 128 | 122 | 11 | 12 | −39.11 |
| 12 | 298 | 149 | 145 | 12 | 12 | −44.19 |
| 20 | 770 | 385 | 381 | 19 | 19 | −113.16 |
| 40 | 3127 | 1563 | 1561 | 39 | 39 | −463.53 |

![Figure 1](figures/fig1_smallest_counterexamples.png)

*Figure 1.* Left: smallest n at which (2.34) fails, by exact exhaustive search (k = 3..40), with the curve 2k(k − 1).
Right: log10 of the relative BI gap (I_n(j) − I_n(i))/I_n(j) at that counterexample. The dashed line marks
double-precision resolution.

![Figure 2](figures/fig2_binet_error_k3.png)

*Figure 2.* For k = 3, the Binet relative error at multiples of k, normalised by |w*|^t: e(3t)/|w*|^t = 2|d*| cos(tθ + α)
with θ ≈ −0.2455 (Lemma 5). Red bars (e(3t) > 0) are the t for which component 3t + 1 is strictly more important than
the middle component in all large systems. The positive runs t = 11–23, 37–49, 62–74, 88–100 agree with the exact
computations up to n = 600, where the edges of each run are decided by finite-n corrections.

**Persistence [CERTIFIED for the stated ranges].**
* For k = 3 and every t in the positive runs of e(3t) (t = 11–23, 38–48, 64–74, 89–…), exact computation shows
  I_n(⌊n/2⌋) < I_n(3t + 1) for every n from the onset up to 600, as Theorem 1 predicts.
* For every k = 3..10 and 12, every n from the first failure up to the search cap n ≤ min(30k + 1, 400) fails.

**Why earlier studies missed the failures.** Yao's range n ≤ 10k + 1 lies entirely below the smallest counterexamples.
Yao reports that Chang et al. used n = 60, 70, …, 200 for 3 ≤ k ≤ 8, and that range does contain failing n (e.g. k = 3,
n = 80, 90). But the relative differences there are at most 2.4 × 10^{−14} for k = 3, 4 and far smaller for k ≥ 5.
That is at or below the resolution of double-precision floating point. Whether Chang et al. evaluated (2.34) at those n,
and in what arithmetic, we cannot tell without their paper.

**Other conjectures [CERTIFIED].** The same exact machinery (≻c by exact evaluation at 1/2; ≻u by exact root counting of
I_n(i) − I_n(j) on (0, 1)) finds 0 failures of (2.32), (2.33), (2.35)–(2.39):
* 125,934 checks for 3 ≤ k ≤ 20, n ≤ 10k + 1;
* 774,792 checks for 3 ≤ k ≤ 12, n ≤ min(30k + 1, 400) (all 24,476 failures in this run are failures of (2.34)).

For fixed components, the n → ∞ versions of these conjectures reduce to inequalities between values of e_p(m). An
exploratory scan of p ∈ [0.005, 0.995], checked exactly at p = 1/50 and p = 199/200, shows no failure [OBSERVED].

## 7. Independent verification

* **Three verifiers for the certificates.** Each uses a different formula for N and a different language:
  * Python, order-(k + 1) recursion plus exact BI from Lemma 0, with self-tests against brute-force enumeration of
    strings and of BI;
  * PARI/GP, transfer matrix;
  * Node.js BigInt, k-term recursion.
  All 38 certificates pass all three.
* **The search itself.** It was run twice with different algorithms (polynomial BI with exact root counting; integer
  suffix minima), with identical first counterexamples for k ≤ 12. All 24,476 failures found for k ≤ 12 were re-checked
  by a third evaluation: all are strict (no ties).
* **Lemma checks.** Lemmas 2(a), (c), (e), (f), 3 and 5 were checked in rigorous ball arithmetic (Arb) for
  3 ≤ k ≤ 60, together with certified signs of e(tk) for 2 ≤ t ≤ 40.
* **Positive controls.** The published disproofs (2.18), (2.21), (2.28), (2.29), (2.31) are flagged by the ≻u test.
  Yao's numerical Examples 1 and 3 are reproduced to all printed digits.
* **Red team.** An independent re-derivation and replication was performed by a separate agent
  (`RED_TEAM/PS-A01_RED_TEAM.md`). [To be summarised when complete.]

## 8. Sensitivity to conventions

* **Strictness.** All counterexamples are strict reversals, I_n(i) < I_n(tk + 1), so they refute (2.34) whether ≻c is
  read as strict or weak.
* **First half.** Witnesses satisfy n ≥ 2i. For odd n we use i = ⌊n/2⌋ < (n + 1)/2, so the middle component itself is
  never needed.
* **Range of t.** The smallest counterexamples use t = 9–39. If (2.34) had been intended only for small t (e.g.
  t ≤ 8), our results would not contradict it for k ≤ 7. Its wording, "t ≥ 2", has no upper limit.
* **Floating point.** In a first exploratory run, a floating-point probe of the n → ∞ versions produced spurious
  "failures" at small p through catastrophic cancellation in the order-(k + 1) recurrence. Exact checks removed them
  (Section 6). All claims in this paper rest on exact arithmetic.

## 9. Limitations

* The theorem is asymptotic in n. For each k we certify the smallest n exactly only for k ≤ 40.
* The proof of Theorem 1 is not quantitative: it does not give n_0(k, t) or the first failing t for general k. The
  pattern "first t = k − 1 for k ≥ 13" is observed, not proved.
* We have not read Chang, Chen and Hwang (2002) or the journal version Zhu, Yao and Kuo (2012). The exact wording of
  (2.34) there, including any range restrictions, must be checked (Section 3).
* The violations are practically negligible for the CAP (relative differences below 10^{−13}). The contribution is to
  the theory of BI patterns, not to CAP heuristics.

## 10. Reproducibility statement

All results are deterministic. Commands (about one minute on one CPU):

```
cd publication_scout/ACTIVE_PROJECTS/PS-A01_birnbaum_234
python3 verify/find_first.py 3 40            # exhaustive search -> certificates/first_counterexamples.json
python3 verify/certify.py certificates/first_counterexamples.json
gp -q -f verify/certify.gp < /dev/null
node verify/certify.mjs certificates/first_counterexamples.json
python3 verify/lemma_checks.py 60 40          # needs python-flint (Arb)
```

The exhaustive checks of all eight conjectures are in `DEEP_DIVES/pilots/birnbaum/` (`test_conjectures.py`, logs).

## 11. Data and code availability

No external data are used. Code and certificates are in the repository directories named above. They will be archived
with a DOI (e.g. Zenodo) at submission.

## 12. AI-use disclosure (draft; to be adapted to the venue's policy)

> The computations, the proofs in Sections 5.1–5.2, and a first draft of this manuscript were produced with the
> assistance of an AI system (Anthropic's Claude, used as an autonomous research agent) under the direction of the
> author(s). The author(s) checked [to be completed: which parts were checked by hand]. All numerical claims are backed
> by exact computations that can be re-run with the code provided. The AI system is not an author and bears no
> responsibility for the content.

## 13. Conclusion

Conjecture (2.34) on structural Birnbaum importance of Lin/Con/k/n:F systems is true for k = 2 and false for every
k ≥ 3. The failure mechanism is the oscillating sign of the Binet error of k-bonacci numbers at multiples of k. The
counterexamples are exponentially small and start near n ≈ 2k². The other patterns in the list, including the uniform
ones used by CAP heuristics, remain consistent with all our exact tests. Their proofs remain open.

## References

(Verified entries only; inspection level in brackets. See `references.bib`.)

* H.-W. Chang, R.J. Chen, F.K. Hwang (2002). The structural Birnbaum importance of consecutive-k systems. *Journal of
  Combinatorial Optimization* 6(2):183–197. doi:10.1023/A:1013803728112. [metadata; not read]
* G.P. Dresden, Z. Du (2014). A simplified Binet formula for k-generalized Fibonacci numbers. *Journal of Integer
  Sequences* 17, Article 14.4.7. arXiv:0905.0304. [metadata/snippet]
* W. Kuo, X. Zhu (2012). *Importance Measures in Reliability, Risk, and Optimization*. Wiley. doi:10.1002/9781118314593.
  [metadata]
* E.P. Miles (1960). Generalized Fibonacci numbers and associated matrices. *American Mathematical Monthly*
  67(8):745–752. doi:10.1080/00029890.1960.11989593. [metadata]
* M.D. Miller (1971). On generalized Fibonacci numbers. *American Mathematical Monthly* 78(10):1108–1109.
  doi:10.1080/00029890.1971.11992952. [metadata]
* D.A. Wolfram (1998). Solving generalized Fibonacci recurrences. *Fibonacci Quarterly* 36(2):129–145.
  doi:10.1080/00150517.1998.12428948. [metadata]
* Q. Yao (2011). *Birnbaum Importance Patterns and Their Applications in the Component Assignment Problem*. PhD
  dissertation, University of Tennessee, Knoxville. https://trace.tennessee.edu/utk_graddiss/1043/ [full text]
* Q. Yao, X. Zhu, W. Kuo (2011). Heuristics for component assignment problems based on the Birnbaum importance. *IIE
  Transactions* 43(9):633–646. doi:10.1080/0740817X.2010.532856. [metadata]
* X. Zhu, Q. Yao, W. Kuo (2012). Patterns of the Birnbaum importance in linear consecutive-k-out-of-n systems. *IIE
  Transactions* 44(4):277–290. doi:10.1080/0740817X.2011.566909. [metadata; not read]

## Supplementary material

* S1. Certificates (k, n, i, j) for k = 3..40: `supplementary/first_counterexamples.json` (copy of the project file).
* S2. Verifier listings: `verify/certify.py`, `certify.gp`, `certify.mjs`.
* S3. Certified table of signs of e(tk), 3 ≤ k ≤ 60, 2 ≤ t ≤ 40: `verify/lemma_checks_output.txt`.
* S4. Exhaustive-check logs for all eight conjectures: `DEEP_DIVES/pilots/birnbaum/run_*.log`.
